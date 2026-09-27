import numpy as np
import pandas as pd
import pytest

from ndx import backtest, config as C, data, lega, premium, stats as S, volforecast as V


def synthetic_panel(n=6000, seed=0):
    """GARCH-like regime-switching returns with an implied vol that carries a
    premium over realised, so the premium test has something to find."""
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range("2001-02-02", periods=n)
    vol = np.empty(n)
    v = 0.18
    for i in range(n):
        v = 0.97 * v + 0.03 * (0.16 if (i // 400) % 3 else 0.35) + rng.normal(0, 0.005)
        vol[i] = max(v, 0.08)
    r = rng.normal(0.0004, vol / np.sqrt(252))
    ndx = 1500 * np.exp(np.cumsum(r))
    p = pd.DataFrame(index=idx)
    p["ndx"] = ndx
    p["ndx_high"] = ndx * (1 + np.abs(rng.normal(0, vol / np.sqrt(252) * 0.6)))
    p["ndx_low"] = ndx * (1 - np.abs(rng.normal(0, vol / np.sqrt(252) * 0.6)))
    p["ndx_open"] = ndx
    p["vxn"] = 100 * vol * 1.15 + rng.normal(0, 1, n)          # 15% premium
    p["spx"] = 1000 * np.exp(np.cumsum(r * 0.8))
    p["vix"] = 100 * vol * 0.8 * 1.20 + rng.normal(0, 1, n)    # 20% premium
    p["vix3m"] = p["vix"] + 1
    p["tbill"] = 2.0
    p["put"] = 100 * np.exp(np.cumsum(r * 0.4 + 0.0001))
    return p


@pytest.fixture(scope="module")
def panel():
    return synthetic_panel()


@pytest.fixture(scope="module")
def fc(panel):
    return V.forecasts(panel)


# ------------------------------------------------------------ causality
def test_forecasts_are_causal(panel):
    cut = panel.index[4000]
    f1 = V.forecasts(panel)
    p2 = panel.copy()
    p2.loc[p2.index > cut, ["ndx", "ndx_high", "ndx_low", "vxn"]] *= 1.5
    f2 = V.forecasts(p2)
    for col in ("rv21", "fc_ewma", "fc_har", "sigma_lr"):
        pd.testing.assert_series_equal(f1[col].loc[:cut], f2[col].loc[:cut], check_names=False)


def test_forward_target_uses_future_only(panel):
    t1 = V.forward_realised_vol(panel["ndx"])
    p2 = panel["ndx"].copy()
    p2.iloc[:2000] *= 0.5
    t2 = V.forward_realised_vol(p2)
    pd.testing.assert_series_equal(t1.iloc[2000:], t2.iloc[2000:])
    assert t1.iloc[-C.H:].isna().all()


def test_weights_are_causal(panel, fc):
    w1 = lega.all_weights(fc)
    cut = panel.index[4000]
    p2 = panel.copy()
    p2.loc[p2.index > cut, ["ndx", "ndx_high", "ndx_low", "vxn"]] *= 1.5
    w2 = lega.all_weights(V.forecasts(p2))
    pd.testing.assert_frame_equal(w1.loc[:cut], w2.loc[:cut])


# ------------------------------------------------------------ rule semantics
def test_primary_rule_is_min_one_target_over_forecast(fc):
    w = lega.exposure(fc, C.PRIMARY)
    d = fc.dropna(subset=["fc_ewma", "sigma_lr"])
    expected = (d["sigma_lr"] / d["fc_ewma"]).clip(upper=1.0)
    np.testing.assert_allclose(w.reindex(d.index).values, expected.values, atol=1e-12)
    assert (w.dropna() <= 1.0).all() and (w.dropna() >= 0).all()


def test_grid_has_16_variants_and_primary_present():
    g = lega.grid()
    assert len(g) == 16
    assert any(v == C.PRIMARY for v in g)


def test_contract_rounding(fc, panel):
    w = lega.exposure(fc, C.PRIMARY)
    c = lega.contracts(w, panel["ndx"], nav_gbp=150_000)
    ok = c.dropna()
    assert (ok["contracts"] == ok["contracts"].round()).all()
    assert (ok["rounding_error"].abs() <= 0.5 * C.MNQ_MULTIPLIER * panel["ndx"].reindex(ok.index) / (150_000 * C.GBPUSD_ILLUSTRATIVE) + 1e-9).all()


def test_ewma_forecast_tracks_regimes(panel, fc):
    d = fc.dropna(subset=["fc_ewma", "fwd_rv21"]).loc[C.EVAL_START:]
    corr = np.corrcoef(np.log(d["fc_ewma"]), np.log(d["fwd_rv21"]))[0, 1]
    assert corr > 0.5


# ------------------------------------------------------------ backtest accounting
def test_backtest_accounting_matches_hand_calculation(panel):
    w = pd.Series(0.5, index=panel.index)
    w.iloc[:10] = np.nan
    rets = backtest.strategy_returns(panel, pd.DataFrame({"x": w}))
    r = panel["ndx"].pct_change()
    cash = panel["tbill"] / 100 / 252
    t = panel.index[100]
    expected = 0.5 * r.loc[t] + 0.5 * cash.loc[t] - 0.5 * C.ROLL_COST_BP_PER_YEAR / 1e4 / 252
    assert rets.loc[t, "x"] == pytest.approx(expected, abs=1e-12)


def test_evaluate_runs_and_reports_all_variants(panel, fc):
    w = lega.all_weights(fc)
    table, rets, comp = backtest.evaluate(panel, w, fc)
    assert set(table.variant) == set(w.columns)
    assert {"full", "IS", "OOS"} <= set(table.period)
    prim = lega.variant_id(C.PRIMARY)
    assert prim in comp and "vs_plain_maxdd" in comp[prim]


# ------------------------------------------------------------ methodology stack
def test_min_trl_reproduces_paper_examples():
    # Bailey & Lopez de Prado (2012): SR 2 annual, daily normal -> ~0.69 years
    yrs = S.min_trl(2 / np.sqrt(252), 0, 3, 0, 0.95) / 252
    assert yrs == pytest.approx(0.69, abs=0.03)
    # monthly, skew -0.72, kurt 5.78 -> ~1.31 years
    yrs_m = S.min_trl(2 / np.sqrt(12), -0.72, 5.78, 0, 0.95) / 12
    assert yrs_m == pytest.approx(1.31, abs=0.05)


def test_expected_max_sharpe_increases_with_trials():
    a, b = S.expected_max_sharpe(10, 1.0), S.expected_max_sharpe(100, 1.0)
    assert 0 < a < b


def test_cscv_pbo_on_noise_is_about_half():
    rng = np.random.default_rng(1)
    M = rng.normal(0, 0.04, size=(192, 16))
    out = S.cscv_pbo(M, S=8)
    assert 0.3 < out["pbo"] < 0.7


def test_cscv_pbo_on_true_skill_is_low():
    rng = np.random.default_rng(2)
    M = rng.normal(0, 0.04, size=(192, 16))
    M[:, 3] += 0.02   # one genuinely good variant (Sharpe ~1.7)
    out = S.cscv_pbo(M, S=8)
    assert out["pbo"] < 0.2


def test_stationary_bootstrap_indices_valid():
    rng = np.random.default_rng(0)
    idx = S.stationary_bootstrap_idx(500, 21, rng)
    assert idx.shape == (500,) and idx.min() >= 0 and idx.max() < 500


def test_cusum_alarms_on_bad_process_not_good():
    k = 0.25 / np.sqrt(12)
    h = S.calibrate_cusum_h(k, good_mean=0.5 / np.sqrt(12), target_arl=84, seed=0)
    good = S.cusum_arl(k, h, 0.5 / np.sqrt(12), n_sim=300, seed=1)
    bad = S.cusum_arl(k, h, 0.0, n_sim=300, seed=1)
    assert bad < good / 1.5


def test_drawdown_cutoff_grows_with_sqrt_time():
    assert S.drawdown_cutoff(6, 0.2) == pytest.approx(0.2)
    assert S.drawdown_cutoff(48, 0.2) == pytest.approx(0.4)


# ------------------------------------------------------------ premium test
def test_premium_test_detects_synthetic_premium(panel, fc):
    out = premium.run(panel, lega.calm_gate(fc))
    full = [r for r in out["rows"] if r["series"].startswith("NDX log") and r["period"] == "full"][0]
    assert full["mean"] < 0 and full["p_mean_lt_zero"] < 0.05
    assert out["criteria"]["ndx_premium_negative_and_significant"]
    assert "put" in out.get("switch", {})


def test_log_ratio_windows_are_non_overlapping(panel):
    lr = premium.log_ratio(panel["ndx"], panel["vxn"])
    gaps = np.diff(lr.index.values).astype("timedelta64[D]").astype(int)
    assert gaps.min() >= 26   # at least ~one month apart


# ------------------------------------------------------------ end to end
def test_end_to_end_offline(tmp_path, monkeypatch, panel):
    from ndx import __main__ as cli
    raw = tmp_path / "raw"
    raw.mkdir()
    monkeypatch.setattr(C, "DATA_RAW", raw)
    monkeypatch.setattr(C, "DATA_OUT", tmp_path)
    monkeypatch.setattr(C, "REPORTS", tmp_path / "reports")
    monkeypatch.setattr(C, "DOCS", tmp_path / "docs")
    monkeypatch.setattr(C, "ROOT", tmp_path)
    monkeypatch.setattr(cli, "STATE", tmp_path / "state")
    (tmp_path / "docs").mkdir()
    for col in ("ndx", "vxn", "vix", "vix3m", "tbill", "put"):
        data.write_cache(col, panel[col])
    data.write_cache("ndx_ohlc", panel[["ndx_open", "ndx_high", "ndx_low", "ndx"]].rename(columns={"ndx_open": "open", "ndx_high": "high", "ndx_low": "low", "ndx": "close"}))
    data.write_cache("spx", panel[["spx"]].assign(open=panel["spx"], high=panel["spx"], low=panel["spx"]).rename(columns={"spx": "close"}))
    rc = cli.run(offline=True, nav=150_000)
    for fn in ("latest.md", "backtest.md", "premium.md", "forecast_quality.md", "dashboard.json", "lega.png", "equity.png"):
        assert (tmp_path / "reports" / fn).exists(), fn
    assert (tmp_path / "state" / "target.json").exists()
    assert (tmp_path / "docs" / "TRIAL_LOG.csv").exists()
    txt = (tmp_path / "reports" / "backtest.md").read_text()
    assert "Multiple testing" in txt and "DSR" in txt


# ------------------------------------------------------------ leg B
def _synthetic_chain(entry, expiry, spot, iv=0.20, rng=None):
    from scipy.stats import norm
    rng = rng or np.random.default_rng(0)
    T = 30 / 365
    rows = []
    for k in np.arange(round(spot * 0.85), round(spot * 1.05), 1.0):
        d1 = (np.log(spot / k) + 0.5 * iv ** 2 * T) / (iv * np.sqrt(T))
        d2 = d1 - iv * np.sqrt(T)
        put = k * norm.cdf(-d2) - spot * norm.cdf(-d1)
        delta = norm.cdf(d1) - 1
        mid = max(put, 0.01)
        rows.append(dict(entry_key=entry, date=entry, expiration=expiry, strike=k, bid=mid * 0.98, ask=mid * 1.02, vol=iv, delta=delta))
    return pd.DataFrame(rows)


def test_legb_third_fridays_and_cycles(panel):
    from ndx import legb
    fr = legb.third_fridays(pd.Timestamp("2024-01-01"), pd.Timestamp("2024-12-31"))
    assert len(fr) == 12 and all(d.weekday() == 4 for d in fr) and all(15 <= d.day <= 21 for d in fr)
    qqq = (panel["ndx"] / 40).rename("close")
    cycles = legb.build_cycles(qqq, pd.Timestamp("2015-01-01"))
    assert len(cycles) > 50
    fs = legb.spx_forecasts(panel)
    assert {"fc_har", "fc_ewma", "rv21", "sigma_lr", "vxn"} <= set(fs.columns)
    assert all(c["entry"] < c["target_expiry"] for c in cycles)


def test_legb_select_put_targets_30_delta():
    from ndx import legb
    ch = _synthetic_chain(pd.Timestamp("2024-01-22"), pd.Timestamp("2024-02-16"), 400.0)
    sel = legb.select_put(ch, 400.0)
    assert sel is not None and abs(sel["delta"] - (-0.30)) < 0.05 and sel["strike"] < 400


def test_legb_simulate_and_evaluate(panel, fc):
    from ndx import legb
    qqq = (panel["ndx"] / 40).rename("close")
    cycles = legb.build_cycles(qqq, pd.Timestamp("2015-01-01"))[:60]
    rng = np.random.default_rng(1)
    chains = pd.concat([_synthetic_chain(c["entry"], c["target_expiry"], float(qqq.loc[c["entry"]]),
                                         iv=float(fc["rv21"].loc[:c["entry"]].iloc[-1] * 1.2 + 0.02), rng=rng) for c in cycles])
    cash = pd.Series(0.0001, index=panel.index)
    sim = legb.simulate(cycles, chains, qqq, fc, cash)
    assert len(sim) == 60 and (sim["skipped"] == "").all()
    # hand check one cycle
    r = sim.iloc[0]
    unit = (r["bid"] * 100 - 2 * legb.COMMISSION - max(r["strike"] - r["settle_px"], 0) * 100) / (r["strike"] * 100)
    assert r["unit_return"] == pytest.approx(unit)
    assert r["B-const"] == pytest.approx(unit + r["cash"])
    assert 0 <= r["size_B-har"] <= 1
    res = legb.evaluate(sim)
    assert set(res["metrics"]) == set(legb.VARIANTS)
    assert "precondition_const_mean_positive" in res["criteria"]
    legb.write_report(res)
    assert (C.REPORTS / "legb.md").exists()
