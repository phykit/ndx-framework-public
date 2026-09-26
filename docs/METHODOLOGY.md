# Methodology and known limitations

## Test design
- **Target.** The primary target is the forward 21-day maximum drawdown of NDX (FRED NASDAQ100). The secondary target is forward 21-day realised volatility. The event target is a drawdown greater than 10% within 63 days.
- **Split.** In-sample runs from 2009 to 2017; out-of-sample runs from 2018 onwards. Signs, windows and thresholds are fixed in `ndx/config.py` before the OOS results are read.
- **Statistics.**
  - The Spearman IC is computed on daily observations. Its t-statistic uses the effective sample size N/21, because the targets overlap.
  - The incremental test uses OLS with Newey-West errors (lag 21) of the target on trailing realised volatility plus the component.
  - AUC is reported for the event target as a description only. With roughly a dozen independent drawdown episodes it carries little statistical power.
- **Verdict hierarchy.** Components are graded as follows:
  - **Supported (adds information):** the OOS sign matches the pre-registered sign, the t-statistic is 2 or more, and the incremental t-statistic is 2 or more.
  - **Supported but subsumed:** the sign matches and the t-statistic is significant, but the component adds nothing once trailing realised volatility is controlled for.
  - **Right sign, not significant.**
  - **Contradicted:** the sign is wrong and significant.

## Known limitations
1. **Model 1 backtest is a proxy.** The backtest uses S&P 500 trailing earnings (Shiller, monthly, lagged 4 months) against the daily S&P 500 price, not NDX forward EPS. Free point-in-time NDX forward EPS does not exist. The live series fixes this going forward only.
2. **Model 1 horizon mismatch.** Valuation is known to have weak power at a one-month horizon. A null result at 21 days does not refute it at one to three years, which is outside this framework's target.
3. **Expected short rate.** The framework calls for SOFR futures, but free SOFR futures history is not available. The 2y Treasury yield is used instead, which embeds a term premium.
4. **Live forward EPS.** Yahoo's `forwardEps` is next-fiscal-year consensus, not a blended 12-month figure. Fiscal years differ across constituents. Coverage is reported with each row.
5. **Breadth.** QQEW/QQQ measures equal-weight against cap-weight performance, not the percentage of stocks above a moving average. The benefit is that it is free of survivorship bias. The drawback is that it is a relative-performance measure, not a participation count.
6. **Credit.** Baa − 10y is investment-grade and slow-moving. ICE high-yield OAS is fetched and stored but not used as a component, because FRED's history of it is now truncated.
7. **Model 2.**
   - The four LLMs share training data, so their average is less diversified than four independent analysts would be.
   - Browsing models can see the actual market move.
   - Most daily index variance is not explained by identifiable news, so large divergence is expected on flow-driven days.
   - There is no inference before 60 sessions, and even then the evaluation is exploratory.
8. **Data vendor risk.** yfinance is unofficial and can break. FRED rate-limits occasionally. Every loader falls back to the committed cache, and the report's as-of date shows staleness.
