"""Leg B: sized short monthly put premium, tested on SPY chains.

Registered in docs/PREREGISTRATION_LEGB.md before any chain data was loaded.
Amendment of 28 Sep 2026 (pre-results): the DoltHub database holds SPY and DIA
but not QQQ, so the free proxy is SPY with S&P-based volatility inputs (VIX,
S&P realised and long-run vol). This tests the sizing mechanism (H-B2); the
Nasdaq-100 premium itself (H-B1) rests on the Carr-Wu test, and the QQQ/XND
version is tested with live quotes at the paper stage.

Data: DoltHub `post-no-preference/options`, table `option_chain` (2019-02
onward), via the public SQL API, one query per cycle entry date, cached.
"""
from __future__ import annotations

import io
import json
import logging
import urllib.parse

import numpy as np
import pandas as pd
import requests

from . import config as C
from . import data as D
from . import stats as S

log = logging.getLogger(__name__)

DOLT = "https://www.dolthub.com/api/v1alpha1/post-no-preference/options/master"
SYMBOL = "SPY"
TARGET_DELTA = -0.30
DELTA_TOL = 0.05
OTM_FALLBACK = 0.07
MIN_DTE, MAX_DTE = 25, 35
MAX_SPREAD = 0.08
COMMISSION = 0.65          # per contract per side
CHAIN_CACHE = "legb_chains_spy_v3"
ENTRY_SLACK_DAYS = 4       # the database is a sampled snapshot; use the first date on or after entry
FETCH_BUDGET_S = 900       # per run; remaining entries are fetched on later runs
MAX_CONSECUTIVE_FAILURES = 6
VARIANTS = ("B-const", "B-har", "B-vxn", "B-rv", "B-switch")
PRIMARY_B = "B-har"


# ------------------------------------------------------------------ calendar
def third_fridays(start: pd.Timestamp, end: pd.Timestamp) -> list[pd.Timestamp]:
    out = []
    for m in pd.period_range(start, end, freq="M"):
        first = m.to_timestamp()
        fridays = pd.date_range(first, first + pd.offsets.MonthEnd(0), freq="W-FRI")
        out.append(fridays[2])
    return [d for d in out if start <= d <= end]


def last_trading_on_or_before(d: pd.Timestamp, cal: pd.DatetimeIndex) -> pd.Timestamp | None:
    i = cal.searchsorted(d, side="right") - 1
    return cal[i] if i >= 0 else None


def first_trading_after(d: pd.Timestamp, cal: pd.DatetimeIndex) -> pd.Timestamp | None:
    i = cal.searchsorted(d, side="right")
    return cal[i] if i < len(cal) else None


# ------------------------------------------------------------------ chains
def _dolt(sql: str) -> pd.DataFrame:
    url = f"{DOLT}?q={urllib.parse.quote(sql)}"
    txt = D._get(url, tries=1, timeout=40)
    js = json.loads(txt)
    if js.get("query_execution_status") not in ("Success", "RowLimit"):
        raise RuntimeError(f"DoltHub: {js.get('query_execution_message', js)}")
    rows = js.get("rows", [])
    return pd.DataFrame(rows)


def diagnostics(sample_date: pd.Timestamp) -> dict:
    """Schema and coverage probes, run when no chain rows have been found.
    Written to reports/legb_diag.md so the failure mode is visible."""
    out = {}
    d = sample_date.date()
    probes = {
        "tables": "SHOW TABLES",
        "min_date": "SELECT MIN(`date`) AS min_date FROM option_chain",
        "max_date": "SELECT MAX(`date`) AS max_date FROM option_chain",
        "symbols_on_sample_date": f"SELECT DISTINCT act_symbol FROM option_chain WHERE `date` = '{d}' LIMIT 60",
        "etfs_on_sample_date": f"SELECT act_symbol, COUNT(*) AS n FROM option_chain WHERE `date` = '{d}' AND act_symbol IN ('QQQ','SPY','IWM','DIA','TQQQ','NDX','XND') GROUP BY act_symbol",
        "sample_rows_any_symbol": f"SELECT * FROM option_chain WHERE `date` = '{d}' LIMIT 5",
        "nearby_dates_any_symbol": f"SELECT DISTINCT `date` FROM option_chain WHERE `date` BETWEEN '{(sample_date - pd.Timedelta(days=7)).date()}' AND '{(sample_date + pd.Timedelta(days=7)).date()}' LIMIT 20",
    }
    for k, q in probes.items():
        try:
            out[k] = _dolt(q).to_dict(orient="records")
        except Exception as e:  # noqa: BLE001
            out[k] = f"error: {e}"
    return out


def fetch_puts(entry: pd.Timestamp) -> pd.DataFrame:
    """All SPY put rows on the first database date on or after `entry` (within
    ENTRY_SLACK_DAYS). Exact-date queries only: the database's primary key
    leads with `date`, and range predicates on it time out on the public API.
    Expirations are filtered client-side."""
    import time as _t
    for k in range(ENTRY_SLACK_DAYS + 1):
        d = (entry + pd.Timedelta(days=k)).date()
        sql = (f"SELECT `date`, expiration, strike, bid, ask, vol, delta FROM option_chain "
               f"WHERE act_symbol = '{SYMBOL}' AND `date` = '{d}' AND call_put = 'Put' LIMIT 2000")
        df = _dolt(sql)
        _t.sleep(0.5)
        if df.empty:
            continue
        for c in ("strike", "bid", "ask", "vol", "delta"):
            df[c] = pd.to_numeric(df[c], errors="coerce")
        df["date"] = pd.to_datetime(df["date"])
        df["expiration"] = pd.to_datetime(df["expiration"])
        df["entry_key"] = entry
        dte = (df["expiration"] - df["date"]).dt.days
        df = df[(dte >= MIN_DTE) & (dte <= MAX_DTE)]
        if df.empty:
            # snapshot exists but no expiration in the window: record as empty for this entry
            return pd.DataFrame(columns=["entry_key", "date", "expiration", "strike", "bid", "ask", "vol", "delta"])
        return df
    return pd.DataFrame(columns=["entry_key", "date", "expiration", "strike", "bid", "ask", "vol", "delta"])


def load_chains(entries: list[pd.Timestamp], offline: bool) -> pd.DataFrame:
    """Put rows for each scheduled entry date; fetches only entries not cached."""
    cols = ["entry_key", "date", "expiration", "strike", "bid", "ask", "vol", "delta"]
    cache = D.read_cache(CHAIN_CACHE)
    if cache is not None and len(cache):
        cache = cache.reset_index()
        for c in ("entry_key", "date", "expiration"):
            cache[c] = pd.to_datetime(cache[c])
        have = set(cache["entry_key"])
    else:
        cache = pd.DataFrame(columns=cols)
        have = set()
    fetched = []
    if not offline:
        import time as _t
        t0, failures = _t.time(), 0
        for e in entries:
            if e in have:
                continue
            if _t.time() - t0 > FETCH_BUDGET_S or failures >= MAX_CONSECUTIVE_FAILURES:
                log.warning("DoltHub fetch budget reached; remaining entries deferred to the next run")
                break
            try:
                df = fetch_puts(e)
                failures = 0
                if df.empty:
                    df = pd.DataFrame([dict(entry_key=e, date=e, expiration=pd.NaT, strike=np.nan, bid=np.nan,
                                            ask=np.nan, vol=np.nan, delta=np.nan)])
                fetched.append(df[cols])
            except Exception as ex:  # noqa: BLE001
                failures += 1
                log.warning("DoltHub %s failed: %s", e.date(), ex)
                continue
    if fetched:
        cache = pd.concat([cache] + fetched, ignore_index=True)
        cache = cache.drop_duplicates(subset=["entry_key", "date", "expiration", "strike"], keep="last")
        D.write_cache(CHAIN_CACHE, cache.set_index("entry_key"))
    D._note(CHAIN_CACHE, "dolthub" if fetched else ("cache" if len(cache) else "missing"),
            cache.set_index("entry_key") if len(cache) else None)
    return cache


# ------------------------------------------------------------------ cycles
def build_cycles(qqq: pd.Series, start: pd.Timestamp) -> list[dict]:
    """Scheduled entries: the first trading day after each third Friday. The
    actual chain date and expiration are resolved from the database rows."""
    cal = qqq.index
    exps = third_fridays(start, cal[-1])
    cycles = []
    for i in range(1, len(exps)):
        entry = first_trading_after(exps[i - 1], cal)
        if entry is None or entry + pd.Timedelta(days=MAX_DTE) > cal[-1]:
            continue
        cycles.append(dict(entry=entry, target_expiry=exps[i]))
    return cycles


def resolve_cycle(c: dict, chains: pd.DataFrame, cal: pd.DatetimeIndex) -> tuple[pd.DataFrame, dict] | None:
    """Pick the first database date on or after the scheduled entry and the
    expiration closest to 30 days from it (the third Friday when listed)."""
    ch = chains[(chains["entry_key"] == c["entry"]) & chains["strike"].notna()]
    if ch.empty:
        return None
    d = ch["date"].min()
    ch = ch[ch["date"] == d]
    exps = sorted(ch["expiration"].dropna().unique())
    if not exps:
        return None
    dtes = {e: (pd.Timestamp(e) - d).days for e in exps}
    ok = [e for e in exps if MIN_DTE <= dtes[e] <= MAX_DTE]
    if not ok:
        return None
    if pd.Timestamp(c["target_expiry"]) in [pd.Timestamp(e) for e in ok]:
        e = pd.Timestamp(c["target_expiry"])
    else:
        e = pd.Timestamp(min(ok, key=lambda x: abs(dtes[x] - 30)))
    settle = last_trading_on_or_before(e, cal)
    if settle is None or settle <= d:
        return None
    return ch[ch["expiration"] == e], dict(entry=d, expiry=e, settle=settle, dte=(e - d).days)


def select_put(chain: pd.DataFrame, spot: float) -> dict | None:
    ch = chain.dropna(subset=["strike", "bid", "ask"]).copy()
    ch = ch[(ch["bid"] > 0) & (ch["ask"] >= ch["bid"])]
    if ch.empty:
        return None
    if ch["delta"].notna().any():
        ch["dd"] = (ch["delta"] - TARGET_DELTA).abs()
        row = ch.sort_values("dd").iloc[0]
        if row["dd"] > DELTA_TOL:
            return None
    else:
        ch["dd"] = (ch["strike"] - spot * (1 - OTM_FALLBACK)).abs()
        row = ch.sort_values("dd").iloc[0]
    mid = (row["bid"] + row["ask"]) / 2
    spread = (row["ask"] - row["bid"]) / mid if mid > 0 else np.inf
    return dict(strike=float(row["strike"]), bid=float(row["bid"]), ask=float(row["ask"]),
                mid=float(mid), spread=float(spread), delta=float(row["delta"]) if pd.notna(row["delta"]) else np.nan,
                iv=float(row["vol"]) if pd.notna(row["vol"]) else np.nan)


def sizes_at(f: pd.DataFrame, entry: pd.Timestamp) -> dict:
    """Registered sizing variants read at the entry close (or the last prior
    close on the NDX calendar)."""
    i = f.index.searchsorted(entry, side="right") - 1
    if i < 0:
        return {v: np.nan for v in VARIANTS}
    row = f.iloc[i]
    slr = row["sigma_lr"]
    med = f["vxn"].expanding(min_periods=3 * C.TRADING_DAYS).median().iloc[i] if "vxn" in f else np.nan

    def scale(x):
        return float(np.clip(slr / x, 0, 1)) if pd.notna(x) and pd.notna(slr) and x > 0 else np.nan

    return {
        "B-const": 1.0,
        "B-har": scale(row.get("fc_har")),
        "B-vxn": scale(row.get("vxn")),
        "B-rv": scale(row.get("rv21")),
        "B-switch": (1.0 if (pd.notna(row.get("fc_har")) and row["fc_har"] < slr and pd.notna(med) and row["vxn"] < med) else 0.0)
                     if pd.notna(slr) else np.nan,
    }


def simulate(cycles: list[dict], chains: pd.DataFrame, qqq: pd.Series, f: pd.DataFrame,
             cash_daily: pd.Series) -> pd.DataFrame:
    rows = []
    for c0 in cycles:
        res = resolve_cycle(c0, chains, qqq.index)
        if res is None:
            has_rows = bool((chains["entry_key"] == c0["entry"]).any() and chains.loc[chains["entry_key"] == c0["entry"], "strike"].notna().any())
            rows.append(dict(entry=c0["entry"], expiry=c0["target_expiry"], settle=pd.NaT, dte=np.nan,
                             spot=np.nan, settle_px=np.nan, cash=0.0, chain_rows=0,
                             skipped="no_expiry_in_window" if has_rows else "no_chain_data",
                             **{v: np.nan for v in VARIANTS}))
            continue
        ch, c = res
        if c["entry"] not in qqq.index:
            c["entry"] = last_trading_on_or_before(c["entry"], qqq.index)
        spot = float(qqq.loc[c["entry"]])
        sel = select_put(ch, spot)
        cash_cycle = float(cash_daily.loc[c["entry"]:c["settle"]].sum()) if len(cash_daily) else 0.0
        base = dict(entry=c["entry"], expiry=c["expiry"], settle=c["settle"], dte=c["dte"], spot=spot,
                    settle_px=float(qqq.loc[c["settle"]]), cash=cash_cycle, chain_rows=int(len(ch)))
        if sel is None:
            rows.append(dict(base, skipped="no_strike_within_delta_tol", **{v: np.nan for v in VARIANTS}))
            continue
        if sel["spread"] > MAX_SPREAD:
            rows.append(dict(base, skipped="spread", **sel, **{v: np.nan for v in VARIANTS}))
            continue
        K = sel["strike"]
        payoff = max(K - base["settle_px"], 0.0) * 100
        premium = sel["bid"] * 100 - 2 * COMMISSION
        capital = K * 100
        unit = (premium - payoff) / capital           # net cycle return per unit size, cash-secured
        sz = sizes_at(f, c["entry"])
        rets = {v: (sz[v] * unit + cash_cycle) if pd.notna(sz[v]) else np.nan for v in VARIANTS}
        rows.append(dict(base, skipped="", **sel, payoff=payoff, premium=premium, unit_return=unit,
                         premium_yield=premium / capital, **{f"size_{v}": sz[v] for v in VARIANTS}, **rets))
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ evaluation
def _cycle_metrics(r: pd.Series, cash: pd.Series) -> dict:
    r = r.dropna()
    if len(r) < 12:
        return {}
    ex = r - cash.reindex(r.index).fillna(0)
    n = len(r)
    ann = float((1 + r).prod() ** (12 / n) - 1)
    return dict(n_cycles=n, mean_cycle=float(r.mean()), ann_return=ann,
                ann_vol=float(r.std(ddof=1) * np.sqrt(12)), sharpe=S.sharpe(ex.values, periods=12),
                max_dd=S.max_drawdown(r.values), worst_cycle=float(r.min()),
                es5=float(-r.nsmallest(max(1, int(round(0.05 * n)))).mean()),
                share_negative=float((r < 0).mean()))


def evaluate(sim: pd.DataFrame) -> dict:
    out = {"metrics": {}, "diffs": {}, "criteria": {}, "pass": None}
    if sim.empty:
        return out
    traded = sim[sim["skipped"] == ""]
    out["n_cycles_total"] = int(len(sim))
    out["n_no_chain_data"] = int((sim["skipped"] == "no_chain_data").sum())
    with_data = sim[sim["skipped"] != "no_chain_data"]
    out["n_with_chain_data"] = int(len(with_data))
    out["n_skipped"] = int((with_data["skipped"] != "").sum())          # quote gate / strike / expiry
    out["skip_share"] = float(out["n_skipped"] / max(1, len(with_data)))
    out["skip_share_including_data_gaps"] = float((sim["skipped"] != "").sum() / max(1, len(sim)))
    out["skip_reasons"] = sim["skipped"].value_counts().to_dict()
    cash = sim.set_index("entry")["cash"]
    for v in VARIANTS:
        out["metrics"][v] = _cycle_metrics(sim.set_index("entry")[v], cash)
    if not out["metrics"].get("B-const"):
        return out
    const = sim.set_index("entry")["B-const"]
    prim = sim.set_index("entry")[PRIMARY_B]
    d = pd.concat([prim, const], axis=1).dropna()
    if len(d) >= 12:
        out["diffs"] = dict(
            maxdd=S.boot_stat_diff(d.iloc[:, 0].values, d.iloc[:, 1].values, S.max_drawdown, n_boot=1000, mean_block=3, seed=C.SEED),
            mean=S.boot_stat_diff(d.iloc[:, 0].values, d.iloc[:, 1].values, np.mean, n_boot=1000, mean_block=3, seed=C.SEED),
            worst=S.boot_stat_diff(d.iloc[:, 0].values, d.iloc[:, 1].values, np.min, n_boot=1000, mean_block=3, seed=C.SEED),
        )
    mc, mp = out["metrics"]["B-const"], out["metrics"].get(PRIMARY_B, {})
    crit = {"precondition_const_mean_positive": bool(mc["mean_cycle"] > 0)}
    if mp:
        crit["maxdd_lower"] = bool(mp["max_dd"] < mc["max_dd"])
        crit["worst_cycle_less_severe"] = bool(mp["worst_cycle"] > mc["worst_cycle"])
        crit["return_within_1pp"] = bool(mp["ann_return"] >= mc["ann_return"] - 0.01)
    crit["skip_share_below_20pct"] = bool(out["skip_share"] < 0.20)
    out["criteria"] = crit
    out["pass"] = bool(all(crit.values())) if mp else None
    # stress cycles
    if len(traded):
        worst = traded.nsmallest(3, "B-const")[["entry", "expiry", "spot", "strike", "settle_px", "premium_yield", "B-const", PRIMARY_B, f"size_{PRIMARY_B}"]]
        out["worst_cycles"] = worst.to_dict(orient="records")
        m2020 = traded[(traded["expiry"] >= "2020-02-15") & (traded["expiry"] <= "2020-04-20")]
        out["covid_cycles"] = m2020[["entry", "expiry", "spot", "strike", "settle_px", "premium_yield", "B-const", PRIMARY_B, f"size_{PRIMARY_B}"]].to_dict(orient="records")
    # multiple testing over the five variants
    M = sim.set_index("entry")[list(VARIANTS)].dropna()
    if len(M) >= 24:
        ex = M.sub(cash.reindex(M.index).fillna(0), axis=0)
        srs = ex.mean() / ex.std(ddof=1)
        var_sr = float(srs.var()) if len(srs) > 1 else 1 / len(M)
        out["multiple_testing"] = dict(
            n_variants=len(VARIANTS), n_cycles=int(len(M)),
            expected_max_sharpe_annual=float(S.expected_max_sharpe(len(VARIANTS), max(var_sr, 1e-9)) * np.sqrt(12)),
            psr_primary=S.psr(float(srs[PRIMARY_B]), len(M)),
            dsr_primary=S.dsr(float(srs[PRIMARY_B]), len(M), len(VARIANTS), max(var_sr, 1e-9)),
        )
    return out


def spx_forecasts(panel: pd.DataFrame) -> pd.DataFrame:
    """The leg A forecasters applied to the S&P 500 with VIX, for sizing SPY puts."""
    from . import volforecast
    if "spx" not in panel or "vix" not in panel:
        raise RuntimeError("S&P 500 close or VIX missing")
    p = pd.DataFrame({"ndx": panel["spx"], "vxn": panel["vix"]}).dropna(subset=["ndx"])
    return volforecast.forecasts(p)


def run(panel: pd.DataFrame, f_unused: pd.DataFrame, offline: bool = False) -> dict:
    und_df = D.equity_ohlc("spy", offline)
    if und_df is None or len(und_df) < 500:
        return {"note": f"{SYMBOL} history unavailable"}
    qqq = und_df["close"].dropna()
    f = spx_forecasts(panel)
    start = pd.Timestamp("2019-02-01")
    cycles = build_cycles(qqq, start)
    entries = [c["entry"] for c in cycles]
    chains = load_chains(entries, offline)
    if chains.empty or chains["strike"].notna().sum() == 0:
        diag = {}
        if not offline and entries:
            diag = diagnostics(entries[len(entries) // 2])
            (C.REPORTS / "legb_diag.md").write_text("# Leg B data diagnostics\n\n```\n" + json.dumps(diag, indent=1, default=str)[:20000] + "\n```\n")
            # drop placeholder rows so the next run refetches with any corrected query
            D.write_cache(CHAIN_CACHE, chains.iloc[0:0].set_index("entry_key"))
        return {"note": f"No option-chain rows available for {SYMBOL} (DoltHub unreachable, symbol absent, or schema mismatch; see legb_diag.md)",
                "n_cycles_total": len(cycles)}
    have = set(chains["entry_key"])
    cycles = [c for c in cycles if c["entry"] in have]
    cash = D.cash_series(panel)
    sim = simulate(cycles, chains, qqq, f, cash)
    sim.to_csv(C.DATA_OUT / "legb_cycles.csv", index=False, float_format="%.6f")
    out = evaluate(sim)
    out["first_cycle"] = str(sim["entry"].min().date()) if len(sim) else None
    out["last_cycle"] = str(sim["expiry"].max().date()) if len(sim) else None
    return out


def write_report(res: dict) -> None:
    from .report import _f
    L = [f"# Leg B backtest: sized short monthly {SYMBOL} put (registered in PREREGISTRATION_LEGB.md; SPY proxy per the 28 Sep 2026 amendment)", ""]
    if res.get("note"):
        L += [f"{res['note']}.", ""]
        if not res.get("metrics"):
            (C.REPORTS / "legb.md").write_text("\n".join(L) + "\n")
            return
    L += [f"Cycles {res.get('first_cycle')} to {res.get('last_cycle')}: {res.get('n_cycles_total')} scheduled; "
          f"{res.get('n_no_chain_data')} with no chain data in the database (excluded from the sample); "
          f"{res.get('n_with_chain_data')} with data, of which {res.get('n_skipped')} skipped by the quote gate, strike tolerance or "
          f"expiry window ({_f(res.get('skip_share'), 1, True)}; {_f(res.get('skip_share_including_data_gaps'), 1, True)} if data gaps are counted). "
          f"Skip reasons: {res.get('skip_reasons')}. "
          "Cash-secured accounting; sold at the bid; 0.65 dollars per side; settled at intrinsic.", "",
          "## Registered criteria (primary `B-har` vs `B-const`)", ""]
    for k, v in res.get("criteria", {}).items():
        L.append(f"- {k}: **{v}**")
    L += ["", f"## Verdict: **{'PASS' if res.get('pass') else ('FAIL' if res.get('pass') is False else 'UNDETERMINED')}**", "",
          "| Variant | Cycles | Mean cycle | Ann return | Ann vol | Sharpe | MaxDD | Worst cycle | ES5 | Share negative |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for v, m in res.get("metrics", {}).items():
        if m:
            L.append(f"| {'**' + v + '**' if v == PRIMARY_B else v} | {m['n_cycles']} | {_f(m['mean_cycle'], 2, True)} | {_f(m['ann_return'], 1, True)} | "
                     f"{_f(m['ann_vol'], 1, True)} | {_f(m['sharpe'])} | {_f(m['max_dd'], 1, True)} | {_f(m['worst_cycle'], 1, True)} | "
                     f"{_f(m['es5'], 1, True)} | {_f(m['share_negative'], 2)} |")
    d = res.get("diffs", {})
    if d:
        L += ["", "## Primary minus unconditioned (block bootstrap, mean block 3 cycles)", "",
              f"- MaxDD: {_f(d['maxdd']['diff'], 1, True)} [{_f(d['maxdd']['ci_lo'], 1, True)}, {_f(d['maxdd']['ci_hi'], 1, True)}], p(improves) {_f(d['maxdd']['p_lt_zero'], 3)}",
              f"- Mean cycle return: {_f(d['mean']['diff'], 2, True)} [{_f(d['mean']['ci_lo'], 2, True)}, {_f(d['mean']['ci_hi'], 2, True)}]",
              f"- Worst cycle: {_f(d['worst']['diff'], 1, True)} [{_f(d['worst']['ci_lo'], 1, True)}, {_f(d['worst']['ci_hi'], 1, True)}], p(less severe) {_f(d['worst']['p_gt_zero'], 3)}"]
    mt = res.get("multiple_testing")
    if mt:
        L += ["", f"Multiple testing: {mt['n_variants']} variants on {mt['n_cycles']} cycles; expected max Sharpe from noise "
              f"{_f(mt['expected_max_sharpe_annual'])}; primary PSR {_f(mt['psr_primary'], 3)}, DSR {_f(mt['dsr_primary'], 3)}."]
    for key, title in (("covid_cycles", "February to April 2020 cycles"), ("worst_cycles", "Worst three cycles (unconditioned)")):
        rows = res.get(key) or []
        if rows:
            L += ["", f"## {title}", "", "| Entry | Expiry | Spot | Strike | Settle | Premium yield | B-const | B-har | size B-har |", "|---|---|---|---|---|---|---|---|---|"]
            for r in rows:
                L.append(f"| {str(r['entry'])[:10]} | {str(r['expiry'])[:10]} | {_f(r['spot'], 1)} | {_f(r['strike'], 0)} | {_f(r['settle_px'], 1)} | "
                         f"{_f(r['premium_yield'], 2, True)} | {_f(r['B-const'], 1, True)} | {_f(r['B-har'], 1, True)} | {_f(r['size_B-har'])} |")
    L += ["", "Limitations: SPY chains with S&P volatility inputs test the sizing mechanism, not the Nasdaq premium; settlement at intrinsic assumes no early assignment; "
          "cycle-level resolution (no intra-month marks); the sample is short and the criteria are point estimates with bootstrap CIs."]
    (C.REPORTS / "legb.md").write_text("\n".join(L) + "\n")
