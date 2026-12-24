# ndx-framework

> Public copy of a private research repository, with vendor data and personal passages removed from history. See [`docs/PROVENANCE.md`](docs/PROVENANCE.md) for what changed and the map from cited commit hashes to this copy.

## Status: closed on 23 December 2026

The owner ended the forward tests by choice on 23 December 2026, with the results to date already known. No registered rule required it. The daily job is switched off and nothing here is being updated.

- **Live rule (registration 2):** behind buy-and-hold when stopped. Over 61 sessions, 28 September to 22 December 2026, it returned **-11.00%** against **-10.07%**.
- **Kill rule:** not triggered. Maximum drawdown was 18.1% against the 20% cutoff. Realised volatility was in band and the CUSUM showed no alarm.
- **Fixed-depth cut (registration 3):** never started. Its first session was due on 4 January 2027, so it has no forward result.
- **What this shows:** very little either way. The registration judges the rule on risk over a long record, and 61 sessions are too few to call it a success or a failure.

The final record is [`reports/live.md`](reports/live.md), last updated in commit `c5dbab9`. The registrations are left exactly as they were committed. The rest of this page describes the project as it ran.

## The project

A pre-registered, free-data research pipeline for holding Nasdaq-100 exposure with less drawdown: a 21-day volatility forecaster, an unlevered exposure rule for Micro E-mini Nasdaq-100 futures (leg A), the inference stack needed to judge it honestly, and the variance-premium test that decides whether an option-selling leg (leg B) is ever built.

It began as a three-model "fragility" framework (equity risk premium spread; LLM news-implied fair value; market conditions composite). Two prior-art reviews, `docs/PRIOR_ART.md` and `docs/PROFITABLE_MODEL_BUILDING.md`, showed that the prediction ambitions were unsupported and the volatility forecast was the asset, so the project was restructured before its first real-data run. `docs/DECISIONS.md` records that.

**Binding documents:** [`docs/PREREGISTRATION.md`](docs/PREREGISTRATION.md) (leg A; registration 2 of 28 September 2026 makes the plain scaler the live rule after registration 1's primary failed) and [`docs/PREREGISTRATION_LEGB.md`](docs/PREREGISTRATION_LEGB.md) (leg B, sized short put premium, registered before any chain data was loaded). Changes are new registrations; `docs/DECISIONS.md` is the log.

## What ran daily until closure (GitHub Actions, 22:30 UTC on weekdays)

1. Fetch NDX, VXN, VIX, S&P 500, T-bill and the Cboe PUT/BXNT/BXN series into a cache kept in GitHub Actions (merged, never truncated). Vendor data is not committed to this repository; see [`docs/PROVENANCE.md`](docs/PROVENANCE.md).
2. Data gate: stale or spiked data stops the run without a position change.
3. Forecasts: trailing 21-day RV; EWMA blend (primary); log-HAR + VXN² (alternate); long-run vol.
4. Leg A weight for all 16 registered variants and the two benchmarks; contract rounding at the configured NAV; `state/target.json` and `reports/latest.md`.
5. Backtest of every variant with costs; risk-metric pass criteria against the plain scaler; block-bootstrap comparisons; PSR, DSR, MinTRL, CSCV; forecast-quality table; the trial log.
6. The Nasdaq-100 variance-premium test and the switch test on the Cboe option-writing indices.
7. Leg B backtest on QQQ end-of-day put chains (DoltHub, cached one entry date per cycle) against its registered criteria; `reports/legb.md`.
8. The forward record of the live rule from 28 September 2026: `reports/live.md`.
9. The forward record of the registration 3 shadow rule (fixed-depth cut), due to start on 4 January 2027: `reports/shadow.md`. It never started.

Outputs: `reports/latest.md`, `reports/backtest.md`, `reports/premium.md`, `reports/forecast_quality.md`, `reports/lega.png`, `reports/equity.png`, `reports/dashboard.json`, `docs/TRIAL_LOG.csv`.

**No broker was connected.** The pipeline wrote a target position, not an order. The paper-trading stage never started.

## Layout

```
ndx/config.py       every tunable, frozen by the registration
ndx/data.py         FRED, Stooq/Yahoo and Cboe loaders with a merged cache; the data gate
ndx/volforecast.py  realised vol, EWMA and HAR forecasters, long-run vol, forecast quality
ndx/lega.py         the exposure rule, the 16-variant grid, benchmarks, contract rounding, the leg B gate
ndx/backtest.py     accounting, metrics, bootstrap comparisons, multiple-testing report
ndx/stats.py        block bootstrap, PSR/MinTRL/DSR, effective trials, CSCV, CUSUM, drawdown cutoff
ndx/premium.py      Carr-Wu premium test and the switch test
ndx/legb.py         leg B: chain loader, cycle builder, put-write simulator with sizing variants, evaluation
ndx/shadow.py       registration 3: the fixed-depth shadow track, its benchmarks and review verdict
ndx/alerts.py       fails the daily job once when a kill rule, CUSUM alarm or band breach first appears
ndx/monitor.py      live monitoring (CUSUM, drawdown cutoff, process bands)
ndx/report.py       markdown, JSON and charts
state/override.json multiplier / reduce-only / no-trade, read before sizing
```

`ndx/stats.py` and `ndx/monitor.py` know nothing about the Nasdaq-100 and are meant to be reused.

## Running locally

```bash
pip install -r requirements.txt
pytest -q                          # 45 tests on synthetic data, ~2 minutes
python -m ndx run --nav 150000     # fetch, forecast, backtest, premium test, reports
python -m ndx run --offline        # cached data only
python -m ndx premium              # the premium test alone
```

## Honest expectations

Leg A is expected to leave Sharpe roughly where buy-and-hold has it and to lower drawdown, expected shortfall and volatility-of-volatility. At a live Sharpe of 0.4 to 0.5 the minimum track record to reject zero skill is 13 to 19 years, so the strategy is judged on process metrics that transfer from backtest to live (volatility, drawdown, turnover, cost), not on P&L. Leg B is built only if the Nasdaq-100 variance premium is shown to exist on free data and a gated version beats unconditioned selling on drawdown after costs.
