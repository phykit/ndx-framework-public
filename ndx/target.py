"""Forward-looking fragility targets, computed from NDX closes only.

The value at date t describes what happens AFTER t (t+1 .. t+h). It is NaN for
the last h dates, which is the correct treatment: those outcomes are unknown.

fwd_maxdd_21 : maximum peak-to-trough decline (positive number) over the path
               from the close at t through t+21, i.e. including a fall from
               today's level.
fwd_rv_21    : annualised realised volatility of daily log returns t+1..t+21.
event_dd_63  : 1 if the max drawdown over t..t+63 exceeds EVENT_DRAWDOWN.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import config as C


def forward_max_drawdown(price: pd.Series, h: int) -> pd.Series:
    v = price.values.astype(float)
    n = len(v)
    out = np.full(n, np.nan)
    for i in range(n - h):
        path = v[i:i + h + 1]
        peak = np.maximum.accumulate(path)
        out[i] = np.max(1 - path / peak)
    return pd.Series(out, index=price.index)


def forward_rv(price: pd.Series, h: int) -> pd.Series:
    r = np.log(price).diff()
    # std of r[t+1..t+h]; rolling on r gives window ending at t+h, shift back h
    return r.rolling(h).std().shift(-h) * np.sqrt(252)


def targets(price: pd.Series) -> pd.DataFrame:
    t = pd.DataFrame(index=price.index)
    t["fwd_maxdd_21"] = forward_max_drawdown(price, C.TARGET_HORIZON)
    t["fwd_rv_21"] = forward_rv(price, C.TARGET_HORIZON)
    dd63 = forward_max_drawdown(price, C.EVENT_HORIZON)
    t["event_dd_63"] = np.where(dd63.isna(), np.nan, (dd63 > C.EVENT_DRAWDOWN).astype(float))
    return t
