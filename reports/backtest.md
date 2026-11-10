# Leg A backtest (registration 1 grid, now sensitivity analysis; history is in-sample for the live rule)

Sample 2011-01-03 onward on the Nasdaq-100 price index; cash earns the 3-month bill; cost 1.0 bp per unit turnover plus 2.0 bp/yr roll. Registration-1 primary `ewma-band-proportional-full` (failed criterion 1 on 2026-09-27; see DECISIONS.md). The live rule since registration 2 is `bench-plain-scaler`; buy-and-hold is its benchmark.

## Registration-1 pass criteria: grid primary vs plain scaler, full sample (recorded; superseded)

- maxdd_better_than_plain_scaler: **False**
- es99_better_than_plain_scaler: **True**
- vol_of_vol_better_than_plain_scaler: **True**
- realised_to_target_in_band_when_reduced: **True**
- realised_to_target_reduced_value: **1.031**
- ALL_PASS: **False**

## Volatility forecast quality (log forecast vs log forward 21-day RV)

| Forecaster | n | R² identity | R² OLS | slope | bias (log) | QLIKE |
|---|---|---|---|---|---|---|
| rv21 | 3967 | 0.140 | 0.327 | 0.57 | 0.004 | 0.432 |
| fc_ewma | 3967 | 0.227 | 0.320 | 0.65 | -0.105 | 0.359 |
| fc_har | 3967 | 0.466 | 0.466 | 1.03 | -0.028 | 0.279 |
| vxn | 3967 | 0.475 | 0.476 | 1.03 | -0.196 | 0.263 |

## full

| Variant | Ann ret | Vol | Sharpe | MaxDD | ES99 (d) | Vol-of-vol | CER γ=5 | Avg exp | Turnover | Real/target (reduced) |
|---|---|---|---|---|---|---|---|---|---|---|
| **ewma-band-proportional-full** | 15.4% | 18.5% | 0.78 | 32.6% | 4.14% | 0.069 | 5.9% | 0.96 | 1.06 | 1.03 |
| bench-plain-scaler | 16.2% | 18.8% | 0.81 | 32.6% | 4.25% | 0.070 | 6.4% | 0.97 | 1.04 | 1.07 |
| bench-buy-hold | 17.0% | 21.0% | 0.78 | 35.6% | 4.93% | 0.099 | 5.3% | 1.00 | 0.00 | n/a |
| ewma-band-proportional-shrunk | 14.7% | 16.9% | 0.80 | 27.9% | 3.73% | 0.055 | 6.4% | 0.92 | 1.65 | 0.82 |
| ewma-band-fixed-full | 13.8% | 16.8% | 0.76 | 24.1% | 3.94% | 0.058 | 5.7% | 0.90 | 1.81 | 0.78 |
| ewma-band-fixed-shrunk | 14.0% | 15.1% | 0.84 | 19.5% | 3.37% | 0.049 | 6.9% | 0.84 | 2.45 | 0.64 |
| ewma-quintile-proportional-full | 15.1% | 18.9% | 0.76 | 36.8% | 4.26% | 0.072 | 5.4% | 0.97 | 1.17 | 1.14 |
| ewma-quintile-proportional-shrunk | 14.4% | 18.4% | 0.74 | 38.1% | 4.17% | 0.068 | 5.1% | 0.96 | 1.74 | 1.00 |
| ewma-quintile-fixed-full | 14.1% | 18.4% | 0.73 | 39.3% | 4.25% | 0.069 | 4.9% | 0.95 | 2.00 | 1.00 |
| ewma-quintile-fixed-shrunk | 14.1% | 18.4% | 0.73 | 39.3% | 4.25% | 0.069 | 4.9% | 0.95 | 2.00 | 1.00 |
| har-band-proportional-full | 15.7% | 19.5% | 0.76 | 36.7% | 4.41% | 0.078 | 5.3% | 0.99 | 1.23 | 1.35 |
| har-band-proportional-shrunk | 14.5% | 18.1% | 0.75 | 34.4% | 4.00% | 0.063 | 5.4% | 0.96 | 2.85 | 0.98 |
| har-band-fixed-full | 14.2% | 17.9% | 0.74 | 31.6% | 4.11% | 0.063 | 5.2% | 0.95 | 2.96 | 1.00 |
| har-band-fixed-shrunk | 13.7% | 15.7% | 0.79 | 24.3% | 3.52% | 0.049 | 6.3% | 0.88 | 4.74 | 0.74 |
| har-quintile-proportional-full | 15.7% | 19.5% | 0.76 | 36.7% | 4.41% | 0.078 | 5.3% | 0.99 | 1.23 | 1.35 |
| har-quintile-proportional-shrunk | 14.5% | 18.2% | 0.74 | 35.0% | 4.05% | 0.064 | 5.3% | 0.96 | 2.78 | 1.03 |
| har-quintile-fixed-full | 13.1% | 16.9% | 0.72 | 31.8% | 3.80% | 0.055 | 5.0% | 0.92 | 4.80 | 0.84 |
| har-quintile-fixed-shrunk | 13.1% | 16.9% | 0.72 | 31.8% | 3.80% | 0.055 | 5.0% | 0.92 | 4.80 | 0.84 |

## OOS

| Variant | Ann ret | Vol | Sharpe | MaxDD | ES99 (d) | Vol-of-vol | CER γ=5 | Avg exp | Turnover | Real/target (reduced) |
|---|---|---|---|---|---|---|---|---|---|---|
| **ewma-band-proportional-full** | 15.7% | 20.4% | 0.69 | 32.6% | 4.38% | 0.069 | 3.6% | 0.93 | 1.66 | 1.02 |
| bench-plain-scaler | 16.9% | 20.7% | 0.73 | 32.6% | 4.53% | 0.070 | 4.3% | 0.95 | 1.67 | 1.08 |
| bench-buy-hold | 18.1% | 24.1% | 0.70 | 35.6% | 5.47% | 0.111 | 2.4% | 1.00 | 0.00 | n/a |
| ewma-band-proportional-shrunk | 14.8% | 18.2% | 0.70 | 27.9% | 3.92% | 0.054 | 4.5% | 0.87 | 2.43 | 0.81 |
| ewma-band-fixed-full | 14.2% | 17.8% | 0.68 | 24.1% | 4.21% | 0.059 | 4.3% | 0.84 | 2.21 | 0.76 |
| ewma-band-fixed-shrunk | 14.1% | 15.9% | 0.74 | 19.5% | 3.57% | 0.053 | 5.5% | 0.76 | 3.68 | 0.66 |
| ewma-quintile-proportional-full | 15.1% | 20.9% | 0.65 | 36.8% | 4.50% | 0.073 | 2.7% | 0.95 | 1.93 | 1.13 |
| ewma-quintile-proportional-shrunk | 13.9% | 20.0% | 0.62 | 38.1% | 4.37% | 0.067 | 2.3% | 0.93 | 2.88 | 0.99 |
| ewma-quintile-fixed-full | 13.6% | 20.0% | 0.60 | 39.3% | 4.51% | 0.069 | 2.1% | 0.92 | 3.34 | 0.99 |
| ewma-quintile-fixed-shrunk | 13.6% | 20.0% | 0.60 | 39.3% | 4.51% | 0.069 | 2.1% | 0.92 | 3.34 | 0.99 |
| har-band-proportional-full | 16.3% | 21.9% | 0.68 | 36.7% | 4.74% | 0.080 | 2.8% | 0.98 | 1.92 | 1.35 |
| har-band-proportional-shrunk | 14.8% | 19.8% | 0.66 | 34.4% | 4.21% | 0.062 | 3.3% | 0.93 | 4.27 | 0.97 |
| har-band-fixed-full | 14.6% | 19.5% | 0.66 | 31.6% | 4.33% | 0.062 | 3.3% | 0.92 | 4.70 | 0.99 |
| har-band-fixed-shrunk | 13.8% | 16.5% | 0.71 | 24.3% | 3.73% | 0.051 | 4.8% | 0.81 | 6.73 | 0.73 |
| har-quintile-proportional-full | 16.3% | 21.9% | 0.68 | 36.7% | 4.74% | 0.080 | 2.8% | 0.98 | 1.92 | 1.35 |
| har-quintile-proportional-shrunk | 14.7% | 20.0% | 0.65 | 35.0% | 4.27% | 0.064 | 3.0% | 0.94 | 4.14 | 1.03 |
| har-quintile-fixed-full | 13.0% | 18.2% | 0.62 | 31.8% | 4.12% | 0.057 | 2.9% | 0.87 | 6.73 | 0.85 |
| har-quintile-fixed-shrunk | 13.0% | 18.2% | 0.62 | 31.8% | 4.12% | 0.057 | 2.9% | 0.87 | 6.73 | 0.85 |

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

- Sharpe minus plain scaler: -0.03 [-0.06, -0.00], one-sided p 0.974
- MaxDD minus plain scaler: 0.0% [-1.2%, 1.7%], p(improves) 0.560
- Sharpe minus buy-and-hold: 0.02 [-0.08, 0.11], one-sided p 0.436
- Spanning alpha vs buy-and-hold: -0.57%/yr [-1.93%, 0.44%], one-sided p 0.870 (191 months)

## Multiple testing (registered grid)

- Variants: 16; effective (clustered at ρ>0.95): 1; months: 191
- Primary Sharpe 0.86; best variant `ewma-band-fixed-shrunk` at 0.92
- Expected max Sharpe from noise: 0.08 at N=16, 0.00 at N=1
- PSR (primary vs 0): 1.000; DSR at N: 0.999; DSR at N_eff: 1.000
- MinTRL to reject zero skill at 95%: 3.9 years

Total-return PSR/DSR above mostly measure index beta. The inference that matters is on the **active return over the plain scaler**:
- Primary active Sharpe -0.58; best active variant `har-band-proportional-full` at -0.15; expected max active Sharpe from noise 0.33 at N=16
- Active PSR 0.001; active DSR 0.000; MinTRL for the active return inf years
- CSCV: PBO 0.431 over 3000 splits; degradation slope -1.04; P(OOS<0) 0.002

Sharpe is reported, not used as the pass criterion: on this sample the best of 16 noise variants would show a Sharpe near the expected-max figure above. The pass criteria are the risk metrics at the top of this page.
