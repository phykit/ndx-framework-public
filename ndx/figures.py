"""Article figures 3 and 4 (python -m ndx.figures). Reads committed data only.

Figure 3: Carr-Wu log(RV/IV^2) by year and by implied-vol tercile, NDX (VXN) vs SPX (VIX).
Figure 4: leg B cycle returns (unconditioned vs HAR-sized), March 2020 cycle marked, HAR size overlaid.
"""
from __future__ import annotations

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from . import config as C, data, premium

NDX_C, SPX_C, GREY = "#1F3864", "#C55A11", "#7F7F7F"


def figure3(panel: pd.DataFrame) -> pd.DataFrame:
    p = panel.loc[C.PREMIUM["start"]:]
    lr_n = premium.log_ratio(panel["ndx"], panel["vxn"]).loc[C.PREMIUM["start"]:]
    lr_s = premium.log_ratio(panel["spx"], panel["vix"]).loc[C.PREMIUM["start"]:]
    yr = pd.DataFrame({"NDX": premium.by_year(lr_n)["mean"], "SPX": premium.by_year(lr_s)["mean"]})
    tn = premium.by_iv_tercile(lr_n, p["vxn"])["mean"]
    ts = premium.by_iv_tercile(lr_s, p["vix"])["mean"]
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4.2), gridspec_kw={"width_ratios": [3, 1.2]})
    x = range(len(yr))
    a.bar([i - 0.2 for i in x], yr["NDX"], 0.4, color=NDX_C, label="Nasdaq-100 (VXN)")
    a.bar([i + 0.2 for i in x], yr["SPX"], 0.4, color=SPX_C, label="S&P 500 (VIX)")
    a.axhline(0, color="black", lw=0.8)
    a.set_xticks(list(x)); a.set_xticklabels([str(y) for y in yr.index], rotation=45, fontsize=8)
    a.set_ylabel("mean log(RV / IV²), monthly windows"); a.set_title("By year (negative = premium to the seller)", fontsize=10)
    a.legend(frameon=False, fontsize=8)
    xi = range(3)
    b.bar([i - 0.2 for i in xi], tn.values, 0.4, color=NDX_C)
    b.bar([i + 0.2 for i in xi], ts.values, 0.4, color=SPX_C)
    b.axhline(0, color="black", lw=0.8)
    b.set_xticks(list(xi)); b.set_xticklabels(["low", "mid", "high"], fontsize=8)
    b.set_title("By implied-vol tercile at window start", fontsize=10)
    for ax in (a, b):
        ax.spines[["top", "right"]].set_visible(False)
    fig.suptitle("Figure 3. Nasdaq-100 and S&P 500 variance premium, " + f"{yr.index.min()} to {yr.index.max()}", fontsize=11)
    fig.tight_layout()
    fig.savefig(C.REPORTS / "fig3_premium.png", dpi=150)
    plt.close(fig)
    return yr


def figure4() -> pd.DataFrame:
    s = pd.read_csv(C.DATA_OUT / "legb_cycles.csv", parse_dates=["entry", "expiry"])
    s = s.dropna(subset=["B-const"]).sort_values("entry")
    fig, a = plt.subplots(figsize=(11, 4.2))
    a.bar(s["entry"], s["B-const"] * 100, width=12, color=GREY, label="Unconditioned (B-const)")
    a.bar(s["entry"] + pd.Timedelta(days=12), s["B-har"] * 100, width=12, color=NDX_C, label="HAR-sized (B-har, registered primary)")
    a.axhline(0, color="black", lw=0.8)
    a.set_ylabel("net cycle return, % of cash secured")
    m = s.loc[s["B-const"].idxmin()]
    a.annotate(f"{m['entry']:%d %b %Y} entry: {m['B-const']*100:.1f}%\nHAR size {m['size_B-har']:.2f}",
               xy=(m["entry"], m["B-const"] * 100), xytext=(m["entry"] + pd.Timedelta(days=200), m["B-const"] * 100 + 3),
               fontsize=8, arrowprops=dict(arrowstyle="->", lw=0.8))
    a2 = a.twinx()
    a2.plot(s["entry"], s["size_B-har"], color=SPX_C, lw=1, label="HAR size (right axis)")
    a2.set_ylim(0, 1.6); a2.set_ylabel("size")
    h1, l1 = a.get_legend_handles_labels(); h2, l2 = a2.get_legend_handles_labels()
    a.legend(h1 + h2, l1 + l2, frameon=False, fontsize=8, loc="lower right")
    for ax in (a, a2):
        ax.spines[["top"]].set_visible(False)
    fig.suptitle(f"Figure 4. Leg B: monthly 30-delta SPY puts, {s['entry'].min():%b %Y} to {s['expiry'].max():%b %Y} ({len(s)} traded cycles)", fontsize=11)
    fig.tight_layout()
    fig.savefig(C.REPORTS / "fig4_legb.png", dpi=150)
    plt.close(fig)
    return s


if __name__ == "__main__":
    panel = data.load_panel(offline=True)
    print(figure3(panel).round(3).to_string())
    print(len(figure4()), "cycles")
