"""Volatility measurement and 21-day-ahead forecasters.

All quantities are annualised volatilities (not variances) unless the name says
otherwise, and every value at date t uses only data observable at the close of
t. Forward targets are NaN for the last H dates.

Primary forecaster (registered): the "truVol" convention used by Nasdaq's
volatility-control indices, variance = max(EWMA(lambda=0.93), EWMA(lambda=0.97))
of squared daily log returns. It has no fitted parameters.

Alternate forecaster: log-HAR on daily/weekly/monthly log realised variance plus
log VXN squared, weighted least squares, refit on an expanding window at each
month end. This is the Bekaert-Hoerova / Clements-Preve specification.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import config as C

ANN = C.TRADING_DAYS


# ------------------------------------------------------------------ measurement
def log_returns(close: pd.Series) -> pd.Series:
    return np.log(close).diff()


def realised_var_cc(close: pd.Series, window: int = C.H) -> pd.Series:
    """Trailing close-to-close realised variance (annualised), no mean removal."""
    r2 = log_returns(close) ** 2
    return r2.rolling(window).mean() * ANN


def realised_var_parkinson(high: pd.Series, low: pd.Series, window: int = C.H) -> pd.Series:
    """Range-based estimator: (1/(4 ln 2)) * mean(ln(H/L)^2), annualised."""
    x = np.log(high / low) ** 2 / (4 * np.log(2))
    return x.rolling(window).mean() * ANN


def daily_var_proxy(panel: pd.DataFrame) -> pd.Series:
    """Daily variance proxy used by the HAR: Parkinson if OHLC is present and
    sane, else squared close-to-close return. Annualised."""
    if {"ndx_high", "ndx_low"} <= set(panel.columns):
        hl = panel[["ndx_high", "ndx_low"]].dropna()
        ok = (hl["ndx_high"] >= hl["ndx_low"]) & (hl["ndx_high"] > 0)
        if ok.mean() > 0.99 and len(hl) > 500:
            pk = (np.log(hl["ndx_high"] / hl["ndx_low"]) ** 2 / (4 * np.log(2)) * ANN)
            pk = pk.where(ok).reindex(panel.index)
            cc = (log_returns(panel["ndx"]) ** 2) * ANN
            return pk.fillna(cc)
    return (log_returns(panel["ndx"]) ** 2) * ANN


def forward_realised_vol(close: pd.Series, h: int = C.H) -> pd.Series:
    """Annualised realised vol of log returns over t+1..t+h (the target)."""
    r = log_returns(close)
    rv = (r ** 2).rolling(h).mean() * ANN
    return np.sqrt(rv.shift(-h))


# ------------------------------------------------------------------ forecasters
def ewma_var(r: pd.Series, lam: float) -> pd.Series:
    """RiskMetrics-style EWMA of squared returns, annualised. Causal."""
    return (r ** 2).ewm(alpha=1 - lam, adjust=False).mean() * ANN


def forecast_ewma(panel: pd.DataFrame) -> pd.Series:
    r = log_returns(panel["ndx"])
    v = pd.concat([ewma_var(r, lam) for lam in C.EWMA_LAMBDAS], axis=1).max(axis=1)
    return np.sqrt(v).rename("fc_ewma")


def _har_design(panel: pd.DataFrame) -> pd.DataFrame:
    dv = daily_var_proxy(panel).clip(lower=1e-8)
    X = pd.DataFrame(index=panel.index)
    for lag in C.HAR_LAGS:
        X[f"lrv{lag}"] = np.log(dv.rolling(lag).mean())
    if "vxn" in panel:
        X["lvxn2"] = np.log((panel["vxn"] / 100) ** 2).clip(lower=-12)
    return X


def _har_target(panel: pd.DataFrame) -> pd.Series:
    dv = daily_var_proxy(panel).clip(lower=1e-8)
    return np.log(dv.rolling(C.H).mean()).shift(-C.H)     # log fwd 21d RV


def forecast_har(panel: pd.DataFrame) -> pd.Series:
    """Expanding-window log-HAR + log VXN^2 with WLS (weights = 1/lagged
    monthly RV, Clements-Preve style). Refit at each month end; between refits
    the last coefficients are applied. Causal: the fit at month end m uses only
    targets fully realised by m (purged by H days)."""
    X = _har_design(panel)
    y = _har_target(panel)
    out = pd.Series(np.nan, index=panel.index, name="fc_har")
    valid = X.notna().all(axis=1)
    month_ends = panel.index.to_series().groupby(panel.index.to_period("M")).last()
    beta = None
    fit_dates = set(month_ends.values)
    idx = panel.index
    for i, t in enumerate(idx):
        if t in fit_dates:
            # training rows: targets known by t => target date + H <= t
            cutoff = i - C.H
            if cutoff > C.HAR_MIN_OBS:
                Xt = X.iloc[:cutoff][valid.iloc[:cutoff]]
                yt = y.iloc[:cutoff].reindex(Xt.index)
                m = yt.notna()
                Xt, yt = Xt[m], yt[m]
                if len(Xt) > C.HAR_MIN_OBS:
                    w = 1.0 / np.exp(Xt["lrv22"]).clip(lower=1e-6)
                    A = np.column_stack([np.ones(len(Xt)), Xt.values])
                    W = np.sqrt(w.values)[:, None]
                    beta, *_ = np.linalg.lstsq(A * W, yt.values * W[:, 0], rcond=None)
        if beta is not None and valid.iloc[i]:
            out.iloc[i] = beta[0] + X.iloc[i].values @ beta[1:]
    # log variance -> vol; add half the residual variance? Kept as the median
    # forecast (no convexity adjustment), which is conservative for sizing.
    return np.sqrt(np.exp(out))


def long_run_vol(close: pd.Series, min_years: int = C.LONG_RUN_MIN_YEARS) -> pd.Series:
    """Expanding-window realised vol with a minimum history. Causal."""
    r = log_returns(close)
    v = (r ** 2).expanding(min_periods=min_years * ANN).mean() * ANN
    return np.sqrt(v).rename("sigma_lr")


def forecasts(panel: pd.DataFrame) -> pd.DataFrame:
    f = pd.DataFrame(index=panel.index)
    f["rv21"] = np.sqrt(realised_var_cc(panel["ndx"]))
    f["fc_ewma"] = forecast_ewma(panel)
    f["fc_har"] = forecast_har(panel)
    f["sigma_lr"] = long_run_vol(panel["ndx"])
    f["fwd_rv21"] = forward_realised_vol(panel["ndx"])
    if "vxn" in panel:
        f["vxn"] = panel["vxn"] / 100
    return f


def forecast_quality(f: pd.DataFrame, start: str = C.EVAL_START) -> pd.DataFrame:
    """OOS R^2 of log forecast vs log forward RV, per forecaster, against the
    naive 'trailing RV' benchmark. Overlapping daily observations; the R^2 is
    descriptive (the inference lives in the bootstrap module)."""
    d = f.loc[start:].dropna(subset=["fwd_rv21"])
    y = np.log(d["fwd_rv21"])
    rows = []
    for col in ("rv21", "fc_ewma", "fc_har", "vxn"):
        if col not in d:
            continue
        x = np.log(d[col])
        m = x.notna() & y.notna()
        if m.sum() < 500:
            continue
        # R^2 of the identity forecast (no fitted slope) and of an OLS line
        resid = y[m] - x[m]
        r2_id = 1 - resid.var() / y[m].var()
        b = np.polyfit(x[m], y[m], 1)
        r2_ols = 1 - (y[m] - np.polyval(b, x[m])).var() / y[m].var()
        # QLIKE on variances: ratio = exp(2 * (log fwd vol - log forecast vol))
        d2 = 2 * (y[m] - x[m])
        qlike = float(np.mean(np.exp(d2) - d2 - 1))
        rows.append(dict(forecaster=col, n=int(m.sum()), r2_identity=float(r2_id),
                         r2_ols=float(r2_ols), slope=float(b[0]), bias_log=float(resid.mean()),
                         qlike=qlike))
    return pd.DataFrame(rows)
