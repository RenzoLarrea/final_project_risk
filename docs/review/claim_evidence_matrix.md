# Claim-evidence matrix: paper draft 3 plus thesis rewrite (S5)

Baseline commit **5174720** ("Paper: thesis rewrite ..."). Gap Analyst, clean context, 2026-12-08. This file replaces the draft-1 matrix (baseline ea64296; in git history).

Scope: the rewritten argument in `docs/paper/paper.md`, read in its rendered form `docs/paper/build/paper.md`. That covers the YAML abstract, the Sec. 1 "Our argument" paragraph with points 1-3, Sec. 6.2 "The gate six months on", the Sec. 6.3 paragraphs "Hedges narrow the gap ..." and "The MBS-aware optimum costs income", the Sec. 8 "Answer to the research question" paragraph, the Table 5 whole-AFS-buffer row, and the Sec. 10 Conclusion. The rest of the paper is read as context. Line numbers ("l.") refer to `docs/paper/build/paper.md`.

Conventions:
- Every number is quoted from the repo file named beside it. I computed nothing.
- "Inference" marks my own reasoning.
- "exists, not read" marks web items found by search on 2026-12-08.
- Currency: F = Foundational, C = Current, D = Dated.
- Status: S = Supported, W = Weak, U = Unsupported, X = Contradicted.
- Section letters: T = thesis (new); P = framing and literature; R = regulation; B = bank profile; M = model; X = results; V = validation; S = proposal (Table 5); Q = brief or rubric items; J = source audit.

## T. The thesis (rewritten sections), the focus of this review

| ID | claim / decision (where) | supporting literature | supporting regulation / practice | data | counter-evidence or strongest objection | currency | status |
|---|---|---|---|---|---|---|---|
| T1 | "The Treasury mix turns out to matter little": at x0's own worst loss the optimizer adds 0.031bn/yr, 0.19% of NII (abstract l.6; Sec. 1 l.23; Sec. 8 l.285; Sec. 10 l.326) | none in repo argues it directly. Ihrig 2018 (Table 2: reserve shares 0-79% depending on risk aversion) suggests banks treat composition as a real choice. Fed SFOS Sep 2025 (respondents rank the return on reserves relative to other HQLA as "mildly important"; exists, not read: https://www.federalreserve.gov/data/sfos/files/senior-financial-officer-survey-202509.pdf) | none needed | income_gap_share.csv row 2: gap 0.03136, 0.187% of NII 16.765. reported_mix.csv: gap_pct_nocov 1.378 (base), 1.457 (2y/5y), 0.006 (all 10y) | (a) The claim is measured on one axis only: accrual gain at a fixed loss. On the risk axis the same pool spans a 0% loss (all reserves) to 15.7% of Tier 1 (all 10y, Sec. 6.1 l.161), so the mix sets the pool's risk. (b) Ex post the mix drove outcomes as large as the effects the paper calls material. Table 4 net returns (replay_windows.csv): full window 0.518 (10% cap) to 1.161 (all bills); oil window -0.607 to 0.797. Handoff S4: 15% cap -1.300 in the oil window. Table 3 MBS-aware leads are 0.307-0.377. (c) Placement: the gap is about 0 under the all-10y placement (adverse item 19). (d) Denominator: a 63bn pool is set against whole-bank NII. (e) "Income" is market-basis accrual, not reported NII (Sec. 5.2). Inference: the defensible claim is "the optimizer adds little to x0 at x0's risk", not "the mix matters little" | n/a (own model) | W |
| T2 | The extra accrual is a term-premium bet (abstract; Sec. 1; Sec. 6.1 l.167; Sec. 10) | Hull App. B (forward identity); ACM and Kim-Wright term-premium estimates at freeze (lit_matrix "TERM PREMIUM ... corrected"; ACM row Unverified by design) | none needed | tr_static_vs_fwd.csv; frontier_switches.csv tr_fwd | Both estimates are positive (0.75 and 0.57 pp, Sec. 5.2 l.114). On the paper's own evidence the bet has positive expected value. That cuts against "keep x0 duration" unless a risk-appetite argument is made (see T9) | C | S |
| T3 | Size: LCR headroom about 7.2bn; Category II shortfall about 12.5bn; "matters more" than the mix (abstract; Sec. 1 pt 1; Sec. 4 l.75; Sec. 10) | none in repo for the "matters more" comparison | 249.30(c) Table 1, 249.30(d)(1) lag, 252.5 (reg_checklist) | usb_lcr_quarterly.csv (Verified); category2_shortfall.csv: 90.5% / 12.5bn (4Q25), 92.8% / 10.0bn (3Q26) | (a) Sec. 4 l.75 compares a one-off stock (12.5bn of HQLA) with an annual flow (0.031bn/yr). The cost of closing the shortfall (carry or funding spread) is not computed, so there is no common metric. (b) The shortfall is conditional. Four-quarter average assets are not computed (Sec. 3 l.65), and Q2 2026 average assets were 694.7bn. In Jun 2026 ABA and BPI asked the Fed to recalibrate and index the tailoring thresholds (exists, not read: https://bankingjournal.aba.com/2026/06/aba-bpi-urge-fed-to-modernize-regulatory-tailoring-thresholds/ ; https://bpi.com/bpi-aba-urge-federal-reserve-to-adjust-tailoring-rule-thresholds/). (c) The capital side of a Category II move (AOCI opt-out lost, 217.22(b)(2)(i), Sec. 3 l.65; bank AOCI loss 6.789bn, Sec. 4 l.92) is not sized in the thesis | C | W (facts S; the comparison is U) |
| T4 | "No reallocation within Level 1 changes either figure" (Sec. 1 pt 1) | Drehmann-Fu pp. 7-8; Feldberg p. 1 | 249.21; 249.22(a)(3) hedged-HQLA caveat is stated | lcr_check.csv | none (true by construction) | C | S |
| T5 | Pool: AFS agency MBS make the "buffer's worst Basel loss" 12.04% vs 3.03% (Sec. 1 pt 2; Sec. 6.3 l.213) | Fuster et al. 2026 Table A.4 (A-17; cross-bank FR Y-14Q averages, 2020-23); Hanson et al. 2024 p. 29 (tighten the 40% agency-MBS limit; duration haircut). The paper cites Hanson in Sec. 2 but does not link it here | none for a buffer-level limit | mbs_hedged_band.csv row 2: 12.037 / 9.005 / 3.032 | (a) Pool naming: under A-16, 24.300bn of the 45.752bn AFS MBS is non-HQLA (Sec. 6.3 l.207), yet it is inside "the buffer's" loss. The 66.146bn FV of HTM MBS, over which A-16 spreads the Level 1/2A amounts, is outside it (bank_profile MBS-4, MBS-5b). Inference: the "whole AFS buffer" is neither the whole HQLA buffer nor HQLA only. (b) The abstract (l.6) says the LCR counts these MBS "as Level 1 or as Level 2A at 85%". By A-16, more than half are treated as non-HQLA | C (Fuster, Hanson) | W |
| T6 | Ratio 2.4-4.0x the unhedged Treasury pool at base A-17; "never below 2.2x" across the duration/convexity range (Sec. 1 pt 2; abstract; Sec. 10) | Fuster Table A.4 (A-17) | none | mbs_hedged_band_summary.csv: M0 3.97 / 3.19 / 2.41; M_Dm1 at 100% on MBS 2.18; M_C0 2.21 | (a) Model accuracy: in the oil window the predicted MBS loss was 1.35x the realized one, and it erred the other way in 2023 (Sec. 6.3 l.245; adverse item 17). This is not carried into the thesis statements. (b) Denominator placement: the bills-capped x0 loss is 3.26% (x0_bills_cap.csv; Sec. 9). The all-10y placement gives 1.83x (adverse item 26, under Verifier re-check). (c) The denominator is held unhedged while the numerator is hedged. That is conservative for the ratio and fine, but it should be said | C | S at base; W as a "floor" |
| T7 | "A loss limit means little unless it names its pool" (abstract; Sec. 1; Sec. 6.3; Sec. 8; Sec. 10) | Hanson p. 29 (implicitly, MBS-specific treatment) | OCC handbook and SRP31 measure whole-bank EVE (Sec. 3) | as T5 | Inference: as a principle it is close to self-evident. Its force depends on (i) naming the pool correctly (T5a) and (ii) setting a level for the pool that carries the risk. Table 5 sets 4% for the Treasury pool and "report; level a team decision (D2)" for the whole AFS buffer (l.294-295). team_decisions.md D2 has no whole-buffer option yet (handoff next step 3) | C | W |
| T8 | MBS-aware optimum gives up 4.05/2.81/0.16% of NII at 3/5/10% whole-buffer caps, "15 to 22 times the 0.19%", "that is why the choice of pool ... is the decision that matters" (Sec. 6.3 l.217) | none | none | income_gap_share.csv rows 5-7; mbs_summary.csv | (a) Non sequitur (inference): the cost arises because the caps (3%, 5%) lie far below x0's own 12.04%. It measures the cost of a *level*, not the importance of the pool. (b) Basis: market-basis accrual. A-18 credits x0's MBS at 5.50% (Sec. 6.3 l.209), while USB's disclosed AFS MBS book yield is 3.91% (bank_profile MBS-5) and MBB paid 3.52% (l.247; adverse item 23). Inference: on the proceeds basis the paper itself uses for repositioning (Table 2), the income given up would be smaller. Expressing it as % of reported NII invites a reported-earnings reading it does not have. (c) Realized: over the full 2026 window the MBS-aware allocations *lead* x0 by 0.307-0.377bn (Table 3) | n/a | W |
| T9 | Recommendation: "keep the reported mix's duration" (Sec. 8 l.285; Sec. 10 l.330) | none | 252.34 (board sets tolerance) | Table 4; tr_static_vs_fwd.csv | It is justified by "the 2026 replays do not settle that bet", which is an absence of evidence and would support any duration. The positive term-premium estimates (T2) point the other way. Inference: what the evidence does support is "x0's 3.03% is the revealed risk appetite; within the board's limit, added duration is a term-premium bet with positive model-estimated premium and unproven realized value" | C | W |
| T10 | Repositioning is a capital decision, value-neutral before tax and costs (Sec. 1 pt 3; Sec. 6.2 l.191; Sec. 8) | Mercer 2023 p. 4 (earn-back definition); Fuster 2026 (opt-out banks rarely sell) | 91 FR 15336 ("often reluctant to sell"); peer releases (lit_matrix REPOSITIONING 1-8) | reset_forward_return.csv (keep = reset = 0.719) | none in repo | C | S |
| T11 | Gate: earn-back at most 3 years; 1-5y bucket 3.26y (Dec 2025) and 3.10y (Jun 2026), "just outside", so "the level the board chooses decides the answer" (abstract; Sec. 1 pt 3; Sec. 8 l.305-307; Sec. 10) | Mercer sample 1-2.8y; small-bank disclosures 1-3.27y; Synovus about 5y | none (no rule sets an earn-back) | gate_2q26.csv: <=1y WAM 0.8 / EB 0.87; 1-5y WAM 3.3 / EB 3.26 (Dec) and WAM 3.1 / EB 3.10 (Jun); 5-10y WAM 6.7 / EB 9.04 and WAM 6.2 / EB 8.62 | (a) Inference, to be checked by script: for a value-neutral reset into the *same maturity* (the paper's construction), the simple earn-back depends only on remaining maturity and the reinvestment yield, and is about equal to or above remaining life. The repo's own columns show EB tracking WAM in the two shorter buckets. A 3-year gate is therefore close to a rule of "sell only bonds within about 3 years of maturity", and the 3.26 to 3.10 "progress" is six months of roll-down. (b) Peer earn-backs of 1-3 years come from trades that reinvested into other assets or tenors (inference; S&P items in the draft-1 matrix, exists, not read). They are not comparable to a same-maturity reset metric. (c) The 5-10y bucket's EB (9.04) is above its WAM (6.7). Under value-neutrality that suggests the bucket's FV and the Treasury par yield at WAM are inconsistent (agency debt, spread or maturity spread within the bucket; inference). Its "far off" verdict and the "lowest-yielding lots first is the worst choice" remark (l.191) may partly be an artifact | C (peers) | W |
| T12 | Capital gate met at every step (CET1 10.75 to 10.48 whole line pre-tax) | peer targets (Synovus 10.0-10.5, Comerica 10) | SCB letter (CET1 requirement 7.1%) | pro_forma_cet1.csv; gate_2q26.csv | The floor (10%) is anchored on smaller peers. USB discloses no CET1 target (decision_rule doc). Acceptable, and labelled the authors' choice | C | S |
| T13 | "The gate six months on": same verdict; 1H26 AFS sales 8.146 vs 3.525; <=1y bucket 1.725 to 0.010; book yield 2.61% to 3.11%, "consistent with a partial repositioning" (Sec. 8 l.307) | none | none | gate_2q26.csv context rows; bank_profile X8-locator-corrected, X14 | Not a test of the recommended strategy, and labelled as such. Missing from the same 10-Q: AFS MBS rose to 47.296 FV with WAM 5.8 to 6.3 years (bank_profile D1). So the pool the thesis says matters grew and lengthened, and the whole-buffer row (T7) is not recomputed at 2Q26 | C | S (as stated); gap in coverage |
| T14 | Answer to the research question: three tiers of limits (size, mix with named pool, repositioning gate) (Sec. 8 l.285; Table 5; Sec. 10) | see T1-T11 | 252.34(a), (f), (g); SR 10-1; SR 12-2 FAQ 7; SR 10-6 and the 2023 addendum | Table 5 | The RQ (spec s2) asks how to allocate among reserves, bills and Treasuries. The answer given is "keep x0 and govern elsewhere". Inference: a grader can accept that only if Sec. 1 explicitly re-scopes the question (it says "the optimization answers its own question", l.23) and if the elsewhere-governance has levels (T7). Rubric 1 (20%: "appropriate framing") and rubric 3 (30%: "logical consistency, feasibility") | C | W |
| T15 | Hedges narrow the gap but do not close it: 7.31 (all on MBS), 7.71 (pro rata), 9.21 (all on Treasuries, capped) (Sec. 6.3 l.215) | Granja 2024 (limited hedging) | 249.22(a)(3) | mbs_hedged_band.csv rows 6, 16, 26; bank_profile X9, X10, H3 | Convention: hedged notional reprices like bills, with no swap spread or basis (stated). Portfolio-layer hedges (9.2bn of 20.7bn closed portfolios, X10) are typical for prepayable pools. Inference only: since ASU 2022-01 the method also covers non-prepayable assets, so this does not identify the asset class | C | S |

## A. Framing and literature (context; carried forward from the draft-1 matrix and updated to draft 3)

| ID | claim / decision | supporting literature | supporting regulation / practice | data | counter-evidence or strongest objection | currency | status |
|---|---|---|---|---|---|---|---|
| P1 | RQ: allocate the movable pool to maximise 12-month income under LCR, SC and a Basel-shock loss cap (Sec. 1 l.19) | Halaj 2013; Ihrig 2018 | 252.34(c)(6)(iv) | P = 63.244 (F33, provisional) | Draft 3 adds the funding profile and the Category II shortfall (Sec. 4), which answers draft-1 finding 5 in part. The thesis now argues the RQ's decision is small (T14) | F/D | W |
| P2 | SVB: liquid-in-name securities with losses (Sec. 1) | Jiang 2023; Feldberg 2023 | Fed SVB review | n/a | SVB's losses were mostly HTM. The thesis's "whole buffer" excludes HTM (T5) | C | S |
| P3 | The LCR fixes size, not mix (Sec. 1-3, 5.4) | Drehmann-Fu; Feldberg; Hanson; BIS QR Sep 2025 Box A (exists, not read: https://www.bis.org/publications/qr-202509/international-liquidity-standards-and-banks-demand-central-bank-reserves) | 249.21; 249.22(a)(3) now cited | lcr_check.csv | none | C | S |
| P4 | Composition as risk-return (Sec. 2) | Halaj 2013; Ihrig 2018 | none | n/a | Dated anchors. No current source on the one-period static form. Dallas Fed WP 2525 (2025) on income and MTM across maturity ladders exists, not read: https://www.dallasfed.org/~/media/documents/research/papers/2025/wp2525.pdf | F/D | W |
| P5 | Duration is not risk in isolation; deposit franchise (Sec. 2, 9) | DSS 2018; DSSW 2023 | SR 10-1 | frontier_switches dnii | The thesis ranks pools by buffer-only loss and is silent on the deposit hedge (Sec. 9 states it) | F/C | S |
| P6 | Liquidity as price risk; SC as a sale-based upper bound (Sec. 2, 5.4) | Feldberg; Hanson; Feinstein | 252.35(a); BCBS 2023 p. 30; DW margins table | coverage_budgets.csv | Addressed in draft 3 (upper-bound wording) | C | S |
| P7 | Novelty, non-systematic search (Sec. 2) | lit_matrix search-negative row | none | n/a | Wording properly hedged | C | W |

## B. Regulation (Sec. 3)

| ID | claim / decision | supporting literature | supporting regulation / practice | data | counter-evidence or strongest objection | currency | status |
|---|---|---|---|---|---|---|---|
| R1 | Category III, alpha 0.85, LCR >= 100% | none | 249.30, 249.10, 50.30 | LCR disclosures | none | C | S |
| R2 | Reg YY stress tests, buffer, limits; levels are the firm's | none | 252.34-35 | none | none | C | S |
| R3 | Basel IRRBB is a benchmark; OCC exam procedures reach USB (>=250bn) | none | SRP31; OCC handbook PDF p. 45 | none | A supervisor's yardstick is whole-bank EVE, not a buffer-level loss. Pool limits are not a supervisory construct (inference; no source in repo either way) | C | S |
| R4 | AOCI opt-out at the bank; 2026 proposal; Category II removes the opt-out | none | 217.22(b)(2)(i), 217.100(b)(1); 91 FR 15337 | RC-R items 3, 3.a | The size of the CET1 effect of losing the opt-out is not computed (T3c) | C | S |
| R5 | Category risk: 725.9bn spot vs 694.7bn Q2 average; four-quarter average not computed | none | 252.5; 249.30(d)(1) | 10-Q pp. 30, 74 | Industry push to recalibrate thresholds (T3b, exists, not read). No Fed proposal to re-index the $700bn Category II line was found by search; March 2026 capital proposals index other thresholds (exists, not read: https://www.fdic.gov/news/financial-institution-letters/2026/regulatory-capital-rule-category-i-and-ii-banking) | C | S (with a currency gap) |
| R6 | LCR review crediting the discount window: "press reports" (Sec. 9 l.322) | none | Bowman speech 2026-03-03 and testimony 2026-06-04 are **held locally** (inputs/regulations; reg_checklist l.189) | none | The paper cites press when the primary source is in the repo. Still no proposal (search 2026-12-08: risk.net/centralbanking report a proposal expected in Q4 2026; exists, not read: https://www.risk.net/regulation/7964255/imminent-us-shake-up-of-lcr-slated-to-include-discount-window) | C | W (citation) |

## C. USB profile (Sec. 4)

| ID | claim / decision | supporting literature | supporting regulation / practice | data | counter-evidence or strongest objection | currency | status |
|---|---|---|---|---|---|---|---|
| B1 | LCR series; headroom 7.2bn | none | none | usb_lcr_quarterly.csv | Quarterly averages, not point in time (Sec. 9 states it) | C | S |
| B2 | Funding profile and uninsured share 52.20% / 53.09% (bank-level) | Jiang 2023; DSSW 2023 | 252.34(g)(2)(i) | funding_profile.csv; uninsured_share.csv | none | C | S |
| B3 | Movable pool 63.244, provisional | none | none | F33 | Entity mix (Sec. 4 states it) | C | W |
| B4 | Hedges: 25.062 AFS in FV hedges; class undisclosed | Granja 2024 | 249.22(a)(3) | bank_profile H2-H4, X9-X10 | Addressed in draft 3 | C | S |
| B5 | NII sensitivity; no EVE disclosed | none | none | bank_profile M1, Table 20, Table 9 | none | C | S |
| B6 | AFS MBS 45.759 (45.752 agency); HTM 76.170 / 67.079 | none | none | bank_profile MBS-1 to MBS-5b | The 2Q26 AFS MBS growth (47.296, WAM 6.3) is not reported (T13) | C | S |

## D. Model (Sec. 5) and MBS extension assumptions

| ID | claim / decision | supporting literature | supporting regulation / practice | data | counter-evidence or strongest objection | currency | status |
|---|---|---|---|---|---|---|---|
| M1 | x0 placement in 5y (A-01, A-05); bills upper bound | none | none | reported_mix.csv; x0_bills_cap.csv; bank_profile X13 buckets | The disclosed buckets (X13) are now used for the gate but not to rebuild x0. The thesis's denominator (3.03%) rests on the assumed placement (T6b) | C | W |
| M2 | Accrual objective, defended for an opt-out bank; total return reported | Hull App. B | DIS70.5 | tr_static_vs_fwd.csv | Addressed in draft 3 (draft-1 finding 1) | F | S |
| M3 | Duration-convexity pricing at maturity points | Hull 14.6 | SRP31.91-92 | shock_check_summary.csv | none | F | S |
| M4 | Loss cap kappa x T1, Basel scale, labelled ours | none | SRP31.82; SR 12-2 FAQ 7 | F12 | The whole-bank scale is applied to two different pools (Treasury, AFS) in Table 5 | C | S |
| M5 | SC and m* (custom) | Feinstein Remark 5.1 | 252.35 | coverage_budgets.csv; x0_m_star.csv | A-10 unsourced (bank_profile D5) | C | W |
| M6 | A-16 LCR level spread pro rata over AFS and HTM MBS; non-HQLA remainder stands in for pledged | none | 249.20; 249.21(d) | MBS-6, MBS-7 | Pledged 17.2bn covers all securities, not only MBS (E1). The 24.3bn non-HQLA remainder is larger than the whole pledged total (inference from the quoted figures). Feeds T5a | C | W |
| M7 | A-17 Fuster cross-bank D and C | Fuster 2026 Table A.4 | none | mbs_hedged_band_summary.csv | USB-specific WAM 5.8y (MBS-5) is a maturity, not a duration. Over-prediction of 1.35x in 2026 (T6a) | C | W |
| M8 | A-18 MBS yield 5.50% | FRED MORTGAGE30US less 0.65pp wedge | none | mbs_dividend_check.csv | USB's AFS MBS book yield is 3.91% (MBS-5) and MBB paid 3.52%. Both flatter x0 income (T8b) | C | W |
| M9 | Freeze by hash before replay | none | none | global_plan addenda | Fuster version date note (global_plan l.51) | n/a | S |

## E. Results and validation (Sec. 6-7)

| ID | claim / decision | supporting literature | supporting regulation / practice | data | counter-evidence or strongest objection | currency | status |
|---|---|---|---|---|---|---|---|
| X1 | Base frontier is linear; corner in 10y; shadow price 0.0491 | none | none | frontier_base.csv | The corner is partly a product of the menu (stated) | n/a | S |
| X2 | x0 close to frontier on accrual; m* near-miss | none | none | reported_mix.csv; x0_m_star.csv | Placement-dependent (stated in 6.1, not in the thesis) | n/a | S |
| X3 | Repositioning split: coupon reset vs duration add-on | Mercer | peers | repositioning_split.csv | See T11 on the earn-back metric | C | S |
| X4 | Hedged-share band for x0 (3.03 to 1.31 to 0.28) | none | 249.22(a)(3) | hedged_share_band.csv | none | n/a | S |
| X5 | MBS extension frontier, sales, replay | Fuster | 249.21(d) | frontier_mbs.csv; mbs_replay_summary.csv | Pledged-MBS sales ignored (stated, one line) | C | S (as an extension) |
| V1 | 2026 three windows; no allocation wins every window | none | none | replay_windows.csv | Supports "the duration bet is unsettled". Also shows mix-driven outcome dispersion (T1b) | n/a | S |
| V2 | Limit utilisation (5% optimum used 26% of its cap) | none | none | limit_utilization.csv | none | n/a | S |
| V3 | 2023 out-of-sample on 4Q22 balance sheet | none | none | replay_2023_actual_*.csv | The abstract says the "frozen 31 December 2025 allocations" were replayed "through ... March 2023". The actual-balance-sheet test uses 4Q22 frontiers (Sec. 7 l.275; global_plan addenda) | n/a | S (abstract wording W) |
| V4 | Loss predictor within 2.0-5.8% for bond-heavy allocations | Hull | none | replay_windows.csv | A pricing check, not a scenario test (stated) | n/a | S |

## F. Proposal (Sec. 8, Table 5)

| ID | claim / decision | supporting literature | supporting regulation / practice | data | counter-evidence or strongest objection | currency | status |
|---|---|---|---|---|---|---|---|
| S1 | LCR trigger below 106.5% | none | 249.10; 252.34(f) | usb_lcr_quarterly.csv | Equal to the 4Q25 value, so it sits at the edge on day one (inference; 2Q26 107.6%, 3Q26 109.1%) | C | S |
| S2 | Uninsured share +2pt trigger | Jiang 2023 | 252.34(g)(2)(i) | uninsured_share.csv | Level is ours (stated) | C | S |
| S3 | Category II readiness: report the shortfall; trigger within 25bn of 700bn | none | 252.5 | category2_shortfall.csv | The trigger needs the four-quarter average, which is not computed (R5) | C | W |
| S4 | Treasury-pool loss limit 4% (ceiling), trigger 3.5% | none | OCC 15% scale; SR 12-2 FAQ 7 | reported_mix.csv; roll-down 2.74% | Coherence: the tight limit sits on the pool with a quarter of the risk (T7) | C | S (levels labelled) |
| S5 | Whole-AFS-buffer loss: report; level D2; trigger +1pt from 12.04% unhedged | none | OCC 15% scale | mbs_hedged_band.csv | No level. The trigger is anchored on the unhedged figure, which the paper says is probably overstated. Not recomputed at 2Q26 (T13). Mis-named pool (T5a) | C | W |
| S6 | SC and m* triggers as changes from the snapshot | none | 252.34(f) | x0_m_star.csv | Draft-1 finding 4 answered | n/a | S |
| S7 | Repositioning gates: CET1 >= 10%, EB <= 3y, tranche one fifth, hedge unwind in loss | Mercer; peers | 249.22(a)(3) | bucket_earnback.csv; gate_2q26.csv | See T11 | C | W (EB metric) |
| S8 | Owner and process; SR 26-2 monitoring threshold | none | 252.34(c)(6)(iv); SR 10-6; SR 26-2 | none | none | C | S |

## G. Brief and rubric items

| ID | item | where answered | gap |
|---|---|---|---|
| Q1 | "Liquidity and interest rate risk analysis" (brief) | Sec. 4, 6 | none |
| Q2 | Out-of-sample and out-of-period backtesting | Sec. 7 | The MBS extension's out-of-sample test is curve-only on the 31 Dec 2025 pool (Table 3 caption) |
| Q3 | "Monitor ... the next quarter ... compare with regulatory metrics" | Sec. 8 "Next-quarter monitoring", "gate six months on" | The thesis's own pool metric (whole AFS buffer) is not monitored at 2Q26 (T13) |
| Q4 | Duration gap (brief l.24) | Pool duration only (Sec. 6.1) | Whole-bank gap out of scope (stated) |
| Q5 | Rubric 1, problem formulation (20%) | Sec. 1 | The RQ is not re-scoped to match the thesis (T14) |
| Q6 | Rubric 3, logical consistency and feasibility (30%) | Sec. 8 | T7, T8, T11 |
| Q7 | Rubric 4-5, presentation and documentation (20%) | whole paper | 25 pp. against the 12-15 target (handoff step 0). "TEAM: author names" placeholder. D1 unresolved. decision_rule_repositioning.md still shows earn-back 4.1y against 4.6y in the paper (stale; adverse inventory notes it) |

## J. Source audit (reading across rows)

- **Held, but supporting nothing in the text:**
  - SRP98, LCR20 and LCR40 appear in References only.
  - Fed Operating Circular 1 (the IORB day count is open).
  - Bowman speech 2026-03-03 and testimony 2026-06-04, and the Barr speech 2026-05-14: none cited. The paper cites "press reports" instead (R6).
  - fr_88-64028 (2023 Basel III endgame proposal).
  - reposition_fuster_columbia_slides.
  - The Hull formula audit PDF, as an input to the tests only (fine).
- **Single or dated source rows:**
  - T1: the thesis's central claim rests only on the Lead's own model, with no external source.
  - P4: the one-period static form rests on Halaj 2013 and Ihrig 2018 (dated).
  - M7: the MBS shock response rests on one paper's cross-bank averages (Fuster 2026).
  - T11: the earn-back level rests on smaller-bank peer disclosures plus Mercer 2023.
- **Literature that bears on the thesis but is not linked:**
  - Hanson et al. 2024 p. 29, on tightening the agency-MBS limit and a duration haircut. It supports T5 and T7, but is cited only in Sec. 2.
- **Newer work found by search (2026-12-08; all exist, not read):**
  - Fed SFOS Sep 2025, for T1.
  - BIS QR Sep 2025 Box A, for P3.
  - Dallas Fed WP 2525 (2025), for P4.
  - ABA/BPI tailoring-threshold letter (Jun 2026), for T3 and R5.
  - Risk.net and Central Banking on the LCR discount-window proposal (expected Q4 2026), for R6.
