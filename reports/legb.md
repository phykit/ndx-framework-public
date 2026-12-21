# Leg B backtest: sized short monthly SPY put (registered in PREREGISTRATION_LEGB.md; SPY proxy per the 28 Sep 2026 amendment)

Cycles None to None: 60 scheduled; 0 with no chain data in the database (excluded from the sample); 60 with data, of which 0 skipped by the quote gate, strike tolerance or expiry window (0.0%; 0.0% if data gaps are counted). Skip reasons: {'': 60}. Cash-secured accounting; sold at the bid; 0.65 dollars per side; settled at intrinsic.

## Registered criteria (primary `B-har` vs `B-const`)

- precondition_const_mean_positive: **True**
- maxdd_lower: **True**
- worst_cycle_less_severe: **True**
- return_within_1pp: **False**
- skip_share_below_20pct: **True**

## Verdict: **FAIL**

| Variant | Cycles | Mean cycle | Ann return | Ann vol | Sharpe | MaxDD | Worst cycle | ES5 | Share negative |
|---|---|---|---|---|---|---|---|---|---|
| B-const | 60 | 1.09% | 13.4% | 9.0% | 1.16 | 21.1% | -12.8% | 8.5% | 0.13 |
| **B-har** | 60 | 0.99% | 12.2% | 7.3% | 1.26 | 17.3% | -10.2% | 6.9% | 0.13 |
| B-vxn | 60 | 0.94% | 11.6% | 6.1% | 1.42 | 13.7% | -8.1% | 5.4% | 0.13 |
| B-rv | 60 | 0.93% | 11.4% | 7.6% | 1.13 | 18.8% | -10.7% | 7.3% | 0.13 |
| B-switch | 60 | 0.55% | 6.7% | 2.7% | 1.49 | 2.7% | -2.5% | 1.3% | 0.07 |

## Primary minus unconditioned (block bootstrap, mean block 3 cycles)

- MaxDD: -3.8% [-6.4%, 0.0%], p(improves) 0.109
- Mean cycle return: -0.10% [-0.29%, 0.08%]
- Worst cycle: 2.6% [0.0%, 2.6%], p(less severe) 0.130

Multiple testing: 5 variants on 60 cycles; expected max Sharpe from noise 0.19; primary PSR 0.996, DSR 0.989.

## Worst three cycles (unconditioned)

| Entry | Expiry | Spot | Strike | Settle | Premium yield | B-const | B-har | size B-har |
|---|---|---|---|---|---|---|---|---|
| 2019-09-23 | 2019-10-18 | 351.6 | 335 | 284.0 | 2.20% | -12.8% | -10.2% | 0.80 |
| 2019-11-18 | 2019-12-20 | 285.3 | 273 | 244.6 | 2.01% | -8.1% | -6.6% | 0.82 |
| 2019-08-19 | 2019-09-20 | 395.9 | 377 | 350.6 | 2.22% | -4.5% | -3.7% | 0.82 |

Limitations: SPY chains with S&P volatility inputs test the sizing mechanism, not the Nasdaq premium; settlement at intrinsic assumes no early assignment; cycle-level resolution (no intra-month marks); the sample is short and the criteria are point estimates with bootstrap CIs.
