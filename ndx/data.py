"""Free-data loaders with a committed CSV cache.

Every loader tries the network and falls back to data/raw/<name>.csv, so a
transient outage does not break the daily run. The cache is committed by the
GitHub Action, which also gives an audit trail of the data each run saw.
Raw closes are stored; nothing is back-adjusted.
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


def read_cache(name: str) -> pd.DataFrame | None:
    p = _cache_path(name)
    if not p.exists():
        return None
    df = pd.read_csv(p, index_col=0, parse_dates=True)
    return df


def write_cache(name: str, df: pd.DataFrame | pd.Series) -> None:
    if isinstance(df, pd.Series):
        df = df.rename(name).to_frame()
    df.to_csv(_cache_path(name))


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


def _merge_cache(name: str, new: pd.DataFrame) -> pd.DataFrame:
    """Union of cached and fresh rows; fresh rows win. Keeps history that a
    vendor later truncates (FRED has done this to some series)."""
    old = read_cache(name)
    if old is not None:
        new = pd.concat([old, new])
        new = new[~new.index.duplicated(keep="last")].sort_index()
    write_cache(name, new)
    return new


# ------------------------------------------------------------------ FRED
def fred(name: str, series_id: str, offline: bool = False) -> pd.Series | None:
    if not offline:
        try:
            txt = _get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series_id}")
            df = pd.read_csv(io.StringIO(txt))
            df.columns = ["date", "value"]
            s = pd.Series(pd.to_numeric(df["value"], errors="coerce").values,
                          index=pd.to_datetime(df["date"]), name=name).dropna()
            if len(s):
                return _merge_cache(name, s.to_frame()).iloc[:, 0].rename(name)
        except Exception as e:  # noqa: BLE001
            log.warning("FRED %s failed (%s); using cache", series_id, e)
    c = read_cache(name)
    return None if c is None else c.iloc[:, 0].rename(name)


# ------------------------------------------------------------------ equities (OHLC)
def stooq(symbol: str) -> pd.DataFrame:
    txt = _get(f"https://stooq.com/q/d/l/?s={symbol}&i=d")
    df = pd.read_csv(io.StringIO(txt))
    df.columns = [c.lower() for c in df.columns]
    df["date"] = pd.to_datetime(df["date"])
    df = df.set_index("date")[["open", "high", "low", "close"]].astype(float)
    return df.dropna()


def yahoo(ticker: str) -> pd.DataFrame:
    import yfinance as yf
    df = yf.download(ticker, start="1990-01-01", auto_adjust=False, progress=False, threads=False)
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    df.columns = [c.lower() for c in df.columns]
    df.index = pd.to_datetime(df.index).tz_localize(None)
    return df[["open", "high", "low", "close"]].astype(float).dropna()


def equity_ohlc(name: str, offline: bool = False) -> pd.DataFrame | None:
    spec = C.EQUITY_TICKERS[name]
    if not offline:
        for src, fn, key in (("stooq", stooq, "stooq"), ("yahoo", yahoo, "yahoo")):
            try:
                df = fn(spec[key])
                if len(df) > 250:
                    return _merge_cache(name, df)
            except Exception as e:  # noqa: BLE001
                log.warning("%s %s failed (%s)", src, spec[key], e)
    return read_cache(name)


# ------------------------------------------------------------------ Cboe
def cboe(name: str, symbol: str, offline: bool = False) -> pd.Series | None:
    if not offline:
        try:
            txt = _get(C.CBOE_CSV.format(sym=symbol))
            df = pd.read_csv(io.StringIO(txt))
            df.columns = [c.strip().lower() for c in df.columns]
            dcol = next(c for c in df.columns if "date" in c)
            vcol = "close" if "close" in df.columns else df.columns[-1]
            s = pd.Series(pd.to_numeric(df[vcol], errors="coerce").values,
                          index=pd.to_datetime(df[dcol]), name=name).dropna()
            if len(s):
                return _merge_cache(name, s.to_frame()).iloc[:, 0].rename(name)
        except Exception as e:  # noqa: BLE001
            log.warning("Cboe %s failed (%s); using cache", symbol, e)
    c = read_cache(name)
    return None if c is None else c.iloc[:, 0].rename(name)


# ------------------------------------------------------------------ panel
def load_panel(offline: bool = False) -> pd.DataFrame:
    """Daily panel on the NDX calendar. Daily series are forward-filled for at
    most five days (holidays), never backward."""
    cols: dict[str, pd.Series] = {}
    for k, sid in C.FRED_SERIES.items():
        s = fred(k, sid, offline)
        if s is not None:
            cols[k] = s
    ohlc = equity_ohlc("ndx_ohlc", offline)
    if ohlc is not None:
        for c in ("open", "high", "low"):
            cols[f"ndx_{c}"] = ohlc[c]
        if "ndx" not in cols:
            cols["ndx"] = ohlc["close"]
    spx = equity_ohlc("spx", offline)
    if spx is not None:
        cols["spx"] = spx["close"]
    for k, sym in C.CBOE_SERIES.items():
        s = cboe(k, sym, offline)
        if s is not None:
            cols[k] = s

    if "ndx" not in cols:
        raise RuntimeError("NDX close unavailable: cannot build panel")
    cal = cols["ndx"].dropna().index
    cal = cal[cal >= pd.Timestamp("1990-01-01")]
    panel = pd.DataFrame(index=cal)
    for k, v in cols.items():
        v = v[~v.index.duplicated(keep="last")].sort_index()
        panel[k] = v.reindex(cal.union(v.index)).ffill(limit=5).reindex(cal)
    return panel


def data_gate(panel: pd.DataFrame, asof: pd.Timestamp | None = None,
              max_spike: float = 8.0) -> list[str]:
    """Stale-data and spike checks. Returns a list of problems (empty = ok)."""
    problems = []
    last = panel.index[-1]
    asof = asof or pd.Timestamp.today().normalize()
    lag = pd.bdate_range(last, asof).size - 1
    if lag > 4:
        problems.append(f"NDX close is {lag} business days old (last {last.date()})")
    r = panel["ndx"].pct_change().dropna()
    if len(r) > 300:
        typical = r.abs().iloc[-252:].mean()
        if abs(r.iloc[-1]) > max_spike * typical:
            problems.append(f"NDX last move {r.iloc[-1]:.2%} exceeds {max_spike}x typical")
    if "vxn" not in panel or panel["vxn"].iloc[-5:].isna().all():
        problems.append("VXN missing for the last five sessions")
    return problems
