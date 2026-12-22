"""Central configuration. Every tunable lives here and is frozen by the
pre-registration in docs/PREREGISTRATION.md before any real-data run.

Any change after that document is committed is a new registration and must be
logged in docs/DECISIONS.md with the date and whether out-of-sample results had
been seen.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_RAW = ROOT / "data" / "raw"
DATA_OUT = ROOT / "data"
REPORTS = ROOT / "reports"
DOCS = ROOT / "docs"

# ---------------------------------------------------------------- data ids
FRED_SERIES = {
    "ndx": "NASDAQ100",        # Nasdaq-100 price index, daily from 1985
    "vxn": "VXNCLS",           # Nasdaq-100 volatility index, from 2001-02-02
    "vix": "VIXCLS",           # from 1990
    "vix3m": "VXVCLS",         # from 2007-12 (hedge-cost input only)
    "tbill": "DTB3",           # 3-month T-bill discount rate, cash yield
}
# S&P 500 for the premium comparison. FRED's SP500 is limited to ten years, so
# it comes from Stooq (primary) or Yahoo (fallback) and is cached.
EQUITY_TICKERS = {
    "spx": {"stooq": "^spx", "yahoo": "^GSPC"},
    "ndx_ohlc": {"stooq": "^ndx", "yahoo": "^NDX"},   # OHLC for range-based RV
    "qqq": {"stooq": "qqq.us", "yahoo": "QQQ"},        # (no free chains found; kept for later)
    "spy": {"stooq": "spy.us", "yahoo": "SPY"},        # settlement prices for leg B (SPY chains)
}
CBOE_CSV = "https://cdn.cboe.com/api/global/us_indices/daily_prices/{sym}_History.csv"
CBOE_SERIES = {
    "put": "PUT",              # S&P 500 PutWrite index
    "bxnt": "BXNT",            # Nasdaq-100 BuyWrite (Thursday roll)
    "bxn": "BXN",
}
# Cboe's own files as fallback for the volatility indices when FRED is unavailable
# (VXN and VIX3M from 2009 there; FRED is longer, so FRED is preferred where present).
CBOE_VOL_FALLBACK = {"vxn": "VXN", "vix": "VIX", "vix3m": "VIX3M"}

# ------------------------------------------------------------ sample
SAMPLE_START = "2001-02-02"    # first VXN observation
EVAL_START = "2011-01-03"      # after the 10-year minimum for the long-run vol
IS_END = "2017-12-31"          # in-sample (reported, not used to fit anything)
OOS_START = "2018-01-01"

# ------------------------------------------------------------ horizons
H = 21                         # forecast horizon, trading days
TRADING_DAYS = 252

# ------------------------------------------------------------ forecaster
EWMA_LAMBDAS = (0.93, 0.97)    # truVol convention: variance = max of the two
HAR_LAGS = (1, 5, 22)          # daily, weekly, monthly log-RV
HAR_REFIT = "M"                # expanding-window refit frequency
HAR_MIN_OBS = 1000             # ~4 years before the first HAR forecast

# ------------------------------------------------------------ leg A rule
LONG_RUN_MIN_YEARS = 10        # expanding-window realised vol, minimum history
LEVERAGE_CAP = 1.0
TARGET_MULT_PRIMARY = 1.0      # sigma_target = mult * sigma_long_run
TARGET_MULT_SHRUNK = 0.8       # Kan-Zhou style shrinkage variant
FIXED_DEPTH = 0.5              # fixed-cut variant: exposure in the high state
QUINTILE_STATE = 0.8           # quintile variant: state on above the 80th pct
                               # of the expanding forecast distribution

# Registration 2 (28 Sep 2026): the LIVE rule is the plain scaler
# min(1, sigma_LR / trailing 21-day RV). No forecaster, no fitted parameters.
# The grid below (registration 1, grid v2) is retained as sensitivity analysis;
# its primary failed criterion 1 on 27 Sep 2026 (see DECISIONS.md).
LIVE_RULE = "bench-plain-scaler"
LIVE_START = "2026-09-28"      # first session of the forward record
LIVE_BENCHMARK = "bench-buy-hold"

# Registration 3: a forward SHADOW rule, tracked in reports/shadow.md only. It is
# never sized and never reaches state/target.json. It is one variant of the
# registration 1 grid, unchanged; everything before `start` is in-sample.
SHADOW = dict(
    rule="ewma-band-fixed-shrunk",   # 0.5 when EWMA > 0.8 * sigma_LR, else 1
    benchmark="bench-plain-scaler",
    start="2027-01-04",              # must be a session after the registration is merged
    review_years=(2027, 2028, 2029), # reviewed at the last session of each, if needed
    min_benchmark_dd=0.10,           # informative window: plain scaler's max drawdown
    min_reduced_sessions=60,         # informative window: shadow sessions below full exposure
    turnover_flag=4.86,              # highest in the registration 1 grid, per year
)

# Registration 1: the (failed) primary and the sensitivity grid (16 variants).
GRID = dict(
    forecaster=("ewma", "har"),
    state=("band", "quintile"),
    depth=("proportional", "fixed"),
    target=("full", "shrunk"),
)
PRIMARY = dict(forecaster="ewma", state="band", depth="proportional", target="full")

# ------------------------------------------------------------ costs
# MNQ: $2 x index, 0.25-pt tick, ~1 tick spread, ~$0.61/side commission.
# Registered cost: 1.0 bp of notional per unit of turnover (round trip),
# above the ~0.3 bp computed, plus 2 bp/yr for four rolls.
COST_BP_PER_TURNOVER = 1.0
ROLL_COST_BP_PER_YEAR = 2.0
MNQ_MULTIPLIER = 2.0
GBPUSD_ILLUSTRATIVE = 1.30
NAV_GBP_DEFAULT = 150_000      # for the contract-rounding series

# ------------------------------------------------------------ validation
CSCV_BLOCKS = 16
PURGE_DAYS = 21
EMBARGO_DAYS = 5
BOOTSTRAP_BLOCK = 21           # mean block length, stationary bootstrap
BOOTSTRAP_N = 2000
SEED = 20260927

# ------------------------------------------------------------ pass criteria (leg A)
PASS = dict(
    realised_to_target_low=0.75,   # realised vol / target vol inside this band
    realised_to_target_high=1.25,
    # relative to the plain 1/sigma scaler with the same cap:
    maxdd_must_improve=True,
    es99_must_improve=True,
    volofvol_must_improve=True,
)

# ------------------------------------------------------------ premium test
PREMIUM = dict(
    start="2010-01-01",
    subperiods=(("2010-01-01", "2019-12-31"), ("2020-01-01", None)),
    # NDX log premium must be negative (IV > RV), significant at 5% on the
    # stationary bootstrap, and at least this fraction of the S&P 500's.
    min_ratio_to_spx=0.7,
    alpha=0.05,
)

# ------------------------------------------------------------ monitoring
ALERT_DD_SHARE = 0.9           # early warning at 90% of the drawdown cutoff (alert only)
MONITOR = dict(
    cusum_k=0.25,              # Philips et al.: midpoint of IR 0.5 and 0
    cusum_h=23.59,             # their threshold (monthly, standardised)
    dd_cutoff_k=0.20,          # Van Hemert: k * sqrt(max(1, t/12))
    vol_band=(0.75, 1.25),     # realised/target
    cost_multiple=1.5,         # realised cost per trade vs assumed
)
