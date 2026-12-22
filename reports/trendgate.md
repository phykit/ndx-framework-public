# Trend-gate test (registration 4)

**Result: FAIL.** One run, 2026-12-22, code `bc153e4`, data caches of commit `950894c` to 2026-12-18. The history is not out-of-sample evidence; see registration 4 in `docs/PREREGISTRATION.md`.

## Criteria

| Criterion | Window A, 1996 to 2010 | Window B, 2011 to 2026 |
|---|---|---|
| 1. Max drawdown lower than the plain scaler | met | met |
| 2. ES99 lower than the plain scaler | met | met |
| 3. Max drawdown lower than the matched scaler | met | met |
| 4. Return no more than 1.0 pp below the matched scaler | met | **not met** |
| 5. Bootstrap p at most 0.05 (both windows together) | met: p = 0.007 | |

T = -0.381 (A -0.649, B -0.113); median on resampled paths 0.179. Window p-values, for information: A 0.005, B 0.171.

## Window A: 1996-01-02 to 2010-12-31 (3780 sessions)

| Rule | Return | Vol | Sharpe | CER γ=5 | MaxDD | ES99 (d) | Vol-of-vol | Mean exposure | Turnover |
|---|---|---|---|---|---|---|---|---|---|
| Buy-and-hold | 9.4% | 33.4% | 0.34 | -16.5% | 82.9% | 7.00% | 0.159 | 1.00 | 0.00 |
| Gate only | 14.7% | 22.3% | 0.59 | 0.7% | 35.7% | 5.32% | 0.143 | 0.67 | 1.73 |
| Plain scaler (live rule) | 10.1% | 23.8% | 0.39 | -4.8% | 66.2% | 4.30% | 0.070 | 0.85 | 2.72 |
| **Gate + scaler (primary)** | 12.4% | 17.8% | 0.57 | 2.3% | 26.6% | 3.77% | 0.104 | 0.60 | 3.10 |
| Exposure-matched scaler | 8.6% | 16.7% | 0.39 | -0.4% | 51.0% | 3.02% | 0.049 | 0.60 | 1.92 |

Gate out in 33% of 180 months, 26 switches. c = 0.704. Interaction: max drawdown +7.6 pp, ES99 +1.15 pp.

| Primary minus | Difference | 95% bootstrap interval |
|---|---|---|
| max_dd vs scaler | -39.53 pp | -38.69 to +2.84 |
| es99 vs scaler | -0.53 pp | -0.96 to -0.20 |
| max_dd vs matched | -24.34 pp | -23.12 to +13.76 |
| es99 vs matched | +0.75 pp | +0.41 to +1.03 |

At 10 bp per unit of turnover: primary return 12.1%, matched 8.4%, scaler 9.8%; criteria 1 to 4 met, met, met, met.

## Window B: 2011-02-11 to 2026-12-18 (3988 sessions)

| Rule | Return | Vol | Sharpe | CER γ=5 | MaxDD | ES99 (d) | Vol-of-vol | Mean exposure | Turnover |
|---|---|---|---|---|---|---|---|---|---|
| Buy-and-hold | 16.8% | 21.2% | 0.76 | 5.0% | 35.6% | 4.98% | 0.101 | 1.00 | 0.00 |
| Gate only | 12.1% | 17.6% | 0.65 | 3.6% | 28.0% | 4.59% | 0.100 | 0.82 | 1.71 |
| Plain scaler (live rule) | 16.0% | 18.8% | 0.80 | 6.1% | 32.6% | 4.26% | 0.071 | 0.96 | 1.07 |
| **Gate + scaler (primary)** | 11.9% | 16.2% | 0.68 | 4.4% | 24.6% | 4.03% | 0.081 | 0.81 | 1.98 |
| Exposure-matched scaler | 13.8% | 15.8% | 0.80 | 6.4% | 27.5% | 3.56% | 0.060 | 0.81 | 0.89 |

Gate out in 18% of 190 months, 27 switches. c = 0.837. Interaction: max drawdown -0.5 pp, ES99 +0.16 pp.

| Primary minus | Difference | 95% bootstrap interval |
|---|---|---|
| max_dd vs scaler | -8.03 pp | -15.64 to +7.56 |
| es99 vs scaler | -0.23 pp | -0.53 to -0.02 |
| max_dd vs matched | -2.93 pp | -9.81 to +12.50 |
| es99 vs matched | +0.47 pp | +0.16 to +0.69 |

At 10 bp per unit of turnover: primary return 11.7%, matched 13.7%, scaler 15.9%; criteria 1 to 4 met, met, met, not met.

## Drawdown inside each fall (description only)

| Period | Buy-and-hold | Gate only | Plain scaler (live rule) | Gate + scaler (primary) | Exposure-matched scaler |
|---|---|---|---|---|---|
| 2000 to 2002 | 82.9% | 35.7% | 66.2% | 16.8% | 51.0% |
| 2007 to 2009 | 53.7% | 26.5% | 44.5% | 26.6% | 32.8% |
| 2020 | 28.0% | 28.0% | 19.4% | 19.4% | 16.4% |
| 2022 | 35.3% | 15.1% | 32.3% | 15.1% | 27.3% |

DSR of the primary's active return over the plain scaler, window B, N = 35: 0.001 (active Sharpe -0.40, 191 months). Not a criterion.
