"""Free-data loaders with a local CSV cache.

Each loader tries the network first and falls back to the cached copy in
data/raw/, so a transient outage does not break the daily run. The cache is
committed to the repo by the GitHub Action, which also gives an audit trail of
what data each run saw.
"""
from __future__ import annotations

import io
import logging
import time

import pandas as pd
import requests

from . import config as C

log = logging.getLogger(__name__)
UA = {"User-Agent": "Mozilla/5.0 (ndx-framework research pipeline)"}


def _cache_path(name: str):
    C.DATA_RAW.mkdir(parents=True, exist_ok=True)
    return C.DATA_RAW / f"{name}.csv"


def _read_cache(name: str) -> pd.Series | None:
    p = _cache_path(name)
    if not p.exists():
        return None
    s = pd.read_csv(p, index_col=0, parse_dates=True).iloc[:, 0]
    s.name = name
    return s


def _write_cache(name: str, s: pd.Series) -> None:
    s.rename(name).to_frame().to_csv(_cache_path(name))


def _get(url: str, tries: int = 3, timeout: int = 30) -> str:
    last = None
    for i in range(tries):
        try:
            r = requests.get(url, headers=UA, timeout=timeout)
            r.raise_for_status()
            return r.text
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(2 * (i + 1))
    raise RuntimeError(f"GET failed: {url}: {last}")


def fred(name: str, series_id: str, offline: bool = False) -> pd.Series | None:
    if not offline:
        try:
            txt = _get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series_id}")
            df = pd.read_csv(io.StringIO(txt))
            df.columns = ["date", "value"]
            s = pd.Series(pd.to_numeric(df["value"], errors="coerce").values,
                          index=pd.to_datetime(df["date"]), name=name).dropna()
            if len(s):
                _write_cache(name, s)
                return s
        except Exception as e:  # noqa: BLE001
            log.warning("FRED %s failed (%s); using cache", series_id, e)
    return _read_cache(name)


def yahoo(name: str, ticker: str, offline: bool = False) -> pd.Series | None:
    """Adjusted close via yfinance."""
    if not offline:
        try:
            import yfinance as yf
            df = yf.download(ticker, start="1995-01-01", auto_adjust=True,
                             progress=False, threads=False)
            if isinstance(df.columns, pd.MultiIndex):
                df.columns = df.columns.get_level_values(0)
            s = df["Close"].dropna()
            s.index = pd.to_datetime(s.index).tz_localize(None)
            s.name = name
            if len(s):
                _write_cache(name, s)
                return s
        except Exception as e:  # noqa: BLE001
            log.warning("Yahoo %s failed (%s); using cache", ticker, e)
    return _read_cache(name)


def sp500_earnings(offline: bool = False) -> pd.Series | None:
    """Monthly trailing-12m S&P 500 earnings (Shiller, via datahub), shifted
    forward by EARNINGS_LAG_MONTHS so it is only used once it was knowable."""
    name = "sp500_earnings"
    s = None
    if not offline:
        try:
            df = pd.read_csv(io.StringIO(_get(C.SP500_EARNINGS_URL)))
            s = pd.Series(df["Earnings"].values, index=pd.to_datetime(df["Date"]),
                          name=name)
            s = s[s > 0]  # recent months are published as 0 = not yet known
            _write_cache(name, s)
        except Exception as e:  # noqa: BLE001
            log.warning("S&P earnings failed (%s); using cache", e)
    if s is None:
        s = _read_cache(name)
    if s is None:
        return None
    s.index = s.index + pd.DateOffset(months=C.EARNINGS_LAG_MONTHS)
    return s


def load_all(offline: bool = False) -> pd.DataFrame:
    """Daily panel on the NDX trading calendar, forward-filled (never back)."""
    cols = {}
    for k, sid in C.FRED_SERIES.items():
        cols[k] = fred(k, sid, offline)
    for k, t in C.YAHOO_TICKERS.items():
        cols[k] = yahoo(k, t, offline)
    cols["sp500_earnings"] = sp500_earnings(offline)

    missing = [k for k, v in cols.items() if v is None]
    if missing:
        log.warning("Missing series (component will be NaN): %s", missing)
    if cols.get("ndx") is None:
        raise RuntimeError("NDX price unavailable: cannot build panel")

    cal = cols["ndx"].index
    panel = pd.DataFrame(index=cal)
    for k, v in cols.items():
        if v is None:
            panel[k] = float("nan")
        else:
            v = v[~v.index.duplicated(keep="last")].sort_index()
            # Staleness cap: daily series may be carried over holidays only;
            # monthly earnings may be carried for ~6 months, not indefinitely.
            limit = 130 if k == "sp500_earnings" else 5
            panel[k] = v.reindex(cal.union(v.index)).ffill(limit=limit).reindex(cal)
    return panel
