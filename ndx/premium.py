"""The Nasdaq-100 variance-premium test (pre-registered gate for leg B).

Carr and Wu (2009) measure the variance risk premium as the log ratio of
realised to implied variance over the option's life:

    LR_t = ln( RV_{t+1..t+21} / IV_t^2 ),   IV_t = VXN_t / 100

A negative mean is a premium to the seller (implied above realised). The test
computes LR for the Nasdaq-100 (VXN) and the S&P 500 (VIX) on NON-OVERLAPPING
21-trading-day windows starting on the first trading day of each month, so
observations are close to independent, and reports the mean, a stationary
block-bootstrap confidence interval and one-sided p-value, by sub-period.

Pass criterion (registered in docs/PREREGISTRATION.md):
  1. NDX mean LR < 0 with bootstrap p < 0.05 over 2010-2026.
  2. NDX mean LR is at least MIN_RATIO_TO_SPX times the S&P 500's mean LR
     (i.e. the Nasdaq premium is not materially smaller).
  3. The sign holds in both sub-periods (2010-2019 and 2020 onward).

Also reported: the variance-swap P&L proxy in vol points, (IV^2 - RV) / (2 IV),
and the same statistics on the switch test (be in the Cboe PUT / BXNT index
only when the leg-A gate reads calm) when the Cboe series are available.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import config as C
from . import stats as S


def log_ratio(close: pd.Series, iv: pd.Series, h: int = C.H) -> pd.Series:
    """Non-overlapping monthly log(RV_fwd / IV^2). Indexed by window start."""
    r = np.log(close).diff()
    rv_fwd = (r ** 2).rolling(h).mean().shift(-h) * C.TRADING_DAYS
    iv2 = (iv / 100) ** 2
    lr = np.log(rv_fwd / iv2)
    starts = close.index.to_series().groupby(close.index.to_period("M")).first()
    lr = lr.reindex(starts.values).dropna()
    return lr


def vs_pnl_volpoints(close: pd.Series, iv: pd.Series, h: int = C.H) -> pd.Series:
    """Short variance-swap P&L proxy in volatility points: (IV^2 - RV)/(2 IV)."""
    r = np.log(close).diff()
    rv_fwd = (r ** 2).rolling(h).mean().shift(-h) * C.TRADING_DAYS
    iv_d = iv / 100
    pnl = (iv_d ** 2 - rv_fwd) / (2 * iv_d) * 100
    starts = close.index.to_series().groupby(close.index.to_period("M")).first()
    return pnl.reindex(starts.values).dropna()


def log_ratio_overlapping(close: pd.Series, iv: pd.Series, h: int = C.H) -> pd.Series:
    """Daily overlapping log(RV_fwd / IV^2); inference needs a block bootstrap."""
    r = np.log(close).diff()
    rv_fwd = (r ** 2).rolling(h).mean().shift(-h) * C.TRADING_DAYS
    return np.log(rv_fwd / (iv / 100) ** 2).dropna()


def log_ratio_calendar(close: pd.Series, iv: pd.Series, days: int = 30) -> pd.Series:
    """Windows matched to the index definition: realised variance over the
    trading days in (t, t + 30 calendar days], non-overlapping monthly starts."""
    r = np.log(close).diff()
    starts = close.index.to_series().groupby(close.index.to_period("M")).first().values
    out = {}
    for t in starts:
        t = pd.Timestamp(t)
        seg = r.loc[t + pd.Timedelta(days=1): t + pd.Timedelta(days=days)]
        if len(seg) < 15 or pd.isna(iv.get(t)):
            continue
        rv = (seg ** 2).mean() * C.TRADING_DAYS
        out[t] = np.log(rv / (iv.loc[t] / 100) ** 2)
    return pd.Series(out)


def by_year(lr: pd.Series) -> pd.DataFrame:
    g = lr.groupby(lr.index.year)
    df = pd.DataFrame({"mean": g.mean(), "n": g.size(), "share_negative": g.apply(lambda x: (x < 0).mean())})
    df.index.name = "year"
    return df


def by_iv_tercile(lr: pd.Series, iv: pd.Series) -> pd.DataFrame:
    """Premium conditional on the implied-vol level at the window start."""
    iv_s = iv.reindex(lr.index)
    q = pd.qcut(iv_s.rank(method="first"), 3, labels=["low IV", "mid IV", "high IV"])
    g = lr.groupby(q, observed=True)
    df = pd.DataFrame({"mean": g.mean(), "n": g.size(), "share_negative": g.apply(lambda x: (x < 0).mean()),
                       "iv_mean": iv_s.groupby(q, observed=True).mean()})
    df.index.name = "tercile"
    return df


def clean_volq(v: pd.Series) -> pd.Series:
    """Drop non-positive prints and stale stretches (the Nasdaq feed has
    returned a single frozen value since late September 2023)."""
    v = v.where(v > 0)
    run_id = (v.diff() != 0).cumsum()
    run_len = v.groupby(run_id).transform("size")
    return v.where(run_len <= 5)


def _summarise(x: pd.Series, label: str, seed: int) -> dict:
    b = S.boot_mean(x.values, n_boot=C.BOOTSTRAP_N, mean_block=3, seed=seed)
    return dict(series=label, n=b["n"], mean=b["mean"], ci_lo=b["ci_lo"], ci_hi=b["ci_hi"],
                p_mean_lt_zero=b["p_lt_zero"], se=b["se"],
                share_negative=float((x < 0).mean()), worst=float(x.max()), best=float(x.min()))


def run(panel: pd.DataFrame, gate: pd.Series | None = None) -> dict:
    out: dict = {"rows": [], "pass": None, "notes": []}
    need = {"ndx", "vxn"}
    if not need <= set(panel.columns):
        out["notes"].append("VXN or NDX missing; premium test not run")
        return out
    have_spx = {"spx", "vix"} <= set(panel.columns) and panel["spx"].notna().sum() > 2500
    periods = [("full", C.PREMIUM["start"], None)] + [
        (f"sub{i+1}", a, b) for i, (a, b) in enumerate(C.PREMIUM["subperiods"])]
    lr_ndx = log_ratio(panel["ndx"], panel["vxn"])
    lr_spx = log_ratio(panel["spx"], panel["vix"]) if have_spx else None
    vp_ndx = vs_pnl_volpoints(panel["ndx"], panel["vxn"])
    vp_spx = vs_pnl_volpoints(panel["spx"], panel["vix"]) if have_spx else None

    stats = {}
    for pname, a, b in periods:
        x = lr_ndx.loc[a:b]
        if len(x) >= 12:
            row = _summarise(x, "NDX log(RV/IV2)", C.SEED)
            row["period"] = pname
            stats[(pname, "ndx")] = row
            out["rows"].append(row)
            vrow = _summarise(vp_ndx.loc[a:b], "NDX short-VS P&L (vol pts)", C.SEED)
            vrow["period"] = pname
            out["rows"].append(vrow)
        if lr_spx is not None:
            y = lr_spx.loc[a:b]
            if len(y) >= 12:
                row = _summarise(y, "SPX log(RV/IV2)", C.SEED)
                row["period"] = pname
                stats[(pname, "spx")] = row
                out["rows"].append(row)
                vrow = _summarise(vp_spx.loc[a:b], "SPX short-VS P&L (vol pts)", C.SEED)
                vrow["period"] = pname
                out["rows"].append(vrow)
        if lr_spx is not None:
            d = pd.concat([lr_ndx, lr_spx], axis=1).dropna().loc[a:b]
            if len(d) >= 12:
                diff = S.boot_mean((d.iloc[:, 0] - d.iloc[:, 1]).values, n_boot=C.BOOTSTRAP_N, mean_block=3, seed=C.SEED)
                out["rows"].append(dict(series="NDX minus SPX log premium", period=pname, n=diff["n"],
                                        mean=diff["mean"], ci_lo=diff["ci_lo"], ci_hi=diff["ci_hi"],
                                        p_mean_lt_zero=diff["p_lt_zero"], se=diff["se"],
                                        share_negative=np.nan, worst=np.nan, best=np.nan))

    # ---- pass criteria
    crit = {}
    full = stats.get(("full", "ndx"))
    if full:
        crit["ndx_premium_negative_and_significant"] = bool(full["mean"] < 0 and full["p_mean_lt_zero"] < C.PREMIUM["alpha"])
        subs = [stats.get((f"sub{i+1}", "ndx")) for i in range(len(C.PREMIUM["subperiods"]))]
        crit["sign_holds_in_subperiods"] = bool(all(s is not None and s["mean"] < 0 for s in subs))
        spx = stats.get(("full", "spx"))
        if spx and spx["mean"] < 0:
            crit["ndx_at_least_min_ratio_of_spx"] = bool(full["mean"] <= C.PREMIUM["min_ratio_to_spx"] * spx["mean"])
            crit["ratio_ndx_to_spx"] = float(full["mean"] / spx["mean"])
        else:
            crit["ndx_at_least_min_ratio_of_spx"] = None
            out["notes"].append("S&P 500 comparison unavailable or S&P premium not negative")
        decided = [v for k, v in crit.items() if isinstance(v, bool)]
        out["pass"] = bool(all(decided)) if decided and crit.get("ndx_at_least_min_ratio_of_spx") is not None else None
    out["criteria"] = crit

    # ---- robustness (reported, not criteria)
    rob = {}
    start = C.PREMIUM["start"]
    try:
        ov = log_ratio_overlapping(panel["ndx"], panel["vxn"]).loc[start:]
        b = S.boot_mean(ov.values, n_boot=C.BOOTSTRAP_N, mean_block=21, seed=C.SEED)
        rob["ndx_overlapping_daily"] = dict(mean=b["mean"], ci_lo=b["ci_lo"], ci_hi=b["ci_hi"], p_lt_zero=b["p_lt_zero"], n=b["n"])
        cal = log_ratio_calendar(panel["ndx"], panel["vxn"]).loc[start:]
        b = S.boot_mean(cal.values, n_boot=C.BOOTSTRAP_N, mean_block=3, seed=C.SEED)
        rob["ndx_30_calendar_days"] = dict(mean=b["mean"], ci_lo=b["ci_lo"], ci_hi=b["ci_hi"], p_lt_zero=b["p_lt_zero"], n=b["n"])
        ex = lr_ndx.loc[start:]
        ex = ex[~((ex.index >= "2020-02-01") & (ex.index <= "2020-04-30"))]
        b = S.boot_mean(ex.values, n_boot=C.BOOTSTRAP_N, mean_block=3, seed=C.SEED)
        rob["ndx_excluding_feb_apr_2020"] = dict(mean=b["mean"], ci_lo=b["ci_lo"], ci_hi=b["ci_hi"], p_lt_zero=b["p_lt_zero"], n=b["n"])
        rob["ndx_by_year"] = by_year(lr_ndx.loc[start:]).round(3).reset_index().to_dict(orient="records")
        rob["ndx_by_iv_tercile"] = by_iv_tercile(lr_ndx.loc[start:], panel["vxn"]).round(3).reset_index().to_dict(orient="records")
        if lr_spx is not None:
            rob["spx_by_year"] = by_year(lr_spx.loc[start:]).round(3).reset_index().to_dict(orient="records")
            ovs = log_ratio_overlapping(panel["spx"], panel["vix"]).loc[start:]
            b = S.boot_mean(ovs.values, n_boot=C.BOOTSTRAP_N, mean_block=21, seed=C.SEED)
            rob["spx_overlapping_daily"] = dict(mean=b["mean"], ci_lo=b["ci_lo"], ci_hi=b["ci_hi"], p_lt_zero=b["p_lt_zero"], n=b["n"])
        vq = clean_volq(panel["volq"]) if "volq" in panel else None
        if vq is not None and vq.notna().sum() > 500:
            lv = log_ratio(panel["ndx"], vq).replace([np.inf, -np.inf], np.nan).dropna()
            vx = lr_ndx.reindex(lv.index).dropna()
            lv = lv.reindex(vx.index)
            b = S.boot_mean(lv.values, n_boot=C.BOOTSTRAP_N, mean_block=3, seed=C.SEED)
            b2 = S.boot_mean(vx.values, n_boot=C.BOOTSTRAP_N, mean_block=3, seed=C.SEED)
            rob["volq_cross_check"] = dict(volq_mean=b["mean"], volq_ci=[b["ci_lo"], b["ci_hi"]], vxn_same_window_mean=b2["mean"],
                                          n=b["n"], first=str(lv.index[0].date()), last=str(lv.index[-1].date()),
                                          corr=float(np.corrcoef(lv.values, vx.values)[0, 1]))
        else:
            rob["volq_cross_check"] = "VOLQ history unavailable"
    except Exception as e:  # noqa: BLE001
        rob["error"] = str(e)
    out["robustness"] = rob

    # ---- switch test on Cboe benchmark indices
    if gate is not None:
        for name in ("put", "bxnt", "bxn"):
            if name in panel and panel[name].notna().sum() > 1000:
                out.setdefault("switch", {})[name] = switch_test(panel, name, gate)
    return out


def switch_test(panel: pd.DataFrame, index_name: str, gate: pd.Series, start: str = C.PREMIUM["start"]) -> dict:
    """Be in the option-writing index when the gate is calm (1), in cash (0)
    otherwise, with the gate read at the previous month end (monthly cycle)."""
    px = panel[index_name].dropna()
    r = px.pct_change()
    from .data import cash_series
    cash = cash_series(panel).reindex(r.index).fillna(0.0)
    g = gate.reindex(px.index).ffill()
    g_m = g.resample("ME").last().reindex(px.index, method="ffill").shift(1)  # decided at month end, applied next month
    on = (g_m >= 0.5).astype(float)
    r_sw = (on.shift(1) * r + (1 - on.shift(1)) * cash).loc[start:]
    r_un = r.loc[start:]
    m_sw = dict(sharpe=S.sharpe((r_sw - cash.loc[start:]).values), max_dd=S.max_drawdown(r_sw.dropna().values),
                ann_return=float((1 + r_sw.dropna()).prod() ** (C.TRADING_DAYS / r_sw.dropna().size) - 1),
                ann_vol=float(r_sw.std(ddof=1) * np.sqrt(C.TRADING_DAYS)), share_on=float(on.loc[start:].mean()))
    m_un = dict(sharpe=S.sharpe((r_un - cash.loc[start:]).values), max_dd=S.max_drawdown(r_un.dropna().values),
                ann_return=float((1 + r_un.dropna()).prod() ** (C.TRADING_DAYS / r_un.dropna().size) - 1),
                ann_vol=float(r_un.std(ddof=1) * np.sqrt(C.TRADING_DAYS)))
    dd = S.boot_stat_diff(r_sw.values, r_un.values, S.max_drawdown, n_boot=500, seed=C.SEED)
    return dict(index=index_name, switched=m_sw, unconditioned=m_un, maxdd_diff_boot=dd)
