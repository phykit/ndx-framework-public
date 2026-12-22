import json

import pytest

from ndx import __main__ as cli, alerts

OK = dict(drawdown=dict(current_dd=0.121, max_dd=0.181, cutoff=0.20, breached=False, breach_date=None),
          process=dict(ratio=1.05, vol_in_band=True), cusum=dict(last=0.5, h=6.14, alarm=False))
IDLE = dict(status="NOT STARTED")


def _live(**kw):
    return {**OK, **{k: {**OK[k], **v} for k, v in kw.items()}}


def test_todays_position_raises_nothing():
    assert alerts.conditions(OK, IDLE) == {}
    assert alerts.conditions(None, dict(status="RUNNING")) == {}
    assert alerts.conditions(dict(days=0), IDLE) == {}


@pytest.mark.parametrize("live,shadow,key", [
    (_live(drawdown=dict(max_dd=0.21, breached=True, breach_date="2027-02-01")), IDLE, "live-drawdown-breach"),
    (_live(drawdown=dict(current_dd=0.181)), IDLE, "live-drawdown-near"),
    (_live(cusum=dict(last=7.0, alarm=True)), IDLE, "live-cusum-alarm"),
    (_live(process=dict(ratio=1.3, vol_in_band=False)), IDLE, "live-vol-band"),
    (OK, dict(error="boom"), "shadow-failed"),
])
def test_each_condition_raises_its_alert(live, shadow, key):
    assert list(alerts.conditions(live, shadow)) == [key]


def test_job_fails_once_per_new_condition(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(cli, "STATE", tmp_path)
    p = tmp_path / "alerts.json"
    assert cli.main(["alerts"]) == 0                       # no file yet
    killed = dict(status="KILLED: drawdown cutoff breached on 2027-05-04")
    breach = alerts.conditions(_live(drawdown=dict(max_dd=0.21, breached=True, breach_date="2027-02-01")), IDLE)
    alerts.update(p, breach)
    assert cli.main(["alerts"]) == 1
    assert "KILL RULE" in capsys.readouterr().out
    alerts.update(p, breach)                               # still breached the next day
    assert cli.main(["alerts"]) == 0
    assert json.loads(p.read_text())["active"] == breach
    alerts.update(p, {**breach, **alerts.conditions(OK, killed)})
    assert cli.main(["alerts"]) == 1                       # a second condition is news
    alerts.update(p, {})
    alerts.update(p, breach)
    assert cli.main(["alerts"]) == 1                       # cleared, then back
