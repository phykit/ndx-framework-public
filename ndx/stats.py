"""Inference and validation tools (the methodology stack).

Everything here is generic: a returns series or a matrix of variant returns in,
statistics out. Nothing in this module knows about the Nasdaq-100, so it can be
reused by other projects.

Contents
  stationary_bootstrap_idx   Politis-Romano resampling indices
  boot_mean, boot_sharpe_diff block-bootstrap CIs and one-sided p-values
  sharpe, psr, min_trl        Bailey & Lopez de Prado (2012)
  expected_max_sharpe, dsr    Bailey & Lopez de Prado (2014)
  effective_trials            cluster count of correlated variants
  cscv_pbo                    probability of backtest overfitting (2017)
  cusum_downside, cusum_arl   Philips, Yashchin & Stein style monitor
  drawdown_cutoff             Van Hemert et al. time-varying limit
"""
from __future__ import annotations

import itertools
import math

import numpy as np
import pandas as pd
from scipy import stats as sps

ANN = 252


# ------------------------------------------------------------------ basics
def sharpe(r: np.ndarray | pd.Series, periods: int = ANN) -> float:
    r = np.asarray(r, dtype=float)
    r = r[~np.isnan(r)]
    if len(r) < 2 or r.std(ddof=1) == 0:
        return np.nan
    return float(r.mean() / r.std(ddof=1) * math.sqrt(periods))


def max_drawdown(r: np.ndarray | pd.Series) -> float:
    x = np.cumprod(1 + np.asarray(r, dtype=float))
    peak = np.maximum.accumulate(x)
    return float(np.max(1 - x / peak))


# ------------------------------------------------------------------ bootstrap
def stationary_bootstrap_idx(n: int, mean_block: float, rng: np.random.Generator) -> np.ndarray:
    """One resample of length n with geometric block lengths (Politis-Romano)."""
    p = 1.0 / mean_block
    idx = np.empty(n, dtype=int)
    i = 0
    while i < n:
        start = rng.integers(0, n)
        L = rng.geometric(p)
        L = min(L, n - i)
        idx[i:i + L] = (start + np.arange(L)) % n
        i += L
    return idx


def boot_mean(x: np.ndarray | pd.Series, n_boot: int = 2000, mean_block: float = 21,
              seed: int = 0) -> dict:
    x = np.asarray(x, dtype=float)
    x = x[~np.isnan(x)]
    rng = np.random.default_rng(seed)
    m = np.empty(n_boot)
    for b in range(n_boot):
        m[b] = x[stationary_bootstrap_idx(len(x), mean_block, rng)].mean()
    return dict(mean=float(x.mean()), ci_lo=float(np.percentile(m, 2.5)),
                ci_hi=float(np.percentile(m, 97.5)),
                p_gt_zero=float((m <= 0).mean()), p_lt_zero=float((m >= 0).mean()),
                se=float(m.std(ddof=1)), n=int(len(x)))


def boot_sharpe_diff(a: np.ndarray | pd.Series, b: np.ndarray | pd.Series, n_boot: int = 2000,
                     mean_block: float = 21, seed: int = 0, periods: int = ANN) -> dict:
    """Paired block bootstrap of Sharpe(a) - Sharpe(b). One-sided p for a > b."""
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    m = ~(np.isnan(a) | np.isnan(b))
    a, b = a[m], b[m]
    rng = np.random.default_rng(seed)
    d = np.empty(n_boot)
    for k in range(n_boot):
        idx = stationary_bootstrap_idx(len(a), mean_block, rng)
        d[k] = sharpe(a[idx], periods) - sharpe(b[idx], periods)
    obs = sharpe(a, periods) - sharpe(b, periods)
    return dict(diff=float(obs), ci_lo=float(np.percentile(d, 2.5)),
                ci_hi=float(np.percentile(d, 97.5)), p_one_sided=float((d <= 0).mean()))


def boot_stat_diff(a, b, fn, n_boot: int = 2000, mean_block: float = 21, seed: int = 0) -> dict:
    """Paired block bootstrap of fn(a) - fn(b) for any statistic fn."""
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    m = ~(np.isnan(a) | np.isnan(b))
    a, b = a[m], b[m]
    rng = np.random.default_rng(seed)
    d = np.empty(n_boot)
    for k in range(n_boot):
        idx = stationary_bootstrap_idx(len(a), mean_block, rng)
        d[k] = fn(a[idx]) - fn(b[idx])
    return dict(diff=float(fn(a) - fn(b)), ci_lo=float(np.percentile(d, 2.5)),
                ci_hi=float(np.percentile(d, 97.5)), p_lt_zero=float((d >= 0).mean()),
                p_gt_zero=float((d <= 0).mean()))


# ------------------------------------------------------------------ PSR / MinTRL / DSR
def psr(sr_hat: float, n: int, skew: float = 0.0, kurt: float = 3.0, sr_bench: float = 0.0) -> float:
    """Probabilistic Sharpe ratio (per-period SR and n observations)."""
    if n < 3:
        return np.nan
    denom = math.sqrt(1 - skew * sr_hat + (kurt - 1) / 4 * sr_hat ** 2)
    z = (sr_hat - sr_bench) * math.sqrt(n - 1) / denom
    return float(sps.norm.cdf(z))


def min_trl(sr_hat: float, skew: float = 0.0, kurt: float = 3.0, sr_bench: float = 0.0,
            conf: float = 0.95) -> float:
    """Minimum track record length in observations (per-period SR)."""
    if sr_hat <= sr_bench:
        return np.inf
    z = sps.norm.ppf(conf)
    return 1 + (1 - skew * sr_hat + (kurt - 1) / 4 * sr_hat ** 2) * (z / (sr_hat - sr_bench)) ** 2


def min_trl_years(sr_annual: float, periods: int = 12, skew: float = -1.0, kurt: float = 6.0,
                  sr_bench_annual: float = 0.0, conf: float = 0.95) -> float:
    sr = sr_annual / math.sqrt(periods)
    sb = sr_bench_annual / math.sqrt(periods)
    return min_trl(sr, skew, kurt, sb, conf) / periods


def expected_max_sharpe(n_trials: int, var_sr: float) -> float:
    """E[max SR] of N zero-mean trials with SR variance var_sr (per period)."""
    if n_trials <= 1:
        return 0.0
    g = 0.5772156649
    return math.sqrt(var_sr) * ((1 - g) * sps.norm.ppf(1 - 1 / n_trials)
                                + g * sps.norm.ppf(1 - 1 / (n_trials * math.e)))


def dsr(sr_hat: float, n: int, n_trials: int, var_sr: float, skew: float = 0.0,
        kurt: float = 3.0) -> float:
    """Deflated Sharpe ratio: PSR against the expected max of N trials."""
    return psr(sr_hat, n, skew, kurt, sr_bench=expected_max_sharpe(n_trials, var_sr))


def effective_trials(returns: pd.DataFrame, corr_threshold: float = 0.95) -> int:
    """Number of clusters of variants whose pairwise correlation exceeds the
    threshold (single-linkage on 1 - corr). A conservative-in-the-right-direction
    count for the DSR: highly correlated variants are one trial."""
    from scipy.cluster.hierarchy import fcluster, linkage
    from scipy.spatial.distance import squareform
    c = returns.corr().values
    d = 1 - c
    np.fill_diagonal(d, 0.0)
    d = np.clip(d, 0, 2)
    Z = linkage(squareform(d, checks=False), method="single")
    labels = fcluster(Z, t=1 - corr_threshold, criterion="distance")
    return int(len(set(labels)))


# ------------------------------------------------------------------ CSCV / PBO
def cscv_pbo(M: np.ndarray, S: int = 16, metric=None, max_combos: int | None = None,
             seed: int = 0) -> dict:
    """Combinatorially symmetric cross-validation (Bailey et al. 2017).

    M: T x N matrix of per-period returns for N variants (rows = time).
    Splits T into S contiguous blocks; for each choice of S/2 blocks as the
    training set, finds the best variant in sample, and records its out-of-
    sample relative rank. PBO = share of splits in which the in-sample winner
    is below the median out of sample.
    """
    metric = metric or (lambda x: np.nanmean(x, axis=0) / (np.nanstd(x, axis=0, ddof=1) + 1e-12))
    T, N = M.shape
    blocks = np.array_split(np.arange(T), S)
    combos = list(itertools.combinations(range(S), S // 2))
    if max_combos and len(combos) > max_combos:
        rng = np.random.default_rng(seed)
        combos = [combos[i] for i in rng.choice(len(combos), max_combos, replace=False)]
    lam = []
    is_perf, oos_perf = [], []
    for c in combos:
        tr = np.concatenate([blocks[i] for i in c])
        te = np.concatenate([blocks[i] for i in range(S) if i not in c])
        p_is = metric(M[tr])
        p_oos = metric(M[te])
        n_star = int(np.nanargmax(p_is))
        rank = (p_oos < p_oos[n_star]).sum() + 1
        omega = rank / (N + 1)
        lam.append(math.log(omega / (1 - omega)))
        is_perf.append(p_is[n_star])
        oos_perf.append(p_oos[n_star])
    lam = np.array(lam)
    is_perf, oos_perf = np.array(is_perf), np.array(oos_perf)
    slope = np.polyfit(is_perf, oos_perf, 1)[0] if len(is_perf) > 2 else np.nan
    return dict(pbo=float((lam < 0).mean()), n_splits=len(combos),
                degradation_slope=float(slope),
                p_oos_below_zero=float((oos_perf < 0).mean()),
                mean_is=float(np.nanmean(is_perf)), mean_oos=float(np.nanmean(oos_perf)))


# ------------------------------------------------------------------ monitoring
def cusum_downside(x: np.ndarray | pd.Series, k: float, h: float) -> pd.DataFrame:
    """One-sided CUSUM for a fall in the mean of standardised returns x.
    S_t = max(0, S_{t-1} + (k - x_t)); alarm when S_t > h.
    k is the reference value (midpoint of good and bad mean), same units as x."""
    x = pd.Series(x, dtype=float)
    S = np.zeros(len(x))
    s = 0.0
    for i, v in enumerate(x.values):
        if np.isnan(v):
            S[i] = s
            continue
        s = max(0.0, s + (k - v))
        S[i] = s
    out = pd.DataFrame({"x": x.values, "cusum": S, "alarm": S > h}, index=x.index)
    return out


def cusum_arl(k: float, h: float, mean: float, sd: float = 1.0, n_sim: int = 2000,
              max_len: int = 1200, seed: int = 0) -> float:
    """Average run length (periods to first alarm) by simulation for i.i.d.
    normal x with the given mean and sd. Use to calibrate h."""
    rng = np.random.default_rng(seed)
    lens = []
    for _ in range(n_sim):
        s, t = 0.0, 0
        while t < max_len:
            s = max(0.0, s + (k - rng.normal(mean, sd)))
            t += 1
            if s > h:
                break
        lens.append(t)
    return float(np.mean(lens))


def calibrate_cusum_h(k: float, good_mean: float, target_arl: float, sd: float = 1.0,
                      seed: int = 0) -> float:
    """Find h such that a 'good' process false-alarms once per target_arl periods."""
    lo, hi = 0.1, 50.0
    for _ in range(25):
        mid = (lo + hi) / 2
        if cusum_arl(k, mid, good_mean, sd, n_sim=600, max_len=int(target_arl * 8), seed=seed) < target_arl:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def drawdown_cutoff(months_live: int, k: float = 0.20) -> float:
    """Van Hemert et al.: cutoff grows with sqrt(max(1, t/12))."""
    return k * math.sqrt(max(1.0, months_live / 12.0))
