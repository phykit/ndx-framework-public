"""CLI.

python -m ndx run [--offline] [--skip-live]   daily pipeline + backtest + reports
python -m ndx model2-ingest --body-file F [--issue N]
"""
from __future__ import annotations

import argparse
import logging
import sys

from . import config as C
from . import data, evaluate, features, model2, report, target


def run(offline: bool, skip_live: bool) -> None:
    C.REPORTS.mkdir(parents=True, exist_ok=True)
    panel = data.load_all(offline=offline)
    raw = features.raw_components(panel)
    z = features.components(panel)
    tg = target.targets(panel["ndx"])
    z.join(tg).to_csv(C.DATA_OUT / "components.csv", float_format="%.5f")

    ev = evaluate.evaluate(z, tg)
    live1 = None
    if not skip_live and not offline:
        try:
            from . import model1_live
            live1 = model1_live.run(panel)
        except Exception as e:  # noqa: BLE001
            logging.warning("Model 1 live snapshot failed: %s", e)
    if live1 is None and (C.DATA_OUT / "model1_live.csv").exists():
        import pandas as pd
        lv = pd.read_csv(C.DATA_OUT / "model1_live.csv")
        live1 = lv.iloc[-1].to_dict() if len(lv) else None

    # Session date for the Model 2 prompt: latest date with a QQQ close.
    sess = panel["qqq"].dropna().index[-1] if panel["qqq"].notna().any() else panel.index[-1]
    model2.write_prompt(sess.date().isoformat())
    div = model2.divergence(panel["ndx"])
    if not div.empty:
        div.to_csv(C.DATA_OUT / "model2_divergence.csv", float_format="%.4f")

    st = report.latest(panel, raw, z, live1, div)
    st["model2_eval"] = model2.evaluate(div, tg)
    report.write_latest(st)
    report.write_backtest(ev, tg)
    report.write_json(st, ev, z)
    report.charts(panel, z)
    print(open(C.REPORTS / "latest.md").read())


def main(argv=None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    ap = argparse.ArgumentParser(prog="ndx")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--offline", action="store_true", help="use cached data only")
    r.add_argument("--skip-live", action="store_true", help="skip Model 1 constituent snapshot")
    m = sub.add_parser("model2-ingest")
    m.add_argument("--body-file", required=True)
    m.add_argument("--issue", type=int)
    a = ap.parse_args(argv)
    if a.cmd == "run":
        run(a.offline, a.skip_live)
    else:
        rows = model2.ingest(open(a.body_file).read(), a.issue)
        print(rows.to_string(index=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
