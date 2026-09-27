# Leg A backtest

Sample 2011-01-03 onward on the Nasdaq-100 price index; cash earns the 3-month bill; cost 1.0 bp per unit turnover plus 2.0 bp/yr roll. Primary variant `ewma-band-proportional-full`. Benchmarks: plain 1/σ scaler on trailing 21-day RV with the same cap, and buy-and-hold.

## Pass criteria (registered): primary vs plain scaler, full sample

- maxdd_better_than_plain_scaler: **True**
- es99_better_than_plain_scaler: **True**
- vol_of_vol_better_than_plain_scaler: **True**
- realised_to_target_in_band_when_reduced: **True**
- realised_to_target_reduced_value: **1.027**
- ALL_PASS: **True**

## Volatility forecast quality (log forecast vs log forward 21-day RV)

| Forecaster | n | R² identity | R² OLS | slope | bias (log) | QLIKE |
|---|---|---|---|---|---|---|
| rv21 | 3935 | 0.144 | 0.329 | 0.57 | 0.002 | 0.431 |
| fc_ewma | 3935 | 0.229 | 0.322 | 0.65 | -0.105 | 0.360 |
| fc_har | 3223 | 0.450 | 0.456 | 1.13 | 0.027 | 0.345 |
| vxn | 3935 | 0.476 | 0.477 | 1.03 | -0.196 | 0.263 |

## full

| Variant | Ann ret | Vol | Sharpe | MaxDD | ES99 (d) | Vol-of-vol | CER γ=5 | Avg exp | Turnover | Real/target (reduced) |
|---|---|---|---|---|---|---|---|---|---|---|
| **ewma-band-proportional-full** | 16.2% | 18.3% | 0.91 | 32.6% | 4.03% | 0.068 | 8.3% | 0.96 | 1.11 | 1.03 |
| bench-plain-scaler | 17.0% | 18.6% | 0.94 | 32.6% | 4.14% | 0.069 | 8.8% | 0.96 | 1.09 | 1.07 |
| bench-buy-hold | 17.8% | 21.0% | 0.89 | 35.6% | 4.87% | 0.100 | 7.6% | 1.00 | 0.00 | n/a |
| ewma-band-proportional-shrunk | 15.4% | 16.7% | 0.94 | 27.9% | 3.61% | 0.054 | 8.7% | 0.91 | 1.68 | 0.81 |
| ewma-band-fixed-full | 14.8% | 16.6% | 0.92 | 24.1% | 3.84% | 0.057 | 8.4% | 0.90 | 2.25 | 0.78 |
| ewma-band-fixed-shrunk | 13.9% | 15.0% | 0.94 | 19.4% | 3.32% | 0.049 | 8.5% | 0.83 | 2.44 | 0.64 |
| ewma-quintile-proportional-full | 16.0% | 18.7% | 0.89 | 36.3% | 4.16% | 0.071 | 7.9% | 0.97 | 1.27 | 1.12 |
| ewma-quintile-proportional-shrunk | 15.4% | 18.1% | 0.88 | 37.0% | 4.07% | 0.066 | 7.8% | 0.95 | 1.86 | 0.98 |
| ewma-quintile-fixed-full | 15.4% | 18.0% | 0.88 | 37.5% | 4.16% | 0.067 | 7.8% | 0.94 | 2.12 | 0.97 |
| ewma-quintile-fixed-shrunk | 15.4% | 18.0% | 0.88 | 37.5% | 4.16% | 0.067 | 7.8% | 0.94 | 2.12 | 0.97 |
| har-band-proportional-full | 17.6% | 20.2% | 0.91 | 37.0% | 4.50% | 0.085 | 8.1% | 0.99 | 1.01 | 1.46 |
| har-band-proportional-shrunk | 16.5% | 18.7% | 0.91 | 35.7% | 4.08% | 0.070 | 8.3% | 0.96 | 2.61 | 1.05 |
| har-band-fixed-full | 15.6% | 18.7% | 0.87 | 38.2% | 4.20% | 0.070 | 7.5% | 0.96 | 3.26 | 1.09 |
| har-band-fixed-shrunk | 14.9% | 16.4% | 0.93 | 30.6% | 3.76% | 0.056 | 8.5% | 0.88 | 5.44 | 0.79 |
| har-quintile-proportional-full | 17.6% | 20.2% | 0.91 | 37.0% | 4.50% | 0.085 | 8.1% | 0.99 | 1.01 | 1.46 |
| har-quintile-proportional-shrunk | 16.6% | 18.7% | 0.91 | 35.6% | 4.09% | 0.070 | 8.4% | 0.96 | 2.53 | 1.06 |
| har-quintile-fixed-full | 16.2% | 15.9% | 1.02 | 29.6% | 3.45% | 0.056 | 10.0% | 0.86 | 5.67 | 0.70 |
| har-quintile-fixed-shrunk | 16.2% | 15.9% | 1.02 | 29.6% | 3.45% | 0.056 | 10.0% | 0.86 | 5.67 | 0.70 |

## OOS

| Variant | Ann ret | Vol | Sharpe | MaxDD | ES99 (d) | Vol-of-vol | CER γ=5 | Avg exp | Turnover | Real/target (reduced) |
|---|---|---|---|---|---|---|---|---|---|---|
| **ewma-band-proportional-full** | 17.1% | 20.1% | 0.89 | 32.6% | 4.26% | 0.067 | 7.8% | 0.93 | 1.70 | 1.01 |
| bench-plain-scaler | 18.4% | 20.5% | 0.93 | 32.6% | 4.42% | 0.069 | 8.5% | 0.94 | 1.74 | 1.07 |
| bench-buy-hold | 19.7% | 24.0% | 0.87 | 35.6% | 5.43% | 0.112 | 6.4% | 1.00 | 0.00 | n/a |
| ewma-band-proportional-shrunk | 15.9% | 17.8% | 0.92 | 27.9% | 3.80% | 0.053 | 8.4% | 0.86 | 2.47 | 0.80 |
| ewma-band-fixed-full | 15.3% | 17.6% | 0.90 | 24.1% | 4.10% | 0.059 | 8.1% | 0.84 | 2.87 | 0.77 |
| ewma-band-fixed-shrunk | 14.1% | 15.7% | 0.92 | 19.4% | 3.55% | 0.053 | 8.3% | 0.74 | 3.67 | 0.66 |
| ewma-quintile-proportional-full | 16.8% | 20.5% | 0.86 | 36.3% | 4.40% | 0.071 | 7.1% | 0.94 | 1.96 | 1.10 |
| ewma-quintile-proportional-shrunk | 15.8% | 19.6% | 0.85 | 37.0% | 4.27% | 0.064 | 7.0% | 0.92 | 2.85 | 0.95 |
| ewma-quintile-fixed-full | 15.8% | 19.5% | 0.85 | 37.5% | 4.42% | 0.067 | 7.1% | 0.90 | 3.21 | 0.94 |
| ewma-quintile-fixed-shrunk | 15.8% | 19.5% | 0.85 | 37.5% | 4.42% | 0.067 | 7.1% | 0.90 | 3.21 | 0.94 |
| har-band-proportional-full | 18.1% | 22.3% | 0.86 | 37.0% | 4.86% | 0.087 | 6.7% | 0.99 | 1.49 | 1.46 |
| har-band-proportional-shrunk | 16.6% | 20.3% | 0.86 | 35.7% | 4.30% | 0.069 | 7.1% | 0.94 | 3.81 | 1.05 |
| har-band-fixed-full | 15.1% | 20.3% | 0.79 | 38.2% | 4.50% | 0.070 | 5.8% | 0.94 | 4.71 | 1.08 |
| har-band-fixed-shrunk | 14.4% | 17.2% | 0.87 | 30.6% | 3.93% | 0.055 | 7.5% | 0.83 | 7.92 | 0.78 |
| har-quintile-proportional-full | 18.1% | 22.3% | 0.86 | 37.0% | 4.86% | 0.087 | 6.7% | 0.99 | 1.49 | 1.46 |
| har-quintile-proportional-shrunk | 16.6% | 20.4% | 0.86 | 35.6% | 4.31% | 0.069 | 7.1% | 0.95 | 3.74 | 1.06 |
| har-quintile-fixed-full | 16.1% | 16.4% | 0.99 | 29.6% | 3.48% | 0.054 | 9.6% | 0.80 | 7.81 | 0.70 |
| har-quintile-fixed-shrunk | 16.1% | 16.4% | 0.99 | 29.6% | 3.48% | 0.054 | 9.6% | 0.80 | 7.81 | 0.70 |

## IS

| Variant | Ann ret | Vol | Sharpe | MaxDD | ES99 (d) | Vol-of-vol | CER γ=5 | Avg exp | Turnover | Real/target (reduced) |
|---|---|---|---|---|---|---|---|---|---|---|
| **ewma-band-proportional-full** | 15.0% | 15.8% | 0.96 | 16.3% | 3.54% | 0.060 | 9.0% | 0.99 | 0.35 | 1.11 |
| bench-plain-scaler | 15.2% | 15.9% | 0.97 | 15.9% | 3.54% | 0.060 | 9.2% | 0.99 | 0.26 | 1.06 |
| bench-buy-hold | 15.5% | 16.2% | 0.97 | 16.3% | 3.70% | 0.066 | 9.2% | 1.00 | 0.00 | n/a |
| ewma-band-proportional-shrunk | 14.6% | 15.1% | 0.98 | 16.1% | 3.27% | 0.051 | 9.1% | 0.98 | 0.67 | 0.82 |
| ewma-band-fixed-full | 14.2% | 15.2% | 0.95 | 17.9% | 3.43% | 0.052 | 8.7% | 0.97 | 1.45 | 0.86 |
| ewma-band-fixed-shrunk | 13.5% | 14.0% | 0.97 | 16.3% | 3.03% | 0.043 | 8.7% | 0.94 | 0.87 | 0.58 |
| ewma-quintile-proportional-full | 15.1% | 16.0% | 0.96 | 16.4% | 3.64% | 0.063 | 8.9% | 1.00 | 0.40 | n/a |
| ewma-quintile-proportional-shrunk | 14.8% | 16.0% | 0.95 | 17.3% | 3.62% | 0.062 | 8.8% | 0.99 | 0.61 | n/a |
| ewma-quintile-fixed-full | 14.7% | 15.9% | 0.94 | 17.7% | 3.62% | 0.061 | 8.7% | 0.99 | 0.73 | n/a |
| ewma-quintile-fixed-shrunk | 14.7% | 15.9% | 0.94 | 17.7% | 3.62% | 0.061 | 8.7% | 0.99 | 0.73 | n/a |
| har-band-proportional-full | 16.6% | 14.7% | 1.12 | 16.3% | 3.37% | 0.056 | 11.0% | 1.00 | 0.00 | n/a |
| har-band-proportional-shrunk | 16.4% | 14.7% | 1.11 | 16.3% | 3.37% | 0.056 | 10.9% | 1.00 | 0.10 | n/a |
| har-band-fixed-full | 16.6% | 14.7% | 1.12 | 16.3% | 3.38% | 0.056 | 11.1% | 1.00 | 0.24 | n/a |
| har-band-fixed-shrunk | 16.0% | 14.5% | 1.09 | 17.5% | 3.38% | 0.054 | 10.6% | 1.00 | 0.24 | n/a |
| har-quintile-proportional-full | 16.6% | 14.7% | 1.12 | 16.3% | 3.37% | 0.056 | 11.0% | 1.00 | 0.00 | n/a |
| har-quintile-proportional-shrunk | 16.6% | 14.7% | 1.12 | 16.3% | 3.37% | 0.056 | 11.0% | 1.00 | 0.00 | n/a |
| har-quintile-fixed-full | 16.2% | 14.6% | 1.10 | 16.3% | 3.37% | 0.057 | 10.8% | 0.99 | 1.20 | n/a |
| har-quintile-fixed-shrunk | 16.2% | 14.6% | 1.10 | 16.3% | 3.37% | 0.057 | 10.8% | 0.99 | 1.20 | n/a |

## Primary vs benchmarks (stationary block bootstrap, full sample)

- Sharpe minus plain scaler: -0.03 [-0.06, 0.00], one-sided p 0.960
- MaxDD minus plain scaler: -0.1% [-1.7%, 1.5%], p(improves) 0.518
- Sharpe minus buy-and-hold: 0.02 [-0.08, 0.12], one-sided p 0.364
- Spanning alpha vs buy-and-hold: -0.38%/yr [-1.63%, 0.68%], one-sided p 0.734 (189 months)

## Multiple testing (registered grid)

- Variants: 16; effective (clustered at ρ>0.95): 2; months: 189
- Primary Sharpe 1.01; best variant `ewma-band-fixed-shrunk` at 1.04
- Expected max Sharpe from noise: 0.11 at N=16, 0.03 at N=2
- PSR (primary vs 0): 1.000; DSR at N: 1.000; DSR at N_eff: 1.000
- MinTRL to reject zero skill at 95%: 3.0 years

Total-return PSR/DSR above mostly measure index beta. The inference that matters is on the **active return over the plain scaler**:
- Primary active Sharpe -0.59; best active variant `har-band-proportional-full` at -0.35; expected max active Sharpe from noise 0.19 at N=16
- Active PSR 0.001; active DSR 0.000; MinTRL for the active return inf years
- CSCV: PBO 0.697 over 3000 splits; degradation slope -0.97; P(OOS<0) 0.000

Sharpe is reported, not used as the pass criterion: on this sample the best of 16 noise variants would show a Sharpe near the expected-max figure above. The pass criteria are the risk metrics at the top of this page.
