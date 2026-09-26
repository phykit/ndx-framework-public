"""Central configuration. Everything that could be tuned lives here and is
frozen before the out-of-sample period is inspected.

PRE-REGISTRATION
----------------
EXPECTED_SIGN records, for every component, the sign of its relationship with
fragility that the framework *claims*. The backtest tests the claim; it does
not choose the sign. Changing a sign after seeing OOS results invalidates the
OOS test for that component and must be logged in docs/DECISIONS.md.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_RAW = ROOT / "data" / "raw"
DATA_OUT = ROOT / "data"
REPORTS = ROOT / "reports"

# ---------------------------------------------------------------- data ids
FRED_SERIES = {
    "ndx": "NASDAQ100",        # Nasdaq-100 close, daily from 1985
    "dgs2": "DGS2",            # 2y Treasury, proxy for expected avg short rate
    "dgs10": "DGS10",
    "dfii10": "DFII10",        # 10y TIPS real yield, from 2003
    "baa10y": "BAA10Y",        # Moody's Baa - 10y, full history (credit)
    "hy_oas": "BAMLH0A0HYM2",  # ICE BofA HY OAS; FRED history now truncated
    "vix": "VIXCLS",
    "vix3m": "VXVCLS",         # 3m VIX, from 2007
    "vxn": "VXNCLS",           # Nasdaq-100 volatility index, from 2001
}
YAHOO_TICKERS = {
    "qqq": "QQQ",              # cap-weighted NDX ETF
    "qqew": "QQEW",            # equal-weighted NDX ETF (breadth proxy), 2006+
    "spx": "^GSPC",            # price for S&P earnings-yield proxy
}
SP500_EARNINGS_URL = (
    "https://raw.githubusercontent.com/datasets/s-and-p-500/main/data/data.csv"
)
# Shiller-style monthly trailing earnings are published with a lag. Treat a
# month's earnings as known only this many months later (conservative).
EARNINGS_LAG_MONTHS = 4

# ------------------------------------------------------------ fragility
# Fragility is defined forward-looking and must be computable from NDX alone.
TARGET_HORIZON = 21            # trading days
EVENT_HORIZON = 63
EVENT_DRAWDOWN = 0.10          # event: >10% max drawdown within 63 days

# ------------------------------------------------------------ features
Z_WINDOW = 756                 # 3y rolling window for causal z-scores
Z_MIN = 252
CHANGE_WINDOW = 21
BREADTH_WINDOW = 63
RATES_CHANGE_WINDOW = 63

# ------------------------------------------------------------ evaluation
START = "2009-01-01"           # after z-score burn-in for all core series
IS_END = "2017-12-31"          # in-sample: 2009-2017
OOS_START = "2018-01-01"       # out-of-sample: 2018 onwards (inspected once)

# Sign convention: every component is built so that a higher z means MORE
# fragile under the framework's hypothesis. expected_sign is therefore +1 for
# all components; it is kept explicit so that a reversal is a visible edit.
COMPONENTS = {
    # model 1: valuation / compensation (higher spread = less fragile, so the
    # feature is the NEGATIVE spread z)
    "m1_ey_minus_2y": dict(model=1, expected_sign=+1,
        label="-(Earnings yield - 2y UST) z", note="S&P 500 trailing EY proxy in backtest"),
    "m1_ey_minus_real10": dict(model=1, expected_sign=+1,
        label="-(Earnings yield - 10y TIPS) z", note="S&P 500 trailing EY proxy in backtest"),
    # model 3: market conditions
    "m3_credit_level": dict(model=3, expected_sign=+1, label="Baa-10y spread z"),
    "m3_credit_change": dict(model=3, expected_sign=+1, label="Baa-10y 21d change z"),
    "m3_rates_change": dict(model=3, expected_sign=+1,
        label="2y UST 63d change z", note="ambiguous a priori: rates fall in crises"),
    "m3_vol_level": dict(model=3, expected_sign=+1, label="VXN z"),
    "m3_vol_term": dict(model=3, expected_sign=+1, label="VIX/VIX3M z (inversion)"),
    "m3_breadth": dict(model=3, expected_sign=+1,
        label="-(QQEW/QQQ 63d change) z", note="narrowing leadership = fragile"),
}
BASELINE = "trailing_rv"       # every component must add information beyond this
