# NDX Three-Model Framework

This framework asks how robust the current Nasdaq-100 environment is. It answers from three angles, and each component has to earn its place against a defined, forward-looking measure of fragility.

| Model | Question | Status |
|---|---|---|
| 1. Equity risk premium | Are investors compensated for owning NDX relative to rates? | Backtested on an S&P 500 proxy; a live NDX forward-EY series accumulates daily |
| 2. LLM fundamental fair value | Did NDX move in line with the day's fundamental information? | Live-only (it cannot be backtested honestly); captured manually; inference after 60 sessions |
| 3. Market conditions | Are credit, rates, volatility and breadth becoming more or less supportive? | Backtested from 2009 |

**Outputs, refreshed each weekday at 22:30 UTC by GitHub Actions:**
- [`reports/latest.md`](reports/latest.md): today's readings.
- [`reports/backtest.md`](reports/backtest.md): whether each component predicts fragility out of sample.
- [`reports/components.png`](reports/components.png): the charts.
- [`reports/model2_prompt.md`](reports/model2_prompt.md): today's Model 2 prompt.

## Definitions

**Fragility** is always forward-looking and measured on NDX alone:
- **Primary:** the maximum drawdown over the next 21 trading days.
- **Secondary:** realised volatility over the next 21 days.
- **Event:** a drawdown greater than 10% within 63 days.

Every component is z-scored against a trailing three-year window. Only data available at that day's close is used, and this is tested in `tests/`. Each component is oriented so that **a higher z means more fragile**.

| Component | Source (free) | Note |
|---|---|---|
| −(earnings yield − 2y UST) | Shiller S&P 500 earnings (datahub), ^GSPC, FRED DGS2 | The 2y yield stands in for SOFR-implied expected rates, because free SOFR futures history does not exist |
| −(earnings yield − 10y TIPS) | as above, FRED DFII10 | Addresses the Fed-model mismatch between a real yield and a nominal one |
| Baa − 10y spread, level and 21d change | FRED BAA10Y | Full history; ICE high-yield OAS history on FRED is now truncated |
| 2y UST 63d change | FRED DGS2 | The expected sign is ambiguous, because rates fall in crises |
| VXN level | FRED VXNCLS | The Nasdaq-100 volatility index |
| VIX / VIX3M | FRED VIXCLS, VXVCLS | Term-structure inversion |
| −(QQEW/QQQ 63d log change) | Yahoo | Breadth proxy: equal-weight against cap-weight NDX. It avoids the survivorship bias that a constituent history would bring |

**Model 1, live:** each run pulls every Nasdaq-100 constituent's market cap and consensus forward EPS from Yahoo. It aggregates them to an index forward earnings yield (`data/model1_live.csv`) and archives the snapshot (`data/model1_snapshots/`).

**No composite is fitted.** The report shows an unweighted mean z per model, and flags when Models 1 and 3 point in opposite directions.

## Model 2 daily routine (about 5 minutes)

1. Open `reports/model2_prompt.md` (on GitHub or the mobile app) and copy the prompt.
2. Paste it into Claude, Gemini, Perplexity and Copilot.
3. Click the link in the prompt file, which opens a pre-filled "Model 2 session" issue form. Paste each JSON reply and tick any model that browsed.
4. Submit. An Action parses the issue into `data/model2_log.csv`, comments with what it recorded, and closes the issue. Resubmitting the same date replaces that date's entries.

**Why the web-search tick box matters:** Perplexity (always) and Gemini (often) browse the web, and can see how NDX actually moved. That contaminates the "fair value" estimate. The report therefore shows the divergence using all four models and using only the models that did not browse.

Keep this repository **private**. The issue form writes to the log, so on a public repo anyone could add entries.

## Running locally

```bash
pip install -r requirements.txt
pytest -q
python -m ndx run            # fetch, compute, report
python -m ndx run --offline  # use cached data in data/raw only
```

See `docs/METHODOLOGY.md` for the limitations, and `docs/DECISIONS.md` for the log of any change made after the out-of-sample results were first seen.
