"""Model 1, live leg: Nasdaq-100 forward earnings yield from constituent data.

Free historical forward EPS for the NDX does not exist, so the backtest uses a
S&P 500 trailing earnings-yield proxy. This module builds the real quantity
going forward: each run appends one row to data/model1_live.csv and stores the
constituent snapshot, so a genuine point-in-time NDX series accumulates.

Definition: EY = sum_i(mcap_i * fwdEPS_i / price_i) / sum_i(mcap_i), i.e. the
aggregate earnings / aggregate market value, where fwdEPS is Yahoo's
next-fiscal-year consensus. Fiscal years are not aligned across companies;
this is a known limitation, recorded in docs/METHODOLOGY.md.
"""
from __future__ import annotations

import datetime as dt
import logging
import time

import pandas as pd

from . import config as C

log = logging.getLogger(__name__)
WIKI = "https://en.wikipedia.org/wiki/Nasdaq-100"


def constituents() -> list[str]:
    import io

    import requests
    html = requests.get(WIKI, headers={"User-Agent": "Mozilla/5.0"}, timeout=30).text
    for t in pd.read_html(io.StringIO(html)):
        cols = [str(c).lower() for c in t.columns]
        for key in ("ticker", "symbol"):
            if key in cols:
                syms = t.iloc[:, cols.index(key)].astype(str).str.strip()
                syms = [s.replace(".", "-") for s in syms if s and s != "nan"]
                if 90 <= len(syms) <= 110:
                    return syms
    raise RuntimeError("Could not parse Nasdaq-100 constituents")


def snapshot() -> pd.DataFrame:
    import yfinance as yf
    rows = []
    for s in constituents():
        try:
            info = yf.Ticker(s).info
            rows.append(dict(ticker=s, mcap=info.get("marketCap"),
                             price=info.get("currentPrice") or info.get("regularMarketPrice"),
                             fwd_eps=info.get("forwardEps"),
                             ttm_eps=info.get("trailingEps")))
        except Exception as e:  # noqa: BLE001
            log.warning("%s failed: %s", s, e)
            rows.append(dict(ticker=s))
        time.sleep(0.3)
    return pd.DataFrame(rows)


def aggregate(df: pd.DataFrame) -> dict:
    d = df.dropna(subset=["mcap", "price"])
    tot = df["mcap"].sum(skipna=True)
    out = {}
    for col, key in (("fwd_eps", "ey_fwd"), ("ttm_eps", "ey_ttm")):
        x = d.dropna(subset=[col])
        # negative EPS kept: aggregate earnings include losses
        out[key] = 100 * (x["mcap"] * x[col] / x["price"]).sum() / x["mcap"].sum()
        out[f"coverage_{key}"] = x["mcap"].sum() / tot if tot else float("nan")
    out["n"] = len(d)
    return out


def run(panel: pd.DataFrame | None = None) -> dict:
    today = dt.date.today().isoformat()
    snap = snapshot()
    sdir = C.DATA_OUT / "model1_snapshots"
    sdir.mkdir(parents=True, exist_ok=True)
    snap.to_csv(sdir / f"{today}.csv", index=False)
    row = dict(date=today, **aggregate(snap))
    if panel is not None:
        last = panel.dropna(subset=["dgs2"]).iloc[-1]
        row["dgs2"] = last["dgs2"]
        row["dfii10"] = last["dfii10"]
        row["spread_2y"] = row["ey_fwd"] - last["dgs2"]
        row["spread_real10"] = row["ey_fwd"] - last["dfii10"]
    path = C.DATA_OUT / "model1_live.csv"
    log_df = pd.read_csv(path) if path.exists() else pd.DataFrame()
    if len(log_df):
        log_df = log_df[log_df["date"] != today]
    log_df = pd.concat([log_df, pd.DataFrame([row])], ignore_index=True)
    log_df.to_csv(path, index=False)
    return row
