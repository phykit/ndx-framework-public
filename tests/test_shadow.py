import json

import numpy as np
import pandas as pd
import pytest

from ndx import config as C, lega, shadow, volforecast as V
from test_pipeline import synthetic_panel

RULE = C.SHADOW["rule"]


@pytest.fixture(scope="module")
def world():
    p = synthetic_panel(n=7600)                    # runs past the last review
    f = V.forecasts(p)
    return p, f, lega.all_weights(f)


def test_rule_is_the_registered_formula(world):
    _, f, w = world
    d = f.dropna(subset=["fc_ewma", "sigma_lr"])
    expected = np.where(d["fc_ewma"] > 0.8 * d["sigma_lr"], 0.5, 1.0)
    np.testing.assert_array_equal(w[RULE].reindex(d.index).values, expected)


def test_nothing_before_start_enters_the_record(world):
    p, f, w = world
    before = p.index[p.index < C.SHADOW["start"]]
    s = shadow.record(p.loc[before], w.loc[before], f.loc[before])
    assert s["days"] == 0 and s["status"] == "NOT STARTED"
    end = pd.Timestamp("2027-06-30")
    a = shadow.record(p.loc[:end], w.loc[:end], f.loc[:end])
    assert a["record"].index[0] == pd.Timestamp(C.SHADOW["start"])
    p2 = p.copy()                                   # same returns from the start on, different level before
    p2.loc[p2.index < before[-1], "ndx"] *= 1.3
    b = shadow.record(p2.loc[:end], w.loc[:end], f.loc[:end])
    pd.testing.assert_frame_equal(a["record"], b["record"])


def test_exposure_matching(world):
    p, f, w = world
    end = pd.Timestamp("2027-12-31")
    rets, held, c = shadow.window(p.loc[:end], w.loc[:end])
    if (c * held[C.SHADOW["benchmark"]] <= 1).all():
        assert held[shadow.MATCHED].mean() == pytest.approx(held[RULE].mean())
    assert held[shadow.MATCHED].max() <= 1


def test_drawdown_counts_a_loss_on_the_first_day():
    r = pd.Series([-0.1, 0.02], index=pd.bdate_range("2027-01-04", periods=2))
    assert shadow.drawdown_path(r).max() == pytest.approx(0.1)


def test_breach_is_permanent_and_uses_the_cutoff_of_the_day():
    idx = pd.bdate_range("2027-01-04", periods=780)
    r = pd.Series(0.0, index=idx)
    r.iloc[100] = -0.21                             # over 20% in year one, under the later cutoff
    assert shadow.first_breach(r, idx[0]) == idx[100]
    r2 = pd.Series(0.0, index=idx)
    r2.iloc[700] = -0.21                            # month 32: the cutoff is about 33%
    assert shadow.first_breach(r2, idx[0]) is None


def _fake(monkeypatch, world, informative, passes, end, breach=None):
    p, f, w = world
    real = shadow.assess

    def assess(rets, held):
        a = real(rets, held)
        a["informative"] = informative(rets.index[-1].year)
        a["criteria"] = {k: passes for k in a["criteria"]}
        return a
    monkeypatch.setattr(shadow, "assess", assess)
    monkeypatch.setattr(shadow, "first_breach", lambda r, s: pd.Timestamp(breach) if breach else None)
    return shadow.record(p.loc[:end], w.loc[:end], f.loc[:end])["status"]


@pytest.mark.parametrize("informative,passes,end,breach,expected", [
    (lambda y: True, True, "2027-12-30", None, "RUNNING"),                     # no verdict before the review
    (lambda y: True, True, "2028-01-10", None, "PASSED at the 2027 review"),
    (lambda y: True, False, "2028-01-10", None, "KILLED: failed at the 2027 review"),
    (lambda y: y > 2027, True, "2028-02-10", None, "RUNNING: 2027 review inconclusive"),
    (lambda y: y > 2027, True, "2029-02-10", None, "PASSED at the 2028 review"),
    (lambda y: False, True, "2030-01-10", None, "CLOSED: unresolved at the 2029 review"),
    (lambda y: True, True, "2028-01-10", "2027-05-04", "KILLED: drawdown cutoff breached on 2027-05-04"),
    (lambda y: True, False, "2028-06-01", "2028-03-01", "KILLED: failed at the 2027 review"),
])
def test_verdicts(monkeypatch, world, informative, passes, end, breach, expected):
    assert world[0].index[-1] >= pd.Timestamp("2030-01-10")
    assert _fake(monkeypatch, world, informative, passes, end, breach) == expected


def test_report_renders_and_a_shadow_failure_does_not_stop_the_run(world, tmp_path, monkeypatch):
    from ndx import __main__ as cli, data
    p, f, w = world
    end = "2028-01-10"
    for name in ("DATA_RAW", "DATA_OUT", "REPORTS", "DOCS"):
        monkeypatch.setattr(C, name, tmp_path)
    monkeypatch.setattr(cli, "STATE", tmp_path / "state")
    shadow.write_report(shadow.record(p.loc[:end], w.loc[:end], f.loc[:end]))
    txt = (tmp_path / "shadow.md").read_text()
    assert "Exposure-matched scaler" in txt and "review" in txt

    monkeypatch.setattr(data, "load_panel", lambda offline: p.loc[:"2026-12-21"])
    monkeypatch.setattr(data, "data_gate", lambda panel: [])
    outputs = []
    for broken in (False, True):
        if broken:
            monkeypatch.setattr(shadow, "record", lambda *a: 1 / 0)
        assert cli.run(offline=True, nav=150_000, do_backtest=False) == 0
        outputs.append((json.loads((tmp_path / "state" / "target.json").read_text()), (tmp_path / "live.md").read_text()))
    assert outputs[0] == outputs[1]
    assert "failed on this run" in (tmp_path / "shadow.md").read_text()
