"""Alerts from the daily run.

The daily job fails, and so GitHub notifies the owner, on the first run in which
a condition below appears. A condition that is still present on later runs stays
in state/alerts.json but does not fail the job again, so that a red run always
means something new. A condition that clears and comes back alerts again.

Alerts inform. They change no rule, weight or target.
"""
from __future__ import annotations

import json

from . import config as C, report


def conditions(live: dict | None, shadow: dict | None) -> dict[str, str]:
    """Active alert conditions, as {key: message}."""
    out: dict[str, str] = {}
    pct = lambda x: report._f(x, 1, True)  # noqa: E731
    dd = (live or {}).get("drawdown") or {}
    if dd.get("breached"):
        out["live-drawdown-breach"] = (f"KILL RULE: live drawdown passed its cutoff on {dd['breach_date']} "
                                       f"(maximum {pct(dd['max_dd'])}).")
    elif dd and dd["current_dd"] >= C.ALERT_DD_SHARE * dd["cutoff"]:
        out["live-drawdown-near"] = f"Live drawdown {pct(dd['current_dd'])} is close to the {pct(dd['cutoff'])} cutoff."
    cu = (live or {}).get("cusum") or {}
    if cu.get("alarm"):
        out["live-cusum-alarm"] = f"CUSUM alarm: {report._f(cu['last'])} against {report._f(cu['h'])}. Investigate."
    pr = (live or {}).get("process") or {}
    if pr and not pr["vol_in_band"]:
        out["live-vol-band"] = f"Live realised volatility is out of band: {report._f(pr['ratio'])} of its long-run level."
    if shadow:
        if "error" in shadow:
            out["shadow-failed"] = f"The shadow track failed to run: {shadow['error']}"
        elif shadow["status"] not in ("NOT STARTED", "RUNNING"):
            out[f"shadow-{shadow['status']}"] = f"Shadow rule status is now: {shadow['status']}."
    return out


def update(path, active: dict[str, str]) -> dict[str, str]:
    """Store the active conditions and return those absent from the last run."""
    old = json.loads(path.read_text())["active"] if path.exists() else {}
    new = {k: v for k, v in active.items() if k not in old}
    path.write_text(json.dumps({"active": active, "new": new}, indent=1, ensure_ascii=False) + "\n")
    return new


def check(path) -> int:
    """Print the new alerts of the last run as GitHub annotations; 1 if any."""
    new = json.loads(path.read_text())["new"] if path.exists() else {}
    for msg in new.values():
        print("::error title=NDX alert::" + msg.replace("%", "%25").replace("\n", " "))
    return 1 if new else 0
