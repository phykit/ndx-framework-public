"""Markdown, JSON and chart outputs."""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from . import config as C
from . import model2


def _f(x, nd=2, pct=False):
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return "n/a"
    return f"{x:.{nd}f}{'%' if pct else ''}"


def _pctile(s: pd.Series, window: int = 252) -> float:
    s = s.dropna()
    if len(s) < 20:
        return np.nan
    tail = s.iloc[-window:]
    return float((tail <= tail.iloc[-1]).mean() * 100)


RAW_FOR = {
    "m1_ey_minus_2y": ("ey_minus_2y", "pp"), "m1_ey_minus_real10": ("ey_minus_real10", "pp"),
    "m3_credit_level": ("baa10y", "pp"), "m3_credit_change": ("baa10y_chg", "pp"),
    "m3_rates_change": ("dgs2_chg", "pp"), "m3_vol_level": ("vxn", ""),
    "m3_vol_term": ("vix_term", "x"), "m3_breadth": ("breadth_chg", "log"),
}


def state_label(z: float) -> str:
    if np.isnan(z):
        return "n/a"
    if z >= 1:
        return "Fragile"
    if z >= 0.5:
        return "Elevated"
    if z <= -1:
        return "Robust"
    if z <= -0.5:
        return "Supportive"
    return "Neutral"


def latest(panel, raw, z, live1, div) -> dict:
    asof = z.dropna(subset=["m3_vol_level"]).index[-1]
    comps = []
    for c, meta in C.COMPONENTS.items():
        rc, unit = RAW_FOR[c]
        zv = float(z.loc[asof, c]) if not np.isnan(z.loc[asof, c]) else np.nan
        comps.append(dict(component=c, model=meta["model"], label=meta["label"],
                          raw=float(raw.loc[asof, rc]) if pd.notna(raw.loc[asof, rc]) else None,
                          unit=unit, z=None if np.isnan(zv) else zv,
                          z_1m_ago=float(z[c].shift(21).loc[asof]) if pd.notna(z[c].shift(21).loc[asof]) else None,
                          pctile_1y=_pctile(z[c].loc[:asof]), state=state_label(zv),
                          note=meta.get("note", "")))
    m1, m3 = float(z.loc[asof, "model1_mean"]), float(z.loc[asof, "model3_mean"])
    disagree = (not np.isnan(m1) and not np.isnan(m3) and abs(m1 - m3) >= 1 and np.sign(m1) != np.sign(m3))
    last_div = None
    if not div.empty:
        d = div.dropna(subset=["actual_pct"])
        if len(d):
            r = d.iloc[-1]
            last_div = {k: (None if pd.isna(v) else float(v)) for k, v in r.items()}
            last_div["session_date"] = d.index[-1].date().isoformat()
    return dict(asof=asof.date().isoformat(), ndx=float(panel.loc[asof, "ndx"]),
                trailing_rv=float(z.loc[asof, "trailing_rv"]), components=comps,
                model1_mean=m1, model3_mean=m3, models_disagree=bool(disagree),
                model1_live=live1, model2_status=model2.status(div), model2_last=last_div)


def write_latest(st: dict) -> None:
    L = [f"# NDX Three-Model Framework: {st['asof']}", "",
         f"NDX {st['ndx']:,.0f}; trailing 21d realised vol {st['trailing_rv']*100:.1f}%.", "",
         "Orientation: every z-score is built so that **higher = more fragile**. "
         "States: z ≥ 1 Fragile, ≥ 0.5 Elevated, ≤ -0.5 Supportive, ≤ -1 Robust.", "",
         "| Model | Component | Raw | z | z 1m ago | 1y pctile | State |",
         "|---|---|---|---|---|---|---|"]
    for c in st["components"]:
        L.append(f"| {c['model']} | {c['label']} | {_f(c['raw'], 3)} {c['unit']} | {_f(c['z'])} | "
                 f"{_f(c['z_1m_ago'])} | {_f(c['pctile_1y'], 0)} | {c['state']} |")
    L += ["", f"**Model 1 mean z:** {_f(st['model1_mean'])} ({state_label(st['model1_mean'])})  ",
          f"**Model 3 mean z:** {_f(st['model3_mean'])} ({state_label(st['model3_mean'])})  ",
          f"**Models disagree:** {'YES: treat any single reading with caution' if st['models_disagree'] else 'no'}", ""]
    lv = st.get("model1_live")
    L += ["## Model 1, live NDX forward earnings yield", ""]
    if lv:
        L.append(f"Forward EY {_f(lv.get('ey_fwd'))}% (coverage {_f(100*lv.get('coverage_ey_fwd', np.nan), 0)}% of cap); "
                 f"minus 2y UST {_f(lv.get('spread_2y'))} pp; minus 10y TIPS {_f(lv.get('spread_real10'))} pp. "
                 "This series is accumulating; the backtest uses the S&P 500 trailing-EY proxy.")
    else:
        L.append("Not captured this run.")
    L += ["", "## Model 2, LLM fair-value divergence", "", st["model2_status"]]
    if st.get("model2_last"):
        d = st["model2_last"]
        L.append(f"Last session {d['session_date']}: actual {_f(d['actual_pct'])}%, consensus "
                 f"{_f(d['consensus_all'])}% ({int(d['n_llms'] or 0)} LLMs, {int(d['n_browsed'] or 0)} browsed), "
                 f"divergence {_f(d['divergence'])} pp; clean-only divergence {_f(d['divergence_clean'])} pp.")
    L += ["", "See [backtest.md](backtest.md) for whether each component has earned its place."]
    (C.REPORTS / "latest.md").write_text("\n".join(L) + "\n")


def write_backtest(ev: pd.DataFrame, tg: pd.DataFrame) -> None:
    oos = tg.loc[C.OOS_START:].dropna(subset=["fwd_maxdd_21"])
    L = ["# Backtest: does each component predict NDX fragility?", "",
         f"Primary target: forward {C.TARGET_HORIZON}-day maximum drawdown of NDX. Secondary: forward "
         f"{C.TARGET_HORIZON}-day realised volatility; event: >{C.EVENT_DRAWDOWN:.0%} drawdown within "
         f"{C.EVENT_HORIZON} days.", "",
         f"In-sample {C.START[:4]}-{C.IS_END[:4]}; out-of-sample {C.OOS_START[:4]}-"
         f"{oos.index[-1].date() if len(oos) else 'n/a'}. Expected signs are pre-registered in `ndx/config.py`.", "",
         "IC = Spearman rank correlation with the target; t uses effective N = N / 21 for overlap. "
         "Inc. t = Newey-West t-stat of the component after controlling for trailing 21d realised vol. "
         "AUC = ability to rank >10% drawdown episodes (0.5 = none).", "",
         "## Out-of-sample (the test that counts)", ""]
    for per in ("OOS", "IS"):
        if per == "IS":
            L += ["", "## In-sample", ""]
        L += ["| Component | IC maxDD | t | Inc. t | IC fwd RV | Inc. t RV | AUC event | Verdict |",
              "|---|---|---|---|---|---|---|---|"]
        for _, r in ev[ev.period == per].iterrows():
            L.append(f"| {r['label']} | {_f(r['ic_fwd_maxdd_21'])} | {_f(r['t_fwd_maxdd_21'], 1)} | "
                     f"{_f(r['inc_t_fwd_maxdd_21'], 1)} | {_f(r['ic_fwd_rv_21'])} | {_f(r['inc_t_fwd_rv_21'], 1)} | "
                     f"{_f(r['auc_event_dd_63'])} | {r['verdict']} |")
    L += ["", "## Out-of-sample: mean forward 21d max drawdown by component quintile", "",
          "| Component | Q1 (least fragile) | Q2 | Q3 | Q4 | Q5 (most fragile) |", "|---|---|---|---|---|---|"]
    for _, r in ev[ev.period == "OOS"].iterrows():
        L.append(f"| {r['label']} | " + " | ".join(_f(100 * q, 1, True) for q in r["q_maxdd"]) + " |")
    L += ["", "## Reading this table", "",
          "- A component earns its place only if the OOS sign matches the pre-registered sign, it is "
          "significant, and it survives the realised-vol control. VXN will almost certainly predict forward "
          "realised vol; the question is whether it adds anything beyond trailing realised vol.",
          "- Model 1 in this backtest is an S&P 500 trailing earnings-yield proxy, not NDX forward EY. "
          "Valuation typically has little power at a 21-day horizon; a null here is not evidence against it "
          "at 1-3 year horizons, which this framework does not test.",
          "- Do not change signs, windows or thresholds in response to this table without logging it in "
          "`docs/DECISIONS.md`; doing so turns the OOS period into in-sample."]
    (C.REPORTS / "backtest.md").write_text("\n".join(L) + "\n")


def charts(panel, z) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    tail = z.loc[z.index[-1] - pd.DateOffset(years=3):]
    fig, axes = plt.subplots(3, 1, figsize=(11, 10), sharex=True,
                             gridspec_kw=dict(height_ratios=[1.2, 1, 1]))
    axes[0].plot(panel.loc[tail.index, "ndx"], color="#1f3b73", lw=1.2)
    axes[0].set_title("Nasdaq-100")
    for ax, cols, title in ((axes[1], [c for c in C.COMPONENTS if c.startswith("m1_")] + ["model1_mean"], "Model 1: valuation (z, higher = more fragile)"),
                            (axes[2], [c for c in C.COMPONENTS if c.startswith("m3_")] + ["model3_mean"], "Model 3: conditions (z, higher = more fragile)")):
        for c in cols:
            ax.plot(tail[c], lw=2.2 if c.endswith("mean") else 0.9,
                    color="black" if c.endswith("mean") else None,
                    label=C.COMPONENTS.get(c, {}).get("label", c))
        ax.axhline(0, color="grey", lw=0.6)
        ax.axhspan(1, 4, color="#d9534f", alpha=0.06)
        ax.set_ylim(-3.5, 3.5)
        ax.set_title(title)
        ax.legend(fontsize=7, ncol=3, loc="upper left")
    fig.tight_layout()
    fig.savefig(C.REPORTS / "components.png", dpi=110)
    plt.close(fig)


def write_json(st: dict, ev: pd.DataFrame, z: pd.DataFrame) -> None:
    hist = z.loc[z.index[-1] - pd.DateOffset(years=5):, list(C.COMPONENTS) + ["model1_mean", "model3_mean"]]
    ev2 = ev.copy()
    ev2["q_maxdd"] = ev2["q_maxdd"].apply(lambda q: [None if pd.isna(x) else float(x) for x in q])
    payload = dict(latest=st, backtest=json.loads(ev2.to_json(orient="records")),
                   history=dict(dates=[d.date().isoformat() for d in hist.index],
                                series={c: [None if pd.isna(v) else round(float(v), 3) for v in hist[c]] for c in hist}))
    (C.REPORTS / "dashboard.json").write_text(json.dumps(payload, default=lambda o: None, indent=1))
