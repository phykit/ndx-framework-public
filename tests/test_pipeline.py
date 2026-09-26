import numpy as np
import pandas as pd
import pytest

from ndx import config as C
from ndx import features, model2, target


def synthetic_panel(n=3000, seed=0):
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range("2005-01-03", periods=n)
    vol = 0.01 + 0.01 * (np.sin(np.arange(n) / 200) > 0.7)
    ndx = 1000 * np.exp(np.cumsum(rng.normal(0.0003, vol)))
    p = pd.DataFrame(index=idx)
    p["ndx"] = ndx
    p["qqq"] = ndx / 40
    p["qqew"] = p["qqq"] * np.exp(np.cumsum(rng.normal(0, 0.003, n)))
    p["spx"] = ndx / 5
    p["sp500_earnings"] = 60 + np.cumsum(rng.normal(0, 0.05, n))
    for k, lvl in dict(dgs2=2, dgs10=3, dfii10=0.5, baa10y=2, hy_oas=4).items():
        p[k] = lvl + np.cumsum(rng.normal(0, 0.02, n))
    p["vix"] = 15 + 1000 * vol + rng.normal(0, 1, n)
    p["vix3m"] = p["vix"] + 1
    p["vxn"] = p["vix"] * 1.2
    return p


def test_forward_max_drawdown_known_path():
    s = pd.Series([100, 110, 99, 105, 120, 120.0])
    dd = target.forward_max_drawdown(s, 2)
    # from t=0 path 100,110,99 -> peak 110, trough 99 -> 10%
    assert dd.iloc[0] == pytest.approx(0.10)
    # from t=2 path 99,105,120 -> no decline
    assert dd.iloc[2] == pytest.approx(0.0)
    assert dd.iloc[-2:].isna().all()


def test_forward_rv_uses_future_returns_only():
    s = pd.Series(np.exp(np.cumsum(np.r_[0, np.ones(9) * 0.01, np.array([0.05, -0.05] * 5)])))
    rv = target.forward_rv(s, 3)
    r = np.log(s).diff()
    assert rv.iloc[2] == pytest.approx(r.iloc[3:6].std() * np.sqrt(252))
    assert rv.iloc[-3:].isna().all()


def test_components_are_causal():
    p = synthetic_panel()
    cut = p.index[2000]
    z1 = features.components(p)
    p2 = p.copy()
    p2.loc[p2.index > cut] *= 1.7          # change the future
    z2 = features.components(p2)
    pd.testing.assert_frame_equal(z1.loc[:cut], z2.loc[:cut])


def test_targets_do_not_depend_on_past_beyond_t():
    p = synthetic_panel()
    t1 = target.targets(p["ndx"])
    p2 = p["ndx"].copy()
    p2.iloc[:1000] *= 0.5                   # change the past
    t2 = target.targets(p2)
    pd.testing.assert_frame_equal(t1.iloc[1000:], t2.iloc[1000:])


BODY = """### Session date

2026-09-25

### Claude reply

```json
{"session_date": "2026-09-25", "fair_value_change_pct": -0.4, "confidence": "medium",
 "used_web_search": false, "drivers": [{"item": "PCE above consensus", "contribution_pct": -0.4}]}
```

### Gemini reply

0.2

### Perplexity reply

{"fair_value_change_pct": -0.1, "used_web_search": true, "drivers": []}

### Copilot reply

_No response_

### Web search used

- [ ] claude
- [X] gemini
- [ ] perplexity
- [ ] copilot
"""


def test_parse_issue():
    rows = {r["llm"]: r for r in model2.parse_issue(BODY, 7)}
    assert set(rows) == {"claude", "gemini", "perplexity"}
    assert rows["claude"]["fv_pct"] == -0.4 and not rows["claude"]["used_web_search"]
    assert rows["gemini"]["fv_pct"] == 0.2 and rows["gemini"]["used_web_search"]
    assert rows["perplexity"]["used_web_search"]


def test_ingest_replaces_resubmission(tmp_path, monkeypatch):
    monkeypatch.setattr(model2, "LOG", tmp_path / "log.csv")
    model2.ingest(BODY, 1)
    model2.ingest(BODY.replace("-0.4, \"confidence\"", "-0.9, \"confidence\""), 2)
    lg = pd.read_csv(tmp_path / "log.csv")
    assert len(lg) == 3
    assert lg.loc[lg.llm == "claude", "fv_pct"].item() == -0.9


def test_end_to_end_offline(tmp_path, monkeypatch):
    from ndx import __main__ as cli
    from ndx import data
    p = synthetic_panel(4500)
    raw = tmp_path / "raw"
    raw.mkdir()
    monkeypatch.setattr(C, "DATA_RAW", raw)
    monkeypatch.setattr(C, "DATA_OUT", tmp_path)
    monkeypatch.setattr(C, "REPORTS", tmp_path / "reports")
    monkeypatch.setattr(model2, "LOG", tmp_path / "model2_log.csv")
    monkeypatch.setattr(C, "START", "2008-01-01")
    monkeypatch.setattr(C, "IS_END", "2012-12-31")
    monkeypatch.setattr(C, "OOS_START", "2013-01-01")
    for col in p:
        data._write_cache(col, p[col])
    # earnings cache is monthly and lag-shifted on read
    data._write_cache("sp500_earnings", p["sp500_earnings"].resample("MS").first())
    model2.ingest(BODY.replace("2026-09-25", p.index[-5].date().isoformat()), 1)
    cli.run(offline=True, skip_live=True)
    for f in ("latest.md", "backtest.md", "dashboard.json", "components.png", "model2_prompt.md"):
        assert (tmp_path / "reports" / f).exists(), f
    txt = (tmp_path / "reports" / "backtest.md").read_text()
    assert "Out-of-sample" in txt
