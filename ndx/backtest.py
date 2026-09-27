"""Daily backtest of weight series on the Nasdaq-100 price index.

Accounting (identical for every variant and benchmark):
  r_strategy_t = w_{t-1} * r_ndx_t + (1 - w_{t-1}) * cash_t - cost_t
  cost_t       = |w_t - w_{t-1}| * COST_BP_PER_TURNOVER/1e4 + w_{t-1} * roll/252
where r_ndx is the price return (no dividends, applied equally to all
variants), cash is the 3-month T-bill yield, and w_t is the weight decided at
the close of t and held over t+1. A weight decided at the close is executed at
the close (MNQ trades until 17:00 ET, after the 16:00 cash close), which is
the registered assumption; slippage against it is a monitored quantity live.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import config as C
from . import stats as S


def strategy_returns(panel: pd.DataFrame, weights: pd.DataFrame) -> pd.DataFrame:
    r = panel["ndx"].pct_change()
    from .data import cash_series
    cash = cash_series(panel)
    out = {}
    for col in weights:
        w = weights[col]
        w_prev = w.shift(1)
        turnover = (w - w_prev).abs()
        cost = turnover * C.COST_BP_PER_TURNOVER / 1e4 + w_prev.abs() * C.ROLL_COST_BP_PER_YEAR / 1e4 / C.TRADING_DAYS
        out[col] = w_prev * r + (1 - w_prev) * cash - cost
    return pd.DataFrame(out)


def _es(r: pd.Series, q: float = 0.01) -> float:
    r = r.dropna()
    cut = r.quantile(q)
    return float(-r[r <= cut].mean())


def metrics(r: pd.Series, cash: pd.Series, w: pd.Series | None = None,
            target: pd.Series | None = None) -> dict:
    r = r.dropna()
    if len(r) < 60:
        return {}
    ex = r - cash.reindex(r.index).fillna(0.0)
    ann_ret = float((1 + r).prod() ** (C.TRADING_DAYS / len(r)) - 1)
    vol = float(r.std(ddof=1) * np.sqrt(C.TRADING_DAYS))
    rv21 = r.rolling(21).std(ddof=1) * np.sqrt(C.TRADING_DAYS)
    m = dict(
        n_days=int(len(r)), ann_return=ann_ret, ann_vol=vol,
        sharpe=S.sharpe(ex.values), max_dd=S.max_drawdown(r.values),
        es99_daily=_es(r, 0.01), vol_of_vol=float(rv21.dropna().std(ddof=1)),
        worst_day=float(r.min()), worst_month=float(r.resample("ME").apply(lambda x: (1 + x).prod() - 1).min()),
        calmar=(ann_ret / S.max_drawdown(r.values)) if S.max_drawdown(r.values) > 0 else np.nan,
        cer_gamma5=float(ex.mean() * C.TRADING_DAYS - 5 / 2 * vol ** 2),
    )
    mo = r.resample("ME").apply(lambda x: (1 + x).prod() - 1)
    m["skew_monthly"] = float(mo.skew())
    m["kurt_monthly"] = float(mo.kurt() + 3)
    if w is not None:
        wr = w.reindex(r.index)
        m["avg_exposure"] = float(wr.mean())
        m["turnover_per_year"] = float(wr.diff().abs().sum() / len(r) * C.TRADING_DAYS)
        m["share_days_reduced"] = float((wr < 0.999).mean())
        if target is not None:
            t = target.reindex(r.index)
            m["realised_to_target"] = float(vol / t.mean()) if t.notna().any() else np.nan
            red = wr < 0.999
            if red.sum() > 60:
                m["realised_to_target_reduced"] = float(r[red].std(ddof=1) * np.sqrt(C.TRADING_DAYS) / t[red].mean())
    return m


def spanning_alpha(r: pd.Series, bench: pd.Series, cash: pd.Series, n_boot: int = C.BOOTSTRAP_N,
                   seed: int = C.SEED) -> dict:
    """Monthly OLS alpha of the strategy on the benchmark (excess returns), with
    a stationary-bootstrap one-sided p-value for alpha > 0."""
    ex = (r - cash.reindex(r.index).fillna(0)).resample("ME").sum()
    bx = (bench - cash.reindex(bench.index).fillna(0)).resample("ME").sum()
    d = pd.concat([ex, bx], axis=1).dropna()
    if len(d) < 36:
        return {}
    y, x = d.iloc[:, 0].values, d.iloc[:, 1].values

    def alpha(yy, xx):
        b = np.polyfit(xx, yy, 1)
        return (yy - b[0] * xx).mean() * 12

    rng = np.random.default_rng(seed)
    a = np.empty(n_boot)
    for k in range(n_boot):
        idx = S.stationary_bootstrap_idx(len(y), 3, rng)
        a[k] = alpha(y[idx], x[idx])
    return dict(alpha_annual=float(alpha(y, x)), ci_lo=float(np.percentile(a, 2.5)),
                ci_hi=float(np.percentile(a, 97.5)), p_one_sided=float((a <= 0).mean()),
                n_months=int(len(d)))


def evaluate(panel: pd.DataFrame, weights: pd.DataFrame, f: pd.DataFrame,
             start: str = C.EVAL_START) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """Returns (metrics table, daily returns, comparisons vs benchmarks)."""
    rets = strategy_returns(panel, weights).loc[start:]
    from .data import cash_series
    cash = cash_series(panel)
    target = f["sigma_lr"]
    periods = {"full": (start, None), "IS": (start, C.IS_END), "OOS": (C.OOS_START, None)}
    rows = []
    for col in rets:
        for pname, (a, b) in periods.items():
            r = rets[col].loc[a:b]
            m = metrics(r, cash, weights[col], target)
            if m:
                rows.append(dict(variant=col, period=pname, **m))
    table = pd.DataFrame(rows)

    comp = {}
    bench = rets["bench-plain-scaler"]
    bh = rets["bench-buy-hold"]
    for col in rets:
        if col.startswith("bench"):
            continue
        r = rets[col]
        comp[col] = dict(
            vs_plain_sharpe=S.boot_sharpe_diff(r.values, bench.values, n_boot=500, seed=C.SEED),
            vs_plain_maxdd=S.boot_stat_diff(r.values, bench.values, S.max_drawdown, n_boot=500, seed=C.SEED),
            vs_bh_sharpe=S.boot_sharpe_diff(r.values, bh.values, n_boot=500, seed=C.SEED),
            spanning_vs_bh=spanning_alpha(r, bh, cash, n_boot=500),
        )
    return table, rets, comp


def trial_matrix(rets: pd.DataFrame, freq: str = "ME") -> tuple[np.ndarray, list[str]]:
    """Monthly return matrix of the variants (benchmarks excluded) for CSCV."""
    cols = [c for c in rets if not c.startswith("bench")]
    mo = rets[cols].resample(freq).apply(lambda x: (1 + x).prod() - 1).dropna()
    return mo.values, cols


def multiple_testing_report(rets: pd.DataFrame, cash: pd.Series, primary: str) -> dict:
    M, cols = trial_matrix(rets)
    n_months = M.shape[0]
    mo_cash = cash.reindex(rets.index).fillna(0).resample("ME").sum().reindex(
        rets.resample("ME").last().index).values[-n_months:]
    Mx = M - mo_cash[:, None]
    srs = np.nanmean(Mx, axis=0) / np.nanstd(Mx, axis=0, ddof=1)      # monthly SR
    var_sr = float(np.var(srs, ddof=1)) if len(srs) > 1 else 1.0 / n_months
    n_eff = S.effective_trials(pd.DataFrame(Mx, columns=cols))
    i = cols.index(primary)
    prim = Mx[:, i]
    sk, ku = float(sps_skew(prim)), float(sps_kurt(prim))
    # Active returns over the plain scaler: the inference that matters for a
    # long-only overlay, since total-return PSR/DSR mostly measure index beta.
    bench_mo = rets["bench-plain-scaler"].resample("ME").apply(lambda x: (1 + x).prod() - 1).dropna()
    bench_mo = bench_mo.reindex(rets[cols].resample("ME").apply(lambda x: (1 + x).prod() - 1).dropna().index).values[-n_months:]
    A = M - bench_mo[:, None]
    srs_a = np.nanmean(A, axis=0) / (np.nanstd(A, axis=0, ddof=1) + 1e-12)
    var_sr_a = float(np.var(srs_a, ddof=1)) if len(srs_a) > 1 else 1.0 / n_months
    pa = A[:, i]
    ska, kua = float(sps_skew(pa)), float(sps_kurt(pa))
    active = dict(
        primary_active_sharpe_annual=float(srs_a[i] * np.sqrt(12)),
        best_active_variant=cols[int(np.nanargmax(srs_a))],
        best_active_sharpe_annual=float(np.nanmax(srs_a) * np.sqrt(12)),
        expected_max_active_sharpe_annual_N=float(S.expected_max_sharpe(len(cols), max(var_sr_a, 1e-9)) * np.sqrt(12)),
        psr_active_primary=S.psr(srs_a[i], n_months, ska, kua),
        dsr_active_primary_N=S.dsr(srs_a[i], n_months, len(cols), max(var_sr_a, 1e-9), ska, kua),
        min_trl_years_active_primary=(S.min_trl(srs_a[i], ska, kua) / 12) if srs_a[i] > 0 else float("inf"),
    )
    out = dict(
        active=active,
        n_variants=len(cols), n_effective=n_eff, n_months=int(n_months),
        primary_sharpe_annual=float(srs[i] * np.sqrt(12)),
        best_variant=cols[int(np.nanargmax(srs))],
        best_sharpe_annual=float(np.nanmax(srs) * np.sqrt(12)),
        expected_max_sharpe_annual_N=float(S.expected_max_sharpe(len(cols), max(var_sr, 1e-9)) * np.sqrt(12)),
        expected_max_sharpe_annual_Neff=float(S.expected_max_sharpe(n_eff, max(var_sr, 1e-9)) * np.sqrt(12)),
        psr_primary=S.psr(srs[i], n_months, sk, ku),
        dsr_primary_N=S.dsr(srs[i], n_months, len(cols), max(var_sr, 1e-9), sk, ku),
        dsr_primary_Neff=S.dsr(srs[i], n_months, n_eff, max(var_sr, 1e-9), sk, ku),
        min_trl_years_primary=S.min_trl(srs[i], sk, ku) / 12 if srs[i] > 0 else np.inf,
        cscv=S.cscv_pbo(Mx, S=C.CSCV_BLOCKS, max_combos=3000, seed=C.SEED),
    )
    return out


def sps_skew(x):
    from scipy.stats import skew
    return skew(x[~np.isnan(x)])


def sps_kurt(x):
    from scipy.stats import kurtosis
    return kurtosis(x[~np.isnan(x)]) + 3
