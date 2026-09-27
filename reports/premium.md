# Nasdaq-100 variance premium test (gate for leg B)

Carr-Wu log(RV/IV²) on non-overlapping monthly windows; negative = premium to the seller. Stationary block bootstrap, 2,000 draws.

| Series | Period | n | Mean | 95% CI | p(mean<0) | Share negative | Worst month | Best month |
|---|---|---|---|---|---|---|---|---|
| NDX log(RV/IV2) | full | 200 | -0.448 | [-0.550, -0.347] | 0.000 | 0.79 | 1.90 | -2.60 |
| NDX short-VS P&L (vol pts) | full | 200 | 1.637 | [0.092, 2.965] | 0.982 | 0.21 | 14.73 | -100.13 |
| SPX log(RV/IV2) | full | 200 | -0.624 | [-0.733, -0.515] | 0.000 | 0.83 | 2.06 | -2.35 |
| SPX short-VS P&L (vol pts) | full | 200 | 2.261 | [0.648, 3.567] | 0.997 | 0.17 | 15.11 | -113.83 |
| NDX minus SPX log premium | full | 200 | 0.176 | [0.138, 0.215] | 1.000 | n/a | n/a | n/a |
| NDX log(RV/IV2) | sub1 | 120 | -0.520 | [-0.647, -0.403] | 0.000 | 0.78 | 1.57 | -2.60 |
| NDX short-VS P&L (vol pts) | sub1 | 120 | 2.183 | [0.966, 3.406] | 1.000 | 0.22 | 14.73 | -36.49 |
| SPX log(RV/IV2) | sub1 | 120 | -0.662 | [-0.796, -0.532] | 0.000 | 0.85 | 1.64 | -2.35 |
| SPX short-VS P&L (vol pts) | sub1 | 120 | 2.536 | [1.376, 3.667] | 1.000 | 0.15 | 13.08 | -37.73 |
| NDX minus SPX log premium | sub1 | 120 | 0.142 | [0.101, 0.185] | 1.000 | n/a | n/a | n/a |
| NDX log(RV/IV2) | sub2 | 80 | -0.341 | [-0.512, -0.165] | 0.000 | 0.79 | 1.90 | -1.94 |
| NDX short-VS P&L (vol pts) | sub2 | 80 | 0.817 | [-2.917, 3.553] | 0.707 | 0.21 | 14.60 | -100.13 |
| SPX log(RV/IV2) | sub2 | 80 | -0.567 | [-0.749, -0.384] | 0.000 | 0.81 | 2.06 | -1.89 |
| SPX short-VS P&L (vol pts) | sub2 | 80 | 1.848 | [-2.159, 4.439] | 0.858 | 0.19 | 15.11 | -113.83 |
| NDX minus SPX log premium | sub2 | 80 | 0.226 | [0.164, 0.291] | 1.000 | n/a | n/a | n/a |

## Registered criteria

- ndx_premium_negative_and_significant: **True**
- sign_holds_in_subperiods: **True**
- ndx_at_least_min_ratio_of_spx: **True**
- ratio_ndx_to_spx: **0.7185791382062389**

## Verdict: **PASS**

## Switch test on Cboe option-writing indices (gate read at prior month end)

| Index | Switched Sharpe | Unconditioned Sharpe | Switched MaxDD | Unconditioned MaxDD | ΔMaxDD [95% CI] | p(improves) | Share on |
|---|---|---|---|---|---|---|---|
| PUT | 0.47 | 0.72 | 11.1% | 28.9% | -17.8% [-35.8%, 0.6%] | 0.028 | 0.39 |
| BXNT | 0.45 | 0.67 | 15.4% | 25.3% | -10.0% [-30.9%, 3.2%] | 0.050 | 0.39 |
| BXN | 0.42 | 0.62 | 15.8% | 25.0% | -9.2% [-32.5%, 3.1%] | 0.060 | 0.39 |
