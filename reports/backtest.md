# Leg A backtest (registration 1 grid, now sensitivity analysis; history is in-sample for the live rule)

Sample 2011-01-03 onward on the Nasdaq-100 price index; cash earns the 3-month bill; cost 1.0 bp per unit turnover plus 2.0 bp/yr roll. Registration-1 primary `ewma-band-proportional-full` (failed criterion 1 on 2026-09-27; see DECISIONS.md). The live rule since registration 2 is `bench-plain-scaler`; buy-and-hold is its benchmark.

## Registration-1 pass criteria: grid primary vs plain scaler, full sample (recorded; superseded)

- maxdd_better_than_plain_scaler: **False**
- es99_better_than_plain_scaler: **True**
- vol_of_vol_better_than_plain_scaler: **True**
- realised_to_target_in_band_when_reduced: **True**
- realised_to_target_reduced_value: **1.033**
- ALL_PASS: **False**

## Volatility forecast quality (log forecast vs log forward 21-day RV)

| Forecaster | n | R² identity | R² OLS | slope | bias (log) | QLIKE |
|---|---|---|---|---|---|---|
| rv21 | 3989 | 0.145 | 0.325 | 0.57 | 0.008 | 0.440 |
| fc_ewma | 3989 | 0.229 | 0.317 | 0.65 | -0.101 | 0.365 |
| fc_har | 3989 | 0.466 | 0.467 | 1.04 | -0.025 | 0.284 |
| vxn | 3989 | 0.475 | 0.476 | 1.04 | -0.193 | 0.264 |

## full

| Variant | Ann ret | Vol | Sharpe | MaxDD | ES99 (d) | Vol-of-vol | CER γ=5 | Avg exp | Turnover | Real/target (reduced) |
|---|---|---|---|---|---|---|---|---|---|---|
| **ewma-band-proportional-full** | 14.9% | 18.6% | 0.75 | 32.6% | 4.17% | 0.070 | 5.4% | 0.96 | 1.09 | 1.03 |
| bench-plain-scaler | 15.7% | 18.8% | 0.78 | 32.6% | 4.26% | 0.071 | 5.9% | 0.96 | 1.06 | 1.07 |
| bench-buy-hold | 16.4% | 21.2% | 0.75 | 35.6% | 4.98% | 0.101 | 4.6% | 1.00 | 0.00 | n/a |
| ewma-band-proportional-shrunk | 14.3% | 17.0% | 0.78 | 27.9% | 3.75% | 0.056 | 6.0% | 0.91 | 1.67 | 0.82 |
| ewma-band-fixed-full | 13.5% | 16.8% | 0.74 | 24.1% | 3.94% | 0.058 | 5.4% | 0.90 | 1.80 | 0.78 |
| ewma-band-fixed-shrunk | 13.7% | 15.2% | 0.81 | 19.5% | 3.37% | 0.050 | 6.6% | 0.84 | 2.44 | 0.65 |
| ewma-quintile-proportional-full | 14.6% | 19.0% | 0.73 | 36.8% | 4.28% | 0.073 | 4.8% | 0.97 | 1.20 | 1.14 |
| ewma-quintile-proportional-shrunk | 13.9% | 18.4% | 0.71 | 38.1% | 4.17% | 0.068 | 4.7% | 0.95 | 1.76 | 1.00 |
| ewma-quintile-fixed-full | 13.8% | 18.4% | 0.71 | 39.3% | 4.25% | 0.069 | 4.6% | 0.95 | 1.99 | 0.99 |
| ewma-quintile-fixed-shrunk | 13.8% | 18.4% | 0.71 | 39.3% | 4.25% | 0.069 | 4.6% | 0.95 | 1.99 | 0.99 |
| har-band-proportional-full | 15.0% | 19.6% | 0.73 | 36.7% | 4.45% | 0.079 | 4.6% | 0.99 | 1.29 | 1.35 |
| har-band-proportional-shrunk | 13.9% | 18.1% | 0.72 | 34.4% | 4.02% | 0.064 | 4.9% | 0.95 | 2.91 | 0.98 |
| har-band-fixed-full | 13.6% | 18.0% | 0.71 | 31.6% | 4.11% | 0.064 | 4.7% | 0.95 | 3.13 | 1.01 |
| har-band-fixed-shrunk | 13.4% | 15.7% | 0.77 | 24.3% | 3.52% | 0.049 | 6.0% | 0.87 | 4.71 | 0.74 |
| har-quintile-proportional-full | 15.0% | 19.6% | 0.73 | 36.7% | 4.45% | 0.079 | 4.6% | 0.99 | 1.29 | 1.35 |
| har-quintile-proportional-shrunk | 13.9% | 18.3% | 0.71 | 35.0% | 4.06% | 0.065 | 4.7% | 0.96 | 2.86 | 1.04 |
| har-quintile-fixed-full | 12.7% | 16.9% | 0.70 | 31.8% | 3.80% | 0.056 | 4.6% | 0.92 | 4.84 | 0.84 |
| har-quintile-fixed-shrunk | 12.7% | 16.9% | 0.70 | 31.8% | 3.80% | 0.056 | 4.6% | 0.92 | 4.84 | 0.84 |

## OOS

| Variant | Ann ret | Vol | Sharpe | MaxDD | ES99 (d) | Vol-of-vol | CER γ=5 | Avg exp | Turnover | Real/target (reduced) |
|---|---|---|---|---|---|---|---|---|---|---|
| **ewma-band-proportional-full** | 14.8% | 20.4% | 0.64 | 32.6% | 4.42% | 0.070 | 2.7% | 0.93 | 1.71 | 1.02 |
| bench-plain-scaler | 16.0% | 20.8% | 0.69 | 32.6% | 4.55% | 0.071 | 3.5% | 0.94 | 1.70 | 1.08 |
| bench-buy-hold | 17.0% | 24.3% | 0.66 | 35.6% | 5.53% | 0.112 | 1.2% | 1.00 | 0.00 | n/a |
| ewma-band-proportional-shrunk | 14.0% | 18.2% | 0.66 | 27.9% | 3.93% | 0.055 | 3.8% | 0.86 | 2.46 | 0.82 |
| ewma-band-fixed-full | 13.6% | 17.8% | 0.66 | 24.1% | 4.21% | 0.060 | 3.7% | 0.84 | 2.18 | 0.76 |
| ewma-band-fixed-shrunk | 13.6% | 16.0% | 0.71 | 19.5% | 3.58% | 0.053 | 5.0% | 0.75 | 3.64 | 0.66 |
| ewma-quintile-proportional-full | 14.2% | 20.9% | 0.61 | 36.8% | 4.53% | 0.074 | 1.8% | 0.95 | 1.97 | 1.13 |
| ewma-quintile-proportional-shrunk | 13.1% | 20.0% | 0.58 | 38.1% | 4.37% | 0.067 | 1.6% | 0.92 | 2.90 | 0.98 |
| ewma-quintile-fixed-full | 13.1% | 20.0% | 0.58 | 39.3% | 4.51% | 0.069 | 1.6% | 0.91 | 3.31 | 0.98 |
| ewma-quintile-fixed-shrunk | 13.1% | 20.0% | 0.58 | 39.3% | 4.51% | 0.069 | 1.6% | 0.91 | 3.31 | 0.98 |
| har-band-proportional-full | 15.0% | 22.0% | 0.62 | 36.7% | 4.78% | 0.081 | 1.6% | 0.98 | 2.03 | 1.35 |
| har-band-proportional-shrunk | 13.7% | 19.9% | 0.61 | 34.4% | 4.22% | 0.063 | 2.3% | 0.93 | 4.37 | 0.98 |
| har-band-fixed-full | 13.5% | 19.6% | 0.61 | 31.6% | 4.33% | 0.063 | 2.3% | 0.92 | 4.99 | 1.00 |
| har-band-fixed-shrunk | 13.3% | 16.6% | 0.67 | 24.3% | 3.73% | 0.051 | 4.3% | 0.80 | 6.67 | 0.73 |
| har-quintile-proportional-full | 15.0% | 22.0% | 0.62 | 36.7% | 4.78% | 0.081 | 1.6% | 0.98 | 2.03 | 1.35 |
| har-quintile-proportional-shrunk | 13.6% | 20.1% | 0.60 | 35.0% | 4.27% | 0.065 | 2.0% | 0.93 | 4.26 | 1.03 |
| har-quintile-fixed-full | 12.4% | 18.3% | 0.58 | 31.8% | 4.12% | 0.058 | 2.3% | 0.87 | 6.78 | 0.85 |
| har-quintile-fixed-shrunk | 12.4% | 18.3% | 0.58 | 31.8% | 4.12% | 0.058 | 2.3% | 0.87 | 6.78 | 0.85 |

## IS

| Variant | Ann ret | Vol | Sharpe | MaxDD | ES99 (d) | Vol-of-vol | CER γ=5 | Avg exp | Turnover | Real/target (reduced) |
|---|---|---|---|---|---|---|---|---|---|---|
| **ewma-band-proportional-full** | 15.1% | 15.9% | 0.95 | 16.3% | 3.55% | 0.061 | 8.8% | 0.99 | 0.29 | 1.13 |
| bench-plain-scaler | 15.3% | 15.9% | 0.96 | 16.0% | 3.56% | 0.061 | 9.0% | 0.99 | 0.24 | 1.04 |
| bench-buy-hold | 15.5% | 16.2% | 0.96 | 16.3% | 3.70% | 0.066 | 9.0% | 1.00 | 0.00 | n/a |
| ewma-band-proportional-shrunk | 14.7% | 15.2% | 0.96 | 16.1% | 3.30% | 0.052 | 8.9% | 0.98 | 0.64 | 0.83 |
| ewma-band-fixed-full | 13.3% | 15.3% | 0.88 | 19.1% | 3.43% | 0.053 | 7.6% | 0.98 | 1.31 | 0.87 |
| ewma-band-fixed-shrunk | 13.8% | 14.1% | 0.97 | 15.8% | 3.03% | 0.043 | 8.7% | 0.94 | 0.87 | 0.58 |
| ewma-quintile-proportional-full | 15.1% | 16.1% | 0.94 | 16.3% | 3.64% | 0.063 | 8.7% | 1.00 | 0.20 | n/a |
| ewma-quintile-proportional-shrunk | 14.9% | 16.0% | 0.94 | 17.2% | 3.62% | 0.062 | 8.6% | 1.00 | 0.27 | n/a |
| ewma-quintile-fixed-full | 14.8% | 16.0% | 0.93 | 17.7% | 3.62% | 0.062 | 8.5% | 1.00 | 0.29 | n/a |
| ewma-quintile-fixed-shrunk | 14.8% | 16.0% | 0.93 | 17.7% | 3.62% | 0.062 | 8.5% | 1.00 | 0.29 | n/a |
| har-band-proportional-full | 15.0% | 16.1% | 0.94 | 17.5% | 3.69% | 0.063 | 8.6% | 1.00 | 0.33 | n/a |
| har-band-proportional-shrunk | 14.2% | 15.6% | 0.92 | 17.2% | 3.49% | 0.057 | 8.2% | 0.99 | 1.01 | 1.01 |
| har-band-fixed-full | 13.7% | 15.7% | 0.88 | 19.1% | 3.62% | 0.057 | 7.7% | 0.99 | 0.73 | n/a |
| har-band-fixed-shrunk | 13.4% | 14.5% | 0.93 | 20.0% | 3.16% | 0.044 | 8.2% | 0.97 | 2.18 | 0.75 |
| har-quintile-proportional-full | 15.0% | 16.1% | 0.94 | 17.5% | 3.69% | 0.063 | 8.6% | 1.00 | 0.33 | n/a |
| har-quintile-proportional-shrunk | 14.2% | 15.6% | 0.91 | 17.1% | 3.49% | 0.057 | 8.2% | 0.99 | 1.03 | 1.03 |
| har-quintile-fixed-full | 13.1% | 14.9% | 0.89 | 18.1% | 3.19% | 0.048 | 7.7% | 0.98 | 2.33 | 0.80 |
| har-quintile-fixed-shrunk | 13.1% | 14.9% | 0.89 | 18.1% | 3.19% | 0.048 | 7.7% | 0.98 | 2.33 | 0.80 |

## Primary vs benchmarks (stationary block bootstrap, full sample)

- Sharpe minus plain scaler: -0.03 [-0.06, -0.00], one-sided p 0.986
- MaxDD minus plain scaler: 0.0% [-1.4%, 2.3%], p(improves) 0.610
- Sharpe minus buy-and-hold: 0.02 [-0.07, 0.11], one-sided p 0.434
- Spanning alpha vs buy-and-hold: -0.57%/yr [-1.86%, 0.69%], one-sided p 0.846 (192 months)

## Multiple testing (registered grid)

- Variants: 16; effective (clustered at ρ>0.95): 1; months: 192
- Primary Sharpe 0.83; best variant `ewma-band-fixed-shrunk` at 0.90
- Expected max Sharpe from noise: 0.08 at N=16, 0.00 at N=1
- PSR (primary vs 0): 0.999; DSR at N: 0.998; DSR at N_eff: 0.999
- MinTRL to reject zero skill at 95%: 4.2 years

Total-return PSR/DSR above mostly measure index beta. The inference that matters is on the **active return over the plain scaler**:
- Primary active Sharpe -0.62; best active variant `har-band-proportional-full` at -0.23; expected max active Sharpe from noise 0.29 at N=16
- Active PSR 0.000; active DSR 0.000; MinTRL for the active return inf years
- CSCV: PBO 0.405 over 3000 splits; degradation slope -1.04; P(OOS<0) 0.004

Sharpe is reported, not used as the pass criterion: on this sample the best of 16 noise variants would show a Sharpe near the expected-max figure above. The pass criteria are the risk metrics at the top of this page.
