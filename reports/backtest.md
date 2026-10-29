# Leg A backtest (registration 1 grid, now sensitivity analysis; history is in-sample for the live rule)

Sample 2011-01-03 onward on the Nasdaq-100 price index; cash earns the 3-month bill; cost 1.0 bp per unit turnover plus 2.0 bp/yr roll. Registration-1 primary `ewma-band-proportional-full` (failed criterion 1 on 2026-09-27; see DECISIONS.md). The live rule since registration 2 is `bench-plain-scaler`; buy-and-hold is its benchmark.

## Registration-1 pass criteria: grid primary vs plain scaler, full sample (recorded; superseded)

- maxdd_better_than_plain_scaler: **False**
- es99_better_than_plain_scaler: **True**
- vol_of_vol_better_than_plain_scaler: **True**
- realised_to_target_in_band_when_reduced: **True**
- realised_to_target_reduced_value: **1.022**
- ALL_PASS: **False**

## Volatility forecast quality (log forecast vs log forward 21-day RV)

| Forecaster | n | R² identity | R² OLS | slope | bias (log) | QLIKE |
|---|---|---|---|---|---|---|
| rv21 | 3959 | 0.141 | 0.328 | 0.57 | 0.003 | 0.431 |
| fc_ewma | 3959 | 0.228 | 0.321 | 0.65 | -0.106 | 0.359 |
| fc_har | 3959 | 0.467 | 0.467 | 1.03 | -0.029 | 0.278 |
| vxn | 3959 | 0.476 | 0.476 | 1.03 | -0.197 | 0.263 |

## full

| Variant | Ann ret | Vol | Sharpe | MaxDD | ES99 (d) | Vol-of-vol | CER γ=5 | Avg exp | Turnover | Real/target (reduced) |
|---|---|---|---|---|---|---|---|---|---|---|
| **ewma-band-proportional-full** | 16.1% | 18.4% | 0.81 | 32.6% | 4.06% | 0.069 | 6.5% | 0.96 | 1.04 | 1.02 |
| bench-plain-scaler | 16.8% | 18.7% | 0.84 | 32.6% | 4.17% | 0.070 | 6.9% | 0.97 | 1.03 | 1.06 |
| bench-buy-hold | 17.5% | 20.9% | 0.80 | 35.6% | 4.87% | 0.099 | 5.8% | 1.00 | 0.00 | n/a |
| ewma-band-proportional-shrunk | 15.3% | 16.8% | 0.84 | 27.9% | 3.65% | 0.055 | 7.0% | 0.92 | 1.61 | 0.81 |
| ewma-band-fixed-full | 14.5% | 16.7% | 0.80 | 24.1% | 3.84% | 0.057 | 6.4% | 0.90 | 1.79 | 0.76 |
| ewma-band-fixed-shrunk | 14.4% | 15.1% | 0.86 | 19.5% | 3.33% | 0.049 | 7.3% | 0.84 | 2.42 | 0.64 |
| ewma-quintile-proportional-full | 15.8% | 18.8% | 0.79 | 36.8% | 4.18% | 0.072 | 6.0% | 0.97 | 1.15 | 1.13 |
| ewma-quintile-proportional-shrunk | 15.0% | 18.3% | 0.77 | 38.1% | 4.09% | 0.068 | 5.7% | 0.96 | 1.71 | 0.98 |
| ewma-quintile-fixed-full | 14.8% | 18.3% | 0.76 | 39.3% | 4.17% | 0.068 | 5.6% | 0.95 | 1.98 | 0.98 |
| ewma-quintile-fixed-shrunk | 14.8% | 18.3% | 0.76 | 39.3% | 4.17% | 0.068 | 5.6% | 0.95 | 1.98 | 0.98 |
| har-band-proportional-full | 16.3% | 19.4% | 0.79 | 36.7% | 4.34% | 0.078 | 5.9% | 0.99 | 1.20 | 1.34 |
| har-band-proportional-shrunk | 15.1% | 18.0% | 0.79 | 34.4% | 3.93% | 0.063 | 6.0% | 0.96 | 2.80 | 0.97 |
| har-band-fixed-full | 14.9% | 17.9% | 0.78 | 31.6% | 4.02% | 0.063 | 6.0% | 0.95 | 2.87 | 0.99 |
| har-band-fixed-shrunk | 14.0% | 15.7% | 0.81 | 24.3% | 3.51% | 0.049 | 6.6% | 0.88 | 4.72 | 0.73 |
| har-quintile-proportional-full | 16.3% | 19.4% | 0.79 | 36.7% | 4.34% | 0.078 | 5.9% | 0.99 | 1.20 | 1.34 |
| har-quintile-proportional-shrunk | 15.1% | 18.1% | 0.78 | 35.0% | 3.96% | 0.064 | 5.9% | 0.96 | 2.72 | 1.02 |
| har-quintile-fixed-full | 13.8% | 16.8% | 0.76 | 31.8% | 3.70% | 0.055 | 5.7% | 0.92 | 4.72 | 0.83 |
| har-quintile-fixed-shrunk | 13.8% | 16.8% | 0.76 | 31.8% | 3.70% | 0.055 | 5.7% | 0.92 | 4.72 | 0.83 |

## OOS

| Variant | Ann ret | Vol | Sharpe | MaxDD | ES99 (d) | Vol-of-vol | CER γ=5 | Avg exp | Turnover | Real/target (reduced) |
|---|---|---|---|---|---|---|---|---|---|---|
| **ewma-band-proportional-full** | 16.8% | 20.2% | 0.74 | 32.6% | 4.26% | 0.069 | 4.7% | 0.93 | 1.62 | 1.01 |
| bench-plain-scaler | 18.0% | 20.6% | 0.78 | 32.6% | 4.42% | 0.070 | 5.4% | 0.95 | 1.65 | 1.07 |
| bench-buy-hold | 19.1% | 24.0% | 0.74 | 35.6% | 5.37% | 0.111 | 3.3% | 1.00 | 0.00 | n/a |
| ewma-band-proportional-shrunk | 15.8% | 18.0% | 0.76 | 27.9% | 3.80% | 0.054 | 5.5% | 0.87 | 2.37 | 0.81 |
| ewma-band-fixed-full | 15.4% | 17.7% | 0.75 | 24.1% | 4.05% | 0.059 | 5.4% | 0.84 | 2.16 | 0.75 |
| ewma-band-fixed-shrunk | 14.9% | 15.8% | 0.79 | 19.5% | 3.52% | 0.053 | 6.2% | 0.76 | 3.63 | 0.65 |
| ewma-quintile-proportional-full | 16.2% | 20.7% | 0.70 | 36.8% | 4.38% | 0.072 | 3.8% | 0.95 | 1.90 | 1.11 |
| ewma-quintile-proportional-shrunk | 15.1% | 19.9% | 0.67 | 38.1% | 4.25% | 0.066 | 3.5% | 0.93 | 2.83 | 0.97 |
| ewma-quintile-fixed-full | 14.8% | 19.9% | 0.66 | 39.3% | 4.39% | 0.068 | 3.3% | 0.92 | 3.29 | 0.97 |
| ewma-quintile-fixed-shrunk | 14.8% | 19.9% | 0.66 | 39.3% | 4.39% | 0.068 | 3.3% | 0.92 | 3.29 | 0.97 |
| har-band-proportional-full | 17.3% | 21.7% | 0.72 | 36.7% | 4.63% | 0.080 | 3.9% | 0.98 | 1.88 | 1.34 |
| har-band-proportional-shrunk | 15.9% | 19.6% | 0.71 | 34.4% | 4.10% | 0.062 | 4.3% | 0.93 | 4.19 | 0.97 |
| har-band-fixed-full | 15.9% | 19.4% | 0.72 | 31.6% | 4.20% | 0.062 | 4.6% | 0.92 | 4.54 | 0.98 |
| har-band-fixed-shrunk | 14.4% | 16.5% | 0.74 | 24.3% | 3.72% | 0.051 | 5.4% | 0.81 | 6.70 | 0.73 |
| har-quintile-proportional-full | 17.3% | 21.7% | 0.72 | 36.7% | 4.63% | 0.080 | 3.9% | 0.98 | 1.88 | 1.34 |
| har-quintile-proportional-shrunk | 15.8% | 19.9% | 0.70 | 35.0% | 4.14% | 0.064 | 4.1% | 0.94 | 4.04 | 1.02 |
| har-quintile-fixed-full | 14.2% | 18.1% | 0.68 | 31.8% | 3.96% | 0.057 | 4.1% | 0.87 | 6.59 | 0.83 |
| har-quintile-fixed-shrunk | 14.2% | 18.1% | 0.68 | 31.8% | 3.96% | 0.057 | 4.1% | 0.87 | 6.59 | 0.83 |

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

- Sharpe minus plain scaler: -0.02 [-0.06, 0.00], one-sided p 0.944
- MaxDD minus plain scaler: 0.0% [-1.5%, 1.6%], p(improves) 0.514
- Sharpe minus buy-and-hold: 0.02 [-0.07, 0.12], one-sided p 0.356
- Spanning alpha vs buy-and-hold: -0.44%/yr [-1.65%, 0.60%], one-sided p 0.760 (190 months)

## Multiple testing (registered grid)

- Variants: 16; effective (clustered at ρ>0.95): 1; months: 190
- Primary Sharpe 0.90; best variant `ewma-band-fixed-shrunk` at 0.96
- Expected max Sharpe from noise: 0.08 at N=16, 0.00 at N=1
- PSR (primary vs 0): 1.000; DSR at N: 0.999; DSR at N_eff: 1.000
- MinTRL to reject zero skill at 95%: 3.6 years

Total-return PSR/DSR above mostly measure index beta. The inference that matters is on the **active return over the plain scaler**:
- Primary active Sharpe -0.57; best active variant `har-band-proportional-full` at -0.15; expected max active Sharpe from noise 0.31 at N=16
- Active PSR 0.001; active DSR 0.000; MinTRL for the active return inf years
- CSCV: PBO 0.460 over 3000 splits; degradation slope -1.04; P(OOS<0) 0.000

Sharpe is reported, not used as the pass criterion: on this sample the best of 16 noise variants would show a Sharpe near the expected-max figure above. The pass criteria are the risk metrics at the top of this page.
