# Pre-registration: Nasdaq-100 volatility-scaled exposure (leg A) and the variance-premium gate (leg B)

**Registered:** 27 September 2026, before any run on real data. The commit that first contains this document is the registration: `104268c7181fc214573578067e8e73eacebd7d26` (27 September 2026). The data caches in `data/raw/` were empty at registration.

**Change policy:** any change to a rule, parameter, grid, sample, cost model, metric or threshold below is a new registration. It must be logged in `DECISIONS.md` with the date, the reason, and whether out-of-sample results had been seen. A change made after out-of-sample results have been seen turns the affected test into an in-sample test, and the document must say so.

## 1. Hypotheses and economic rationale

**H-A (leg A).** Nasdaq-100 realised volatility is persistent and expected return does not scale proportionally with it (Moreira and Muir 2017). An unlevered rule that reduces exposure when forecast volatility exceeds its long-run level therefore lowers maximum drawdown, expected shortfall and volatility-of-volatility relative to (i) a plain inverse-volatility scaler on trailing realised volatility and (ii) buy-and-hold, at a Sharpe ratio that is not expected to differ from either. Sign: exposure falls as forecast volatility rises.

**H-B (premium gate).** The Nasdaq-100 option market prices variance above what is subsequently realised, as compensation for crash risk (Ilmanen 2011; Bollerslev, Tauchen and Zhou 2009), and the premium is not materially smaller than the S&P 500's. If H-B fails, no option leg is built. If it passes, a separate registration for leg B follows; nothing in this document authorises trading options.

Both hypotheses were written before the data were loaded. They preceded the code.

## 2. Data

| Series | Source | Notes |
|---|---|---|
| NDX close | FRED `NASDAQ100` | Price index; no dividends; applied identically to every variant |
| NDX OHLC | Stooq `^ndx`, fallback Yahoo `^NDX` | Parkinson range for the HAR daily variance proxy only |
| VXN | FRED `VXNCLS` from 2001-02-02, merged with Cboe `VXN_History.csv` | Implied vol for the HAR regressor, the leg B gate and the premium test |
| VIX | FRED `VIXCLS` | S&P comparison in the premium test |
| S&P 500 close | Stooq `^spx`, fallback Yahoo `^GSPC` | S&P comparison only |
| 3-month bill | FRED `DTB3` | Cash return on the unexposed fraction |
| PUT, BXNT, BXN | Cboe daily CSVs | Switch test only |

Sample start 2001-02-02 (first VXN). Evaluation start 2011-01-03 (ten-year minimum history for the long-run volatility). In-sample label 2011 to 2017, out-of-sample label 2018 onward; nothing is fitted on either, and the labels exist so that the two halves are always reported separately. Raw closes are cached and committed; caches are merged, never truncated, so a vendor's later truncation cannot change history. The sample will not be changed.

## 3. Rules

**Volatility measurement.** Trailing 21-day close-to-close realised variance, annualised, no mean removal. Forward target: realised volatility over t+1 to t+21.

**Primary forecaster (`ewma`).** Variance = max(EWMA(λ=0.93), EWMA(λ=0.97)) of squared daily log returns, annualised (Nasdaq's truVol convention). No fitted parameters.

**Alternate forecaster (`har`).** Log-HAR on the 1-, 5- and 22-day means of the daily variance proxy (squared close-to-close return; grid v1 used the Parkinson range where OHLC existed, changed after the first real-data run, see `DECISIONS.md`) plus log VXN², weighted least squares with weights 1/monthly RV, refit at each month end on an expanding window whose targets are fully realised (purged by 21 days), minimum 1,000 observations. The median forecast is used (no convexity adjustment).

**Long-run volatility σ_LR.** Expanding-window realised volatility of NDX, minimum ten years.

**Leg A exposure.** exposure_t = min(1, σ_target,t / forecast_t) in the high state, 1 otherwise, floored at 0. Evaluated daily at the close, held over the next session. No leverage.

**Primary variant.** `ewma-band-proportional-full`: forecaster ewma; high state when forecast > σ_LR; proportional cut; σ_target = σ_LR. This is min(1, σ_LR / forecast), continuous at the boundary.

**Sensitivity grid (16 variants, all reported in full).**

| Dimension | Values |
|---|---|
| forecaster | ewma, har |
| state | band (forecast > σ_target), quintile (forecast above the 80th percentile of its own expanding distribution, three-year minimum) |
| depth | proportional (σ_target / forecast), fixed (0.5 in the high state) |
| target | full (σ_target = σ_LR), shrunk (σ_target = 0.8 σ_LR, the Kan-Zhou style shrinkage) |

**Benchmarks.** (i) Plain scaler: min(1, σ_LR / trailing 21-day RV). (ii) Buy-and-hold.

**Contract rounding.** Target contracts = weight × NAV(USD) / (2 × index level), rounded to nearest. The rounding is the no-trade band. The unrounded weight and the rounding error are reported as outcome-neutral observables. Default illustrative NAV £150,000 at 1.30 USD/GBP; the live NAV replaces it.

**Leg B gate (registered, not traded).** Calm = primary forecast < σ_LR and VXN < its expanding median (three-year minimum). Used only in the switch test.

**Trend gate.** Not part of this registration. If tested, it is a separate 2×2 registration.

## 4. Accounting and costs

r_t = w_{t-1} r^{NDX}_t + (1 − w_{t-1}) cash_t − |w_t − w_{t-1}| × 1.0 bp − w_{t-1} × 2 bp / 252.

The 1.0 bp per unit turnover is above the computed 0.3 bp for MNQ (one-tick spread, about $0.61 per side commission); the 2 bp per year covers four rolls. Realised cost per trade is a monitored quantity live; the registered assumption is breached at 1.5 times.

## 5. Validation design

- Full-sample, in-sample-label and out-of-sample-label metrics for every variant and benchmark.
- Stationary block bootstrap (mean block 21 days, 2,000 draws; 500 for the pairwise comparisons) for the Sharpe difference and the maximum-drawdown difference between the primary and each benchmark, one-sided.
- Spanning regression of monthly primary excess returns on buy-and-hold excess returns, alpha with a block-bootstrap one-sided p-value.
- Multiple testing over the grid: PSR, expected maximum Sharpe of N and N_eff noise trials (N_eff = clusters at ρ > 0.95), DSR at both counts, MinTRL, and CSCV probability of backtest overfitting with S = 16 blocks on monthly returns.
- Forecast quality: R² of log forecast against log forward RV (identity and OLS), bias and QLIKE, for trailing RV, ewma, har and VXN.

## 6. Pass criteria for leg A (primary versus plain scaler, full sample)

1. Maximum drawdown lower.
2. Daily 99 per cent expected shortfall lower.
3. Volatility-of-volatility (standard deviation of rolling 21-day realised vol) lower.
4. Realised volatility during reduced-exposure days, divided by the mean σ_target on those days, inside [0.75, 1.25].

Sharpe, CER (γ = 5), spanning alpha, PSR, DSR and PBO are reported and are not pass criteria. A Sharpe shortfall against either benchmark does not fail the leg; a Sharpe excess does not pass it. On this sample the expected best-of-16 Sharpe from noise is about 0.36 (annualised, computed from the DSR formula), so no Sharpe criterion would be informative.

## 7. Prior for live monitoring

Annualised Sharpe of the primary: normal, mean equal to the full-sample backtest Sharpe after the Bonferroni haircut at N_eff trials, standard deviation equal to the cross-variant dispersion of Sharpe from the grid, floored at 0.3. Updated monthly by normal-normal conjugacy from the live record. Maximum drawdown prior: the backtest's, not haircut (Wiecki et al.: risk transfers, return does not).

## 8. Incubation

Six months on a paper account, starting only after (i) this registration, (ii) the account decision (a standing NDX exposure of at least £100,000, without which the rule is binary and is not run), and (iii) a broker connection with the six operational gates in section 10. The window is a falsification window. Promotion criteria, all process-based:

- realised volatility within [0.75, 1.25] of target on reduced days;
- turnover within the registered grid's range;
- realised cost per trade within 1.5 times the assumed cost;
- rounding-error series consistent with the backtest at the live NAV;
- no reconciliation lock left unexplained;
- no drawdown beyond the cutoff in section 9.

A raw Sharpe shortfall over six months is not evidence and is registered as not being evidence.

## 9. Sizing and kill rules

- Leverage cap 1.0. At Sharpe 0.4 and 20 per cent volatility, full Kelly is 2.0×, so the cap is half Kelly; no further shrinkage is applied to the position. The `shrunk` grid variant carries the Kan-Zhou style 0.8 factor as a sensitivity.
- Override file `state/override.json`: multiplier in [0, 1], reduce-only, no-trade. Changing it is a commit, not a code change.
- Hard cutoff on live drawdown: 20 per cent × √max(1, months/12) (Van Hemert et al.), i.e. 20 per cent in year one, 28 at two years, 35 at three, 45 at five. A healthy Sharpe-0.5 strategy trips this with material probability; that is accepted and stated.
- CUSUM on monthly excess return over the plain scaler, standardised by the registered target volatility, reference k = 0.25 (annualised IR units), threshold calibrated by simulation to a false alarm once per 84 months for an IR of 0.5. An alarm triggers investigation and at most a multiplier reduction, never automatic termination.
- Process kill: any breach of the volatility, turnover or cost bands above.
- Giacomini-Rossi forecast-breakdown test on the forecaster quarterly; a component that trips both this and the CUSUM is suspended to a registered state, not re-weighted.

## 10. Operational defaults (for the paper and live stages)

1. Stale-data abort: latest NDX close within four business days; no move above 8× the trailing-year mean absolute move; VXN present. Failure stops the run without a position change.
2. Reconcile-and-lock: read broker positions and open orders first; any mismatch with `state/target.json` writes a lock and stops.
3. Override file read before sizing.
4. Hard limits on contracts and notional; at most one net order per instrument per run, with a deterministic client order id from date and instrument.
5. Flat-if-unsure means submit nothing on any exception; on a missed run, hold the position and alert; never liquidate on ambiguous information.
6. Quarterly roll is manual and diarised; it is not in the automated path.

The current pipeline implements 1, 3 and the target file; 2, 4, 5 and 6 require the broker connection and are implemented at the paper stage.

## 11. Premium test (gate for leg B)

Carr-Wu log(RV_{t+1..t+21} / VXN_t²) on non-overlapping monthly windows from 2010-01-01, and the same for the S&P 500 with VIX. Stationary block bootstrap (mean block 3 months, 2,000 draws).

Pass if, and only if:
1. NDX mean log ratio < 0 with p < 0.05 (2010 to date);
2. the sign holds in both sub-periods, 2010 to 2019 and 2020 to date;
3. NDX mean log ratio ≤ 0.7 × the S&P 500's mean log ratio (the Nasdaq premium at least 70 per cent of the S&P's).

The switch test on PUT, BXNT and BXN (in the index when the gate read calm at the prior month end, cash otherwise) is reported for information; it is not a pass criterion because it tests at-the-money monthly writing on a different index or a different structure.

## 12. Trial log

`docs/TRIAL_LOG.csv` receives one row per variant per distinct data snapshot and grid version. Any variant run outside the grid, including exploratory ones, must be appended there with its Sharpe before it is discussed. The DSR is computed from the count in that file.

## 13. What would count as failure

Leg A fails if any of criteria 1 to 3 in section 6 fails on the full sample, or if criterion 4 fails and the reason is not a data defect. Failure is published in `reports/backtest.md` and this document is not amended to rescue it. H-B fails on any of the three criteria in section 11, and the option leg is then not built.

---

# Registration 2 (28 September 2026): successor live rule for leg A

**Status of registration 1.** Its primary, `ewma-band-proportional-full`, failed criterion 1 of section 6 on the run of record of 27 September 2026 (maximum drawdown tied with the plain scaler at 32.6%). Registration 1 is not amended. Its grid remains in the reports as sensitivity analysis and its trial log is kept.

**Live rule.** exposure_t = min(1, σ_LR,t / RV21,t), where RV21 is trailing 21-day close-to-close realised volatility and σ_LR the expanding-window realised volatility with a ten-year minimum. No forecaster. No fitted parameters. Leverage cap 1. Contract rounding as in section 3.

**Why this rule.** It is the benchmark the forecaster could not beat; it has no free parameters; and on 2011 to 2026 it improved on buy-and-hold on every registered risk metric (maximum drawdown 32.6% vs 35.6%, ES99 4.17% vs 4.87%, vol-of-vol 0.070 vs 0.100, Sharpe 0.85 vs 0.81, CER(γ=5) 7.2% vs 6.1%). **Those figures are in-sample for this registration**, because the rule was chosen after they were seen. Nothing in this registration claims them as out-of-sample evidence.

**Hypothesis for the forward record.** Relative to buy-and-hold, the live rule lowers maximum drawdown, ES99 and vol-of-vol at a Sharpe ratio not lower by more than 0.1. This is testable only as the forward record accumulates; the minimum track record for the active return is decades, so the forward record is judged on the process metrics of section 8 and the kill rules of section 9, with buy-and-hold as the CUSUM benchmark.

**Forward record.** Starts with the session of 28 September 2026 (the first close after this registration). `reports/live.md` recomputes it daily from committed closes at the registered accounting (section 4); the daily `state/target.json` commits are the audit trail of each decision. Monitoring: process bands after 40 sessions, CUSUM against buy-and-hold after 60 sessions, drawdown cutoff 20% × √max(1, months/12) from the first session.

**Deeper-cut variants.** `ewma-band-fixed-shrunk` and the other fixed-depth variants reach lower drawdowns (19.5% to 28%) at lower return. They are not the live rule. A later change to a deeper cut would be a choice of risk appetite, registered as such, not a backtest result.

**Everything else** (data, accounting, incubation, sizing, operational defaults, premium test, trial log, change policy) is unchanged from registration 1.

---

# Registration 3 (drafted 21 December 2026): fixed-depth cut as a forward shadow rule

**Status.** This registration takes effect when it is merged to `main`. Until then it is a draft and any part of it may change. It adds a shadow track. It does not change registration 2: the live rule, its forward record, its monitoring, `state/target.json` and the contract target are as before. The shadow rule is never sized, never written to `state/target.json` and never sent to a broker.

**Shadow rule.** `ewma-band-fixed-shrunk` from the registration 1 grid, with its parameters unchanged:

exposure_t = 0.5 if EWMA_t > 0.8 × σ_LR,t, otherwise 1.

EWMA_t is the section 3 forecaster, the square root of max(EWMA(λ=0.93), EWMA(λ=0.97)) of squared daily log returns, annualised. σ_LR,t is the expanding-window realised volatility with a ten-year minimum. Accounting and costs are those of section 4. There is no other variant, no fallback variant and no fitted parameter.

**How it was chosen, and what that costs.** It was picked after its history had been seen, as the grid variant with the lowest maximum drawdown. On the run of record of 27 September 2026 it had a maximum drawdown of 19.5% at 14.7% a year and a Sharpe of 0.88; the daily run of 21 December 2026 gives 19.5%, 13.9% and 0.83. It is one of 16 variants, run under two grid versions, all in `TRIAL_LOG.csv`. The CSCV probability of backtest overfitting across the grid was 0.44 on the run of record, so choosing the best variant from this grid is close to a coin toss. **All history to the start date below is in-sample for this registration**, including the sessions since 28 September 2026, because the daily backtest has been publishing this variant's results throughout. No new historical run was made to write this registration.

**Hypothesis (H-D).** Cutting to a fixed half exposure at a lower volatility threshold reduces drawdown and tail loss by more than holding less exposure would. The second half of that sentence is the test. Over the backtest the shadow rule held 0.83 of full exposure on average and the plain scaler 0.96. A rule that holds less will usually show a lower drawdown, a lower ES99 and a lower vol-of-vol whether or not its timing is any good, so beating the plain scaler on those metrics is not enough.

**Benchmarks.**

1. The plain scaler (the live rule of registration 2).
2. The **exposure-matched scaler**: c × the plain scaler's weight, capped at 1, where c is the shadow rule's mean held exposure divided by the plain scaler's, both over the forward window to date. It holds the same average exposure as the shadow rule before the cap binds, and differs only in when it holds it. c is known only after the fact, so this is a yardstick and not a tradeable rule, and its past daily returns are restated as c moves. It has not been run on history and will not be.

**Forward record.** The first session is **4 January 2027**, whose return is earned on the weight decided at the close of 31 December 2026. Only sessions from that date count. If this registration is merged after the close of 31 December 2026, the start date must first be moved to a session that follows the merge. `reports/shadow.md` recomputes the record daily from committed closes.

**Reviews.** At the last session of 2027, and if needed of 2028 and 2029. Figures printed between reviews are readings, not verdicts, and no decision is taken on them except the drawdown kill below.

**Informative window.** A calm year cannot test a rule for turbulent ones. A review reaches a verdict only if, since the start date, the plain scaler's maximum drawdown has reached 10% and the shadow rule has held reduced exposure for at least 60 sessions. Otherwise the review is inconclusive and the track runs to the next one. If the 2029 review is still inconclusive, the track is closed as unresolved.

**Success criteria (all five, over the whole forward window).**

1. Maximum drawdown lower than the plain scaler's.
2. ES99 lower than the plain scaler's.
3. Vol-of-vol lower than the plain scaler's.
4. Maximum drawdown lower than the exposure-matched scaler's.
5. ES99 lower than the exposure-matched scaler's.

A tie is a fail, as in registration 1. Sharpe, return, CER and turnover are reported and are not criteria.

**Kill criteria.**

1. At any session, drawdown from the running peak (the starting value included) above 20% × √max(1, months/12), tested against the cutoff in force on that session. A breach is permanent: the cutoff's later growth does not undo it.
2. At an informative review, failure of any success criterion.

A killed rule is closed, not re-tuned. Trying another depth or threshold is a new registration with a new start date.

**Process readings, not kills.** Section 9 makes a breach of the volatility and turnover bands a process kill. That is not carried over, because this rule does not target volatility: at half exposure its realised volatility is half the index's, whatever that is. The following are printed and flagged only: realised volatility on reduced sessions against the rule's own target of 0.8 × σ_LR, band [0.75, 1.25], from 60 reduced sessions; and annual turnover against the registration 1 grid's highest value, 4.86. The published backtest ratio of 0.65 is measured against σ_LR; against the rule's own target it is about 0.81. The CUSUM is not run for this track.

**What a pass would mean.** One year holds about three observations beyond the 99% quantile and usually one main drawdown, so passing is weak evidence and could easily be luck. A pass does not promote the rule. It allows the owner to consider a deeper cut as a choice of risk appetite, under a further registration, which is the position already taken in registration 2. A failure is more useful: it closes the best lead left in the grid.

**Everything else** is unchanged from registrations 1 and 2.

---

# Registration 4 (drafted 22 December 2026): 2×2 test of a 10-month trend gate

**Status.** This registration takes effect when it is merged to `main`. Until then it is a draft and any part of it may change. No trend-gate return, drawdown or signal has been computed on Nasdaq-100 data to write it. It is a one-off historical test. It does not change registrations 2 or 3: the live rule, both forward records, their monitoring and `state/target.json` are as before.

**Question (H-E).** Does moving to cash when the index is below its 10-month average reduce drawdown by more than the volatility scaler already does, and by more than simply holding less? The mechanism is the slow bear market: prices grind down for a year or more without volatility staying far above its long-run level, so the scaler stays close to fully invested.

**Prior.** Modest. Faber reports the 10-month rule halving the S&P 500's maximum drawdown over 1901 to 2012, in sample. Zakamulin's out-of-sample tests find reported timing performance highly overstated, with many false signals and an advantage mainly in bear markets ([2014](https://ideas.repec.org/a/pal/assmgt/v15y2014i4d10.1057_jam.2014.25.html), [2015](https://papers.ssrn.com/abstract=2677212)). Huang, Li, Wang and Zhou find little evidence of time-series momentum asset by asset ([2020](https://alphaarchitect.com/2020/03/30/an-empirical-challenge-for-trend-following/)). Volatility scaling itself adds some time-series momentum ([Harvey et al. 2018](https://people.duke.edu/~charvey/Research/Published_Papers/P135_The_impact_of.pdf)), so the two rules overlap. The expected outcome is a fail.

**Trend gate.** At the last session of each calendar month, g = 1 if the NDX close is above the mean of the last ten month-end closes, that close included; otherwise g = 0. A tie is 0. The state is held from the next session to the last session of the following month. When g = 0 the whole position is in bills. There is one lookback, one rebalance day and one depth. Other lookbacks, daily checks, partial cuts and the Daniel-Moskowitz bear state are not run, before or after the result.

**The 2×2.**

| | Gate off | Gate on |
|---|---|---|
| **Scaler off** | Buy-and-hold: 1 | Gate only: g |
| **Scaler on** | Plain scaler (live rule): min(1, σ_LR / RV21) | **Primary:** g × min(1, σ_LR / RV21) |

The scaler is evaluated daily and the gate monthly. Accounting and costs are those of section 4. The verdict rests on the primary against the plain scaler. The gate-only cell and the interaction, (primary − plain scaler) − (gate only − buy-and-hold) in maximum drawdown and ES99, are reported and cannot rescue a fail.

**Exposure-matched scaler.** As in registration 3: c × the plain scaler's weight, where c is the primary's mean held exposure divided by the plain scaler's over the same window. Here c is at most 1, so average exposure matches exactly. It is a yardstick and not a tradeable rule.

**Windows.** Both use the cached data in commit `950894c`, ending 18 December 2026. Later sessions are not added.

| Window | Evaluated | History used for σ_LR | Status |
|---|---|---|---|
| A | 2 January 1996 to 31 December 2010 | from 2 January 1986 | No rule has been evaluated on it in this repository. Not blind: the 2000 to 2002 and 2008 bear markets are common knowledge, and published trend results cover them |
| B | 3 January 2011 to 18 December 2026 | from 2 February 2001, so the scaler is exactly the live rule | Opened. The scaler, buy-and-hold and 16 grid variants have been published on it since 27 September 2026. The gate has not been run on it |

Window A is a departure from section 2, which fixed the sample for registration 1. It is added because `PROFITABLE_MODEL_BUILDING.md` places the case the gate is meant for in 2000 to 2002 and says 2022 was not one. A test on window B alone might contain no example of what it is testing. Window A is a price index with no futures equivalent for most of its length, and the 1.0 bp cost is optimistic for it; results at 10 bp are reported beside it. Its σ_LR includes the 1987 crash, which raises the scaler's threshold in the 1990s.

**Pass criteria. All must hold; a tie is a fail.**

In window A and in window B separately, the primary has:

1. a lower maximum drawdown than the plain scaler;
2. a lower ES99 than the plain scaler;
3. a lower maximum drawdown than the exposure-matched scaler;
4. an annualised return no more than 1.0 percentage point below the exposure-matched scaler's.

Across both windows:

5. a bootstrap p-value of at most 0.05 for T, the average over the two windows of log(primary maximum drawdown / exposure-matched maximum drawdown).

**Bootstrap for criterion 5.** For each window, the daily NDX and bill returns, σ_LR history included, are resampled together with the stationary block bootstrap (mean block 21 days, 2,000 draws, seed 20260927). The windows are resampled independently. The gate, the scaler, c and the drawdowns are recomputed on every resampled path, on the original calendar. The p-value is (1 + the number of draws with T at or below the observed T) / 2,001. Resampling keeps the average return and most short-run volatility clustering and breaks up trends longer than about a month, so it asks whether the gate did better than it would without long trends. Rotating the observed signal in time was considered and rejected: a gate that sells after falls lowers drawdown somewhat even when prices have no trend, and rotation would credit that to timing.

**How often these criteria pass by luck.** Checked on simulated prices only, 1,000 histories per row, by `tools/reg4_calibration.py`, which reads no market data. The no-trend prices have a constant drift. The bear-market prices add 15-month bears at −40% a year, about one every eight years.

| Criteria | Pass with no trend | Pass with slow bears |
|---|---|---|
| Lower maximum drawdown and ES99 than the scaler, window B only | 78% | 91% |
| Criteria 1 to 3, both windows | 18% | 57% |
| **All five** | **8%** | **46%** |

- The simplest form of the test, drawdown and ES against the scaler, passes about four times in five when there is nothing to find. That is why criteria 3 to 5 exist.
- Criterion 2 was met in every simulated history. It is kept as a guard against harm and carries no evidence.
- ES99 against the exposure-matched scaler, used in registration 3, is **not** a criterion here. An all-or-nothing gate leaves most sessions at the scaler's full weight, so it lost that comparison in at least 99% of simulated windows, with or without bears. It is reported.
- The bootstrap alone rejects 13% of the time at a nominal 5% in the no-trend world, because 21-day blocks do not preserve all volatility persistence. Read its p-value as optimistic.
- Even with a real effect of the size simulated, the test fails more often than it passes. A fail is not proof that the gate does nothing.

These rates depend on the simulated prices and are a guide, not an estimate for the Nasdaq-100.

**Trial count.** The 16 grid variants were run under two grid versions, giving 32 trials, and the plain scaler is one more. This test adds two rules, gate only and the primary, so N = 35 on window B. On window A this repository's count is 2, but the lookback comes from a literature that searched many. DSR on the primary's active return over the plain scaler is reported at N = 35 for window B, with trial dispersion taken from the 16 current grid variants and the two new rules. It is not a criterion. Both new rules are appended to `TRIAL_LOG.csv` for each window, under their own grid version, before the result is discussed.

**Also reported, not criteria.** For all four cells and the matched scaler, per window: return, volatility, Sharpe, CER (γ = 5), vol-of-vol, mean exposure, turnover, number of gate switches, share of months out, and bootstrap intervals for the maximum-drawdown and ES99 differences. Drawdowns are also shown for the 2000 to 2002, 2007 to 2009, 2020 and 2022 falls, as description only: with about four episodes, no claim is made from any one of them.

**What a historical pass can and cannot show.**

- It can show that the gate would have cut the main drawdowns of two separate periods by more than holding less would have, at a limited cost in return.
- It cannot be out-of-sample evidence. Window B has been open since September, the outcome of window A's bear markets is known to everyone, and the idea was picked up knowing both.
- It rests on a handful of bear markets. Thirty years of daily data do not change that.
- It cannot show that returns can be predicted.

**What follows.**

- **Pass:** the gate becomes eligible for a forward shadow track, under a further registration with its own start date and criteria. The live rule does not change.
- **Fail, including a pass in one window only:** the trend gate is closed. Another lookback, depth or signal is not tried on this history.

**Running it.** After the merge, the test is written as its own command, outside the daily run, and checked on synthetic data. That code is committed before it first touches market data. It is then run once and the result published in `reports/trendgate.md` and `DECISIONS.md`, whatever it is. A rerun is allowed only for a coding or data defect, with both results published.

**Everything else** is unchanged from registrations 1 to 3.
