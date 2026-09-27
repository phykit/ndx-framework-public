# Leg B backtest: sized short monthly SPY put (registered in PREREGISTRATION_LEGB.md; SPY proxy per the 28 Sep 2026 amendment)

Cycles 2019-03-18 to 2026-09-18: 86 total, 61 skipped by the quote gate or missing chain (70.9%). Cash-secured accounting; sold at the bid; 0.65 dollars per side; settled at intrinsic.

## Registered criteria (primary `B-har` vs `B-const`)

- precondition_const_mean_positive: **True**
- maxdd_lower: **False**
- worst_cycle_less_severe: **False**
- return_within_1pp: **True**
- skip_share_below_20pct: **False**

## Verdict: **FAIL**

| Variant | Cycles | Mean cycle | Ann return | Ann vol | Sharpe | MaxDD | Worst cycle | ES5 | Share negative |
|---|---|---|---|---|---|---|---|---|---|
| B-const | 25 | 1.02% | 12.9% | 2.9% | 2.83 | 2.3% | -2.3% | 2.3% | 0.08 |
| **B-har** | 25 | 1.01% | 12.7% | 2.8% | 2.83 | 2.3% | -2.3% | 2.3% | 0.08 |
| B-vxn | 25 | 0.97% | 12.3% | 2.7% | 2.80 | 2.3% | -2.3% | 2.3% | 0.08 |
| B-rv | 25 | 0.98% | 12.4% | 2.8% | 2.76 | 2.3% | -2.3% | 2.3% | 0.08 |
| B-switch | 25 | 0.75% | 9.4% | 1.4% | 3.74 | 0.0% | 0.3% | -0.3% | 0.00 |

## Primary minus unconditioned (block bootstrap, mean block 3 cycles)

- MaxDD: 0.0% [-0.0%, 0.0%], p(improves) 0.882
- Mean cycle return: -0.02% [-0.05%, 0.00%]
- Worst cycle: 0.0% [0.0%, 0.0%], p(less severe) 1.000

Multiple testing: 5 variants on 25 cycles; expected max Sharpe from noise 0.50; primary PSR 1.000, DSR 0.998.

## Worst three cycles (unconditioned)

| Entry | Expiry | Spot | Strike | Settle | Premium yield | B-const | B-har | size B-har |
|---|---|---|---|---|---|---|---|---|
| 2025-02-24 | 2025-03-21 | 597.2 | 585 | 564.0 | 0.95% | -2.3% | -2.3% | 1.00 |
| 2026-02-23 | 2026-03-20 | 682.4 | 662 | 648.6 | 1.03% | -0.7% | -0.7% | 1.00 |
| 2023-11-20 | 2023-12-15 | 454.3 | 445 | 469.3 | 0.54% | 0.9% | 0.9% | 1.00 |

Limitations: SPY chains with S&P volatility inputs test the sizing mechanism, not the Nasdaq premium; settlement at intrinsic assumes no early assignment; cycle-level resolution (no intra-month marks); the sample is short and the criteria are point estimates with bootstrap CIs.
