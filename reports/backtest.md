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
| fc_har | 3223 | 0.450 | 0.471 | 1.26 | 0.265 | 0.723 |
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
| har-band-proportional-full | 18.4% | 21.1% | 0.90 | 35.6% | 4.87% | 0.098 | 8.0% | 1.00 | 0.11 | n/a |
| har-band-proportional-shrunk | 18.1% | 20.5% | 0.91 | 36.5% | 4.64% | 0.089 | 8.2% | 1.00 | 0.57 | 1.73 |
| har-band-fixed-full | 18.6% | 20.4% | 0.94 | 35.6% | 4.58% | 0.086 | 8.8% | 1.00 | 0.16 | n/a |
| har-band-fixed-shrunk | 16.0% | 19.1% | 0.87 | 41.1% | 4.28% | 0.073 | 7.5% | 0.97 | 2.72 | 1.25 |
| har-quintile-proportional-full | 18.4% | 21.1% | 0.90 | 35.6% | 4.87% | 0.098 | 8.0% | 1.00 | 0.11 | n/a |
| har-quintile-proportional-shrunk | 18.1% | 20.5% | 0.91 | 36.5% | 4.64% | 0.089 | 8.2% | 1.00 | 0.57 | 1.73 |
| har-quintile-fixed-full | 16.0% | 15.8% | 1.02 | 27.5% | 3.37% | 0.053 | 9.9% | 0.86 | 5.28 | 0.73 |
| har-quintile-fixed-shrunk | 16.0% | 15.8% | 1.02 | 27.5% | 3.37% | 0.053 | 9.9% | 0.86 | 5.28 | 0.73 |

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
| har-band-proportional-full | 19.3% | 23.6% | 0.87 | 35.6% | 5.33% | 0.104 | 6.5% | 1.00 | 0.16 | n/a |
| har-band-proportional-shrunk | 18.8% | 22.8% | 0.87 | 36.5% | 5.02% | 0.092 | 6.9% | 0.99 | 0.85 | 1.73 |
| har-band-fixed-full | 19.7% | 22.6% | 0.91 | 35.6% | 4.91% | 0.089 | 7.7% | 0.99 | 0.23 | n/a |
| har-band-fixed-shrunk | 15.8% | 20.9% | 0.80 | 41.1% | 4.58% | 0.072 | 5.9% | 0.96 | 4.02 | 1.25 |
| har-quintile-proportional-full | 19.3% | 23.6% | 0.87 | 35.6% | 5.33% | 0.104 | 6.5% | 1.00 | 0.16 | n/a |
| har-quintile-proportional-shrunk | 18.8% | 22.8% | 0.87 | 36.5% | 5.02% | 0.092 | 6.9% | 0.99 | 0.85 | 1.73 |
| har-quintile-fixed-full | 15.8% | 16.3% | 0.98 | 27.5% | 3.36% | 0.050 | 9.4% | 0.80 | 7.23 | 0.73 |
| har-quintile-fixed-shrunk | 15.8% | 16.3% | 0.98 | 27.5% | 3.36% | 0.050 | 9.4% | 0.80 | 7.23 | 0.73 |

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
| har-band-proportional-shrunk | 16.6% | 14.7% | 1.12 | 16.3% | 3.37% | 0.056 | 11.0% | 1.00 | 0.00 | n/a |
| har-band-fixed-full | 16.6% | 14.7% | 1.12 | 16.3% | 3.37% | 0.056 | 11.0% | 1.00 | 0.00 | n/a |
| har-band-fixed-shrunk | 16.6% | 14.7% | 1.12 | 16.3% | 3.37% | 0.056 | 11.0% | 1.00 | 0.00 | n/a |
| har-quintile-proportional-full | 16.6% | 14.7% | 1.12 | 16.3% | 3.37% | 0.056 | 11.0% | 1.00 | 0.00 | n/a |
| har-quintile-proportional-shrunk | 16.6% | 14.7% | 1.12 | 16.3% | 3.37% | 0.056 | 11.0% | 1.00 | 0.00 | n/a |
| har-quintile-fixed-full | 16.3% | 14.6% | 1.11 | 16.3% | 3.37% | 0.057 | 10.9% | 1.00 | 1.20 | n/a |
| har-quintile-fixed-shrunk | 16.3% | 14.6% | 1.11 | 16.3% | 3.37% | 0.057 | 10.9% | 1.00 | 1.20 | n/a |

## Primary vs benchmarks (stationary block bootstrap, full sample)

- Sharpe minus plain scaler: -0.03 [-0.06, 0.00], one-sided p 0.960
- MaxDD minus plain scaler: -0.1% [-1.7%, 1.5%], p(improves) 0.518
- Sharpe minus buy-and-hold: 0.02 [-0.08, 0.12], one-sided p 0.364
- Spanning alpha vs buy-and-hold: -0.38%/yr [-1.63%, 0.68%], one-sided p 0.734 (189 months)

## Multiple testing (registered grid)

- Variants: 16; effective (clustered at ρ>0.95): 2; months: 189
- Primary Sharpe 1.01; best variant `ewma-band-fixed-shrunk` at 1.04
- Expected max Sharpe from noise: 0.09 at N=16, 0.03 at N=2
- PSR (primary vs 0): 1.000; DSR at N: 1.000; DSR at N_eff: 1.000
- MinTRL to reject zero skill at 95%: 3.0 years
- CSCV: PBO 0.741 over 3000 splits; degradation slope -0.97; P(OOS<0) 0.000

Sharpe is reported, not used as the pass criterion: on this sample the best of 16 noise variants would show a Sharpe near the expected-max figure above. The pass criteria are the risk metrics at the top of this page.
