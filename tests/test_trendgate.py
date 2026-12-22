"""Registration 4 code, on synthetic prices only."""
import json

import numpy as np
import pandas as pd
import pytest

from ndx import backtest, config as C, data, lega, stats as S, trendgate as G, volforecast as V
from test_pipeline import synthetic_panel

WIN = {"A": dict(history="2001-02-02", start="2011-03-01", end="2017-12-29"),
       "B": dict(history="2003-02-03", start="2013-03-01", end="2024-01-24")}


@pytest.fixture(scope="module")
def world():
    p = synthetic_panel()
    return p, p["ndx"], data.cash_series(p)


@pytest.fixture(scope="module")
def result(world):
    _, ndx, cash = world
    return G.evaluate(ndx, cash, WIN, n_boot=60)


def test_registered_constants():
    assert (G.LOOKBACK, G.RETURN_FLOOR, G.ALPHA, C.BOOTSTRAP_BLOCK, C.BOOTSTRAP_N, C.SEED) == (10, 0.01, 0.05, 21, 2000, 20260927)
    assert G.WINDOWS["A"] == dict(history="1986-01-02", start="1996-01-02", end="2010-12-31")
    assert G.WINDOWS["B"] == dict(history="2001-02-02", start="2011-01-03", end="2026-12-18")


def test_gate_matches_a_plain_monthly_calculation(world):
    _, ndx, _ = world
    me = G.month_ends(ndx.index)
    g = pd.Series(G.gate(ndx.values[:, None], me)[:, 0], index=ndx.index)
    closes = ndx.groupby(ndx.index.to_period("M")).last()
    state = (closes > closes.rolling(10).mean()).astype(float).where(closes.rolling(10).mean().notna())
    months = ndx.index.to_period("M")
    for d in ndx.index[300:2000:7]:
        k = d.to_period("M")
        last = d == ndx.index[months == k][-1]
        assert g[d] == state[k if last else k - 1]


def test_an_unfinished_month_is_not_a_month_end():
    assert not G.month_ends(pd.bdate_range("2026-11-02", "2026-12-18"))[-1]
    assert G.month_ends(pd.bdate_range("2026-11-02", "2026-12-31"))[-1]
    assert G.month_ends(pd.bdate_range("2026-11-02", "2026-12-18")).sum() == 1


def test_a_tie_is_out():
    idx = pd.bdate_range("2001-01-01", periods=400)
    g = G.gate(np.full((400, 1), 100.0), G.month_ends(idx))
    assert np.nanmax(g) == 0


def test_scaler_and_accounting_match_the_existing_code(world):
    p, ndx, cash = world
    live = lega.benchmark_plain_scaler(V.forecasts(p))
    r = ndx.pct_change().values[:, None]
    np.testing.assert_allclose(G.scaler(r)[:, 0], live.values, rtol=1e-10)
    d = G.prepare(ndx, cash, dict(WIN["A"], end=str(ndx.index[-1].date())))
    w = G.cells(d["r"], d["cash"], d["me"], d["i0"])
    frame = pd.DataFrame({k: v[:, 0] for k, v in w.items()}, index=d["index"])
    want = backtest.strategy_returns(p, frame).loc[WIN["A"]["start"]:]
    pd.testing.assert_frame_equal(G.returns(d, w), want, check_freq=False)


def test_signals_are_causal(world):
    _, ndx, cash = world
    cut = 4000
    bumped = ndx.copy()
    bumped.iloc[cut + 1:] *= 0.5
    me = G.month_ends(ndx.index)
    for fn in (lambda x: G.gate(x.values[:, None], me), lambda x: G.scaler(x.pct_change().values[:, None])):
        np.testing.assert_allclose(fn(ndx)[:cut + 1], fn(bumped)[:cut + 1])


def test_exposure_is_matched_and_criteria_agree_with_the_metrics(result):
    for w in result["windows"].values():
        m = w["metrics"]
        assert m["matched"]["avg_exposure"] == pytest.approx(m["gate-scaler"]["avg_exposure"])
        assert w["c"] <= 1
        a, s, x = m["gate-scaler"], m["scaler"], m["matched"]
        assert list(w["criteria"].values()) == [a["max_dd"] < s["max_dd"], a["es99_daily"] < s["es99_daily"],
                                                a["max_dd"] < x["max_dd"], a["ann_return"] >= x["ann_return"] - 0.01]
        assert w["t"] == pytest.approx(np.log(a["max_dd"] / x["max_dd"]))
    allc = all(all(w["criteria"].values()) for w in result["windows"].values())
    assert result["passed"] == (allc and result["p"] <= 0.05)


def test_unresampled_path_reproduces_the_observed_statistic(world, monkeypatch):
    _, ndx, cash = world
    d = G.prepare(ndx, cash, WIN["B"])
    monkeypatch.setattr(S, "stationary_bootstrap_idx", lambda n, block, rng: np.arange(n))
    np.testing.assert_allclose(G.bootstrap(d, 2, np.random.default_rng(0)), G.t_stat(d, d["r"], d["cash"])[0])


def test_a_planted_slow_bear_is_caught_and_a_steady_rise_is_not():
    idx = pd.bdate_range("2001-02-02", "2024-01-24")
    rng = np.random.default_rng(1)
    r = rng.normal(0.0006, 0.01, len(idx))
    for a in ("2014-01-01", "2020-01-01"):
        i = idx.searchsorted(pd.Timestamp(a))
        r[i:i + 400] -= 0.0025
    ndx, cash = pd.Series(100 * np.cumprod(1 + r), index=idx), pd.Series(1e-4, index=idx)
    assert G.evaluate(ndx, cash, WIN, n_boot=99)["passed"]
    up = pd.Series(100 * np.exp(0.0005 * np.arange(len(idx)) + 0.01 * np.sin(np.arange(len(idx)))), index=idx)
    assert not G.evaluate(up, cash, WIN, n_boot=20)["passed"]


def test_report_and_trial_log(result, world, tmp_path):
    p, ndx, _ = world
    f = V.forecasts(p)
    grid = pd.concat([lega.exposure(f, v) for v in lega.grid()], axis=1)
    R = result["windows"]["B"]["returns"]
    res = dict(result, dsr=G.active_dsr(R, backtest.strategy_returns(p, grid).loc[R.index[0]:R.index[-1]]))
    assert 0 <= res["dsr"]["dsr"] <= 1
    text = G.markdown(res, "test")
    assert "nan" not in text and text.count("Window") >= 4
    log = tmp_path / "log.csv"
    head = (C.DOCS / "TRIAL_LOG.csv").read_text().splitlines()[:2]
    log.write_text("\n".join(head) + "\n")
    G.append_trials(res, ndx, log)
    t = pd.read_csv(log)
    assert len(t) == 5 and t.iloc[1:].notna().all().all()
    assert set(t.grid_version.iloc[1:]) == {"reg4-window-A", "reg4-window-B"}
    json.dumps({k: v for k, v in res.items() if k != "windows"}, default=float)


def test_it_runs_only_once(tmp_path, monkeypatch):
    monkeypatch.setattr(C, "REPORTS", tmp_path)
    (tmp_path / "trendgate.md").write_text("done")
    with pytest.raises(SystemExit, match="one run"):
        G.main()
