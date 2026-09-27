# Decisions log

Record every change to rules, parameters, grids, samples, cost models, metrics or thresholds, with the date, the reason, and whether out-of-sample results had been seen. A change made after out-of-sample results have been seen turns the affected test into an in-sample test.

| Date | Change | Reason | OOS already seen? |
|---|---|---|---|
| 2026-09-26 | Initial three-model specification frozen (ERP spread; LLM fair-value panel; market conditions composite; forward 21-day max drawdown target). | Build. | No |
| 2026-09-27 | Three-model framework retired before any real-data run. Replaced by: a volatility forecaster (EWMA blend primary, log-HAR + VXN² alternate); leg A, an unlevered exposure rule min(1, σ_LR / forecast) with a 16-variant registered grid; a plain 1/σ scaler and buy-and-hold as benchmarks; risk-metric pass criteria; a full inference stack (block bootstrap, PSR, DSR, MinTRL, CSCV, CUSUM, drawdown cutoff); and the Carr-Wu Nasdaq-100 variance-premium test as the gate for any option leg. Model 1 (Fed-model spreads), Model 2 (LLM numeric fair value) and the drawdown-composite target were dropped. Model 2's live-logging workflow and issue form were removed. | Two prior-art reviews (`PRIOR_ART.md`, `PROFITABLE_MODEL_BUILDING.md`): the Fed model is contradicted; a numeric LLM fair-value panel has no prior art and a contaminated backfill; at a 21-day horizon only volatility is reliably predictable and forward max drawdown is largely a transform of it; the realistic value of the model is sizing, judged on drawdown, ES and vol-of-vol against a properly specified baseline. | No. The previous specification had run only on synthetic data. |
| 2026-09-27 | `docs/PREREGISTRATION.md` committed. | Registration before the first real-data run. | No |
