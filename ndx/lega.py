"""Leg A: unlevered exposure rule and its benchmarks.

exposure_t = min(cap, sigma_target_t / forecast_t) in the "high" state, else cap.

Variants (the registered 16-point grid, one primary):
  forecaster: "ewma" (primary) | "har"
  state:      "band"     -> high when forecast > sigma_long_run
              "quintile" -> high when forecast > 80th pct of its own expanding
                            distribution (min 3 years)
  depth:      "proportional" -> sigma_target / forecast
              "fixed"        -> FIXED_DEPTH
  target:     "full"   -> sigma_target = sigma_long_run
              "shrunk" -> sigma_target = 0.8 * sigma_long_run

With target="full", state="band" and depth="proportional" the rule is simply
min(1, sigma_lr / forecast), continuous at the boundary.

The position is evaluated daily. There is no explicit no-trade band: the
contract rounding at the account's NAV is the band, and the unrounded weight
is reported alongside so the rounding error is an observable.
"""
from __future__ import annotations

import itertools

import numpy as np
import pandas as pd

from . import config as C


def variant_id(v: dict) -> str:
    return f"{v['forecaster']}-{v['state']}-{v['depth']}-{v['target']}"


def grid() -> list[dict]:
    keys = list(C.GRID)
    return [dict(zip(keys, combo)) for combo in itertools.product(*(C.GRID[k] for k in keys))]


def exposure(f: pd.DataFrame, v: dict, cap: float = C.LEVERAGE_CAP) -> pd.Series:
    fc = f[f"fc_{v['forecaster']}"]
    slr = f["sigma_lr"]
    mult = C.TARGET_MULT_PRIMARY if v["target"] == "full" else C.TARGET_MULT_SHRUNK
    target = mult * slr
    if v["state"] == "band":
        high = fc > target
    else:
        q = fc.expanding(min_periods=3 * C.TRADING_DAYS).quantile(C.QUINTILE_STATE)
        high = fc > q
    if v["depth"] == "proportional":
        cut = (target / fc).clip(upper=cap)
    else:
        cut = pd.Series(C.FIXED_DEPTH, index=f.index)
    w = pd.Series(cap, index=f.index, dtype=float)
    w[high] = cut[high]
    w[fc.isna() | slr.isna()] = np.nan
    return w.clip(lower=0.0, upper=cap).rename(variant_id(v))


def benchmark_plain_scaler(f: pd.DataFrame, cap: float = C.LEVERAGE_CAP) -> pd.Series:
    """Plain 1/sigma scaler on trailing 21-day realised vol, same cap."""
    w = (f["sigma_lr"] / f["rv21"]).clip(upper=cap)
    w[f["rv21"].isna() | f["sigma_lr"].isna()] = np.nan
    return w.clip(lower=0.0).rename("bench-plain-scaler")


def benchmark_buy_hold(f: pd.DataFrame) -> pd.Series:
    w = pd.Series(1.0, index=f.index)
    w[f["sigma_lr"].isna()] = np.nan
    return w.rename("bench-buy-hold")


def contracts(weight: pd.Series, index_level: pd.Series, nav_gbp: float = C.NAV_GBP_DEFAULT,
              gbpusd: float = C.GBPUSD_ILLUSTRATIVE, multiplier: float = C.MNQ_MULTIPLIER) -> pd.DataFrame:
    """Round the target weight to whole MNQ contracts at a stated NAV.
    Returns the contract count, the implied weight and the rounding error."""
    nav_usd = nav_gbp * gbpusd
    notional_per = multiplier * index_level
    target_n = weight * nav_usd / notional_per
    n = target_n.round()
    implied = n * notional_per / nav_usd
    return pd.DataFrame({"target_contracts": target_n, "contracts": n,
                         "implied_weight": implied, "rounding_error": implied - weight})


def calm_gate(f: pd.DataFrame) -> pd.Series:
    """Leg B gate (registered, not traded yet): calm = primary forecast below
    the long-run vol AND VXN below its expanding median (3-year minimum).
    1 = calm (premium may be sold), 0 = not calm."""
    fc = f["fc_ewma"]
    calm = fc < f["sigma_lr"]
    if "vxn" in f:
        med = f["vxn"].expanding(min_periods=3 * C.TRADING_DAYS).median()
        calm &= f["vxn"] < med
    g = calm.astype(float)
    g[fc.isna() | f["sigma_lr"].isna()] = np.nan
    return g.rename("gate_calm")


def all_weights(f: pd.DataFrame) -> pd.DataFrame:
    cols = [exposure(f, v) for v in grid()]
    cols += [benchmark_plain_scaler(f), benchmark_buy_hold(f)]
    return pd.concat(cols, axis=1)
