# Methodology and known limitations

The binding document is `PREREGISTRATION.md`. This note explains the choices and lists what the design cannot do.

## Why volatility, not drawdown or direction

At a 21-day horizon realised volatility is forecastable out of sample (HAR plus implied variance, R² about 0.5 to 0.57 on the S&P 500) whereas direction is not (the best market-timing models reach a monthly out-of-sample R² of 1 to 2 per cent). Forward maximum drawdown over 21 days is close to 1.25 × σ × √T for a driftless path, so a drawdown target is mostly a volatility target with extra noise. The forecaster is the asset; leg A is its cheapest expression.

## Why an unlevered rule

With no leverage above 1, every published volatility-targeting rule collapses to "cut exposure in the high state, hold full exposure otherwise", and the published alpha of the levered versions (earned by levering into calm months) is not available. The realistic claim, and the registered one, is lower drawdown, expected shortfall and volatility-of-volatility at unchanged Sharpe. Real-time evidence (Cederburg et al. 2020; DeMiguel, Martin-Utrera and Uppal 2024) gives roughly even odds that the Sharpe is slightly lower than buy-and-hold; that is why Sharpe is not a pass criterion.

## Why the plain scaler is the benchmark

Testing against buy-and-hold or against trailing realised volatility overstates a forecaster's incremental value. The honest comparison is a rule with the same cap and the same target that uses no forecast at all.

## Why the grid is closed

Sixteen registered variants with one primary, all reported. On 15 years of monthly data the expected best-of-16 Sharpe from noise is about 0.36 annualised; any Sharpe-based pass criterion would select noise. The trial log makes the deflated Sharpe a reproducible number.

## Inference

- Overlapping daily targets: descriptive R² only; inference uses a stationary block bootstrap (mean block 21 days) and monthly aggregation.
- Multiple testing: PSR, DSR at N and at the clustered effective N, MinTRL, and CSCV probability of backtest overfitting (S = 16).
- Comparisons: paired block bootstrap of Sharpe and maximum-drawdown differences; spanning alpha with a bootstrap one-sided p-value.

## Limitations

1. **Price index, no dividends.** Applied equally to all variants. A futures implementation earns price return plus the dividend-financing differential; the difference is small at 1x and identical across variants.
2. **Close-to-close execution.** Weights decided at the cash close are assumed executed at that close. MNQ trades until 17:00 ET, so this is feasible, and live slippage is monitored.
3. **Contract granularity.** At £50,000 the rule is binary; at £150,000 it moves in steps of about 30 per cent; a no-trade band finer than one contract exists only near £500,000. The rounding error is reported, not hidden.
4. **Fast crashes.** Any rule that reads last month's volatility misses a five-week crash such as February to March 2020 in large part. The registered prior is a near-index loss in a gap and a 30 to 40 per cent drawdown in a slow bear.
5. **HAR forecaster.** Expanding-window refits are causal but the specification (lags, weights, regressors) was chosen from the literature, not searched; it is the alternate, not the primary.
6. **Premium test.** The Carr-Wu log ratio measures the variance premium across all strikes, not the P&L of a 30-delta put; it is a gate, not a strategy test. VXN begins in 2001 and the test starts in 2010.
7. **No broker connection.** The pipeline writes a target, not an order. Reconcile-and-lock, order idempotency and flat-if-unsure are implemented at the paper stage with the broker API.
8. **Data vendors.** yfinance is rate-limited from cloud addresses; Stooq is primary for OHLC and Yahoo the fallback; FRED supplies closes and rates. Every loader falls back to the committed cache, and the report's as-of date shows staleness.
9. **Tax and regulation.** MNQ is a Section 1256 contract for a US person and a section 143 financial future for UK CGT; the year-end marks differ (31 December and 5 April). These are flags for professional advice, not conclusions.
