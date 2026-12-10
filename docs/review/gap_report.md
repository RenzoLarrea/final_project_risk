# Gap report: S5 thesis rewrite (paper draft 3)

Baseline commit **5174720**. Gap Analyst, clean context, 2026-12-08. This file replaces the draft-1 gap report (baseline ea64296; in git history). Row IDs (T, P, R, B, M, X, V, S, Q) refer to `docs/review/claim_evidence_matrix.md`. Line numbers ("l.") refer to `docs/paper/build/paper.md`.

**Scope and limits**
- I read the rewritten argument against three things: the spec s2 research question, `context/brief.txt` and `context/gradingRubric.md`. I also checked it against the Lead's adverse-results inventory (`docs/review/adverse_results_2026-12-08.md`).
- I computed no numbers. Every figure is quoted from the repo file named beside it.
- "Inference" marks my own reasoning.
- Web items come from searches on 2026-12-08. Each is marked "exists, not read".
- Most draft-1 findings are now addressed in the paper: accrual vs total return, hedges, the funding profile, re-based triggers, discount-window monetisation, limit utilisation, next-quarter LCR, and citing SR 10-6, BCBS 2023 and DIS70. They are not repeated here.

## Ranked findings (most damaging first)

### 1. "The Treasury mix matters little" is measured on one axis only, and the repo's own results contradict the general form of the claim
- **Gap:** The 0.19%-of-NII figure is the accrual gain *at x0's own worst loss*. The paper turns it into "the mix is not where the risk is" (Sec. 10 l.326), yet the same mix sets the pool's risk and drove realized outcomes as large as the effects the paper calls material.
- **Why it matters:**
  - Rubric 2 (30%, "validity of results") and rubric 1 (20%, framing).
  - Rows T1, T14, X2, V1.
  - This is the central claim of the abstract, Sec. 1, Sec. 8 and Sec. 10.
- **Evidence:**
  - Risk axis: the pool spans from no loss (all reserves) to 15.7% of Tier 1 (whole pool in 10y; Sec. 6.1 l.161). x0 uses 3.03% (reported_mix.csv).
  - Realized: Table 4 (replay_windows.csv) full-window net returns run from 0.518 (10% cap) to 1.161 (all bills), and oil-window returns from -0.607 to 0.797. The 15% cap returned -1.300 in the oil window (handoff, S4 results). For comparison, the MBS-aware leads in Table 3 are 0.307-0.377, and the paper calls the MBS-aware income cost of 0.47-0.68bn (income_gap_share.csv) "the decision that matters".
  - Placement: under the all-10y placement the gap is 0.006% of pool income (reported_mix.csv row 4; adverse item 19). The abstract and Sec. 1 quote only the base figure.
  - Basis: the gain is market-basis model accrual on a 63bn pool, set against whole-bank reported NII (income_gap_share.csv note).
  - Inference: what the evidence supports is narrower: "at the risk USB already takes in this pool, re-mixing Treasuries adds little expected accrual". The mix still decides how much rate risk the pool carries, and ex post it decided outcomes.
- **Suggested fix:**
  - Restate T1 everywhere (abstract, Sec. 1, 8, 10) as "the optimizer adds little to the reported mix at the reported mix's risk", with the placement band beside it (0.19% base; about 0 if all 10y).
  - Add one sentence that the mix still sets the risk (0-15.7% of Tier 1) and that realized outcomes across mixes were wide (Table 4).
  - Drop "the mix is not where the risk is". Replace it with "most of the buffer's *current* rate risk sits outside the Treasury mix".
- **Tag:** RETHINK. It changes the framing of the central claim, which still awaits the user's approval (handoff step 0). The wording itself is ADAPT once approved.

### 2. The repositioning gate's earn-back is, by construction, close to a remaining-maturity rule, so "the level the board chooses decides the answer" misreads what the gate measures
- **Gap:** The paper defines the coupon reset as selling at fair value and buying back the *same maturity* at market (value-neutral, l.191). For that trade, the simple earn-back depends mainly on remaining maturity (inference). A 3-year gate therefore admits only bonds within about 3 years of maturity, whose losses pull to par over the same horizon anyway. The peer earn-backs used to set the level come from differently built trades.
- **Why it matters:**
  - Rubric 3 (30%, "logical consistency ... real-world applicability").
  - Rows T11, S7.
  - Thesis point 3 (abstract, Sec. 1, Sec. 8, Sec. 10).
- **Evidence:**
  - gate_2q26.csv shows earn-back tracking weighted-average maturity in the two shorter buckets: <=1y WAM 0.8 / EB 0.87; 1-5y WAM 3.3 / EB 3.26 (Dec 2025) and WAM 3.1 / EB 3.10 (Jun 2026). The 3.26 to 3.10 "improvement" (l.307) matches six months of roll-down.
  - The 5-10y bucket shows EB 9.04 against WAM 6.7 (and 8.62 against 6.2). Inference: under value-neutrality, an earn-back well above remaining life suggests the bucket's fair value and the Treasury par yield at its WAM are not consistent (agency debt, spread, or a wide maturity spread within the bucket; gate_2q26.csv note: "Treasury par curve without agency spread"). The "far off" verdict and the remark that selling the lowest-yielding lots first is "the worst choice here" (l.191) may partly be an artifact of this.
  - Peer anchors: Mercer 1-2.8y and small-bank disclosures 1-3.27y (lit_matrix REPOSITIONING). Inference: short earn-backs on long bonds are possible only if the reinvestment differs in tenor or asset (loans, higher-spread securities) or the computation differs. The paper does not show that the peers' trades were same-maturity resets, so the level is borrowed from a different metric.
  - Web check: no source states this rule in "earn-back" language. Practitioners call it a "breakeven horizon" (search 2026-12-08; nothing read).
- **Suggested fix:**
  - ADAPT: have the quant-backtester script the breakeven horizon of a value-neutral same-maturity reset as a function of remaining maturity and yield, and add a remaining-maturity column beside every earn-back in Table 2, Sec. 8 and Table 5 (no LLM arithmetic). Re-derive the 5-10y figure with an agency spread or cash-flow-level pricing, or flag it.
  - FILL: literature-triage reads one or two peer trades (Synovus 8-K, Mercer p. 4, already local) to record what was bought with the proceeds and how the earn-back was computed.
  - RETHINK (user): if the gate is in effect a maturity rule, either (a) say so and justify it as a capital-timing rule ("realize losses only on bonds near maturity"), or (b) re-specify it on a comparable basis, for example capital hit against total-return pickup including any change in duration. The accepted decision rule (`docs/decision_rule_repositioning.md`) would change.
- **Tag:** RETHINK (with the ADAPT and FILL parts above).

### 3. The pool the thesis names is mis-named: "the buffer's worst Basel loss" includes MBS the model treats as non-HQLA and excludes the HTM MBS that make up much of HQLA
- **Gap:**
  - The whole-buffer figure (12.04%) includes all 45.752bn of AFS agency MBS, of which A-16 treats 24.300bn as non-HQLA (Sec. 6.3 l.207).
  - It excludes the HTM MBS (66.146bn FV; bank_profile MBS-4, MBS-5b), over which A-16 spreads USB's Level 1 and Level 2A amounts. These count toward the LCR buffer at fair value.
  - The abstract says the LCR counts the AFS MBS "as Level 1 or as Level 2A at 85%" (l.6).
- **Why it matters:**
  - The thesis's own principle is "a loss limit means little unless it names its pool".
  - Rubric 2 (validity) and rubric 3 (applicability).
  - Rows T5, T7, M6, P2.
  - A supervisor will note that SVB's losses were in HTM (Sec. 1 l.17).
- **Evidence:**
  - mbs_hedged_band.csv note ("Whole AFS buffer = Treasury pool + AFS agency MBS sleeves L1/L2A/non-HQLA").
  - Sec. 6.3 A-16 bullet. bank_profile MBS-6 (HQLA L1 108.529, L2A 11.913 unweighted; no split by security type).
  - Inference: the 24.300bn non-HQLA stand-in exceeds the 17.2bn of *all* securities pledged (bank_profile E1, MBS-7), so A-16 is generous to the non-HQLA share.
- **Suggested fix:**
  - ADAPT: rename the measure throughout to "AFS portfolio (reserves, Treasuries, AFS MBS)" or similar. Report the loss on its HQLA-only part as a second line.
  - Add one reported row for the HTM MBS's worst Basel loss under A-17 (new output file; reporting only, no constraint), so that the three pools (Treasury, AFS, HQLA including HTM) are named and sized.
  - Fix the abstract sentence.
- **Tag:** ADAPT (definitions and reporting; the inputs are Verified rows).

### 4. The proposal sets a tight limit on the pool with little risk and no level on the pool with most risk, and its "cost" argument is a non sequitur on a flattering basis
- **Gap:**
  - Table 5 sets a 4% ceiling for the Treasury pool (x0 at 3.03%) but only "report; level a team decision (D2)" for the whole AFS buffer at 12.04% (l.294-295).
  - The argument that the pool "is the decision that matters" (l.217) rests on the income given up under 3% and 5% whole-buffer caps. Inference: that measures the cost of a chosen *level* far below current exposure, not the importance of the pool.
- **Why it matters:**
  - Rubric 3 (30%, "logical consistency, feasibility, effectiveness").
  - Rows T7, T8, S4, S5.
  - SR 10-1 asks for limits that are neither never nor routinely breached (reg_checklist row 52). A limit without a level cannot be tested against that.
- **Evidence:**
  - income_gap_share.csv rows 5-7 (-4.05 / -2.81 / -0.16% of NII) are market-basis. A-18 credits x0's MBS at 5.50% (l.209), while USB discloses an AFS MBS book yield of 3.91% (bank_profile MBS-5) and MBB paid 3.52% (mbs_dividend_check.csv; adverse item 23, "not linked to item 21").
  - Table 2 already uses a proceeds basis for the Treasury repositioning. Using the same basis for MBS sales would be consistent (inference: the income given up would be smaller).
  - Table 3: over the full 2026 window the MBS-aware allocations *lead* x0 by 0.307-0.377bn.
  - team_decisions.md D2 lists no whole-buffer option (only Treasury-pool levels, l.28).
- **Suggested fix:**
  - ADAPT: recompute the MBS-aware income cost on the proceeds/book basis (script) and show both bases. Link the yield-proxy bias to the cost sentence.
  - Rewrite l.217 so the cost is attributed to the cap level.
  - Add whole-buffer options to D2, with evidence for each, for example: the current hedge band (7.31-12.04%); the OCC/Basel 15% scale (whole-bank, labelled); or "no increase from the snapshot" as a ratchet. The team picks the level.
- **Tag:** ADAPT (basis and wording). The level itself is a team decision (RETHINK only if the team declines to set any level, which would drop the practicality of thesis point 2).

### 5. The MBS ratio (2.4-4.0x, "never below 2.2x") is presented as a floor, but its main driver is a cross-bank duration the model over-predicted by 1.35x out of period
- **Gap:** The thesis statements (abstract, Sec. 1 point 2, Sec. 10) carry the ratio and the 2.2x floor without the out-of-period accuracy evidence (adverse item 17) or the denominator's placement dependence (adverse items 19, 26, 31).
- **Why it matters:**
  - Rubric 2 (30%, "validity of results").
  - Rows T6, M7.
- **Evidence:**
  - mbs_hedged_band_summary.csv: 3.97 (unhedged), 2.41 (all hedges on MBS), 2.18 (duration -1y, all on MBS).
  - Sec. 6.3 l.245: predicted MBS loss 1.35x the realized loss in the oil window, wrong in the other direction in March 2023.
  - x0_bills_cap.csv: the denominator rises to 3.26% when bills are capped. Adverse item 26: all-10y gives 1.83x (under Verifier re-check).
  - A-17 is a 2020-23 cross-bank average (Fuster Table A.4), not USB's book. USB discloses only maturities (WAM 5.8y; bank_profile D5).
- **Suggested fix:**
  - ADAPT: say "about 2-4 times under our assumed MBS durations" in the abstract and Conclusion. In Sec. 6.3, add one sentence linking the 1.35x over-prediction to the ratio. Since the error ran both ways, the honest statement is that the direction of the bias is unknown, so the ratio is a model range, not a floor.
  - Optionally have a script report the ratio with the MBS shock scaled by the realized/predicted factor, as a sensitivity.
- **Tag:** ADAPT.

### 6. "Size matters more" compares a stock with a flow, rests on a Category II move that is conditional, and leaves the capital half of that move unsized
- **Gap:** Sec. 4 l.75 and the abstract compare a one-off 12.5bn HQLA need with 0.031bn a year of income without a common metric. The Category II trigger is not computed (four-quarter average). The thesis omits that a Category II move would also end the AOCI opt-out (Sec. 3 l.65), the risk most directly tied to the buffer's unrealized losses.
- **Why it matters:**
  - Rubric 1 (framing) and rubric 3.
  - Rows T3, R4, R5, S3.
  - Thesis point 1.
- **Evidence:**
  - category2_shortfall.csv (12.5bn at 4Q25; 10.0bn at 3Q26).
  - Q2 2026 average assets 694.7bn, spot 725.9bn (Sec. 3). 249.30(d)(1) lag.
  - Bank AOCI loss 6.789bn (Sec. 4 l.92; RC-R). 217.22(b)(2)(i).
  - Currency: in June 2026 ABA and BPI asked the Fed to recalibrate and index the tailoring thresholds (exists, not read: https://bankingjournal.aba.com/2026/06/aba-bpi-urge-fed-to-modernize-regulatory-tailoring-thresholds/ ; https://bpi.com/bpi-aba-urge-federal-reserve-to-adjust-tailoring-rule-thresholds/). Search found no Fed proposal re-indexing the $700bn line. The March 2026 proposals index other thresholds (exists, not read: https://www.fdic.gov/news/financial-institution-letters/2026/regulatory-capital-rule-category-i-and-ii-banking).
- **Suggested fix:**
  - ADAPT: by script, add (a) the four-quarter average total assets from the 10-Qs held; (b) a pro forma CET1 ratio with AOCI included (holding-company AOCI if sourced, else the bank figure, labelled); (c) an annual carry cost of closing the shortfall at a stated, labelled spread, so the comparison with 0.031bn/yr is like for like. Otherwise drop the "against 0.031bn a year" comparison.
  - FILL: the regulatory agent reads the ABA/BPI letter and checks the Fed proposals page for any threshold-indexing proposal, then adds a reg_checklist row.
- **Tag:** ADAPT + FILL.

### 7. The recommendation "keep the reported mix's duration" has no decision criterion, and the paper's own evidence leans the other way
- **Gap:** Sec. 8 l.285 justifies keeping x0's duration because "the 2026 replays do not settle that bet". An unsettled bet supports any duration, and the two term-premium estimates the paper cites are positive.
- **Why it matters:**
  - Rubric 3 (logical consistency).
  - Rubric 1: the RQ asks *how* to allocate. Rows T2, T9, T14.
- **Evidence:**
  - Sec. 5.2 l.114: ACM 0.75pp, Kim-Wright 0.57pp at the freeze.
  - tr_static_vs_fwd.csv: total return is flat under forwards and rises with duration on a static curve.
  - Table 4: no allocation wins every window.
- **Suggested fix:**
  - ADAPT: state the criterion. For example: "the board's risk appetite, revealed by x0 at about 3% of Tier 1 for this pool, is the binding choice. Within it, extra duration earns a model-estimated positive but unproven term premium, and the gain (0.19% of NII) is within our placement uncertainty, so we do not recommend moving."
  - Give the concrete frontier allocation at x0's loss beside it (reported_mix.csv `frontier_income_nocov`; frontier_base.csv), so the RQ gets a direct answer before the paper argues it is small.
- **Tag:** ADAPT.

### 8. Next-quarter monitoring skips the thesis's own key metric, and the 2Q26 data show that the pool the thesis says matters grew
- **Gap:** "The gate six months on" re-runs the earn-back, and Sec. 8 monitors the LCR and the Category II shortfall. The whole-AFS-buffer loss (Table 5's new row) is not recomputed at 30 Jun 2026. The 10-Q shows AFS MBS up to 47.296bn FV with WAM up from 5.8 to 6.3 years.
- **Why it matters:**
  - Brief "Results Validation" ("monitor the actual results ... for the next quarter").
  - Rubric 2 and 3.
  - Rows T13, S5, Q3.
- **Evidence:**
  - bank_profile D1 (Verified).
  - Table 5 trigger "rise of 1 point from 31 Dec 2025 (12.04% unhedged)" (l.295).
  - The Treasury-pool roll-down to 2.74% at 30 Jun 2026 is reported (l.294), so the machinery exists.
- **Suggested fix:**
  - ADAPT: a script recomputes the whole-buffer worst loss and the hedge band at 30 Jun 2026 (2Q26 AFS MBS, the 2026-06-30 curve, Tier 1 60.802 per bank_profile X2, hedged AFS 22.882 per H3), labelled as post-freeze monitoring, not a re-optimisation.
  - Report the result against the +1pt trigger.
- **Tag:** ADAPT.

### 9. The thesis's central claim rests on the Lead's model alone; literature that would support or test it is held or easy to name but not used
- **Gap:**
  - No source is cited for "the composition within Level 1 matters little" or for "the MBS pool carries the risk".
  - Hanson et al. (2024, p. 29), already cited in Sec. 2, proposes tightening the agency-MBS limit and a duration haircut. That is direct support for thesis point 2, but it is not linked in Sec. 6.3 or 8.
  - The paper cites "press reports" for the LCR discount-window review although the Bowman speech and testimony are held locally (reg_checklist l.189).
- **Why it matters:**
  - Rubric 1 and documentation (10%).
  - Rows T1, T5, T7, R6.
  - Matrix section J.
- **Evidence:**
  - lit_synthesis / paper Sec. 2 l.45 (Hanson).
  - inputs/regulations/fed_bowman_speech_liquidity_2026-03-03.pdf and fed_bowman_testimony_2026-06-04.pdf.
  - Newer items (exist, not read):
    - Fed Senior Financial Officer Survey, Sep 2025 (return on reserves vs other HQLA "mildly important"): https://www.federalreserve.gov/data/sfos/files/senior-financial-officer-survey-202509.pdf
    - BIS Quarterly Review Sep 2025, Box A: https://www.bis.org/publications/qr-202509/international-liquidity-standards-and-banks-demand-central-bank-reserves
    - Dallas Fed WP 2525 (2025), income vs MTM across maturity ladders: https://www.dallasfed.org/~/media/documents/research/papers/2025/wp2525.pdf
    - LCR discount-window proposal expected in Q4 2026 (risk.net): https://www.risk.net/regulation/7964255/imminent-us-shake-up-of-lcr-slated-to-include-discount-window
- **Suggested fix:**
  - FILL: literature-triage reads the SFOS 2025 and BIS Box A pages (and optionally the Dallas Fed paper) and adds lit_matrix rows.
  - The Lead links Hanson p. 29 in Sec. 6.3 and 8.
  - Replace "press reports" with the Bowman citations.
  - Cite or drop SRP98, LCR20 and LCR40 (References only).
- **Tag:** FILL.

### 10. Documentation and presentation: length, a misdescribed replay in the abstract, and stale companion files
- **Gap:** Four items:
  - The PDF is 25 pages against a 12-15 target (handoff step 0).
  - The abstract says the "frozen 31 December 2025 allocations" were replayed "through 2026 and March 2023". The actual-balance-sheet 2023 test uses 4Q22 frontiers (Sec. 7 l.275; global_plan addenda).
  - `docs/decision_rule_repositioning.md` still shows earn-back 4.1y (base) and 2.9y (all 10y), against 4.6y and 3.2y in the paper.
  - "TEAM: author names" and D1 remain open.
- **Why it matters:** Rubric 4-5 (20%). Rows V3, Q7.
- **Evidence:** as cited above. adverse_results_2026-12-08.md header notes the 4.6y change.
- **Suggested fix:**
  - ADAPT: fix the abstract sentence.
  - Add a dated "superseded figures" note to the decision-rule doc rather than editing history.
  - When cutting to 15 pages, keep the thesis evidence (Tables 2, 5, the 6.3 hedge band) and move the variants, the MBS sales sensitivities and the 2023 detail to an appendix.
- **Tag:** ADAPT.

## Three readers: what each would ask that nothing in the repo answers

**Skeptical bank risk practitioner**
- Your coupon-reset earn-back is basically remaining maturity. Why would a 3-year gate ever let me sell the long, deep-discount bonds, and why compare it with peers who bought something different? (Finding 2)
- "Whole buffer" includes 24bn you say isn't HQLA and leaves out 66bn of HTM MBS that is. Which number goes in my limit report? (Finding 3)
- You limit the Treasury sleeve at 4% and leave the MBS sleeve, at three or four times the risk, without a number. Which limit would ALCO actually breach first? (Finding 4)
- Your income cost of selling MBS uses a 5.50% yield on bonds I carry at 3.91%. What is the cost on my books? (Finding 4)
- AFS MBS grew and lengthened in 1H26. What did your whole-buffer metric read at June? (Finding 8)

**U.S. supervisor**
- SVB's problem was HTM. Your pool-naming argument stops at AFS. Where is the HTM MBS rate risk relative to HQLA? (Finding 3)
- You say Category II "would" open a 12.5bn gap. What is the four-quarter average today, when does 249.30(d) bite, and what happens to CET1 when the opt-out ends? (Finding 6)
- The OCC's yardstick for a bank your size is whole-bank EVE. Why should a buffer-level limit, on either pool, carry weight? (R3; the paper labels its limits as the authors' own, which is the right answer, but it should say so in Sec. 8 rather than leaning on "OCC 15% whole-bank scale" in Table 5's justification column.)
- You cite press reports on an LCR change when you hold the Governor's speech. (Finding 9)

**Course professor (rubric and brief)**
- Your question asks how to allocate the buffer. Your answer is "keep what they have and govern elsewhere". Where did you re-scope the question, and on what criterion is "keep" optimal? (Findings 1, 7; rubric 1, 20%)
- Is "the mix matters little" a result, or a consequence of measuring on one axis and dividing by whole-bank NII? (Finding 1; rubric 2, 30%)
- Your proposal's most important limit has no level. Is that feasible and effective? (Finding 4; rubric 3, 30%)
- You were asked to monitor the next quarter. You did, for the gate and the LCR. Why not for the metric your thesis rests on? (Finding 8)
- Fifteen pages, please. (Finding 10)

## What is solid (do not redo)
- **Size facts:** the LCR series and 7.2bn headroom, the Category II shortfall arithmetic by script (category2_shortfall.csv), the 249.30(d) lag and the AOCI consequence of Category II from rule text (T3 facts, R1, R4, R5).
- **Value-neutrality of a coupon reset and the two-decision split** (coupon reset vs duration add-on): Table 2 and reset_forward_return.csv (T10, X3). The capital-gate arithmetic (pro_forma_cet1.csv, T12).
- **Hedge treatment:** the hedged-share bands for x0 and the whole AFS book, conventions stated, Verified inputs (T15, X4, B4).
- **Accrual vs total return:** reported, defended for an opt-out bank, and the term-premium estimates sourced (M2, T2).
- **The fact that AFS MBS carry more modelled rate risk than the AFS Treasury pool at x0** (9.00% vs 3.03% of Tier 1 at base A-17; MBS alone never below 4.07% even fully hedged). The direction is robust across the tested range. Only the ratio's precision (Finding 5) and the pool's naming (Finding 3) need work.
- **Discipline:** the freeze by hash, in-sample vs held-out separation, the adverse-results inventory (which already lists items 17, 19 and 23), honest labelling of model vs USB figures, and the reproducibility apparatus (M9, V2, V4, Appendix A).
- **The funding profile and uninsured-share trigger** (B2, S2), and the re-based SC/m* triggers (S6).

Sources (web, 2026-12-08; all exist, not read):
- [ABA Banking Journal, ABA-BPI urge Fed to modernize tailoring thresholds](https://bankingjournal.aba.com/2026/06/aba-bpi-urge-fed-to-modernize-regulatory-tailoring-thresholds/)
- [BPI, BPI and ABA urge Federal Reserve to adjust tailoring rule thresholds](https://bpi.com/bpi-aba-urge-federal-reserve-to-adjust-tailoring-rule-thresholds/)
- [FDIC FIL 2026, Regulatory capital rule, Category I and II](https://www.fdic.gov/news/financial-institution-letters/2026/regulatory-capital-rule-category-i-and-ii-banking)
- [Risk.net, Imminent US shake-up of LCR slated to include discount window](https://www.risk.net/regulation/7964255/imminent-us-shake-up-of-lcr-slated-to-include-discount-window)
- [Fed Senior Financial Officer Survey, Sep 2025](https://www.federalreserve.gov/data/sfos/files/senior-financial-officer-survey-202509.pdf)
- [BIS Quarterly Review Sep 2025, international liquidity standards and reserve demand](https://www.bis.org/publications/qr-202509/international-liquidity-standards-and-banks-demand-central-bank-reserves)
- [Dallas Fed Working Paper 2525 (2025)](https://www.dallasfed.org/~/media/documents/research/papers/2025/wp2525.pdf)
