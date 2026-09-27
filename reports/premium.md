# Nasdaq-100 variance premium test (gate for leg B)

Carr-Wu log(RV/IV²) on non-overlapping monthly windows; negative = premium to the seller. Stationary block bootstrap, 2,000 draws.

| Series | Period | n | Mean | 95% CI | p(mean<0) | Share negative | Worst month | Best month |
|---|---|---|---|---|---|---|---|---|
| NDX log(RV/IV2) | full | 200 | -0.449 | [-0.550, -0.347] | 0.000 | 0.79 | 1.90 | -2.60 |
| NDX short-VS P&L (vol pts) | full | 200 | 1.638 | [0.093, 2.966] | 0.982 | 0.21 | 14.73 | -100.13 |
| SPX log(RV/IV2) | full | 200 | -0.625 | [-0.734, -0.516] | 0.000 | 0.83 | 2.06 | -2.35 |
| SPX short-VS P&L (vol pts) | full | 200 | 2.262 | [0.648, 3.570] | 0.997 | 0.17 | 15.11 | -113.83 |
| NDX minus SPX log premium | full | 200 | 0.176 | [0.139, 0.216] | 1.000 | n/a | n/a | n/a |
| NDX log(RV/IV2) | sub1 | 120 | -0.520 | [-0.647, -0.404] | 0.000 | 0.78 | 1.57 | -2.60 |
| NDX short-VS P&L (vol pts) | sub1 | 120 | 2.184 | [0.967, 3.407] | 1.000 | 0.22 | 14.73 | -36.49 |
| SPX log(RV/IV2) | sub1 | 120 | -0.664 | [-0.798, -0.533] | 0.000 | 0.85 | 1.64 | -2.35 |
| SPX short-VS P&L (vol pts) | sub1 | 120 | 2.538 | [1.376, 3.669] | 1.000 | 0.15 | 13.08 | -37.73 |
| NDX minus SPX log premium | sub1 | 120 | 0.144 | [0.102, 0.186] | 1.000 | n/a | n/a | n/a |
| NDX log(RV/IV2) | sub2 | 80 | -0.341 | [-0.513, -0.166] | 0.000 | 0.79 | 1.90 | -1.94 |
| NDX short-VS P&L (vol pts) | sub2 | 80 | 0.818 | [-2.917, 3.553] | 0.707 | 0.21 | 14.60 | -100.13 |
| SPX log(RV/IV2) | sub2 | 80 | -0.567 | [-0.749, -0.384] | 0.000 | 0.81 | 2.06 | -1.89 |
| SPX short-VS P&L (vol pts) | sub2 | 80 | 1.848 | [-2.159, 4.439] | 0.858 | 0.19 | 15.11 | -113.83 |
| NDX minus SPX log premium | sub2 | 80 | 0.225 | [0.164, 0.291] | 1.000 | n/a | n/a | n/a |

## Registered criteria

- ndx_premium_negative_and_significant: **True**
- sign_holds_in_subperiods: **True**
- ndx_at_least_min_ratio_of_spx: **True**
- ratio_ndx_to_spx: **0.7177991574746099**

## Verdict: **PASS**

## Switch test on Cboe option-writing indices (gate read at prior month end)

| Index | Switched Sharpe | Unconditioned Sharpe | Switched MaxDD | Unconditioned MaxDD | ΔMaxDD [95% CI] | p(improves) | Share on |
|---|---|---|---|---|---|---|---|
| PUT | 0.39 | 0.60 | 13.1% | 28.9% | -15.8% [-35.5%, 1.9%] | 0.046 | 0.57 |
| BXNT | 0.43 | 0.57 | 17.5% | 25.3% | -7.8% [-31.0%, 3.3%] | 0.060 | 0.57 |
| BXN | 0.36 | 0.52 | 18.0% | 25.0% | -7.0% [-30.8%, 4.0%] | 0.082 | 0.57 |
