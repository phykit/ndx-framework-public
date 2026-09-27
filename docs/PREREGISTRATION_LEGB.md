# Pre-registration: leg B, sized short Nasdaq-100 put premium

**Registered:** 28 September 2026, before any option-chain data had been loaded or examined. The commit that first contains this document is the registration. Gate: the Nasdaq-100 variance-premium test passed on 27 September 2026 (`DECISIONS.md`), which is the precondition set in registration 1 for this document to exist.

**Change policy:** as in `PREREGISTRATION.md`. Any change after option-chain results have been seen is a new registration.

## 1. Hypothesis and economic rationale

**H-B1.** Systematic sale of a monthly, roughly 30-delta Nasdaq-100 put earns a positive net premium after realistic bid-ask and commission, because implied variance exceeds realised as compensation for crash risk (the premium test measured this at −0.45 in log terms for 2010 to 2026, negative in 79 per cent of months).

**H-B2.** Sizing the position by a volatility forecast (smaller when forecast volatility is high relative to its long-run level) lowers the strategy's maximum drawdown and expected shortfall relative to a constant-size sale at a return not materially lower, because the premium is thinnest, and the tail fattest, when ex-ante risk is rising (Cheng 2019). A binary switch was shown on 27 September 2026 to lower drawdown at a large cost to Sharpe on the Cboe PUT index; this registration tests continuous sizing instead.

Both hypotheses were written before any option chain was examined.

## 2. Data

- **Option chains:** QQQ end-of-day chains from the DoltHub `post-no-preference/options` database (`option_chain` table: date, expiration, strike, call/put, bid, ask, implied vol, delta), fetched through its public SQL API for the entry date of each cycle only, cached to `data/raw/legb_chains.csv` and committed. QQQ chains are the free proxy for XND and options on MNQ, which are the instruments that would be traded.
- **Settlement:** QQQ close on each expiry date (Stooq or Yahoo), cached.
- **Volatility inputs:** the leg A forecasts (`fc_har`, `fc_ewma`, `rv21`, `sigma_lr`) and VXN, as already computed.
- **Cash:** FRED `DTB3`.
- **Sample:** from the first month the chain data exist (expected 2019) to the latest complete cycle. The sample is short; this is stated up front and the inference is sized to it. No in-sample / out-of-sample split is possible with about 80 cycles; the registered criteria are the only protection against selection, and the grid is closed.

## 3. Rules

**Cycle.** One cycle per standard monthly expiry (third Friday). Entry at the close of the first trading day after the previous expiry; exit at expiry. Hold to expiry; no rolling of a losing position; no early close.

**Contract.** Sell one QQQ put with the expiry 25 to 35 calendar days from entry (the standard monthly), strike = the listed strike whose delta is closest to −0.30 at entry. If delta is unavailable, the strike closest to 7 per cent below spot.

**Prices.** Sold at the bid. Settlement at intrinsic value, max(K − S_T, 0), at the expiry close (QQQ options are physically settled; intrinsic settlement is the cash-equivalent and early assignment is assumed away, which is stated as a limitation). Commission 0.65 dollars per contract per side.

**Quote gate.** Skip the cycle (earn cash) if (ask − bid) / mid exceeds 8 per cent, or if bid is zero, or if no strike within 0.05 of the target delta exists.

**Capital.** Cash-secured: capital per contract = K × 100. Cycle return = (premium − commission − payoff) / (K × 100) plus the cash yield over the cycle. This is the Cboe PUT convention and the conservative one; a Reg-T margin view (premium + max(15% × S − OTM, 10% × K)) is reported for information.

**Sizing variants (the registered grid, one primary):**

| Id | Size at entry | Volatility measure |
|---|---|---|
| `B-const` | 1.0 (benchmark: unconditioned) | none |
| `B-har` (**primary**) | min(1, σ_LR / forecast) | log-HAR + VXN² forecast (`fc_har`) |
| `B-vxn` | min(1, σ_LR / VXN) | implied volatility |
| `B-rv` | min(1, σ_LR / RV21) | trailing realised volatility (the leg A live rule) |
| `B-switch` | 1 if forecast < σ_LR and VXN < its expanding median, else 0 | the registration-1 gate |

Size is read at the entry close and fixed for the cycle. Fractional size is allowed in the backtest; the contract-rounded version at one contract per £100,000 is reported alongside.

## 4. Pass criteria (primary `B-har` against `B-const`, full sample, net of costs)

Precondition: `B-const` has a positive mean net cycle return (H-B1). If it does not, leg B is not built in any form.

1. Maximum drawdown lower.
2. Worst single cycle less severe.
3. Annualised net return not lower than `B-const`'s by more than 1.0 percentage point.
4. Cycles skipped by the quote gate below 20 per cent of the sample.

Sharpe, PSR and the deflated Sharpe at N = 5 are reported and are not pass criteria. With about 80 cycles, a stationary block bootstrap (mean block 3 cycles) confidence interval is reported for each difference; significance is not required because the sample cannot deliver it, and the registration says so rather than pretending otherwise. The registered prior for the live Sharpe of the sized leg is 0.3 to 0.45 net, per `PROFITABLE_MODEL_BUILDING.md`.

## 5. Stress and sizing (unchanged from the prior-art review)

- Report the February to March 2020 cycle and the worst three cycles explicitly.
- One-day stress per contract: spot −10 per cent with implied volatility doubled; the free cash reserve per contract is the stressed loss plus the stressed margin, about 9,000 dollars per XND-sized contract.
- Capital rule for any live version: margin at most 3 to 4 per cent of net liquidation (Santa-Clara and Saretto), one contract per roughly £100,000; a second contract on an account under £200,000 is prohibited.

## 6. Promotion

Leg B goes to paper only if: all four criteria pass; leg A has completed six clean months on paper (registration 1, section 8); and the broker gates of section 10 are in place, including the live quote gate. Twelve paper cycles with realised spread and slippage logged precede any live contract. The forward record for leg B starts at the first paper cycle, not at this registration.

## 7. What would count as failure

H-B1 fails if `B-const`'s mean net cycle return is not positive. H-B2 fails if criterion 1, 2 or 3 fails. Failure is published in `reports/legb.md` and this document is not amended.

---

## Amendment of 28 September 2026 (before any chain results were seen)

The DoltHub database holds SPY and DIA chains from February 2019 but not QQQ (diagnostics in the run of 28 September 2026). No free QQQ chain source of comparable depth was found. The proxy underlying is therefore **SPY**, with the sizing inputs computed on the S&P 500 (VIX, S&P realised and long-run volatility, and the HAR + VIX² forecast) exactly as the leg A forecasters compute them for the Nasdaq-100. The rules, strike selection, costs, quote gate, sizing grid, criteria and stress reporting are unchanged.

What this tests and what it does not: it tests H-B2, whether sizing by a volatility forecast improves on constant-size selling, on the index with the deepest premium record; it does not test the Nasdaq-100 premium, which rests on the Carr-Wu test of 27 September 2026, and it does not test QQQ or XND execution, which the paper stage tests with live quotes. Transfer from S&P to Nasdaq-100 is an assumption of this registration and is stated as such.
