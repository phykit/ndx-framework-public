# Leg B backtest: sized short monthly SPY put (registered in PREREGISTRATION_LEGB.md; SPY proxy per the 28 Sep 2026 amendment)

Cycles 2019-02-22 to 2020-01-17: 11 total, 10 skipped by the quote gate or missing chain (90.9%). Cash-secured accounting; sold at the bid; 0.65 dollars per side; settled at intrinsic.

## Registered criteria (primary `B-har` vs `B-const`)


## Verdict: **UNDETERMINED**

| Variant | Cycles | Mean cycle | Ann return | Ann vol | Sharpe | MaxDD | Worst cycle | ES5 | Share negative |
|---|---|---|---|---|---|---|---|---|---|

Limitations: SPY chains with S&P volatility inputs test the sizing mechanism, not the Nasdaq premium; settlement at intrinsic assumes no early assignment; cycle-level resolution (no intra-month marks); the sample is short and the criteria are point estimates with bootstrap CIs.
