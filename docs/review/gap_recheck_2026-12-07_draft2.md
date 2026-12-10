# Gap re-check: paper draft 2 against the merged review (2026-12-07)

Gap Analyst, clean context. Skill step 7 (scoped re-run). Baseline: commit 321cd41. This file does not rewrite `gap_report.md` or `claim_evidence_matrix.md`.

**Scope:**
- Every item in `docs/review/review_2026-12-07_paper.md` (items 1-20, decisions U1/U2), checked against:
  - draft 2 (`docs/paper/paper.md`; rendered numbers in `docs/paper/build/paper.md`, which is the file the line numbers below refer to);
  - the new outputs: `repositioning.csv`, `repositioning_split.csv`, `replay_windows.csv`, `frontier_returns.csv`, `limit_utilization.csv`, `pool_duration.csv`, `funding_profile.csv`, `category2_shortfall.csv`;
  - `docs/decision_rule_repositioning.md`, `docs/team_decisions.md` D2, `docs/review/adverse_results_2026-12-07.md`, `docs/decisions.md` l.23.

**Method limits:**
- No number here was computed. Every figure is quoted from the file named next to it.
- "Inference" marks my own reasoning.
- Web items were retrieved 2026-12-07. They exist; they were not read.

## A. Status of the merged-review findings

| # | Finding (short) | Verdict | Evidence |
|---|---|---|---|
| 1 | Question and answer do not match; cap level not derived (U1) | **Partly closed** | The user kept the question (decisions.md l.23). The two-decision split makes the answer a defended policy (build l.17, l.225), and the cap now has anchors (Table 4 l.233). Still open: the question says "maximize income", but the answer keeps x0's duration, which is below the income maximum at the proposed 4% limit. The 4% limit also makes V1 feasible (feasible from 3.5%: pool_duration.csv V1 rows; build l.187). So the paper does not say whether duration should be added up to the limit. See N5. |
| 2 | Recommended point's oil-window result not reported (PR-3) | **Closed** | V1 5% at -0.080, rank 11 (Table 3, build l.206; replay_windows.csv). Also in the adverse-results inventory, row 1. |
| 3 | Ex-post oil window start; full window reverses the result (PR-2) | **Partly closed** | All three windows are now tabulated (Table 3), and the ex-post start is disclosed (l.197, l.257). Still open: Sec. 8 (l.225) and Sec. 10 (l.262) cite "lost it in the 2026 rate rise" as a reason for the duration verdict. Over the full window, the 5% optimum beat x0 (0.831 vs 0.776, l.211). See N4. |
| 4 | Accrual is not total return (GA-1) | **Closed** | tr_fwd is reported beside accrual (l.159, from frontier_returns.csv), and accrual is defended for an opt-out bank (l.106). One residual is a FILL: the size of the term premium is unsourced. See N12. |
| 5 | LCR limit with no mix lever (EX-1) | **Closed** | Size and mix are now separate tiers (Table 4, l.229-239). The size remedy is stated (l.245). |
| 6 | AFS fair-value hedges ignored; x0 is a par proxy (GA-2 + EX-4) | **Partly closed** | Hedges are stated (l.82), 249.22(a)(3) is cited (l.49), and hedges are listed as a limitation (l.252). Not done: the hedged-share band (0-100%), which the merged review routed to quant. Hedge data already in the repo is unused (bank_profile H3, see N9). x0 is still replayed as par bonds at the market coupon (l.195), so the replayed "reported mix" behaves like the *repositioned* book (see N7). |
| 7 | Rate shock and outflows independent (EX-3) | **Closed** | m* is relabelled as a combined stress with a 252.35(a)(3) cite and a "not linked behaviorally" caveat (l.134). |
| 8 | Triggers breached on day one; unanchored levels; no board tolerance (GA-4/EX-5/EX-2) | **Partly closed** | Triggers are now changes from 31 Dec 2025 (Table 4), and governance and owners are stated (l.245). Still open: (a) x0's own m* is in no output file (adverse_results row 10), so the m* trigger's starting value is not reported. (b) m* below 1 is still the region EX-5 called invalid; restating the trigger as a change does not address that. (c) The 4% limit's stated justification ("margin for one tranche") conflicts with Table 2 (see N5). (d) The SC trigger (1 point) and the m* trigger (0.01) have no stated anchor beyond "our construct". |
| 9 | Funding side missing; Category II unsized; materiality (U2) | **Partly closed** | A funding profile (l.65, funding_profile.csv) and the Category II shortfall (l.67, category2_shortfall.csv) are added. Still open: the profile is descriptive only and drives no limit or trigger except LCR and Category II readiness (N8). Category II is treated only as an LCR event; its capital consequence is missing (N1). The materiality sentence compares a stock with a flow (N10). |
| 10 | Validation shows rates moved, not that the framework worked (GA-6, PR-4) | **Partly closed** | Done: limit utilization (l.213, limit_utilization.csv), in-sample/out-of-period/out-of-sample named (l.195), next-quarter LCR and Category II values (l.247). Not done: mix and repositioning metrics recomputed at 31 Mar / 30 Jun 2026 (Table 4 metrics), and the gate re-evaluated at 2Q26. Also, USB's own 1H26 repositioning is not used as a check against the gate (N7). "Limits held" overstates what the file supports (N10). |
| 11 | Payback ignores book-yield pickup (GA-3) | **Closed** (as asked) | Book-basis earn-back is in Table 2 (l.171-183; repositioning_split.csv) with a Mercer cite. **But** the fix opens N2 and N3: the economics of a same-maturity coupon reset, and the line-average basis. |
| 12 | SC charges full MTM (GA-7) | **Closed** | DW margins 95-99% are cited; SC is labeled a sale-based upper bound (l.128). |
| 13 | x0 placement ignores the disclosed maturity split (GA-8) | **Open** (band reported, disclosure unused) | Three placements are reported (l.163, l.243), but x0 is still not built from the EX-13 Note 4 buckets (bank_profile l.67, still Unverified). Sec. 8 (l.243) now *uses* the all-10y placement to say the gate could be met. That placement is contradicted by the disclosed buckets (see N3). |
| 14 | Corner at the 10y menu edge; no >10y check (PR-6) | **Partly closed** | Stated in l.155 and l.254. A cheap close is available: bank_profile l.67 shows USB's AFS Treasury-and-agency line has nil above 10 years, so a 10y menu edge matches USB's book (Verifier to confirm l.67). |
| 15 | No duration metric (GA-10) | **Closed** | Pool duration is reported (l.159, pool_duration.csv), monitored quarterly (l.247), and the whole-bank gap is explained as needing deposit durations (l.251). |
| 16 | Half-finished facts (GA-9) | **Partly closed** | "Reportedly" is gone and the HTM subtraction is gone. The OCC scope is stated (l.53) but not applied to USB in words. The AOCI opt-out is still cited at bank level only (l.55), although reg_checklist row 133 (Verified) gives the Company-level statement. |
| 17 | Repo sources unused (GA-11) | **Partly closed** | SR 10-6 and the 2023 addendum are now used (l.245). BCBS 2023, DIS70, SRP98 and SR 26-2 appear in References only (l.270-284). The FDIC OIG case study is not used. |
| 18 | No model performance thresholds / monitoring (EX-6) | **Open** | SR 26-2 is in References only. Sec. 8 monitors "realized against predicted MTM" (l.247) with no threshold. The reg_checklist row on ongoing monitoring (l.154, Verified) is unused. |
| 19 | Placeholders; presentation deck | **Open (deferred by user)** | The D1 box (l.189), "TEAM: author names" (l.3) and the Table 4 D1 alternatives (l.234) still render. |
| 20 | Overclaim wording | **Partly closed** | The old items are fixed. New ones are listed in N10. |

## B. New gaps opened or exposed by draft 2 (ranked, most damaging first)

### N1. Category II is treated as an LCR event only; it would also end the AOCI opt-out, which changes the repositioning gate
- **Gap:** Sec. 3, Sec. 4 and Table 4 size the Category II LCR shortfall but never say that Category II firms cannot opt out of AOCI. A move to Category II would therefore put USB's unrealized AFS losses into CET1 whether or not it sells.
- **Why it matters:**
  - Problem formulation (20%) and practicality (30%).
  - The repositioning gate (a), "pro forma CET1 after the loss", assumes the opt-out. Under Category II a sale moves the loss from AOCI to retained earnings, with no further CET1 effect (inference from 12 CFR 217.22(b)(2), reg_checklist row 129).
  - The paper already treats the 2026 AOCI *proposal* this way (l.55, l.247). It misses that the category trigger it flags (l.57) has the same effect sooner, under current law.
- **Evidence:**
  - reg_checklist row 133 (Verified): the 10-K says a move to advanced approaches brings "a requirement to recognize elements of accumulated other comprehensive income in regulatory capital".
  - lit_matrix REPOSITIONING 9: Fuster slides, "Largest BHCs (Cat I/II; e.g., >$700bn) may not use filter".
  - Bank-level AOCI loss of 6.789bn (paper l.84).
  - The 249.30(d) transition (reg_checklist row 47, Verified: the old outflow percentage may be used until the first day of the third calendar quarter after the increase) is also unused. It sets the lead time behind the "within $25bn" trigger.
- **Suggested fix:**
  - Add one sentence each in Sec. 3 "Category risk" and Sec. 8.
  - Restate gate (a) as conditional on the capital regime (opt-out vs AOCI-recognizing).
  - Cite 249.30(d) beside the Category II readiness row.
  - Optional FILL: consolidated AOCI from the 10-K or FR Y-9C.
- **Tag:** ADAPT (evidence Verified in repo); small FILL.

### N2. The coupon reset is presented as "raising income without adding rate risk"; the accrual-versus-total-return discipline applied to duration is not applied to repositioning
- **Gap:** Draft 2 tells readers that extra duration accrual is a term-premium bet (l.106, l.159). It then presents the coupon reset as a pure income gain (l.225, l.262). In the model, a sale and buy-back of the same maturity at market converts an unrealized loss into a realized loss plus higher future accrual. Before tax and costs, that is close to value-neutral (inference).
- **Why it matters:**
  - Modeling soundness (30%).
  - This is the core of the answer to the research question (l.225, l.262).
  - The peer anchor for the 3-year earn-back is not like-for-like.
- **Evidence:**
  - repositioning_split.csv note: lots are "re-bought in the same bucket at the 31 Dec 2025 market yield", and the Basel loss is "identical by construction".
  - Inference: for a same-maturity reset, loss ≈ PV of the coupon shortfall. So earn-back ≈ the remaining life's annuity factor, and a ≤3-year gate amounts to "reset only bonds with roughly three years or less left". Quant should check this with a script, not take it from me.
  - Peer earn-backs come from reinvesting at much higher yields or into other assets: Mercer pickup 360-535bp, purchases at 5.00-6.67% (lit_matrix REPOSITIONING 7); loans, BTFP paydown, cash (rows 1, 5, 11(5)). They are not same-maturity resets.
  - frontier_returns.csv already holds tr_fwd, so the same check is cheap for the reset.
- **Suggested fix:**
  - Quant: report the 12-month forward total return of the coupon reset beside its accrual gain (one column in repositioning_split.csv).
  - Lead: reword to "raises reported net interest income; economically close to neutral before tax". State what does justify a reset: tax timing, earnings run-rate, and the capital regime (N1).
  - Note that peer earn-backs reflect different reinvestment.
- **Tag:** ADAPT. Escalate to RETHINK (user) only if the check confirms near-neutrality and the Lead wants to drop or reword the repositioning arm of the answer.

### N3. The gate verdict ("not met today") rests on line-average loss and yield, while a disclosed bucket table exists and contradicts the all-10y case
- **Gap:** Earn-back uses the F13 line-average loss rate (an upper bound) and the 2.61% line-average book yield. That basis is what makes earn-back "independent of tranche size" (l.183). Peers sell cheapest-first or lowest-yield-first (lit_matrix REPOSITIONING 11(3); Comerica row 4). Sec. 8 (l.243) says the gate would be met if the book were "mostly long, as in our all-10-year placement".
- **Why it matters:**
  - Modeling soundness (30%) and practicality (30%). This verdict is the operative output of the proposal.
  - Three choices push it the same way: an upper-bound loss, line averages, and a threshold at the low end of the peer range.
- **Evidence:**
  - bank_profile l.67 (Unverified): the AFS Treasury-and-agency buckets give amortized cost / fair value / maturity / yield, with the 5-10y bucket at 7,724 / 6,894 / 6.7y / 2.30% (the lowest yield) and >10y nil. Weighted-average maturity of the line is 4.0y, also in the paper at l.77.
  - The all-10y placement is therefore inconsistent with the disclosure. The tranche-invariance is an artifact of averaging.
- **Suggested fix:**
  - FILL: Verifier confirms bank_profile l.67.
  - ADAPT: quant computes bucket-level earn-back (per disclosed bucket cost, fair value and yield) and a "lowest-yield bucket first" tranche.
  - Drop the all-10y sentence in Sec. 8, or label it as ruled out by the disclosure.
  - Say in Sec. 8 that the 3-year level drives the verdict (D2 already lists 4.5-5 years).
- **Tag:** FILL + ADAPT.

### N4. The duration verdict cites the out-of-period result as a reason (look-ahead)
- **Gap:** "Duration ... lost it in the 2026 rate rise" (l.225) and "it was lost when rates rose in 2026" (l.262) are given as reasons for a policy dated 31 Dec 2025. The full window shows the opposite for the 5% point.
- **Why it matters:**
  - Spec section 3, anti-goal 3 (an allocation chosen with knowledge of the shock it is tested on), at least in spirit.
  - Modeling soundness (30%). Professor reader: hindsight.
- **Evidence:**
  - Table 3: full-window 5% optimum 0.831 vs x0 0.776 (l.211). The paper itself notes "No allocation wins in every window" (l.211).
  - The ex-ante grounds already exist: flat tr_fwd (l.159) and the term-premium bet (l.106).
- **Suggested fix:** State the duration verdict on ex-ante grounds only (tr_fwd flat, loss limit, coverage). Present Sec. 7 as a test of that verdict that is mixed across windows.
- **Tag:** ADAPT.

### N5. The 4% duration limit is justified by a margin that Table 2 shows is not needed, and it permits the add-on the answer advises against
- **Gap:** Table 4 justifies 4% as "reported mix uses 3.03%; margin for one tranche or drift" (l.233). Table 2 shows a coupon-reset tranche adds 0 worst Basel loss (l.173-175).
- **Why it matters:**
  - Practicality (30%): an examiner will ask what the margin is for.
  - Problem formulation (20%): the answer says "keep the reported mix's duration" (l.225), but at 4% the reinvest-only LP adds 10y notes.
  - decision_rule_repositioning.md l.53 says the anchor must not be set "at a level that makes our preferred variant feasible".
- **Evidence:**
  - pool_duration.csv: x0 1.49y; V1 at 4.0% 1.99y; V1 infeasible below 3.5%.
  - repositioning_split.csv C_addon rows.
- **Suggested fix:**
  - Justify the margin by drift only: how much x0's worst loss moves with curve level and roll-down between quarterly reviews. That needs a script number, or else use a round "about one review period" wording labelled TEAM.
  - State explicitly whether the policy adds duration up to the limit. If not, the limit is a ceiling for drift, not a target.
- **Tag:** ADAPT.

### N6. The CET1 gate cannot be evaluated from anything in the paper
- **Gap:** Gate (a) is a pro forma CET1 *ratio* of at least 10% (l.236). The paper gives the loss as "% of CET1 capital" (Table 2; "0.37% of CET1 capital", l.243), which a reader will take as ratio points.
- **Why it matters:**
  - Practicality (30%) and documentation (10%).
  - D2 itself says "The effect in ratio points needs RWA, which is not computed" (team_decisions.md D2 row 1).
- **Evidence:** CET1 is 51.665bn and the ratio 10.8% (l.84). No RWA row in bank_profile was found in this pass. RWA is disclosed in EX-13 Table 1 (inference: standard capital table).
- **Suggested fix:**
  - FILL: bank-data-extractor records RWA at 31 Dec 2025.
  - Quant: add pro forma CET1 ratio columns (full sale, 20% tranche, after-tax variant labeled).
  - Lead: reword "0.37% of CET1 capital" so it cannot be read as percentage points.
- **Tag:** FILL + ADAPT.

### N7. The repositioning arm has no out-of-period test, and USB's own 1H26 repositioning, a free "next-quarter actual result", is not confronted with the gate
- **Gap:** x0 is replayed as par bonds at the market coupon (l.195), so its replay is effectively the repositioned book. Keeping and resetting are never compared out of period. Separately, USB repositioned "a portion" in 1H26 (l.185). That sits uneasily with "gate not met today" (l.243), and the paper does not discuss the tension.
- **Why it matters:**
  - Brief l.24-26: "monitor the actual results of recommended risk management strategies for the next quarter. Compare the results with industry benchmarks".
  - Rubric: modeling soundness and practicality.
- **Evidence:**
  - reg_checklist row 143 (Verified): segment noninterest income down 23m, "primarily due to losses from repositioning", with no size, earn-back or budget stated.
  - lit_matrix REPOSITIONING 6.
- **Suggested fix:**
  - FILL: read the 1Q26/2Q26 earnings releases and supplements for the loss size and any earn-back.
  - ADAPT: say whether USB's action passes or fails the paper's gate, and why. Likely reasons: a looser threshold, lowest-yield lots (N3), or hedged lots.
  - Optional quant: a keep-versus-reset replay from the 31 Dec 2025 freeze. The decision is taken at the freeze date, so there is no look-ahead.
- **Tag:** FILL + ADAPT.

### N8. The funding side is a profile, not a risk control; no funding limit, and no uninsured-deposit figure
- **Gap:**
  - Sec. 4 profiles outflow categories (l.65), but Table 4 has no funding-side limit apart from the LCR and Category II rows.
  - 12 CFR 252.34(g)(2) requires a Category III holding company to set limits on funding concentrations, maturing liabilities and off-balance-sheet exposures.
  - The paper motivates itself with SVB, Feldberg and Hanson on uninsured deposits (l.15, l.37) but never gives USB's uninsured-deposit share.
- **Why it matters:**
  - Brief title ("Funding Liquidity ...") and spec s1 ("demand and supply").
  - Practicality (30%): a supervisor's first question.
- **Evidence:**
  - reg_checklist row 148 (Verified).
  - funding_profile.csv: unsecured wholesale 49.1% of outflows at 4Q25; credit and liquidity facilities about 21.6%.
  - grep shows no USB uninsured-deposit row in memories/ or workspace/outputs.
  - Estimated uninsured deposits are reported in the Call Report (RC-O memoranda; inference about the line, extractor to confirm) and the Call Reports are local.
- **Suggested fix:**
  - FILL: extractor adds the uninsured-deposit share (4Q25, 2Q26).
  - ADAPT: add one Table 4 "Funding" row, e.g. a monitored share of unsecured wholesale outflows with a change trigger, cited to 252.34(g)(2). The level is TEAM.
- **Tag:** FILL + ADAPT.

### N9. Hedge facts in the repo would narrow the "hedged share unknown" limitation and may reverse the sign of "unwind cost"
- **Gap:** The paper says the hedged asset class is unknown and treats unwinding as a cost (l.82, Table 4 l.239). The repo holds hedge details that bear on both points and are unused.
- **Why it matters:**
  - Modeling soundness: x0's risk and the sale cost.
  - Practicality: the gate's condition (c).
- **Evidence:**
  - bank_profile H3 (Verified): cumulative fair-value hedging adjustment on hedged AFS of (75)m at 31 Dec 2025.
  - The portfolio-layer method designates 9.2bn of 20.7bn closed portfolios.
  - Discontinued hedge relationships on 11.8bn of AFS.
  - Inference only:
    - The small cumulative adjustment suggests recently placed hedges with small unwind value at the freeze date.
    - The portfolio-layer designation is commonly used for prepayable assets (MBS), so the hedged amount may not be all Treasuries. ASU 2022-01 widened that method, so this is not conclusive.
- **Suggested fix:**
  - FILL: extractor reads the 10-K hedge note for the asset class of the portfolio-layer hedges.
  - ADAPT: Lead rewords condition (c) as "hedge unwind gain or loss counted" and cites H3.
- **Tag:** FILL + ADAPT.

### N10. New overclaims and wording errors
- **Items:**
  - "Limits held" (l.213). limit_utilization.csv's own note says "this is a comparison, not a limit test".
  - "the reported mix stays in the middle throughout" (l.211). Its ranks are 14, 5 and 7 of 17 (Table 3).
  - l.67 and l.262 set a 12.5bn stock against "0.031 billion a year". That is also no longer the decision's stake in draft 2: the coupon-reset pickup is 0.231bn/yr and the 5% add-on 0.088bn/yr (Table 2).
  - l.65: "Outflows grew faster than the retail share, which fell to 16.6%" does not parse.
- **Why it matters:** Presentation (10%) and documentation (10%).
- **Suggested fix:** Lead text edits.
- **Tag:** ADAPT.

### N11. Reference list errors that change attribution
- **Gap:** Granja et al. (2024), cited at l.35, appears in References as "Granja, J., KeyCorp (2024). Form 8-K" (l.292). The Granja paper's title is listed under "Jiang ... (2024)" (l.294). The local file is `inputs/papers/granja2024_bookvaluerisk_w32293.pdf`. BCBS 2023, DIS70, SRP98 and SR 26-2 are listed but not cited in the text.
- **Why it matters:** Documentation (10%).
- **Suggested fix:** Fix the two entries. Either cite or drop the uncited items (cite SR 26-2 with N-EX-6 fix, item 18).
- **Tag:** ADAPT (Verifier to re-check References).

### N12. The term-premium bet is named but not sized
- **Gap:** l.106 and l.159 rest the duration case on whether the term premium is positive. No source sizes it at the freeze date. frontier_returns.csv also holds tr_static (unchanged curve), which is unreported and gives the other bound.
- **Evidence (web, exists, not read):**
  - The NY Fed ACM term-premium series. A secondary source (CEIC) reports about 0.77% for the 10-year in December 2025: https://www.ceicdata.com/en/united-states/treasury-term-premia
  - https://libertystreeteconomics.newyorkfed.org/tag/acm-term-premium
- **Suggested fix:**
  - FILL: literature-triage reads the NY Fed ACM data page for the 31 Dec 2025 value.
  - Report tr_static beside tr_fwd as a bound.
- **Tag:** FILL (low).

### N13. The pending LCR change on discount-window capacity is only alluded to
- **Gap:** l.258 says "press reports indicate an LCR review". A report says the proposal would let banks count discount-window capacity in the LCR, which would bear on the SC upper-bound argument (l.128) and on the size tier.
- **Evidence (web, exists, not read):** https://www.centralbanking.com/regulation/7977452/imminent-us-shake-up-of-lcr-slated-to-include-discount-window (report; proposal text not found).
- **Suggested fix:** FILL: regulatory agent checks the Fed and Federal Register for a Q4 2026 proposal before submission. Cite it if it exists, otherwise keep the hedge wording.
- **Tag:** FILL (low).

## C. Readers' questions draft 2 still leaves open

- **Practitioner:**
  - "If I sell a 5-year and buy a 5-year, what have I gained except accounting?" (N2)
  - "Which lots would you sell first?" (N3)
  - "Your hedge unwind is a gain, not a cost?" (N9)
- **U.S. supervisor:**
  - "If you cross 700bn, AOCI enters CET1. Where is that?" (N1)
  - "Where are your 252.34(g)(2) funding concentration limits?" (N8)
  - "What is the pro forma CET1 ratio?" (N6)
  - "What are the model's performance thresholds under SR 26-2?" (item 18)
- **Professor:**
  - "You used the 2026 result to choose the policy." (N4)
  - "You monitored next quarter's LCR but not your own strategy. USB repositioned in 1H26; did your rule agree?" (N7, item 10)
  - "Your 4% limit allows what you advise against." (N5)

## D. What is solid in draft 2 (do not redo)

- **Two-tier limit table:** size vs mix vs repositioning, with owners and a remedy that does not force sales (l.227-245). It closes EX-1 and most of EX-2.
- **Accrual vs total return:** tr_fwd is beside accrual, and accrual is defended for an opt-out bank (l.106, l.159).
- **Three replay windows:** all three in one table, with the ex-post start disclosed and V1's loss reported (Table 3, l.197-211).
- **Book-basis earn-back mechanics:** tax-invariant, scaling with tranche (as constructed), and the market-basis payback explained as the wrong basis (l.183). N3 is about the basis inputs, not the formula.
- **Category II shortfall and funding profile:** scripted from disclosed LCR lines and labeled counterfactual (category2_shortfall.csv, funding_profile.csv).
- **SC as a sale-based upper bound:** DW margins Verified (reg_checklist row 151); combined-scenario relabel of m* (l.128, l.134).
- **Pool duration reported and monitored;** the whole-bank duration gap is correctly scoped out (l.159, l.251).
- **Peer repositioning evidence:** read in full and Verified (lit_matrix REPOSITIONING 1-8). It supports the capital-first structure of the gate. Only the earn-back anchor's comparability is in question (N2).

## Sources (web, retrieved 2026-12-07; exist, not read)
- [CEIC, United States Treasury Term Premia](https://www.ceicdata.com/en/united-states/treasury-term-premia)
- [Liberty Street Economics, ACM term premium tag](https://libertystreeteconomics.newyorkfed.org/tag/acm-term-premium)
- [Central Banking, "Imminent US shake-up of LCR slated to include discount window"](https://www.centralbanking.com/regulation/7977452/imminent-us-shake-up-of-lcr-slated-to-include-discount-window)
