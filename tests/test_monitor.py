import pandas as pd

from ndx import config as C, monitor, report


def _returns(day, loss, n=780):
    r = pd.Series(0.0, index=pd.bdate_range("2026-09-28", periods=n))
    r.iloc[1] = 0.01
    r.iloc[day] = -loss
    return r


def test_year_one_breach_still_shows_after_the_cutoff_has_grown():
    r = _returns(100, 0.21)
    out = monitor.drawdown_check(r, r.index[0])
    assert out["max_dd"] < out["cutoff"]            # today's cutoff alone would hide it
    assert out["breached"] and out["breach_date"] == r.index[100].date().isoformat()


def test_same_loss_later_is_not_a_breach(tmp_path, monkeypatch):
    r = _returns(700, 0.21)
    out = monitor.drawdown_check(r, r.index[0])
    assert not out["breached"] and out["breach_date"] is None
    monkeypatch.setattr(C, "REPORTS", tmp_path)
    rec = pd.DataFrame({"live": r, "buy_hold": r})
    for case, text in ((r, "(not breached)"), (_returns(100, 0.21), "**BREACHED** on ")):
        report.write_live(dict(start="2026-09-28", days=len(r), cum_return_live=0.0, cum_return_bh=0.0,
                               drawdown=monitor.drawdown_check(case, r.index[0]), record=rec))
        assert text in (tmp_path / "live.md").read_text()
