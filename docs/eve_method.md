# How the whole-bank EVE estimate is built (draft for team review)

Status: **design draft, 2026-12-11. Nothing built or run yet.** The team reviews this before any code is written. Decisions are logged in `docs/decisions.md` (2026-12-11 entries).

## 0. What this is, and what it is not

- **It is an estimate.** We are outside USB and work only from what the public can see: USB's 10-K and 10-Qs, the bank's Call Reports, public LCR disclosures, Basel rules and published research. USB's own model uses internal cash flows and behavioral data we do not have.
- **USB publishes no EVE figure** in its 2019-2026 filings (`memories/bank_profile.md` rows V1-V3). So there is nothing of USB's to reproduce. The estimate shows what public data imply under stated assumptions.
- **It is never presented as USB's number,** and never as the result of a regulatory test. The wording in the paper is "our estimate, measured against the Basel outlier line" (rule: `docs/independent_review/GOALS.md`; spec §3).
- **Every input is either cited** (file and page) **or a labeled assumption** with a low / base / high range. Assumptions are frozen before any 2026 number is computed.

## 1. The question it answers

EVE (economic value of equity) is the present value of the bank's assets minus the present value of its liabilities. ΔEVE is how much that value changes when interest rates jump. Basel defines six rate shocks for US dollars: parallel up or down 200bp, short rates up or down 300bp, steepener and flattener (SRP31.90-31.92; `reg_checklist.md` EVE-11).

We report: **worst loss across the six shocks ÷ Tier 1 capital**, against the **Basel 15% outlier line** (SRP31.82-31.84).

- **Room at 31 Dec 2025** = 15% minus our estimate at that date.
- **Cost of the 2026 shift** = how far the Level 1 → Level 2A shift moved the ratio toward 15%.
- Tier 1 (consolidated, USD m): 58,917 at 31 Dec 2025; 60,802 at 30 Jun 2026; 62,267 at 30 Sep 2026 (V19, Verified).

## 2. Method: a duration-gap estimate, done by maturity bucket

The blind session's plan (`docs/planning/plan_session_2026-12-10.md` §8) chose a **duration-gap estimate**, the method in the SVB course example and Hull, which the OCC handbook names as a standard approach. We keep that method and improve it in one way:

**Plain version.** Each balance-sheet line gets one duration (how sensitive its value is to rates). Loss ≈ −duration × amount × rate change. Assets minus liabilities gives the bank's loss.

**Problem with the plain version.** One duration per line only works for a parallel shift. Four of the six Basel shocks move short and long rates differently (steepener, flattener, short up, short down), so a single duration cannot tell them apart.

**What we do instead (bucketed duration gap).** USB's filings already split many lines by when they mature or reprice (e.g. Call Report buckets ≤3m, 3-12m, 1-3y, 3-5y, 5-15y, >15y). For each line and each bucket:

    change in value ≈ − (bucket duration) × (amount in bucket) × (Basel shock at that bucket's maturity)

Then sum over buckets and lines: assets minus liabilities, plus hedges. The Basel shock at any maturity comes from the code we already have (`workspace/scripts/curves.py`, six scenarios, tested against the Basel worked examples; model_spec F03). This is simpler than Basel's full 19-bucket cash-flow method (which needs contractual cash flows only USB has) but uses everything the filings disclose. **This is a decision of ours (2026-12-11), recorded as D3 in `docs/team_decisions.md` with the sidenote wording for the paper.**

## 3. Balance-sheet lines and where each comes from

| Line | Data | Source (rows in `memories/bank_profile.md`) | Assumption needed |
|---|---|---|---|
| Securities (Treasuries, agencies) | Maturity/repricing buckets | Call Report RC-B Memo 2 (V16; earlier D2-D4) | Bucket duration from bucket midpoint |
| Agency MBS | Holdings by type | RC-B, 10-K Table 8 | Effective duration and convexity from Fuster et al. Table A.4 (already used, model_spec A-17) |
| Residential mortgages | Balances; repricing buckets | RC-C Part I (V8), RC-C Memo 2 (V7) | Prepayment speed (not disclosed, V21); Basel multipliers 0.8 / 1.2 by scenario (BEH-2) |
| Other loans (commercial, CRE, card, other retail) | Maturity and fixed vs floating | 10-K Table 7 at 31 Dec 2025 (V6); RC-C for 2026 dates (V7, V9) | Floating loans reprice at next reset |
| Time deposits | Maturity by year / bucket | 10-K Note 11 (V11); RC-E (V12) | Early-withdrawal multipliers by scenario (BEH-3) |
| Non-maturity deposits (checking, savings, money market, noninterest-bearing) | Balances by type | 10-K (V10); uninsured share (V13) | **The key assumption, see §4** |
| Short-term borrowings, long-term debt | Amounts, maturities, rates | 10-K debt table (V17) | 2026 maturities not disclosed (assume 31 Dec 2025 profile) |
| Interest-rate swaps (hedges) | Notional, receive vs pay fixed, hedge type | 10-K derivatives note (V18) | **Maturity not disclosed**: heuristic in §4b |
| Equity | Excluded | Basel rule (EVE-9) | none |

## 4. The deposit assumption (drives the result)

Checking, savings and money-market deposits have no maturity date. How long they behave as if they stay is the single biggest driver of the estimate. Longer assumed life makes the bank look safer against rising rates.

- **Base case: Basel's caps** (SRP31.112, Table 4; `reg_checklist.md` NMD-3, Verified). Maximum share treated as stable / maximum average maturity: retail transactional 90% / 5 years; retail non-transactional 70% / 4.5 years; wholesale 50% / 4 years. The rest reprices overnight.
- **Low / high band** from published research dated before 31 Dec 2025 (`memories/lit_matrix.md`, section "Deposit behavior for whole-bank EVE", Verified): OCC Fall 2025 industry percentiles for deposit life by product (25th / median / 75th), and Drechsler et al. (2023), who use 10 years.
- **Sorting USB's deposits into Basel's three categories (decided 2026-12-11).** USB does not disclose a retail / wholesale split (V14), so the mapping is our assumption:
  - **Base, (a) by business segment:** the wholesale share of every non-maturity product = the Wealth, Corporate, Commercial and Institutional Banking segment's share of average deposits (V14(a); FY2025 averages for 31 Dec 2025, 3Q26 averages for 30 Sep 2026, nearest available for 30 Jun 2026, labeled). The rest is retail: noninterest-bearing and interest checking are retail transactional; savings and money market are retail non-transactional. Leans toward wholesale (wealth clients are individuals), so it is the cautious choice.
  - **Band, (b) by owner:** money market and savings split by the Call Report's personal vs other accounts (V14(b), RC-E Memo 7); checking as in (a).
  - **Band, (c) insured vs uninsured:** uninsured deposits (V13) are wholesale, insured are retail, split by product as in (a).
- **Deposit band (revised 2026-12-11 after the blind session's review, before the freeze).** Longer assumed deposit life makes USB's rate-up loss look smaller, so the caps are the friendliest end Basel allows; a band with base at the caps only extends one way. The OCC 2025 industry percentiles sit at or above the caps for several products, so they give no interior point. Per Basel category (stable share and average life):
  - **High** = Basel caps (90% / 5y, 70% / 4.5y, 50% / 4y).
  - **Low (stress)** = uninsured deposits treated as non-stable (reprice overnight), following the 2023 run evidence (Jiang et al. 2023; Drechsler et al. 2023); insured deposits at the caps, with average life at the OCC Fall 2025 25th percentile where that is below the cap.
  - **Base** = midpoint of low and high, a rule fixed before any number is run.
  - **Beyond caps:** Drechsler et al. (2023) 10-year life, a separate labeled sensitivity, not part of the band.
- Non-core deposits reprice overnight; core deposits are placed so that their average life equals the case's value.

## 4b. Swap maturities (heuristic, user decision 2026-12-11)

USB discloses swap notionals but not their maturities or fixed rates (V18). Rule: **a hedge is assumed to last as long as the thing it hedges.** Hedge accounting only allows a hedge that closely offsets its hedged item, so for fair value hedges the terms should track that item (reasoning, to be cited at the citation stage).

| Swaps (31 Dec 2025 notional, USD m; V18) | What they hedge (EX-13 text, V18) | Base maturity | Band |
|---|---|---|---|
| Fair value hedges, pay fixed (25,154) | AFS securities | AFS weighted-average maturity, 5.5 years (10-K Table 8) | Treasury/agency WAM to MBS WAM: 4.0 to 6.3 years (30 Jun 2026 10-Q; nearest date with the split) |
| Fair value hedges, receive fixed (7,950) | Long-term debt | Long-term debt maturity schedule (10-K Note 13, V17) | same schedule shifted one bucket shorter / longer |
| Cash flow hedges, receive fixed (25,350); pay fixed (1,000) | Floating-rate loans and debt | Middle of the 10-K's 1-5 year loan bucket (assumption, no hedged maturity disclosed) | 1 to 5 years |
| Other economic hedges (swaps, futures, forwards) | Not stated per item | Same rule as the matching hedge direction | same |
| Options (purchased 8,930; written 2,553) | | Left out (Basel option add-on cannot be computed; Departure 4) | |
| Customer-related derivatives (1,353,721) | Customer trades, offset by opposite trades | Left out: receive-fixed and pay-fixed customer swaps largely offset (V18) | |

## 5. Freezing (prevents tuning the answer)

Before any 2026 number is computed, all assumptions (deposit mapping and band, prepayment speed, swap maturities per §4b, bucket durations) go into one assumptions file. The file is `workspace/inputs_model/eve_assumptions.csv`; its SHA-256 hash is recorded in `memories/global_plan.md` and in `validate.FROZEN_EVE`, and every script that computes a 2026 number checks the freeze first, as was done for the frozen allocations. Any later change is logged as a change, with the reason.

## 6. Dates and entities

- **One entity at every date: the bank, U.S. Bank N.A. (USBNA), from its Call Reports.** Tier 1 = USBNA Tier 1 (61,819,590 USD thousands at 31 Dec 2025; V19), as in the existing model (`assets.T1_USBNA`).
- Changed 2026-12-11 from "consolidated at 31 Dec 2025, USBNA for 2026": using one entity removes the mismatch between the starting point and the change, and the blind session's build plan made the same choice.
- Where the Call Report lacks an item (swap hedge types, segment deposit shares, long-term debt detail), the consolidated 10-K figure is used as a labeled proxy. The LCR stays consolidated (USB publishes it that way). Every output carries an `entity` column.

## 7. Known departures from the Basel standard method (go into Limitations)

From `reg_checklist.md`, "Departures" (2026-12-11):

1. Filing buckets instead of contractual cash flows in 19 Basel buckets.
2. No USB prepayment or early-withdrawal history; baselines are assumed.
3. No 10-year deposit history to split stable from non-stable; Basel's caps are used instead.
4. Embedded options (caps, floors) and their volatility add-on cannot be computed from filings.
5. US examiners expect a bank's own data and back-testing; a public-data estimate cannot meet that.
6. Our estimate is not the supervisory outlier test.

## 8. What the team may want to check

- Is the bucketed duration gap clear enough to explain in the Modeling chapter?
- Is Basel's cap the right base case for deposits, with the OCC percentiles and the 10-year value as the band?
- The deposit mapping in §4 (segment base, owner and insured bands).
- Anything on the balance sheet we have missed?

## 9. Build steps (after team review)

Built in this repo by `quant-backtester`, test first, then checked by the Verifier:
1. Assumptions file frozen and hashed (§5).
2. Balance-sheet input table built by script from the cited cells (`workspace/outputs/usb_eve_inputs_2026-12-11.csv`).
3. Bucketed ΔEVE under the six shocks, low / base / high, at 31 Dec 2025.
4. The same at 30 Jun and 30 Sep 2026 (USBNA), and the change attributable to the securities shift.

## 10. Results status and issues found after the freeze (2026-12-11)

- **31 Dec 2025 results** (USBNA, ESTIMATE): `workspace/outputs/eve_summary_2025-12-31.csv` (commit 89a9e07). Base worst loss 30.16% of Tier 1 (steepener); low 40.54%; high (Basel caps) 25.70%; beyond-caps 10y 25.86%; other sensitivities 26.7%-37.4%.
- **Independent recompute** (separate agent, without reading the engine code): matches every block and scenario to within 0.0011 bn.
- **Issues found, not changed in the frozen file** (changing it after seeing results would be a hindsight change; each is reported with its size instead):
  1. *Where the shock is read for mortgages.* The frozen `placement_rule` says behavioral lives replace the band midpoint before duration is computed, but not where the shock is read. The engine (written before any result) reads it at the behavioral life. Other readings: at the band midpoint, base 33.27%; at the duration, base 29.07%. Reported as an interpretation range.
  2. *Receive-fixed swaps hedging parent-company debt.* The consolidated receive-fixed notionals (fair value 7.95 bn, other 5.318 bn) hedge consolidated long-term debt, much of it issued by the parent, not USBNA. Counting them in a bank-only estimate may book a hedge without its hedged item. Their effect: -0.92 bn (parallel up), -0.52 bn (base steepener), i.e. under 1.5 points of Tier 1. Stated as a limitation.
  3. *Foreign-office deposits omitted.* USBNA RC item 13.b (about 5.96 bn) is not in the inputs. Small; to be added as an input (inputs are not frozen) with the 2026 inputs.
  4. Minor ambiguities with effects under 0.04 bn: yield for cash-flow-hedge fixed legs, time-deposit redemption form, subordinated-notes placement, uninsured-share approximation.
