"""CLI.

python -m ndx run [--offline] [--nav 150000] [--no-backtest]
    Daily pipeline: data gate -> forecasts -> leg A weight -> contract target ->
    reports. The backtest and premium test are re-run on every call (they are
    cheap) so the reports never go stale.

python -m ndx premium [--offline]
    The Nasdaq-100 variance-premium test only.

python -m ndx alerts
    Exit 1 if the last run raised a new alert (used by the daily job).

python -m ndx trial-log
    Append the current grid's results to docs/TRIAL_LOG.csv (also done by run).
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import logging
import sys

import pandas as pd

from . import alerts, backtest, config as C, data, lega, legb, monitor, premium, report, shadow, volforecast

log = logging.getLogger("ndx")
STATE = C.ROOT / "state"


def read_override() -> dict:
    p = STATE / "override.json"
    if not p.exists():
        return {"multiplier": 1.0, "reduce_only": False, "no_trade": False}
    return json.loads(p.read_text())


def pass_evaluation(table: pd.DataFrame) -> dict:
    prim = lega.variant_id(C.PRIMARY)
    t = table[table.period == "full"].set_index("variant")
    if prim not in t.index or "bench-plain-scaler" not in t.index:
        return {}
    p, b = t.loc[prim], t.loc["bench-plain-scaler"]
    out = {
        "maxdd_better_than_plain_scaler": bool(p["max_dd"] < b["max_dd"]),
        "es99_better_than_plain_scaler": bool(p["es99_daily"] < b["es99_daily"]),
        "vol_of_vol_better_than_plain_scaler": bool(p["vol_of_vol"] < b["vol_of_vol"]),
    }
    rt = p.get("realised_to_target_reduced")
    if pd.notna(rt):
        lo, hi = C.PASS["realised_to_target_low"], C.PASS["realised_to_target_high"]
        out["realised_to_target_in_band_when_reduced"] = bool(lo <= rt <= hi)
        out["realised_to_target_reduced_value"] = round(float(rt), 3)
    out["ALL_PASS"] = all(v for k, v in out.items() if isinstance(v, bool))
    return out


def append_trial_log(table: pd.DataFrame, mt: dict, panel_hash: str) -> None:
    p = C.DOCS / "TRIAL_LOG.csv"
    full = table[table.period == "full"].copy()
    full.insert(0, "run_date", dt.date.today().isoformat())
    full.insert(1, "data_hash", panel_hash)
    full.insert(2, "grid_version", "v2-2026-09-27")
    cols = ["run_date", "data_hash", "grid_version", "variant", "n_days", "ann_return", "ann_vol", "sharpe",
            "max_dd", "es99_daily", "vol_of_vol", "cer_gamma5", "avg_exposure", "turnover_per_year"]
    full = full[[c for c in cols if c in full.columns]]
    old = pd.read_csv(p) if p.exists() else pd.DataFrame()
    if len(old) and (old["data_hash"] == panel_hash).any() and (old["grid_version"] == "v2-2026-09-27").any():
        return   # same data, same grid: nothing new to log
    pd.concat([old, full], ignore_index=True).to_csv(p, index=False)


def live_record(panel: pd.DataFrame, weights: pd.DataFrame) -> dict:
    """Forward record of the live rule from LIVE_START, recomputed from the
    committed data each day (idempotent). The daily target.json commits in git
    history are the audit trail of what was decided when."""
    rets = backtest.strategy_returns(panel, weights[[C.LIVE_RULE, C.LIVE_BENCHMARK]])
    r_live = rets[C.LIVE_RULE].loc[C.LIVE_START:].dropna()
    r_bh = rets[C.LIVE_BENCHMARK].loc[C.LIVE_START:].dropna()
    out = dict(start=C.LIVE_START, days=int(len(r_live)))
    if len(r_live) == 0:
        return out
    out["cum_return_live"] = float((1 + r_live).prod() - 1)
    out["cum_return_bh"] = float((1 + r_bh).prod() - 1)
    out["drawdown"] = monitor.drawdown_check(r_live, pd.Timestamp(C.LIVE_START))
    sigma_target = float(volforecast.long_run_vol(panel["ndx"]).loc[:C.LIVE_START].iloc[-1])
    out["process"] = monitor.process_bands(r_live, sigma_target) if len(r_live) >= 40 else {}
    if len(r_live) >= 60:
        cu = monitor.cusum_report(r_live, r_bh, sd_annual=sigma_target)
        out["cusum"] = dict(last=float(cu["cusum"].iloc[-1]), h=float(cu.attrs["h"]),
                            alarm=bool(cu["alarm"].iloc[-1]), months=int(len(cu)))
    out["record"] = pd.DataFrame({"live": r_live, "buy_hold": r_bh})
    return out


def run(offline: bool, nav: float, do_backtest: bool = True) -> int:
    C.REPORTS.mkdir(parents=True, exist_ok=True)
    STATE.mkdir(exist_ok=True)
    panel = data.load_panel(offline=offline)
    panel = panel.loc[C.SAMPLE_START:]
    problems = data.data_gate(panel)
    (C.REPORTS / "data_status.md").write_text(data.status_markdown())
    if "tbill" not in panel:
        log.warning("No bill rate available: cash return set to zero for this run")
    if problems:
        for p in problems:
            log.error("DATA GATE: %s", p)

    f = volforecast.forecasts(panel)
    weights = lega.all_weights(f)
    gate = lega.calm_gate(f)
    override = read_override()
    st = report.latest_state(panel, f, weights, gate, nav)
    live = None
    if panel.index[-1] >= pd.Timestamp(C.LIVE_START):
        live = live_record(panel, weights)
        report.write_live(live)
    try:
        sh = shadow.record(panel, weights, f)
        shadow.write_report(sh)
    except Exception as e:  # noqa: BLE001  (the shadow track must never stop the live rule)
        log.warning("shadow track failed: %s", e)
        sh = {"error": str(e)}
        shadow.write_report(sh)
    if not problems:      # on bad data the job already fails; keep the last good alert state
        alerts.update(STATE / "alerts.json", alerts.conditions(live, sh))
    st["override"] = override
    st["data_gate_problems"] = problems
    st["effective_target_contracts"] = 0 if override.get("no_trade") else round(st["contracts"] * float(override.get("multiplier", 1.0)))
    report.write_latest(st, problems, override)
    (STATE / "target.json").write_text(json.dumps(st, indent=1, default=str))
    f.join(weights).join(gate).to_csv(C.DATA_OUT / "lega_daily.csv", float_format="%.5f")

    if do_backtest:
        table, rets, comp = backtest.evaluate(panel, weights, f)
        cash = data.cash_series(panel)
        mt = backtest.multiple_testing_report(rets, cash, lega.variant_id(C.PRIMARY))
        fq = volforecast.forecast_quality(f)
        pe = pass_evaluation(table)
        report.write_backtest(table, comp, mt, fq, pe)
        fq.to_csv(C.REPORTS / "forecast_quality.csv", index=False)
        (C.REPORTS / "forecast_quality.md").write_text("# Forecast quality\n\n" + fq.to_markdown(index=False) + "\n")
        panel_hash = hashlib.sha256(pd.util.hash_pandas_object(panel["ndx"].dropna()).values.tobytes()).hexdigest()[:12]
        append_trial_log(table, mt, panel_hash)
        pt = premium.run(panel, gate)
        report.write_premium(pt)
        try:
            lb = legb.run(panel, f, offline=offline)
            legb.write_report(lb)
        except Exception as e:  # noqa: BLE001
            log.warning("leg B backtest failed: %s", e)
            legb.write_report({"note": f"leg B backtest failed: {e}"})
        (C.REPORTS / "data_status.md").write_text(data.status_markdown())
        report.write_json(st, table, mt, pt, f, weights)
        try:
            report.charts(panel, f, weights, rets)
        except Exception as e:  # noqa: BLE001
            log.warning("charts failed: %s", e)
    print((C.REPORTS / "latest.md").read_text())
    return 1 if problems else 0


def main(argv=None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    ap = argparse.ArgumentParser(prog="ndx")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--offline", action="store_true")
    r.add_argument("--nav", type=float, default=C.NAV_GBP_DEFAULT, help="account NAV in GBP for contract rounding")
    r.add_argument("--no-backtest", action="store_true")
    p = sub.add_parser("premium")
    p.add_argument("--offline", action="store_true")
    sub.add_parser("alerts")
    a = ap.parse_args(argv)
    if a.cmd == "alerts":
        return alerts.check(STATE / "alerts.json")
    if a.cmd == "run":
        return run(a.offline, a.nav, not a.no_backtest)
    panel = data.load_panel(offline=a.offline).loc[C.SAMPLE_START:]
    f = volforecast.forecasts(panel)
    pt = premium.run(panel, lega.calm_gate(f))
    C.REPORTS.mkdir(parents=True, exist_ok=True)
    report.write_premium(pt)
    print((C.REPORTS / "premium.md").read_text())
    return 0


if __name__ == "__main__":
    sys.exit(main())
