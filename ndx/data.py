"""Free-data loaders with a committed CSV cache.

Every loader tries the network and falls back to data/raw/<name>.csv, so a
transient outage does not break the daily run. The cache is committed by the
GitHub Action, which also gives an audit trail of the data each run saw.
Raw closes are stored; nothing is back-adjusted.
"""
from __future__ import annotations

import io
import json
import logging
import os
import time

import pandas as pd
import requests

from . import config as C

log = logging.getLogger(__name__)
UA = {"User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                     "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"),
      "Accept": "text/csv,text/plain,*/*"}
STATUS: dict[str, dict] = {}     # series -> {source, rows, last} for reports/data_status.md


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
            if r.status_code != 200:
                raise RuntimeError(f"HTTP {r.status_code}: {r.text[:120]!r}")
            return r.text
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(2 * (i + 1))
    raise RuntimeError(f"GET failed: {url}: {last}")


def _note(name: str, source: str, s: pd.Series | pd.DataFrame | None) -> None:
    if s is None or len(s) == 0:
        STATUS[name] = dict(source=source, rows=0, last=None)
    else:
        STATUS[name] = dict(source=source, rows=int(len(s)), last=str(s.index[-1].date()))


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
_FRED_CSV_DOWN = False


def _fred_csv(series_id: str) -> pd.Series:
    global _FRED_CSV_DOWN
    if _FRED_CSV_DOWN:
        raise RuntimeError("fredgraph.csv unreachable earlier in this run; skipped")
    try:
        txt = _get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series_id}", tries=2, timeout=20)
    except Exception:
        _FRED_CSV_DOWN = True
        raise
    df = pd.read_csv(io.StringIO(txt))
    df.columns = ["date", "value"]
    return pd.Series(pd.to_numeric(df["value"], errors="coerce").values,
                     index=pd.to_datetime(df["date"])).dropna()


def _fred_api(series_id: str) -> pd.Series:
    key = os.environ.get("FRED_API_KEY", "")
    if not key:
        raise RuntimeError("FRED_API_KEY not set")
    txt = _get("https://api.stlouisfed.org/fred/series/observations"
               f"?series_id={series_id}&api_key={key}&file_type=json")
    obs = json.loads(txt)["observations"]
    s = pd.Series([o["value"] for o in obs], index=pd.to_datetime([o["date"] for o in obs]))
    return pd.to_numeric(s, errors="coerce").dropna()


def fred(name: str, series_id: str, offline: bool = False) -> pd.Series | None:
    if not offline:
        for label, fn in (("fred-csv", _fred_csv), ("fred-api", _fred_api)):
            try:
                s = fn(series_id)
                if len(s):
                    out = _merge_cache(name, s.rename(name).to_frame()).iloc[:, 0].rename(name)
                    _note(name, label, out)
                    return out
            except Exception as e:  # noqa: BLE001
                log.warning("%s %s failed: %s", label, series_id, e)
    c = read_cache(name)
    _note(name, "cache" if c is not None else "missing", c)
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
                    out = _merge_cache(name, df)
                    _note(name, src, out)
                    return out
            except Exception as e:  # noqa: BLE001
                log.warning("%s %s failed (%s)", src, spec[key], e)
    c = read_cache(name)
    _note(name, "cache" if c is not None else "missing", c)
    return c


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
                out = _merge_cache(name, s.to_frame()).iloc[:, 0].rename(name)
                _note(name, "cboe", out)
                return out
        except Exception as e:  # noqa: BLE001
            log.warning("Cboe %s failed (%s); using cache", symbol, e)
    c = read_cache(name)
    _note(name, "cache" if c is not None else "missing", c)
    return None if c is None else c.iloc[:, 0].rename(name)


# ------------------------------------------------------------------ Treasury (T-bill fallback)
TREASURY_BILLS = ("https://home.treasury.gov/resource-center/data-chart-center/interest-rates/"
                  "daily-treasury-rates.csv/all/all?type=daily_treasury_bill_rates&field_tdr_date_value=all")


def treasury_tbill(offline: bool = False) -> pd.Series | None:
    name = "tbill_treasury"
    if not offline:
        try:
            df = pd.read_csv(io.StringIO(_get(TREASURY_BILLS, timeout=90)))
            col = next(c for c in df.columns if "13 WEEKS" in c.upper() and "DISCOUNT" in c.upper())
            s = pd.Series(pd.to_numeric(df[col], errors="coerce").values,
                          index=pd.to_datetime(df["Date"]), name=name).dropna().sort_index()
            if len(s):
                out = _merge_cache(name, s.to_frame()).iloc[:, 0].rename(name)
                _note(name, "treasury.gov", out)
                return out
        except Exception as e:  # noqa: BLE001
            log.warning("treasury.gov bills failed (%s)", e)
    c = read_cache(name)
    _note(name, "cache" if c is not None else "missing", c)
    return None if c is None else c.iloc[:, 0].rename(name)


NASDAQ_HIST = ("https://api.nasdaq.com/api/quote/VOLQ/historical?assetclass=index"
               "&fromdate=2019-01-01&todate={today}&limit=10000")


def volq(offline: bool = False) -> pd.Series | None:
    """Nasdaq-100 Volatility Index (VOLQ) history, best effort from Nasdaq's
    quote API; cached. Used only as a cross-check in the premium test."""
    name = "volq"
    if not offline:
        try:
            import datetime as _dt
            txt = _get(NASDAQ_HIST.format(today=_dt.date.today().isoformat()), tries=1, timeout=40)
            rows = json.loads(txt)["data"]["tradesTable"]["rows"]
            s = pd.Series([float(str(r["close"]).replace(",", "")) for r in rows],
                          index=pd.to_datetime([r["date"] for r in rows]), name=name).sort_index()
            if len(s) > 100:
                out = _merge_cache(name, s.to_frame()).iloc[:, 0].rename(name)
                _note(name, "nasdaq-api", out)
                return out
        except Exception as e:  # noqa: BLE001
            log.warning("VOLQ failed (%s)", e)
    c = read_cache(name)
    _note(name, "cache" if c is not None else "missing", c)
    return None if c is None else c.iloc[:, 0].rename(name)


def cash_series(panel: pd.DataFrame) -> pd.Series:
    """Daily cash return from the 3-month bill; zero where unavailable."""
    if "tbill" in panel:
        return (panel["tbill"].ffill() / 100 / C.TRADING_DAYS).fillna(0.0)
    return pd.Series(0.0, index=panel.index)


def _combine(primary: pd.Series | None, fallback: pd.Series | None) -> pd.Series | None:
    if primary is None:
        return fallback
    if fallback is None:
        return primary
    return primary.combine_first(fallback)


# ------------------------------------------------------------------ panel
def load_panel(offline: bool = False) -> pd.DataFrame:
    """Daily panel on the NDX calendar. Daily series are forward-filled for at
    most five days (holidays), never backward. Volatility indices come from
    FRED with Cboe's own files as the fallback; the bill rate from FRED with
    treasury.gov as the fallback."""
    STATUS.clear()
    cols: dict[str, pd.Series] = {}
    for k, sid in C.FRED_SERIES.items():
        s = fred(k, sid, offline)
        if s is not None:
            cols[k] = s
    for k, sym in C.CBOE_VOL_FALLBACK.items():
        fb = cboe(f"{k}_cboe", sym, offline)
        combined = _combine(cols.get(k), fb)
        if combined is not None:
            cols[k] = combined
    if "tbill" not in cols:
        tb = treasury_tbill(offline)
        if tb is not None:
            cols["tbill"] = tb
    vq = volq(offline)
    if vq is not None:
        cols["volq"] = vq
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
    if "ndx" in cols and ohlc is not None:
        cols["ndx"] = _combine(cols["ndx"], ohlc["close"])
    cal = cols["ndx"].dropna().index
    cal = cal[cal >= pd.Timestamp("1990-01-01")]
    panel = pd.DataFrame(index=cal)
    for k, v in cols.items():
        v = v[~v.index.duplicated(keep="last")].sort_index()
        panel[k] = v.reindex(cal.union(v.index)).ffill(limit=5).reindex(cal)
    return panel


def status_markdown() -> str:
    L = ["# Data status", "", "| Series | Source this run | Rows | Last date |", "|---|---|---|---|"]
    for k, v in sorted(STATUS.items()):
        L.append(f"| {k} | {v['source']} | {v['rows']} | {v['last'] or 'n/a'} |")
    return "\n".join(L) + "\n"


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
