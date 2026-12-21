"""Markdown, JSON and chart outputs."""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from . import config as C
from . import lega


def _f(x, nd=2, pct=False):
    try:
        if x is None or (isinstance(x, float) and np.isnan(x)):
            return "n/a"
        if pct:
            return f"{100 * x:.{nd}f}%"
        return f"{x:.{nd}f}"
    except Exception:  # noqa: BLE001
        return str(x)


# ------------------------------------------------------------------ latest
def latest_state(panel, f, weights, gate, nav_gbp) -> dict:
    asof = f.dropna(subset=["fc_ewma", "sigma_lr"]).index[-1]
    prim = lega.variant_id(C.PRIMARY)
    w = weights[C.LIVE_RULE]
    ctr = lega.contracts(w, panel["ndx"], nav_gbp)
    row = dict(
        asof=asof.date().isoformat(), ndx=float(panel.loc[asof, "ndx"]),
        vxn=float(panel.loc[asof, "vxn"]) if "vxn" in panel and pd.notna(panel.loc[asof, "vxn"]) else None,
        rv21=float(f.loc[asof, "rv21"]), fc_ewma=float(f.loc[asof, "fc_ewma"]),
        fc_har=float(f.loc[asof, "fc_har"]) if pd.notna(f.loc[asof, "fc_har"]) else None,
        sigma_lr=float(f.loc[asof, "sigma_lr"]),
        state_high=bool(f.loc[asof, "rv21"] > f.loc[asof, "sigma_lr"]),
        weight=float(w.loc[asof]), weight_grid_primary=float(weights[prim].loc[asof]),
        nav_gbp=nav_gbp, contracts=int(ctr.loc[asof, "contracts"]),
        target_contracts=float(ctr.loc[asof, "target_contracts"]),
        implied_weight=float(ctr.loc[asof, "implied_weight"]),
        gate_calm=(None if pd.isna(gate.loc[asof]) else bool(gate.loc[asof] >= 0.5)),
        weight_1m_ago=float(w.shift(21).loc[asof]) if pd.notna(w.shift(21).loc[asof]) else None,
    )
    return row


def write_latest(st: dict, gate_problems: list[str], override: dict) -> None:
    L = [f"# Leg A target position: {st['asof']}", "",
         f"Live rule (registration 2): min(1, σ_LR / trailing 21-day RV). Forward record from {C.LIVE_START}.", ""]
    if gate_problems:
        L += ["**DATA GATE FAILED. No position change today.**", ""] + [f"- {p}" for p in gate_problems] + [""]
    L += [
        f"NDX {st['ndx']:,.0f}; VXN {_f(st['vxn'], 1)}; trailing 21d RV {_f(st['rv21'], 1, True)}; "
        f"EWMA forecast {_f(st['fc_ewma'], 1, True)}; HAR forecast {_f(st['fc_har'], 1, True)}; "
        f"long-run vol {_f(st['sigma_lr'], 1, True)}.", "",
        f"State: **{'HIGH volatility (exposure reduced)' if st['state_high'] else 'normal (full exposure)'}**  ",
        f"Live-rule weight: **{_f(st['weight'], 3)}** (one month ago {_f(st['weight_1m_ago'], 3)}; "
        f"registration-1 grid primary would be {_f(st['weight_grid_primary'], 3)}, sensitivity only)  ",
        f"At NAV £{st['nav_gbp']:,.0f}: target {_f(st['target_contracts'], 2)} contracts, "
        f"**hold {st['contracts']} MNQ** (implied weight {_f(st['implied_weight'], 3)}).", "",
        f"Override multiplier in force: {override.get('multiplier', 1.0)}; reduce-only: {override.get('reduce_only', False)}; "
        f"no-trade: {override.get('no_trade', False)}.", "",
        f"Leg B gate (not traded): {'CALM' if st['gate_calm'] else ('NOT CALM' if st['gate_calm'] is not None else 'n/a')}.", "",
        "This is a target, not an order. No broker is connected. The paper-trading stage starts only after the "
        "pre-registration is committed and the account decision is taken; see docs/PREREGISTRATION.md.",
        "", "See [live.md](live.md), [backtest.md](backtest.md), [premium.md](premium.md) and [forecast_quality.md](forecast_quality.md).",
    ]
    (C.REPORTS / "latest.md").write_text("\n".join(L) + "\n")


def write_live(live: dict) -> None:
    L = [f"# Live record of the registered rule (from {live['start']})", "",
         "Recomputed from committed closes each day; the daily `state/target.json` commits are the audit trail. "
         "No broker is connected: this is the rule's paper record at the registered accounting, not a trading record.", ""]
    if live.get("days", 0) == 0:
        L.append("No sessions yet.")
    else:
        L += [f"Sessions: {live['days']}. Cumulative return: live rule {_f(live['cum_return_live'], 2, True)}, "
              f"buy-and-hold {_f(live['cum_return_bh'], 2, True)}.", ""]
        dd = live.get("drawdown", {})
        if dd:
            L.append(f"Drawdown: current {_f(dd['current_dd'], 1, True)}, max {_f(dd['max_dd'], 1, True)}, "
                     f"registered cutoff at month {dd['months_live']}: {_f(dd['cutoff'], 1, True)} "
                     f"({'**BREACHED** on ' + dd['breach_date'] if dd['breached'] else 'not breached'}).")
        pr = live.get("process", {})
        if pr:
            L.append(f"Realised vol {_f(pr['realised_vol'], 1, True)} vs long-run {_f(pr['target_vol'], 1, True)} "
                     f"(ratio {_f(pr['ratio'])}, {'in band' if pr['vol_in_band'] else '**out of band**'}).")
        cu = live.get("cusum")
        if cu:
            L.append(f"CUSUM vs buy-and-hold over {cu['months']} months: {_f(cu['last'])} against threshold {_f(cu['h'])} "
                     f"({'**ALARM: investigate**' if cu['alarm'] else 'no alarm'}).")
        else:
            L.append("CUSUM starts after 60 sessions; process bands after 40.")
        rec = live["record"]
        L += ["", "| Date | Live rule | Buy-and-hold |", "|---|---|---|"]
        for d, row in rec.tail(15).iterrows():
            L.append(f"| {d.date()} | {_f(row['live'], 2, True)} | {_f(row['buy_hold'], 2, True)} |")
    (C.REPORTS / "live.md").write_text("\n".join(L) + "\n")


# ------------------------------------------------------------------ backtest
def write_backtest(table: pd.DataFrame, comp: dict, mt: dict, fq: pd.DataFrame, pass_eval: dict) -> None:
    prim = lega.variant_id(C.PRIMARY)
    L = ["# Leg A backtest (registration 1 grid, now sensitivity analysis; history is in-sample for the live rule)", "",
         f"Sample {C.EVAL_START} onward on the Nasdaq-100 price index; cash earns the 3-month bill; "
         f"cost {C.COST_BP_PER_TURNOVER} bp per unit turnover plus {C.ROLL_COST_BP_PER_YEAR} bp/yr roll. "
         f"Registration-1 primary `{prim}` (failed criterion 1 on 2026-09-27; see DECISIONS.md). "
         f"The live rule since registration 2 is `bench-plain-scaler`; buy-and-hold is its benchmark.", "",
         "## Registration-1 pass criteria: grid primary vs plain scaler, full sample (recorded; superseded)", ""]
    for k, v in pass_eval.items():
        L.append(f"- {k}: **{v}**")
    L += ["", "## Volatility forecast quality (log forecast vs log forward 21-day RV)", "",
          "| Forecaster | n | R² identity | R² OLS | slope | bias (log) | QLIKE |", "|---|---|---|---|---|---|---|"]
    for _, r in fq.iterrows():
        L.append(f"| {r['forecaster']} | {r['n']} | {_f(r['r2_identity'], 3)} | {_f(r['r2_ols'], 3)} | "
                 f"{_f(r['slope'], 2)} | {_f(r['bias_log'], 3)} | {_f(r['qlike'], 3)} |")
    for per in ("full", "OOS", "IS"):
        L += ["", f"## {per}", "",
              "| Variant | Ann ret | Vol | Sharpe | MaxDD | ES99 (d) | Vol-of-vol | CER γ=5 | Avg exp | Turnover | Real/target (reduced) |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
        t = table[table.period == per]
        order = [prim] + [v for v in t.variant if v.startswith("bench")] + [v for v in t.variant if v != prim and not v.startswith("bench")]
        for v in order:
            r = t[t.variant == v]
            if r.empty:
                continue
            r = r.iloc[0]
            L.append(f"| {'**' + v + '**' if v == prim else v} | {_f(r['ann_return'], 1, True)} | {_f(r['ann_vol'], 1, True)} | "
                     f"{_f(r['sharpe'])} | {_f(r['max_dd'], 1, True)} | {_f(r['es99_daily'], 2, True)} | "
                     f"{_f(r['vol_of_vol'], 3)} | {_f(r['cer_gamma5'], 1, True)} | {_f(r.get('avg_exposure'), 2)} | "
                     f"{_f(r.get('turnover_per_year'), 2)} | {_f(r.get('realised_to_target_reduced'), 2)} |")
    c = comp.get(prim, {})
    L += ["", "## Primary vs benchmarks (stationary block bootstrap, full sample)", ""]
    if c:
        L += [f"- Sharpe minus plain scaler: {_f(c['vs_plain_sharpe']['diff'])} "
              f"[{_f(c['vs_plain_sharpe']['ci_lo'])}, {_f(c['vs_plain_sharpe']['ci_hi'])}], one-sided p {_f(c['vs_plain_sharpe']['p_one_sided'], 3)}",
              f"- MaxDD minus plain scaler: {_f(c['vs_plain_maxdd']['diff'], 1, True)} "
              f"[{_f(c['vs_plain_maxdd']['ci_lo'], 1, True)}, {_f(c['vs_plain_maxdd']['ci_hi'], 1, True)}], p(improves) {_f(c['vs_plain_maxdd']['p_lt_zero'], 3)}",
              f"- Sharpe minus buy-and-hold: {_f(c['vs_bh_sharpe']['diff'])} "
              f"[{_f(c['vs_bh_sharpe']['ci_lo'])}, {_f(c['vs_bh_sharpe']['ci_hi'])}], one-sided p {_f(c['vs_bh_sharpe']['p_one_sided'], 3)}"]
        sa = c.get("spanning_vs_bh", {})
        if sa:
            L.append(f"- Spanning alpha vs buy-and-hold: {_f(sa['alpha_annual'], 2, True)}/yr "
                     f"[{_f(sa['ci_lo'], 2, True)}, {_f(sa['ci_hi'], 2, True)}], one-sided p {_f(sa['p_one_sided'], 3)} ({sa['n_months']} months)")
    L += ["", "## Multiple testing (registered grid)", "",
          f"- Variants: {mt['n_variants']}; effective (clustered at ρ>0.95): {mt['n_effective']}; months: {mt['n_months']}",
          f"- Primary Sharpe {_f(mt['primary_sharpe_annual'])}; best variant `{mt['best_variant']}` at {_f(mt['best_sharpe_annual'])}",
          f"- Expected max Sharpe from noise: {_f(mt['expected_max_sharpe_annual_N'])} at N={mt['n_variants']}, "
          f"{_f(mt['expected_max_sharpe_annual_Neff'])} at N={mt['n_effective']}",
          f"- PSR (primary vs 0): {_f(mt['psr_primary'], 3)}; DSR at N: {_f(mt['dsr_primary_N'], 3)}; DSR at N_eff: {_f(mt['dsr_primary_Neff'], 3)}",
          f"- MinTRL to reject zero skill at 95%: {_f(mt['min_trl_years_primary'], 1)} years",
          "", "Total-return PSR/DSR above mostly measure index beta. The inference that matters is on the "
          "**active return over the plain scaler**:",
          f"- Primary active Sharpe {_f(mt['active']['primary_active_sharpe_annual'])}; best active variant "
          f"`{mt['active']['best_active_variant']}` at {_f(mt['active']['best_active_sharpe_annual'])}; "
          f"expected max active Sharpe from noise {_f(mt['active']['expected_max_active_sharpe_annual_N'])} at N={mt['n_variants']}",
          f"- Active PSR {_f(mt['active']['psr_active_primary'], 3)}; active DSR {_f(mt['active']['dsr_active_primary_N'], 3)}; "
          f"MinTRL for the active return {_f(mt['active']['min_trl_years_active_primary'], 1)} years",
          f"- CSCV: PBO {_f(mt['cscv']['pbo'], 3)} over {mt['cscv']['n_splits']} splits; degradation slope {_f(mt['cscv']['degradation_slope'], 2)}; "
          f"P(OOS<0) {_f(mt['cscv']['p_oos_below_zero'], 3)}", "",
          "Sharpe is reported, not used as the pass criterion: on this sample the best of 16 noise variants would show a Sharpe "
          "near the expected-max figure above. The pass criteria are the risk metrics at the top of this page."]
    (C.REPORTS / "backtest.md").write_text("\n".join(L) + "\n")


# ------------------------------------------------------------------ premium
def write_premium(pt: dict) -> None:
    L = ["# Nasdaq-100 variance premium test (gate for leg B)", "",
         "Carr-Wu log(RV/IV²) on non-overlapping monthly windows; negative = premium to the seller. "
         "Stationary block bootstrap, 2,000 draws.", ""]
    if pt.get("notes"):
        L += [f"- {n}" for n in pt["notes"]] + [""]
    if pt.get("rows"):
        L += ["| Series | Period | n | Mean | 95% CI | p(mean<0) | Share negative | Worst month | Best month |",
              "|---|---|---|---|---|---|---|---|---|"]
        for r in pt["rows"]:
            L.append(f"| {r['series']} | {r['period']} | {r['n']} | {_f(r['mean'], 3)} | [{_f(r['ci_lo'], 3)}, {_f(r['ci_hi'], 3)}] | "
                     f"{_f(r['p_mean_lt_zero'], 3)} | {_f(r['share_negative'], 2)} | {_f(r['worst'], 2)} | {_f(r['best'], 2)} |")
    L += ["", "## Registered criteria", ""]
    for k, v in pt.get("criteria", {}).items():
        L.append(f"- {k}: **{v}**")
    L += ["", f"## Verdict: **{'PASS' if pt.get('pass') else ('FAIL' if pt.get('pass') is False else 'UNDETERMINED')}**", ""]
    rob = pt.get("robustness") or {}
    if rob:
        L += ["## Robustness (reported, not criteria; 2010 onward)", ""]
        for key, label in (("ndx_overlapping_daily", "NDX, daily overlapping windows (block 21)"),
                           ("ndx_30_calendar_days", "NDX, 30-calendar-day windows (index definition)"),
                           ("ndx_excluding_feb_apr_2020", "NDX, excluding Feb to Apr 2020"),
                           ("spx_overlapping_daily", "SPX, daily overlapping windows (block 21)")):
            r = rob.get(key)
            if isinstance(r, dict):
                L.append(f"- {label}: mean {_f(r['mean'], 3)} [{_f(r['ci_lo'], 3)}, {_f(r['ci_hi'], 3)}], p(mean<0) {_f(r['p_lt_zero'], 3)}, n {r['n']}")
        vq = rob.get("volq_cross_check")
        if isinstance(vq, dict):
            L.append(f"- VOLQ cross-check {vq['first']} to {vq.get('last', '?')} ({vq['n']} months; feed frozen after Sep 2023, stale values removed): log premium on VOLQ {_f(vq['volq_mean'], 3)} "
                     f"[{_f(vq['volq_ci'][0], 3)}, {_f(vq['volq_ci'][1], 3)}] vs VXN {_f(vq['vxn_same_window_mean'], 3)} on the same windows; correlation {_f(vq['corr'])}")
        elif vq:
            L.append(f"- VOLQ cross-check: {vq}")
        if rob.get("ndx_by_iv_tercile"):
            L += ["", "| VXN tercile at start | Mean VXN | Mean log premium | n | Share negative |", "|---|---|---|---|---|"]
            for r in rob["ndx_by_iv_tercile"]:
                L.append(f"| {r['tercile']} | {_f(r['iv_mean'], 1)} | {_f(r['mean'], 3)} | {r['n']} | {_f(r['share_negative'], 2)} |")
        if rob.get("ndx_by_year"):
            spx_years = {r["year"]: r for r in rob.get("spx_by_year", [])}
            L += ["", "| Year | NDX mean | NDX share neg | SPX mean | SPX share neg |", "|---|---|---|---|---|"]
            for r in rob["ndx_by_year"]:
                sr = spx_years.get(r["year"], {})
                L.append(f"| {r['year']} | {_f(r['mean'], 3)} | {_f(r['share_negative'], 2)} | {_f(sr.get('mean'), 3)} | {_f(sr.get('share_negative'), 2)} |")
        if rob.get("error"):
            L.append(f"- robustness error: {rob['error']}")
        L.append("")
    if pt.get("switch"):
        L += ["## Switch test on Cboe option-writing indices (gate read at prior month end)", "",
              "| Index | Switched Sharpe | Unconditioned Sharpe | Switched MaxDD | Unconditioned MaxDD | ΔMaxDD [95% CI] | p(improves) | Share on |",
              "|---|---|---|---|---|---|---|---|"]
        for name, s in pt["switch"].items():
            L.append(f"| {name.upper()} | {_f(s['switched']['sharpe'])} | {_f(s['unconditioned']['sharpe'])} | "
                     f"{_f(s['switched']['max_dd'], 1, True)} | {_f(s['unconditioned']['max_dd'], 1, True)} | "
                     f"{_f(s['maxdd_diff_boot']['diff'], 1, True)} [{_f(s['maxdd_diff_boot']['ci_lo'], 1, True)}, {_f(s['maxdd_diff_boot']['ci_hi'], 1, True)}] | "
                     f"{_f(s['maxdd_diff_boot']['p_lt_zero'], 3)} | {_f(s['switched']['share_on'], 2)} |")
    (C.REPORTS / "premium.md").write_text("\n".join(L) + "\n")


# ------------------------------------------------------------------ charts and json
def charts(panel, f, weights, rets) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    prim = lega.variant_id(C.PRIMARY)
    start = f.index[-1] - pd.DateOffset(years=5)
    fig, ax = plt.subplots(3, 1, figsize=(11, 10), sharex=True, gridspec_kw=dict(height_ratios=[1.2, 1, 1]))
    ax[0].plot(panel["ndx"].loc[start:], color="#1f3b73", lw=1.2)
    ax[0].set_title("Nasdaq-100")
    ax[1].plot(100 * f["rv21"].loc[start:], lw=0.8, label="trailing 21d RV")
    ax[1].plot(100 * f["fc_ewma"].loc[start:], lw=1.2, label="EWMA forecast (primary)")
    ax[1].plot(100 * f["fc_har"].loc[start:], lw=0.8, label="HAR+VXN forecast")
    ax[1].plot(100 * f["sigma_lr"].loc[start:], lw=1.0, color="black", ls="--", label="long-run vol")
    if "vxn" in f:
        ax[1].plot(100 * f["vxn"].loc[start:], lw=0.6, color="grey", label="VXN")
    ax[1].set_title("Volatility (annualised, %)")
    ax[1].legend(fontsize=7, ncol=3, loc="upper left")
    ax[2].plot(weights[C.LIVE_RULE].loc[start:], lw=1.2, color="black", label="live rule (plain scaler)")
    ax[2].plot(weights[prim].loc[start:], lw=0.8, color="grey", label="registration-1 grid primary")
    ax[2].set_ylim(0, 1.05)
    ax[2].set_title("Leg A exposure")
    ax[2].legend(fontsize=7, loc="lower left")
    fig.tight_layout()
    fig.savefig(C.REPORTS / "lega.png", dpi=110)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(11, 5))
    for col, lw, color in ((C.LIVE_RULE, 1.4, "black"), (prim, 0.9, "grey"), ("bench-buy-hold", 0.9, "#1f3b73")):
        x = (1 + rets[col].dropna()).cumprod()
        ax.plot(x, lw=lw, color=color, label=col)
    ax.set_yscale("log")
    ax.set_title("Cumulative growth of 1 (log scale)")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(C.REPORTS / "equity.png", dpi=110)
    plt.close(fig)


def write_json(st: dict, table: pd.DataFrame, mt: dict, pt: dict, f: pd.DataFrame, weights: pd.DataFrame) -> None:
    prim = lega.variant_id(C.PRIMARY)
    hist = pd.DataFrame({"weight": weights[C.LIVE_RULE], "grid_primary": weights[prim],
                         "fc_ewma": f["fc_ewma"], "sigma_lr": f["sigma_lr"], "rv21": f["rv21"]})
    hist = hist.loc[hist.index[-1] - pd.DateOffset(years=5):]
    payload = dict(latest=st, backtest=json.loads(table.to_json(orient="records")), multiple_testing=mt,
                   premium={k: v for k, v in pt.items() if k != "switch"},
                   history=dict(dates=[d.date().isoformat() for d in hist.index],
                                series={c: [None if pd.isna(v) else round(float(v), 4) for v in hist[c]] for c in hist}))
    (C.REPORTS / "dashboard.json").write_text(json.dumps(payload, default=lambda o: None, indent=1))
