# Nasdaq-100 variance premium test (gate for leg B)

Carr-Wu log(RV/IV²) on non-overlapping monthly windows; negative = premium to the seller. Stationary block bootstrap, 2,000 draws.

| Series | Period | n | Mean | 95% CI | p(mean<0) | Share negative | Worst month | Best month |
|---|---|---|---|---|---|---|---|---|
| NDX log(RV/IV2) | full | 202 | -0.448 | [-0.548, -0.346] | 0.000 | 0.78 | 1.90 | -2.60 |
| NDX short-VS P&L (vol pts) | full | 202 | 1.648 | [0.064, 2.988] | 0.978 | 0.22 | 14.73 | -100.13 |
| SPX log(RV/IV2) | full | 202 | -0.627 | [-0.733, -0.516] | 0.000 | 0.84 | 2.06 | -2.35 |
| SPX short-VS P&L (vol pts) | full | 202 | 2.284 | [0.609, 3.569] | 0.993 | 0.16 | 15.11 | -113.83 |
| NDX minus SPX log premium | full | 202 | 0.179 | [0.142, 0.219] | 1.000 | n/a | n/a | n/a |
| NDX log(RV/IV2) | sub1 | 120 | -0.520 | [-0.647, -0.404] | 0.000 | 0.78 | 1.57 | -2.60 |
| NDX short-VS P&L (vol pts) | sub1 | 120 | 2.184 | [0.967, 3.407] | 1.000 | 0.22 | 14.73 | -36.49 |
| SPX log(RV/IV2) | sub1 | 120 | -0.664 | [-0.798, -0.533] | 0.000 | 0.85 | 1.64 | -2.35 |
| SPX short-VS P&L (vol pts) | sub1 | 120 | 2.538 | [1.376, 3.669] | 1.000 | 0.15 | 13.08 | -37.73 |
| NDX minus SPX log premium | sub1 | 120 | 0.144 | [0.102, 0.186] | 1.000 | n/a | n/a | n/a |
| NDX log(RV/IV2) | sub2 | 82 | -0.342 | [-0.511, -0.178] | 0.000 | 0.78 | 1.90 | -1.94 |
| NDX short-VS P&L (vol pts) | sub2 | 82 | 0.863 | [-2.694, 3.403] | 0.721 | 0.22 | 14.60 | -100.13 |
| SPX log(RV/IV2) | sub2 | 82 | -0.572 | [-0.751, -0.399] | 0.000 | 0.82 | 2.06 | -1.89 |
| SPX short-VS P&L (vol pts) | sub2 | 82 | 1.913 | [-1.772, 4.346] | 0.865 | 0.18 | 15.11 | -113.83 |
| NDX minus SPX log premium | sub2 | 82 | 0.231 | [0.165, 0.295] | 1.000 | n/a | n/a | n/a |

## Registered criteria

- ndx_premium_negative_and_significant: **True**
- sign_holds_in_subperiods: **True**
- ndx_at_least_min_ratio_of_spx: **True**
- ratio_ndx_to_spx: **0.7142754176115339**

## Verdict: **PASS**

## Robustness (reported, not criteria; 2010 onward)

- NDX, daily overlapping windows (block 21): mean -0.405 [-0.483, -0.329], p(mean<0) 0.000, n 4228
- NDX, 30-calendar-day windows (index definition): mean -0.454 [-0.554, -0.353], p(mean<0) 0.000, n 202
- NDX, excluding Feb to Apr 2020: mean -0.467 [-0.565, -0.364], p(mean<0) 0.000, n 199
- SPX, daily overlapping windows (block 21): mean -0.591 [-0.674, -0.507], p(mean<0) 0.000, n 4228
- VOLQ cross-check 2019-10-01 to 2023-09-01 (47 months; feed frozen after Sep 2023, stale values removed): log premium on VOLQ -0.136 [-0.340, 0.084] vs VXN -0.373 on the same windows; correlation 0.99

| VXN tercile at start | Mean VXN | Mean log premium | n | Share negative |
|---|---|---|---|---|
| low IV | 15.7 | -0.415 | 68 | 0.73 |
| mid IV | 20.2 | -0.523 | 67 | 0.85 |
| high IV | 29.0 | -0.406 | 67 | 0.76 |

| Year | NDX mean | NDX share neg | SPX mean | SPX share neg |
|---|---|---|---|---|
| 2010 | -0.759 | 0.92 | -0.817 | 0.92 |
| 2011 | -0.326 | 0.83 | -0.410 | 0.83 |
| 2012 | -0.593 | 0.83 | -0.849 | 1.00 |
| 2013 | -0.605 | 0.83 | -0.737 | 0.83 |
| 2014 | -0.495 | 0.58 | -0.680 | 0.75 |
| 2015 | -0.270 | 0.75 | -0.349 | 0.75 |
| 2016 | -0.542 | 0.75 | -0.670 | 0.75 |
| 2017 | -0.754 | 0.92 | -1.027 | 1.00 |
| 2018 | -0.146 | 0.58 | -0.268 | 0.75 |
| 2019 | -0.709 | 0.83 | -0.831 | 0.92 |
| 2020 | -0.337 | 0.75 | -0.512 | 0.75 |
| 2021 | -0.721 | 0.92 | -0.984 | 1.00 |
| 2022 | 0.086 | 0.50 | -0.090 | 0.50 |
| 2023 | -0.342 | 0.92 | -0.479 | 1.00 |
| 2024 | -0.257 | 0.75 | -0.564 | 0.67 |
| 2025 | -0.461 | 0.83 | -0.717 | 0.92 |
| 2026 | -0.364 | 0.80 | -0.680 | 0.90 |

## Switch test on Cboe option-writing indices (gate read at prior month end)

| Index | Switched Sharpe | Unconditioned Sharpe | Switched MaxDD | Unconditioned MaxDD | ΔMaxDD [95% CI] | p(improves) | Share on |
|---|---|---|---|---|---|---|---|
| PUT | 0.39 | 0.56 | 13.1% | 28.9% | -15.8% [-34.8%, 0.7%] | 0.032 | 0.56 |
| BXNT | 0.43 | 0.50 | 17.5% | 25.3% | -7.8% [-30.7%, 1.0%] | 0.034 | 0.56 |
| BXN | 0.36 | 0.45 | 18.0% | 25.0% | -7.0% [-31.0%, 1.5%] | 0.036 | 0.56 |
