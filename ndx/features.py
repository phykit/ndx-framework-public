"""Component construction. Every transformation is causal: the value at date t
uses only data observable at the close of t."""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import config as C


def rolling_z(s: pd.Series, window: int = C.Z_WINDOW, min_periods: int = C.Z_MIN) -> pd.Series:
    mu = s.rolling(window, min_periods=min_periods).mean()
    sd = s.rolling(window, min_periods=min_periods).std()
    return (s - mu) / sd.replace(0, np.nan)


def raw_components(p: pd.DataFrame) -> pd.DataFrame:
    """Economically interpretable raw values (before z-scoring)."""
    out = pd.DataFrame(index=p.index)
    ey = 100 * p["sp500_earnings"] / p["spx"]            # % trailing EY (proxy)
    out["ey_proxy"] = ey
    out["ey_minus_2y"] = ey - p["dgs2"]
    out["ey_minus_real10"] = ey - p["dfii10"]
    out["baa10y"] = p["baa10y"]
    out["baa10y_chg"] = p["baa10y"].diff(C.CHANGE_WINDOW)
    out["dgs2_chg"] = p["dgs2"].diff(C.RATES_CHANGE_WINDOW)
    out["vxn"] = p["vxn"]
    out["vix_term"] = p["vix"] / p["vix3m"]
    out["breadth_chg"] = np.log(p["qqew"] / p["qqq"]).diff(C.BREADTH_WINDOW)
    out["hy_oas"] = p["hy_oas"]
    r = np.log(p["ndx"]).diff()
    out["trailing_rv"] = r.rolling(C.TARGET_HORIZON).std() * np.sqrt(252)
    return out


def components(p: pd.DataFrame) -> pd.DataFrame:
    """Z-scored components, oriented so that higher = more fragile."""
    raw = raw_components(p)
    z = pd.DataFrame(index=p.index)
    z["m1_ey_minus_2y"] = -rolling_z(raw["ey_minus_2y"])
    z["m1_ey_minus_real10"] = -rolling_z(raw["ey_minus_real10"])
    z["m3_credit_level"] = rolling_z(raw["baa10y"])
    z["m3_credit_change"] = rolling_z(raw["baa10y_chg"])
    z["m3_rates_change"] = rolling_z(raw["dgs2_chg"])
    z["m3_vol_level"] = rolling_z(raw["vxn"])
    z["m3_vol_term"] = rolling_z(raw["vix_term"])
    z["m3_breadth"] = -rolling_z(raw["breadth_chg"])
    z["trailing_rv"] = raw["trailing_rv"]                 # baseline, not z-scored
    # Unweighted, pre-registered model summaries (informative, not fitted).
    m1 = [c for c in z if c.startswith("m1_")]
    m3 = [c for c in z if c.startswith("m3_")]
    z["model1_mean"] = z[m1].mean(axis=1, skipna=True)
    z["model3_mean"] = z[m3].mean(axis=1, skipna=True)
    return z
