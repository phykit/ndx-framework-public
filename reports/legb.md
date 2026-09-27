# Leg B backtest: sized short monthly SPY put (registered in PREREGISTRATION_LEGB.md; SPY proxy per the 28 Sep 2026 amendment)

Cycles 2019-02-22 to 2026-08-14: 90 scheduled; 10 with no chain data in the database (excluded from the sample); 80 with data, of which 12 skipped by the quote gate, strike tolerance or expiry window (15.0%; 24.4% if data gaps are counted). Skip reasons: {'': 68, 'no_strike_within_delta_tol': 12, 'no_chain_data': 10}. Cash-secured accounting; sold at the bid; 0.65 dollars per side; settled at intrinsic.

## Registered criteria (primary `B-har` vs `B-const`)

- precondition_const_mean_positive: **True**
- maxdd_lower: **True**
- worst_cycle_less_severe: **True**
- return_within_1pp: **True**
- skip_share_below_20pct: **True**

## Verdict: **PASS**

| Variant | Cycles | Mean cycle | Ann return | Ann vol | Sharpe | MaxDD | Worst cycle | ES5 | Share negative |
|---|---|---|---|---|---|---|---|---|---|
| B-const | 68 | 0.64% | 7.0% | 12.3% | 0.41 | 26.7% | -26.7% | 11.5% | 0.10 |
| **B-har** | 68 | 0.57% | 6.2% | 11.9% | 0.36 | 26.1% | -26.1% | 11.3% | 0.10 |
| B-vxn | 68 | 0.58% | 6.7% | 9.3% | 0.47 | 19.9% | -19.9% | 9.0% | 0.10 |
| B-rv | 68 | 0.51% | 5.4% | 12.1% | 0.30 | 26.7% | -26.7% | 11.5% | 0.10 |
| B-switch | 68 | 0.44% | 5.4% | 1.5% | 2.17 | 0.1% | -0.1% | 0.0% | 0.01 |

## Primary minus unconditioned (block bootstrap, mean block 3 cycles)

- MaxDD: -0.6% [-0.8%, 2.2%], p(improves) 0.447
- Mean cycle return: -0.07% [-0.16%, -0.01%]
- Worst cycle: 0.6% [0.0%, 0.6%], p(less severe) 0.368

Multiple testing: 5 variants on 68 cycles; expected max Sharpe from noise 0.96; primary PSR 0.799, DSR 0.079.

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
