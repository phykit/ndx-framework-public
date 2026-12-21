"""Registration 3: forward shadow track for the fixed-depth cut.

Tracking only. Nothing here sizes a position or writes to state/. The record is
recomputed from committed closes on every run, as the live record is, and
sessions before C.SHADOW["start"] never enter it.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import backtest, config as C, stats as S

MATCHED = "exposure-matched-scaler"
SHADOW_TARGET_MULT = C.TARGET_MULT_SHRUNK     # the rule's own target: 0.8 * sigma_LR


def drawdown_path(r: pd.Series) -> pd.Series:
    """Drawdown from the running peak, with the starting value of 1 as a peak."""
    x = (1 + r).cumprod()
    return 1 - x / x.cummax().clip(lower=1.0)


def first_breach(r: pd.Series, start: pd.Timestamp) -> pd.Timestamp | None:
    """First session whose drawdown exceeded the cutoff in force on that session.
    Later growth of the cutoff does not undo a breach."""
    for t, dd in drawdown_path(r).items():
        months = max(1, int(round((t - start).days / 30.4)))
        if dd > S.drawdown_cutoff(months, C.MONITOR["dd_cutoff_k"]):
            return t
    return None


def risk(r: pd.Series) -> dict:
    vol = r.rolling(21).std(ddof=1) * np.sqrt(C.TRADING_DAYS)
    return dict(cum_return=float((1 + r).prod() - 1), max_dd=float(drawdown_path(r).max()),
                es99=backtest._es(r, 0.01), vol_of_vol=float(vol.std(ddof=1)))


def last_completed_review(index: pd.DatetimeIndex) -> int | None:
    """Latest review year whose last session is certainly in the data, i.e. the
    data contain a session of a later year."""
    done = [y for y in C.SHADOW["review_years"] if index[-1].year > y]
    return max(done) if done else None


def assess(rets: pd.DataFrame, held: pd.DataFrame) -> dict:
    """Informative-window test and the five success criteria on one window."""
    cfg = C.SHADOW
    m = {c: risk(rets[c]) for c in rets}
    s, p, x = m[cfg["rule"]], m[cfg["benchmark"]], m[MATCHED]
    reduced = int((held[cfg["rule"]] < 0.999).sum())
    return dict(
        metrics=m, reduced_sessions=reduced,
        informative=bool(p["max_dd"] >= cfg["min_benchmark_dd"] and reduced >= cfg["min_reduced_sessions"]),
        criteria={
            "Max drawdown lower than the plain scaler": bool(s["max_dd"] < p["max_dd"]),
            "ES99 lower than the plain scaler": bool(s["es99"] < p["es99"]),
            "Vol-of-vol lower than the plain scaler": bool(s["vol_of_vol"] < p["vol_of_vol"]),
            "Max drawdown lower than the exposure-matched scaler": bool(s["max_dd"] < x["max_dd"]),
            "ES99 lower than the exposure-matched scaler": bool(s["es99"] < x["es99"]),
        })


def window(panel: pd.DataFrame, weights: pd.DataFrame, end: str | None = None) -> tuple[pd.DataFrame, pd.DataFrame, float]:
    """Forward returns and held weights (decided at the prior close) of the shadow
    rule and both benchmarks, from the registered start to `end`."""
    cfg = C.SHADOW
    w = weights[[cfg["rule"], cfg["benchmark"]]].copy()
    h = w.shift(1).loc[cfg["start"]:end].dropna()
    c = float(h[cfg["rule"]].mean() / h[cfg["benchmark"]].mean()) if len(h) else np.nan
    w[MATCHED] = (c * w[cfg["benchmark"]]).clip(upper=C.LEVERAGE_CAP)
    rets = backtest.strategy_returns(panel, w).loc[cfg["start"]:end].dropna()
    return rets, w.shift(1).reindex(rets.index), c


def record(panel: pd.DataFrame, weights: pd.DataFrame, f: pd.DataFrame) -> dict:
    cfg = C.SHADOW
    start = pd.Timestamp(cfg["start"])
    w = weights[cfg["rule"]].dropna()
    out = dict(start=cfg["start"], days=0, status="NOT STARTED",
               asof=w.index[-1].date().isoformat(), weight=float(w.iloc[-1]),
               weight_live=float(weights[C.LIVE_RULE].dropna().iloc[-1]))
    rets, held, c = window(panel, weights)
    if rets.empty:
        return out
    r = rets[cfg["rule"]]
    out.update(days=len(rets), c=c, held_mean=held.mean().to_dict(), status="RUNNING", record=rets,
               current_dd=float(drawdown_path(r).iloc[-1]), **assess(rets, held))
    months = max(1, int(round((rets.index[-1] - start).days / 30.4)))
    out["cutoff"] = S.drawdown_cutoff(months, C.MONITOR["dd_cutoff_k"])
    turn = weights[cfg["rule"]].diff().abs().reindex(rets.index).sum()
    out["turnover_per_year"] = float(turn / len(rets) * C.TRADING_DAYS)
    red = held[cfg["rule"]] < 0.999
    if red.sum() >= cfg["min_reduced_sessions"]:
        target = SHADOW_TARGET_MULT * f["sigma_lr"].reindex(rets.index)[red].mean()
        out["vol_ratio_reduced"] = float(r[red].std(ddof=1) * np.sqrt(C.TRADING_DAYS) / target)

    # Verdict: the earliest of a drawdown kill and an informative annual review.
    breach = first_breach(r, start)
    last = last_completed_review(rets.index)
    for y in cfg["review_years"]:
        if breach is not None and breach.year <= y:
            break
        if last is None or y > last:
            break
        a = assess(*window(panel, weights, f"{y}-12-31")[:2])
        if a["informative"]:
            passed = all(a["criteria"].values())
            out["status"] = f"{'PASSED' if passed else 'KILLED: failed'} at the {y} review"
            out["review"] = dict(year=y, **a)
            return out
        out["status"] = (f"CLOSED: unresolved at the {y} review" if y == cfg["review_years"][-1]
                         else f"RUNNING: {y} review inconclusive")
    if breach is not None and not out["status"].startswith("CLOSED"):
        out["status"] = f"KILLED: drawdown cutoff breached on {breach.date()}"
    return out


def write_report(s: dict) -> None:
    from .report import _f
    rule, bench = C.SHADOW["rule"], C.SHADOW["benchmark"]
    L = [f"# Shadow track: fixed-depth cut (registration 3, from {C.SHADOW['start']})", "",
         "Tracking only: this rule is never sized and does not affect the live rule or `state/target.json`. "
         "Exposure is 0.5 when the EWMA forecast exceeds 0.8 × σ_LR, otherwise 1. "
         "Everything before the start date is in-sample and is not shown here.", ""]
    if "error" in s:
        L.append(f"**The shadow track failed on this run:** {s['error']}. The live rule is unaffected.")
    elif s["days"] == 0:
        L += [f"Status: **{s['status']}**. No forward sessions yet.", "",
              f"At the close of {s['asof']}: shadow weight {_f(s['weight'], 3)}, live rule {_f(s['weight_live'], 3)}."]
    else:
        names = {rule: "Shadow rule", bench: "Plain scaler (live rule)", MATCHED: "Exposure-matched scaler"}
        L += [f"Status: **{s['status']}**. Sessions: {s['days']}. "
              f"At the close of {s['asof']}: shadow weight {_f(s['weight'], 3)}, live rule {_f(s['weight_live'], 3)}.", "",
              f"Shadow drawdown: current {_f(s['current_dd'], 1, True)}, max {_f(s['metrics'][rule]['max_dd'], 1, True)}, "
              f"cutoff now {_f(s['cutoff'], 1, True)}.", "",
              "| Track | Return | MaxDD | ES99 (d) | Vol-of-vol | Mean exposure held |", "|---|---|---|---|---|---|"]
        for k, label in names.items():
            m = s["metrics"][k]
            L.append(f"| {label} | {_f(m['cum_return'], 2, True)} | {_f(m['max_dd'], 1, True)} | {_f(m['es99'], 2, True)} | "
                     f"{_f(m['vol_of_vol'], 3)} | {_f(s['held_mean'][k], 3)} |")
        L += ["", f"The exposure-matched scaler is {_f(s['c'], 3)} × the plain scaler, set so that average exposure equals the "
              "shadow rule's to date; its past returns are restated as that ratio moves.", "",
              "## Success criteria, reading to date (a verdict only at an annual review)", ""]
        L += [f"- {k}: {'yes' if v else 'no'}" for k, v in s["criteria"].items()]
        L += ["", f"Informative window: {'yes' if s['informative'] else 'not yet'} (needs a plain-scaler drawdown of "
              f"{_f(C.SHADOW['min_benchmark_dd'], 0, True)} and {C.SHADOW['min_reduced_sessions']} reduced sessions; "
              f"so far {_f(s['metrics'][bench]['max_dd'], 1, True)} and {s['reduced_sessions']}).", "",
              f"Turnover {_f(s['turnover_per_year'])} a year"
              f"{' (**above the grid range**)' if s['turnover_per_year'] > C.SHADOW['turnover_flag'] else ''}."]
        if "vol_ratio_reduced" in s:
            lo, hi = C.MONITOR["vol_band"]
            q = s["vol_ratio_reduced"]
            L.append(f"Realised vol on reduced sessions / own target: {_f(q)} ({'in band' if lo <= q <= hi else '**out of band**, flag only'}).")
        if "review" in s:
            L += ["", f"## Verdict at the {s['review']['year']} review", ""]
            L += [f"- {k}: **{'met' if v else 'not met'}**" for k, v in s["review"]["criteria"].items()]
        L += ["", "| Date | Shadow | Plain scaler | Exposure-matched |", "|---|---|---|---|"]
        for d, row in s["record"].tail(15).iterrows():
            L.append(f"| {d.date()} | {_f(row[rule], 2, True)} | {_f(row[bench], 2, True)} | {_f(row[MATCHED], 2, True)} |")
    (C.REPORTS / "shadow.md").write_text("\n".join(L) + "\n")
