# Leg B backtest: sized short monthly SPY put (registered in PREREGISTRATION_LEGB.md; SPY proxy per the 28 Sep 2026 amendment)

Cycles 2019-02-22 to 2026-11-13: 93 scheduled; 10 with no chain data in the database (excluded from the sample); 83 with data, of which 12 skipped by the quote gate, strike tolerance or expiry window (14.5%; 23.7% if data gaps are counted). Skip reasons: {'': 71, 'no_strike_within_delta_tol': 12, 'no_chain_data': 10}. Cash-secured accounting; sold at the bid; 0.65 dollars per side; settled at intrinsic.

## Registered criteria (primary `B-har` vs `B-const`)

- precondition_const_mean_positive: **True**
- maxdd_lower: **True**
- worst_cycle_less_severe: **True**
- return_within_1pp: **True**
- skip_share_below_20pct: **True**

## Verdict: **PASS**

| Variant | Cycles | Mean cycle | Ann return | Ann vol | Sharpe | MaxDD | Worst cycle | ES5 | Share negative |
|---|---|---|---|---|---|---|---|---|---|
| B-const | 71 | 0.65% | 7.2% | 12.0% | 0.43 | 26.7% | -26.7% | 8.8% | 0.10 |
| **B-har** | 71 | 0.59% | 6.4% | 11.7% | 0.38 | 26.1% | -26.1% | 8.7% | 0.10 |
| B-vxn | 71 | 0.60% | 6.9% | 9.1% | 0.50 | 19.9% | -19.9% | 6.9% | 0.10 |
| B-rv | 71 | 0.54% | 5.7% | 11.9% | 0.32 | 26.7% | -26.7% | 8.8% | 0.10 |
| B-switch | 71 | 0.45% | 5.6% | 1.5% | 2.25 | 0.1% | -0.1% | 0.0% | 0.01 |

## Primary minus unconditioned (block bootstrap, mean block 3 cycles)

- MaxDD: -0.6% [-0.8%, 2.1%], p(improves) 0.428
- Mean cycle return: -0.07% [-0.16%, -0.01%]
- Worst cycle: 0.6% [0.0%, 0.6%], p(less severe) 0.350

Multiple testing: 5 variants on 71 cycles; expected max Sharpe from noise 0.99; primary PSR 0.819, DSR 0.072.

## February to April 2020 cycles

| Entry | Expiry | Spot | Strike | Settle | Premium yield | B-const | B-har | size B-har |
|---|---|---|---|---|---|---|---|---|
| 2020-01-22 | 2020-02-19 | 331.3 | 325 | 338.3 | 0.64% | 0.8% | 0.8% | 1.00 |
| 2020-02-24 | 2020-03-23 | 322.4 | 310 | 222.9 | 1.35% | -26.7% | -26.1% | 0.98 |
| 2020-03-23 | 2020-04-20 | 222.9 | 207 | 281.6 | 3.86% | 3.9% | 1.6% | 0.41 |

## Worst three cycles (unconditioned)

| Entry | Expiry | Spot | Strike | Settle | Premium yield | B-const | B-har | size B-har |
|---|---|---|---|---|---|---|---|---|
| 2020-02-24 | 2020-03-23 | 322.4 | 310 | 222.9 | 1.35% | -26.7% | -26.1% | 0.98 |
| 2022-04-18 | 2022-05-16 | 438.0 | 430 | 400.1 | 1.43% | -5.5% | -5.5% | 1.00 |
| 2025-02-24 | 2025-03-21 | 597.2 | 585 | 564.0 | 0.95% | -2.3% | -2.3% | 1.00 |

Limitations: SPY chains with S&P volatility inputs test the sizing mechanism, not the Nasdaq premium; settlement at intrinsic assumes no early assignment; cycle-level resolution (no intra-month marks); the sample is short and the criteria are point estimates with bootstrap CIs.
