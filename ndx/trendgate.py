"""Registration 4: one-off 2x2 test of a 10-month trend gate.

    python -m ndx.trendgate

Outside the daily run by design. It reads the data caches from the registered
commit, not the working tree, writes reports/trendgate.md and
reports/trendgate.json, appends the two new rules to docs/TRIAL_LOG.csv, and
refuses to run a second time. Section names below refer to registration 4 in
docs/PREREGISTRATION.md.

Drawdown is measured from the running peak with the starting value included, as
in registration 3 and in the calibration of these criteria.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import io
import json
import subprocess
import tarfile
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

from . import backtest, config as C, data, lega, stats as S, volforecast

DATA_COMMIT = "950894c"
DATA_END = "2026-12-18"
LOOKBACK = 10                       # month-end closes, the current one included
RETURN_FLOOR = 0.01                 # criterion 4, per year
ALPHA = 0.05                        # criterion 5
N_TRIALS_B = 35                     # 16 grid variants x 2 versions, plain scaler, 2 new rules
WINDOWS = {
    "A": dict(history="1986-01-02", start="1996-01-02", end="2010-12-31"),
    # Registered as 3 January 2011, but the live rule has no weight until the close of
    # 10 February 2011 (ten years of history from 2 February 2001). See DECISIONS.md.
    "B": dict(history=C.SAMPLE_START, start="2011-02-11", end=DATA_END),
}
EPISODES = {"2000 to 2002": ("2000-01-01", "2002-12-31"), "2007 to 2009": ("2007-01-01", "2009-12-31"),
            "2020": ("2020-01-01", "2020-12-31"), "2022": ("2022-01-01", "2022-12-31")}
CELLS = ["buy-hold", "gate-only", "scaler", "gate-scaler", "matched"]
LABEL = {"buy-hold": "Buy-and-hold", "gate-only": "Gate only", "scaler": "Plain scaler (live rule)",
         "gate-scaler": "**Gate + scaler (primary)**", "matched": "Exposure-matched scaler"}


# ------------------------------------------------------------------ signals
def month_ends(index: pd.DatetimeIndex) -> np.ndarray:
    """True on the last session of each calendar month. The final row is never a
    month end unless it is the month's last weekday: the month may be unfinished."""
    m = index.to_period("M")
    last = np.r_[m[1:] != m[:-1], False]
    last[-1] = (index[-1] + pd.offsets.BDay(1)).to_period("M") != m[-1]
    return last


def gate(price: np.ndarray, me: np.ndarray) -> np.ndarray:
    """Gate state decided at each close (rows = sessions, columns = paths). It
    changes only at month ends; NaN before the first LOOKBACK month ends."""
    at = np.flatnonzero(me)
    px = price[at]
    cs = np.cumsum(np.vstack([np.zeros((1, px.shape[1])), px]), axis=0)
    sma = (cs[LOOKBACK:] - cs[:-LOOKBACK]) / LOOKBACK
    on = np.full(px.shape, np.nan)
    on[LOOKBACK - 1:] = px[LOOKBACK - 1:] > sma
    k = np.searchsorted(at, np.arange(len(price)), side="right") - 1
    out = np.full(price.shape, np.nan)
    out[k >= 0] = on[k[k >= 0]]
    return out


def scaler(r: np.ndarray) -> np.ndarray:
    """min(1, sigma_LR / RV21) from simple returns; the first row carries none."""
    l2 = np.log1p(r[1:]) ** 2
    cs = np.cumsum(np.vstack([np.zeros((1, l2.shape[1])), l2]), axis=0)
    n = np.arange(len(r))                            # returns seen by row t
    w = np.full(r.shape, np.nan)
    t = n[n >= C.LONG_RUN_MIN_YEARS * C.TRADING_DAYS]
    w[t] = np.minimum(1.0, np.sqrt((cs[t] / t[:, None]) / ((cs[t] - cs[t - C.H]) / C.H)))
    return w


def port(w: np.ndarray, r: np.ndarray, cash: np.ndarray, i0: int, cost_bp: float) -> np.ndarray:
    """Net returns from row i0 on; section 4 accounting, as backtest.strategy_returns."""
    p = w[i0 - 1:-1]
    return (p * r[i0:] + (1 - p) * cash[i0:] - np.abs(w[i0:] - p) * cost_bp / 1e4
            - np.abs(p) * C.ROLL_COST_BP_PER_YEAR / 1e4 / C.TRADING_DAYS)


def mdd(x: np.ndarray) -> np.ndarray:
    v = np.cumprod(1 + x, axis=0)
    return np.max(1 - v / np.maximum(np.maximum.accumulate(v, axis=0), 1.0), axis=0)


def cells(r: np.ndarray, cash: np.ndarray, me: np.ndarray, i0: int,
          only: list[str] = CELLS) -> dict[str, np.ndarray]:
    """Weights decided at each close. r[0] is ignored (no prior close)."""
    price = np.cumprod(1 + np.vstack([np.zeros((1, r.shape[1])), r[1:]]), axis=0)
    g, s = gate(price, me), scaler(r)
    both = g * s
    c = both[i0 - 1:-1].mean(axis=0) / s[i0 - 1:-1].mean(axis=0)
    out = {"buy-hold": np.ones_like(s), "gate-only": g, "scaler": s, "gate-scaler": both, "matched": c * s}
    return {k: out[k] for k in only}


# ------------------------------------------------------------------ one window
def prepare(ndx: pd.Series, cash: pd.Series, win: dict) -> dict:
    """me comes from the full calendar, so the cut at `end` cannot create a month end."""
    me = pd.Series(month_ends(ndx.index), index=ndx.index).loc[win["history"]:win["end"]].values
    px = ndx.loc[win["history"]:win["end"]]
    i0 = int(px.index.searchsorted(pd.Timestamp(win["start"])))
    return dict(index=px.index, r=px.pct_change().values[:, None], cash=cash.reindex(px.index).values[:, None],
                me=me, i0=i0)


def returns(d: dict, w: dict[str, np.ndarray], cost_bp: float = C.COST_BP_PER_TURNOVER) -> pd.DataFrame:
    return pd.DataFrame({k: port(v, d["r"], d["cash"], d["i0"], cost_bp)[:, 0] for k, v in w.items()},
                        index=d["index"][d["i0"]:])


def ann(x: pd.Series) -> float:
    return float((1 + x).prod() ** (C.TRADING_DAYS / len(x)) - 1)


def criteria(R: pd.DataFrame) -> dict[str, bool]:
    dd = {k: float(mdd(R[[k]].values)[0]) for k in R}
    p, s, m = R["gate-scaler"], R["scaler"], R["matched"]
    return {"1. Max drawdown lower than the plain scaler": dd["gate-scaler"] < dd["scaler"],
            "2. ES99 lower than the plain scaler": backtest._es(p) < backtest._es(s),
            "3. Max drawdown lower than the matched scaler": dd["gate-scaler"] < dd["matched"],
            "4. Return no more than 1.0 pp below the matched scaler": ann(p) >= ann(m) - RETURN_FLOOR}


def t_stat(d: dict, r: np.ndarray, cash: np.ndarray) -> np.ndarray:
    w = cells(r, cash, d["me"], d["i0"], ["gate-scaler", "matched"])
    a, b = (mdd(port(w[k], r, cash, d["i0"], C.COST_BP_PER_TURNOVER)) for k in ("gate-scaler", "matched"))
    return np.log(a / b)


def bootstrap(d: dict, n_boot: int, rng: np.random.Generator, chunk: int = 50) -> np.ndarray:
    """log drawdown ratio on resampled (index return, bill return) days, with the
    volatility history included and every signal recomputed on the new path."""
    r, cash = d["r"][1:, 0], d["cash"][1:, 0]
    out = []
    for k in range(0, n_boot, chunk):
        idx = np.stack([S.stationary_bootstrap_idx(len(r), C.BOOTSTRAP_BLOCK, rng)
                        for _ in range(min(chunk, n_boot - k))], axis=1)
        pad = np.zeros((1, idx.shape[1]))
        out.append(t_stat(d, np.vstack([pad, r[idx]]), np.vstack([pad, cash[idx]])))
    return np.concatenate(out)


def evaluate(ndx: pd.Series, cash: pd.Series, windows: dict = WINDOWS, n_boot: int = C.BOOTSTRAP_N) -> dict:
    rng = np.random.default_rng(C.SEED)
    out, T, Tb = {}, [], []
    for name, win in windows.items():
        d = prepare(ndx, cash, win)
        w = cells(d["r"], d["cash"], d["me"], d["i0"])
        assert all(np.isfinite(v[d["i0"] - 1:]).all() for v in w.values()), f"window {name}: missing weights"
        R = returns(d, w)
        held = pd.DataFrame({k: v[d["i0"] - 1:-1, 0] for k, v in w.items()}, index=R.index)
        W = pd.DataFrame({k: v[d["i0"] - 1:, 0] for k, v in w.items()})
        t = float(t_stat(d, d["r"], d["cash"])[0])
        tb = bootstrap(d, n_boot, rng)
        T.append(t)
        Tb.append(tb)
        g = pd.Series(w["gate-only"][:, 0], index=d["index"]).iloc[d["i0"] - 1:]
        gm = g.iloc[:-1][d["me"][d["i0"] - 1:-1]]      # states held during the window
        m = {}
        for k in R:
            q = backtest.metrics(R[k], cash)
            q.update(max_dd=float(mdd(R[[k]].values)[0]), avg_exposure=float(held[k].mean()),
                     turnover_per_year=float(W[k].diff().abs().sum() / len(R) * C.TRADING_DAYS))
            m[k] = q
        inter = {q: (m["gate-scaler"][q] - m["scaler"][q]) - (m["gate-only"][q] - m["buy-hold"][q])
                 for q in ("max_dd", "es99_daily")}
        diffs = {}
        for ref in ("scaler", "matched"):
            for q, fn in (("max_dd", S.max_drawdown), ("es99", lambda x: backtest._es(pd.Series(x)))):
                diffs[f"{q} vs {ref}"] = S.boot_stat_diff(R["gate-scaler"], R[ref], fn, n_boot=n_boot,
                                                          mean_block=C.BOOTSTRAP_BLOCK, seed=C.SEED)
        R10 = returns(d, w, 10.0)
        out[name] = dict(
            window=win, sessions=len(R), returns=R, metrics=m, criteria=criteria(R), interaction=inter, t=t,
            p_window=float((1 + (tb <= t).sum()) / (1 + n_boot)), diffs=diffs,
            c=float(held["gate-scaler"].mean() / held["scaler"].mean()),
            switches=int((gm.diff().abs() > 0).sum()), months=len(gm), months_out=float((gm == 0).mean()),
            at_10bp=dict(criteria=criteria(R10), ann_return={k: ann(R10[k]) for k in R10},
                         max_dd={k: float(mdd(R10[[k]].values)[0]) for k in R10}),
            episodes={e: {k: float(mdd(R[[k]].loc[a:b].values)[0]) for k in R} for e, (a, b) in EPISODES.items()
                      if pd.Timestamp(a) >= R.index[0] and pd.Timestamp(b) <= R.index[-1]})
    obs, sim = float(np.mean(T)), np.mean(Tb, axis=0)
    p = float((1 + (sim <= obs).sum()) / (1 + n_boot))
    return dict(windows=out, T=obs, T_boot_median=float(np.median(sim)), p=p, n_boot=n_boot,
                passed=bool(p <= ALPHA and all(all(v["criteria"].values()) for v in out.values())))


def active_dsr(R: pd.DataFrame, grid: pd.DataFrame) -> dict:
    """DSR of the primary's monthly active return over the plain scaler at N = 35."""
    allr = pd.concat([grid, R[["gate-only", "gate-scaler", "scaler"]]], axis=1)
    mo = allr.resample("ME").apply(lambda x: (1 + x).prod() - 1)
    act = mo.drop(columns="scaler").sub(mo["scaler"], axis=0)
    sr = act.mean() / act.std(ddof=1)
    x = act["gate-scaler"].values
    return dict(active_sharpe=float(sr["gate-scaler"] * np.sqrt(12)), n_trials=N_TRIALS_B, n_months=len(x),
                dsr=S.dsr(sr["gate-scaler"], len(x), N_TRIALS_B, float(sr.var(ddof=1)),
                          float(backtest.sps_skew(x)), float(backtest.sps_kurt(x))))


# ------------------------------------------------------------------ registered data
def load_registered() -> tuple[pd.Series, pd.Series, pd.DataFrame]:
    """(NDX close from 1986, cash, daily panel) from the caches in DATA_COMMIT."""
    raw = subprocess.run(["git", "archive", DATA_COMMIT, "data/raw"], cwd=C.ROOT, check=True,
                         capture_output=True).stdout
    keep = C.DATA_RAW
    with tempfile.TemporaryDirectory() as tmp:
        tarfile.open(fileobj=io.BytesIO(raw)).extractall(tmp, filter="data")
        try:
            C.DATA_RAW = Path(tmp) / "data" / "raw"
            ndx = data.read_cache("ndx")["ndx"].dropna()
            close = data.read_cache("ndx_ohlc")["close"].dropna()
            bill = data.read_cache("tbill")["tbill"].dropna()
            panel = data.load_panel(offline=True).loc[C.SAMPLE_START:DATA_END]
        finally:
            C.DATA_RAW = keep
    ndx = ndx.combine_first(close).loc[:DATA_END]     # as load_panel, which starts in 1990
    b = bill.reindex(ndx.index.union(bill.index)).ffill(limit=5).reindex(ndx.index)
    return ndx, data.cash_series(pd.DataFrame({"tbill": b})), panel


# ------------------------------------------------------------------ output
def append_trials(res: dict, ndx: pd.Series, path: Path) -> None:
    h = hashlib.sha256(pd.util.hash_pandas_object(ndx).values.tobytes()).hexdigest()[:12]
    old = pd.read_csv(path)
    rows = [dict(run_date=dt.date.today().isoformat(), data_hash=h, grid_version=f"reg4-window-{n}", variant=v,
                 **w["metrics"][v]) for n, w in res["windows"].items() for v in ("gate-only", "gate-scaler")]
    pd.DataFrame(rows).reindex(columns=old.columns).to_csv(path, mode="a", header=False, index=False)


def markdown(res: dict, code: str) -> str:
    pc = lambda x, n=1: f"{100 * x:.{n}f}%"
    L = ["# Trend-gate test (registration 4)", "",
         f"**Result: {'PASS' if res['passed'] else 'FAIL'}.** One run, {dt.date.today().isoformat()}, code `{code}`, "
         f"data caches of commit `{DATA_COMMIT}` to {DATA_END}. The history is not out-of-sample evidence; see "
         "registration 4 in `docs/PREREGISTRATION.md`.", "", "## Criteria", "",
         "| Criterion | Window A, 1996 to 2010 | Window B, 2011 to 2026 |", "|---|---|---|"]
    A, B = res["windows"]["A"], res["windows"]["B"]
    yn = lambda v: "met" if v else "**not met**"
    L += [f"| {k} | {yn(A['criteria'][k])} | {yn(B['criteria'][k])} |" for k in A["criteria"]]
    ok = res["p"] <= ALPHA
    L += [f"| 5. Bootstrap p at most {ALPHA} (both windows together) | {yn(ok)}: p = {res['p']:.3f} | |", "",
          f"T = {res['T']:.3f} (A {A['t']:.3f}, B {B['t']:.3f}); median on resampled paths {res['T_boot_median']:.3f}. "
          f"Window p-values, for information: A {A['p_window']:.3f}, B {B['p_window']:.3f}."]
    for n, w in res["windows"].items():
        L += ["", f"## Window {n}: {w['window']['start']} to {w['window']['end']} ({w['sessions']} sessions)", "",
              "| Rule | Return | Vol | Sharpe | CER γ=5 | MaxDD | ES99 (d) | Vol-of-vol | Mean exposure | Turnover |",
              "|---|---|---|---|---|---|---|---|---|---|"]
        for k, m in w["metrics"].items():
            L.append(f"| {LABEL[k]} | {pc(m['ann_return'])} | {pc(m['ann_vol'])} | {m['sharpe']:.2f} | {pc(m['cer_gamma5'])} | "
                     f"{pc(m['max_dd'])} | {pc(m['es99_daily'], 2)} | {m['vol_of_vol']:.3f} | {m['avg_exposure']:.2f} | "
                     f"{m['turnover_per_year']:.2f} |")
        i = w["interaction"]
        L += ["", f"Gate out in {pc(w['months_out'], 0)} of {w['months']} months, {w['switches']} switches. c = {w['c']:.3f}. "
              f"Interaction: max drawdown {100 * i['max_dd']:+.1f} pp, ES99 {100 * i['es99_daily']:+.2f} pp.", "",
              "| Primary minus | Difference | 95% bootstrap interval |", "|---|---|---|"]
        L += [f"| {k} | {100 * v['diff']:+.2f} pp | {100 * v['ci_lo']:+.2f} to {100 * v['ci_hi']:+.2f} |"
              for k, v in w["diffs"].items()]
        z = w["at_10bp"]
        L += ["", f"At 10 bp per unit of turnover: primary return {pc(z['ann_return']['gate-scaler'])}, matched "
              f"{pc(z['ann_return']['matched'])}, scaler {pc(z['ann_return']['scaler'])}; criteria 1 to 4 "
              f"{', '.join('met' if v else 'not met' for v in z['criteria'].values())}."]
    L += ["", "## Drawdown inside each fall (description only)", "",
          "| Period | " + " | ".join(LABEL[k].replace("**", "") for k in CELLS) + " |", "|---" * (len(CELLS) + 1) + "|"]
    for w in res["windows"].values():
        L += [f"| {e} | " + " | ".join(pc(v[k]) for k in CELLS) + " |" for e, v in w["episodes"].items()]
    if "dsr" in res:
        q = res["dsr"]
        L += ["", f"DSR of the primary's active return over the plain scaler, window B, N = {q['n_trials']}: {q['dsr']:.3f} "
              f"(active Sharpe {q['active_sharpe']:.2f}, {q['n_months']} months). Not a criterion."]
    return "\n".join(L) + "\n"


def main() -> None:
    out = C.REPORTS / "trendgate.md"
    if out.exists():
        raise SystemExit("reports/trendgate.md exists: registration 4 allows one run")
    git = lambda *a: subprocess.run(["git", *a], cwd=C.ROOT, check=True, capture_output=True, text=True).stdout.strip()
    if git("status", "--porcelain", "ndx", "tests"):
        raise SystemExit("commit the code before running it on market data")
    ndx, cash, panel = load_registered()
    f = volforecast.forecasts(panel)
    b = WINDOWS["B"]
    d = prepare(ndx, cash, b)
    live = lega.benchmark_plain_scaler(f).loc[b["start"]:]
    mine = pd.Series(scaler(d["r"])[:, 0], index=d["index"]).loc[b["start"]:]
    assert live.index.equals(mine.index) and np.allclose(live, mine), "window B scaler is not the live rule"
    res = evaluate(ndx, cash)
    grid = pd.concat([lega.exposure(f, v) for v in lega.grid()], axis=1)
    res["dsr"] = active_dsr(res["windows"]["B"]["returns"], backtest.strategy_returns(panel, grid).loc[b["start"]:])
    out.write_text(markdown(res, git("rev-parse", "--short", "HEAD")))
    append_trials(res, ndx, C.DOCS / "TRIAL_LOG.csv")
    for w in res["windows"].values():
        w.pop("returns")
    (C.REPORTS / "trendgate.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
    print(out.read_text())


if __name__ == "__main__":
    main()
