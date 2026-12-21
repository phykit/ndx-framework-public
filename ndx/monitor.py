"""Live monitoring for a running leg (used from the day it goes on paper).

Inputs are the strategy's realised monthly returns and the registered
benchmark's, plus the process observables the daily pipeline records. The
outputs are flags, not actions: an alarm triggers the pre-registered
investigation and, at most, a reduction of the override multiplier.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import config as C
from . import stats as S


def monthly(r_daily: pd.Series) -> pd.Series:
    return r_daily.resample("ME").apply(lambda x: (1 + x).prod() - 1)


def cusum_report(r_strategy: pd.Series, r_bench: pd.Series, sd_annual: float | None = None) -> pd.DataFrame:
    """Monthly excess return over the benchmark, standardised by a fixed
    volatility (the registered target, not a trailing estimate, so that the
    statistic cannot be quietened by a rising denominator). k and h are in
    monthly standardised units; h is calibrated so that a strategy with an
    information ratio of 0.5 false-alarms about once per 84 months."""
    ex = monthly(r_strategy) - monthly(r_bench)
    sd_m = (sd_annual or ex.std(ddof=1) * np.sqrt(12)) / np.sqrt(12)
    x = ex / sd_m
    k = C.MONITOR["cusum_k"] / np.sqrt(12)            # midpoint of IR 0.5 and 0, monthly
    good = 0.5 / np.sqrt(12)
    h = S.calibrate_cusum_h(k, good_mean=good, target_arl=84, seed=C.SEED)
    out = S.cusum_downside(x, k, h)
    out.attrs["k"] = k
    out.attrs["h"] = h
    return out


def months_live(start: pd.Timestamp, t: pd.Timestamp) -> int:
    return max(1, int(round((t - start).days / 30.4)))


def first_breach(dd: pd.Series, start: pd.Timestamp) -> pd.Timestamp | None:
    """First session whose drawdown exceeded the cutoff in force on that session.
    The cutoff grows with time; later growth does not undo a breach."""
    for t, x in dd.items():
        if x > S.drawdown_cutoff(months_live(start, t), C.MONITOR["dd_cutoff_k"]):
            return t
    return None


def drawdown_check(r_daily: pd.Series, live_start: pd.Timestamp) -> dict:
    r = r_daily.loc[live_start:].dropna()
    if r.empty:
        return {}
    x = (1 + r).cumprod()
    dd = 1 - x / x.cummax()
    months = months_live(live_start, r.index[-1])
    cutoff = S.drawdown_cutoff(months, C.MONITOR["dd_cutoff_k"])
    breach = first_breach(dd, live_start)
    return dict(months_live=months, current_dd=float(dd.iloc[-1]), max_dd=float(dd.max()),
                cutoff=float(cutoff), breached=breach is not None,
                breach_date=breach.date().isoformat() if breach is not None else None)


def process_bands(r_daily: pd.Series, target_vol: float, realised_cost_bp: float | None = None) -> dict:
    r = r_daily.dropna()
    if len(r) < 40:
        return {}
    rv = float(r.std(ddof=1) * np.sqrt(C.TRADING_DAYS))
    lo, hi = C.MONITOR["vol_band"]
    out = dict(realised_vol=rv, target_vol=target_vol, ratio=rv / target_vol,
               vol_in_band=bool(lo <= rv / target_vol <= hi))
    if realised_cost_bp is not None:
        out["cost_ok"] = bool(realised_cost_bp <= C.MONITOR["cost_multiple"] * C.COST_BP_PER_TURNOVER)
    return out
