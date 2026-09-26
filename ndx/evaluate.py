"""Backtest evaluation of each component against the fragility targets.

Statistical choices (deliberately conservative):
* Spearman IC is computed on all daily observations, but its t-statistic uses
  the effective sample size N / h, because h-day forward targets overlap.
* The incremental test regresses the target on [trailing realised vol,
  component] with Newey-West (HAC) standard errors, lag = h. A component that
  only restates recent volatility should fail here.
* The event test reports AUC; with ~a dozen independent drawdown episodes it
  is descriptive, not a significance test.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats

from . import config as C

TARGETS = ["fwd_maxdd_21", "fwd_rv_21"]


def _ic(x: pd.Series, y: pd.Series, h: int) -> tuple[float, float, int]:
    d = pd.concat([x, y], axis=1).dropna()
    if len(d) < 60:
        return np.nan, np.nan, len(d)
    ic = stats.spearmanr(d.iloc[:, 0], d.iloc[:, 1]).statistic
    n_eff = max(len(d) / h, 3)
    t = ic * np.sqrt(n_eff - 2) / np.sqrt(max(1 - ic ** 2, 1e-9))
    return float(ic), float(t), len(d)


def _nw_ols(y: np.ndarray, X: np.ndarray, lag: int) -> tuple[np.ndarray, np.ndarray]:
    X = np.column_stack([np.ones(len(X)), X])
    XtX_inv = np.linalg.inv(X.T @ X)
    b = XtX_inv @ X.T @ y
    u = y - X @ b
    Xu = X * u[:, None]
    S = Xu.T @ Xu
    for L in range(1, lag + 1):
        w = 1 - L / (lag + 1)
        G = Xu[L:].T @ Xu[:-L]
        S += w * (G + G.T)
    V = XtX_inv @ S @ XtX_inv
    return b, np.sqrt(np.diag(V))


def _incremental_t(comp: pd.Series, base: pd.Series, y: pd.Series, h: int) -> float:
    d = pd.concat([y, base, comp], axis=1).dropna()
    if len(d) < 120:
        return np.nan
    d = (d - d.mean()) / d.std()
    b, se = _nw_ols(d.iloc[:, 0].values, d.iloc[:, 1:].values, lag=h)
    return float(b[2] / se[2])


def _auc(x: pd.Series, ev: pd.Series) -> float:
    d = pd.concat([x, ev], axis=1).dropna()
    pos, neg = d[d.iloc[:, 1] == 1].iloc[:, 0], d[d.iloc[:, 1] == 0].iloc[:, 0]
    if len(pos) < 20 or len(neg) < 20:
        return np.nan
    u = stats.mannwhitneyu(pos, neg).statistic
    return float(u / (len(pos) * len(neg)))


def _quintile_means(x: pd.Series, y: pd.Series) -> list[float]:
    d = pd.concat([x, y], axis=1).dropna()
    if len(d) < 100:
        return [np.nan] * 5
    q = pd.qcut(d.iloc[:, 0].rank(method="first"), 5, labels=False)
    return d.iloc[:, 1].groupby(q).mean().tolist()


def verdict(ic: float, t: float, inc_t: float, expected: int) -> str:
    if np.isnan(ic):
        return "Insufficient data"
    sign_ok = np.sign(ic) == expected
    sig = abs(t) >= 2
    if sign_ok and sig:
        if not np.isnan(inc_t) and inc_t * expected >= 2:
            return "Supported: adds information beyond realised vol"
        return "Supported, but subsumed by realised vol"
    if sign_ok:
        return "Right sign, not significant"
    if sig:
        return "Contradicted: significant wrong sign"
    return "Wrong sign, not significant"


def evaluate(z: pd.DataFrame, tg: pd.DataFrame) -> pd.DataFrame:
    periods = {
        "IS": (C.START, C.IS_END),
        "OOS": (C.OOS_START, None),
    }
    comps = list(C.COMPONENTS) + ["model1_mean", "model3_mean", C.BASELINE]
    rows = []
    for comp in comps:
        meta = C.COMPONENTS.get(comp, {})
        exp = meta.get("expected_sign", +1)
        for pname, (a, b) in periods.items():
            zz = z.loc[a:b]
            tt = tg.loc[a:b]
            model = meta.get("model") or {"model1_mean": 1, "model3_mean": 3}.get(comp, "-")
            row = dict(component=comp, model=model,
                       period=pname, label=meta.get("label", comp))
            for tgt in TARGETS:
                ic, t, n = _ic(zz[comp], tt[tgt], C.TARGET_HORIZON)
                row[f"ic_{tgt}"] = ic
                row[f"t_{tgt}"] = t
                row["n"] = n
                row[f"inc_t_{tgt}"] = (np.nan if comp == C.BASELINE else
                                       _incremental_t(zz[comp], zz[C.BASELINE], tt[tgt], C.TARGET_HORIZON))
            row["auc_event_dd_63"] = _auc(zz[comp], tt["event_dd_63"])
            row["q_maxdd"] = _quintile_means(zz[comp], tt["fwd_maxdd_21"])
            row["verdict"] = (verdict(row["ic_fwd_maxdd_21"], row["t_fwd_maxdd_21"],
                                      row["inc_t_fwd_maxdd_21"], exp)
                              if comp != C.BASELINE else "Baseline")
            rows.append(row)
    return pd.DataFrame(rows)
