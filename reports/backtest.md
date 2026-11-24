# Leg A backtest (registration 1 grid, now sensitivity analysis; history is in-sample for the live rule)

Sample 2011-01-03 onward on the Nasdaq-100 price index; cash earns the 3-month bill; cost 1.0 bp per unit turnover plus 2.0 bp/yr roll. Registration-1 primary `ewma-band-proportional-full` (failed criterion 1 on 2026-09-27; see DECISIONS.md). The live rule since registration 2 is `bench-plain-scaler`; buy-and-hold is its benchmark.

## Registration-1 pass criteria: grid primary vs plain scaler, full sample (recorded; superseded)

- maxdd_better_than_plain_scaler: **False**
- es99_better_than_plain_scaler: **True**
- vol_of_vol_better_than_plain_scaler: **True**
- realised_to_target_in_band_when_reduced: **True**
- realised_to_target_reduced_value: **1.037**
- ALL_PASS: **False**

## Volatility forecast quality (log forecast vs log forward 21-day RV)

| Forecaster | n | R² identity | R² OLS | slope | bias (log) | QLIKE |
|---|---|---|---|---|---|---|
| rv21 | 3977 | 0.139 | 0.324 | 0.57 | 0.006 | 0.437 |
| fc_ewma | 3977 | 0.226 | 0.317 | 0.65 | -0.103 | 0.362 |
| fc_har | 3977 | 0.465 | 0.466 | 1.03 | -0.027 | 0.281 |
| vxn | 3977 | 0.475 | 0.475 | 1.04 | -0.195 | 0.263 |

## full

| Variant | Ann ret | Vol | Sharpe | MaxDD | ES99 (d) | Vol-of-vol | CER γ=5 | Avg exp | Turnover | Real/target (reduced) |
|---|---|---|---|---|---|---|---|---|---|---|
| **ewma-band-proportional-full** | 15.1% | 18.6% | 0.76 | 32.6% | 4.17% | 0.069 | 5.5% | 0.96 | 1.08 | 1.04 |
| bench-plain-scaler | 15.9% | 18.8% | 0.79 | 32.6% | 4.26% | 0.071 | 6.1% | 0.97 | 1.06 | 1.08 |
| bench-buy-hold | 16.6% | 21.1% | 0.76 | 35.6% | 4.98% | 0.100 | 4.8% | 1.00 | 0.00 | n/a |
| ewma-band-proportional-shrunk | 14.5% | 17.0% | 0.79 | 27.9% | 3.75% | 0.055 | 6.1% | 0.92 | 1.66 | 0.82 |
| ewma-band-fixed-full | 13.6% | 16.8% | 0.75 | 24.1% | 3.94% | 0.058 | 5.6% | 0.90 | 1.81 | 0.78 |
| ewma-band-fixed-shrunk | 13.8% | 15.2% | 0.82 | 19.5% | 3.37% | 0.049 | 6.7% | 0.84 | 2.44 | 0.65 |
| ewma-quintile-proportional-full | 14.8% | 19.0% | 0.74 | 36.8% | 4.28% | 0.073 | 5.0% | 0.97 | 1.19 | 1.15 |
| ewma-quintile-proportional-shrunk | 14.1% | 18.4% | 0.72 | 38.1% | 4.17% | 0.068 | 4.8% | 0.96 | 1.75 | 1.01 |
| ewma-quintile-fixed-full | 14.0% | 18.4% | 0.72 | 39.3% | 4.25% | 0.069 | 4.7% | 0.95 | 2.00 | 1.00 |
| ewma-quintile-fixed-shrunk | 14.0% | 18.4% | 0.72 | 39.3% | 4.25% | 0.069 | 4.7% | 0.95 | 2.00 | 1.00 |
| har-band-proportional-full | 15.3% | 19.6% | 0.74 | 36.7% | 4.45% | 0.078 | 4.9% | 0.99 | 1.26 | 1.36 |
| har-band-proportional-shrunk | 14.2% | 18.1% | 0.73 | 34.4% | 4.02% | 0.064 | 5.1% | 0.96 | 2.87 | 0.98 |
| har-band-fixed-full | 13.9% | 18.0% | 0.73 | 31.6% | 4.11% | 0.063 | 5.0% | 0.95 | 3.02 | 1.01 |
| har-band-fixed-shrunk | 13.5% | 15.7% | 0.78 | 24.3% | 3.52% | 0.049 | 6.1% | 0.87 | 4.73 | 0.74 |
| har-quintile-proportional-full | 15.3% | 19.6% | 0.74 | 36.7% | 4.45% | 0.078 | 4.9% | 0.99 | 1.26 | 1.36 |
| har-quintile-proportional-shrunk | 14.1% | 18.3% | 0.73 | 35.0% | 4.06% | 0.065 | 4.9% | 0.96 | 2.81 | 1.04 |
| har-quintile-fixed-full | 12.9% | 16.9% | 0.71 | 31.8% | 3.80% | 0.056 | 4.8% | 0.92 | 4.79 | 0.84 |
| har-quintile-fixed-shrunk | 12.9% | 16.9% | 0.71 | 31.8% | 3.80% | 0.056 | 4.8% | 0.92 | 4.79 | 0.84 |

## OOS

| Variant | Ann ret | Vol | Sharpe | MaxDD | ES99 (d) | Vol-of-vol | CER γ=5 | Avg exp | Turnover | Real/target (reduced) |
|---|---|---|---|---|---|---|---|---|---|---|
| **ewma-band-proportional-full** | 15.1% | 20.5% | 0.66 | 32.6% | 4.42% | 0.069 | 3.0% | 0.93 | 1.69 | 1.02 |
| bench-plain-scaler | 16.4% | 20.8% | 0.70 | 32.6% | 4.55% | 0.071 | 3.8% | 0.95 | 1.69 | 1.08 |
| bench-buy-hold | 17.5% | 24.3% | 0.67 | 35.6% | 5.53% | 0.111 | 1.6% | 1.00 | 0.00 | n/a |
| ewma-band-proportional-shrunk | 14.3% | 18.2% | 0.68 | 27.9% | 3.93% | 0.054 | 4.0% | 0.87 | 2.45 | 0.82 |
| ewma-band-fixed-full | 13.9% | 17.9% | 0.67 | 24.1% | 4.21% | 0.059 | 3.9% | 0.84 | 2.20 | 0.77 |
| ewma-band-fixed-shrunk | 13.8% | 16.0% | 0.72 | 19.5% | 3.58% | 0.053 | 5.2% | 0.75 | 3.66 | 0.66 |
| ewma-quintile-proportional-full | 14.5% | 20.9% | 0.63 | 36.8% | 4.53% | 0.073 | 2.1% | 0.95 | 1.96 | 1.14 |
| ewma-quintile-proportional-shrunk | 13.4% | 20.1% | 0.59 | 38.1% | 4.37% | 0.067 | 1.9% | 0.92 | 2.90 | 0.99 |
| ewma-quintile-fixed-full | 13.3% | 20.0% | 0.59 | 39.3% | 4.51% | 0.069 | 1.8% | 0.92 | 3.32 | 0.99 |
| ewma-quintile-fixed-shrunk | 13.3% | 20.0% | 0.59 | 39.3% | 4.51% | 0.069 | 1.8% | 0.92 | 3.32 | 0.99 |
| har-band-proportional-full | 15.5% | 22.0% | 0.64 | 36.7% | 4.78% | 0.081 | 2.1% | 0.98 | 1.98 | 1.36 |
| har-band-proportional-shrunk | 14.2% | 19.9% | 0.63 | 34.4% | 4.22% | 0.063 | 2.7% | 0.93 | 4.32 | 0.98 |
| har-band-fixed-full | 14.1% | 19.6% | 0.64 | 31.6% | 4.33% | 0.063 | 2.9% | 0.92 | 4.79 | 1.00 |
| har-band-fixed-shrunk | 13.5% | 16.6% | 0.69 | 24.3% | 3.73% | 0.051 | 4.5% | 0.80 | 6.70 | 0.74 |
| har-quintile-proportional-full | 15.5% | 22.0% | 0.64 | 36.7% | 4.78% | 0.081 | 2.1% | 0.98 | 1.98 | 1.36 |
| har-quintile-proportional-shrunk | 14.1% | 20.1% | 0.62 | 35.0% | 4.27% | 0.064 | 2.4% | 0.94 | 4.18 | 1.04 |
| har-quintile-fixed-full | 12.7% | 18.3% | 0.60 | 31.8% | 4.12% | 0.057 | 2.6% | 0.87 | 6.70 | 0.85 |
| har-quintile-fixed-shrunk | 12.7% | 18.3% | 0.60 | 31.8% | 4.12% | 0.057 | 2.6% | 0.87 | 6.70 | 0.85 |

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

- Sharpe minus plain scaler: -0.03 [-0.06, -0.00], one-sided p 0.982
- MaxDD minus plain scaler: 0.0% [-1.5%, 2.5%], p(improves) 0.608
- Sharpe minus buy-and-hold: 0.02 [-0.08, 0.10], one-sided p 0.464
- Spanning alpha vs buy-and-hold: -0.63%/yr [-1.98%, 0.44%], one-sided p 0.890 (191 months)

## Multiple testing (registered grid)

- Variants: 16; effective (clustered at ρ>0.95): 1; months: 191
- Primary Sharpe 0.84; best variant `ewma-band-fixed-shrunk` at 0.91
- Expected max Sharpe from noise: 0.08 at N=16, 0.00 at N=1
- PSR (primary vs 0): 0.999; DSR at N: 0.998; DSR at N_eff: 0.999
- MinTRL to reject zero skill at 95%: 4.1 years

Total-return PSR/DSR above mostly measure index beta. The inference that matters is on the **active return over the plain scaler**:
- Primary active Sharpe -0.61; best active variant `har-band-proportional-full` at -0.19; expected max active Sharpe from noise 0.30 at N=16
- Active PSR 0.000; active DSR 0.000; MinTRL for the active return inf years
- CSCV: PBO 0.416 over 3000 splits; degradation slope -1.04; P(OOS<0) 0.002

Sharpe is reported, not used as the pass criterion: on this sample the best of 16 noise variants would show a Sharpe near the expected-max figure above. The pass criteria are the risk metrics at the top of this page.
