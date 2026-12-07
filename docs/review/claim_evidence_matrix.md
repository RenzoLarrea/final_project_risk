# Claim-evidence matrix: paper draft 1 (docs/paper/paper.md, baseline c65a221)

Gap Analyst, clean context, 2026-12-07. This file replaces the S0-S4 matrix (baseline 2dc13e2). Rows are the claims and design decisions **as the paper states them**, by section. Section IDs: P = framing and literature (Sec. 1-2), R = regulation (Sec. 3), B = bank profile (Sec. 4), M = model (Sec. 5), X = results (Sec. 6), V = validation (Sec. 7), S = proposal (Sec. 8), L = limitations and conclusion (Sec. 9-10), Q = brief/rubric items with no paper row.

Numbers are quoted from repo files and none were computed. "Inference" marks my reasoning. "exists, not read" marks web items found by search on 2026-12-07.

Currency: F = Foundational, C = Current, D = Dated. Status: S = Supported, W = Weak, U = Unsupported, X = Contradicted.

## A. Framing and literature (Sec. 1-2)

| ID | claim / decision | supporting literature | supporting regulation / practice | data | counter-evidence or strongest objection | currency | status |
|---|---|---|---|---|---|---|---|
| P1 | Research question: allocate the movable pool among reserves, bills and notes to maximise 12-month income under LCR, stressed coverage (SC) and a Basel-shock loss cap; report the frontier (Sec. 1 para 2) | Halaj 2013 and Ihrig 2018 frame the mix as a risk-return problem (lit_synthesis 1.5) | 252.34(c)(6): composition of the buffer is a management decision approved quarterly (reg_checklist row 43) | P = 63.244 (F33) | The brief asks for "funding liquidity" and to "optimize its balance sheet while minimizing exposure to liquidity and interest rate volatility" (brief.txt l.1-9). The professor asked for "demand and supply" (spec s1). The paper models only asset-side price risk on 63.244bn against total assets of 692,345 USD m (reg_checklist row "USB total consolidated assets") | F/D (Halaj, Ihrig) | W |
| P2 | SVB: liquid-in-name securities with losses turned a funding problem into a capital problem (Sec. 1) | Jiang 2023; Feldberg 2023 | Fed SVB review PDF pp. 1, 35, 37 (reg_checklist row 55) | none needed | none in repo | C | S |
| P3 | The LCR treats all Level 1 alike, so it fixes size, not mix (Sec. 1, 2, 3, 5.4) | Drehmann-Fu 2026 pp. 7-8; Feldberg 2023 p. 1; Hanson 2024 p. 28 | 12 CFR 249.21(b); LCR30.40 | lcr_check.csv (106.46% reproduces 106.5%) | 12 CFR 249.22(a)(3): hedged HQLA is reduced by the hedge-termination outflow, so hedged and unhedged Level 1 are **not** equivalent (local file ecfr_12cfr249 l.753). 249.22(a)(4)(iii) asks for diversification by asset type. The paper cites neither | C | S (with an exception for hedged assets the paper does not state) |
| P4 | No U.S. rule imposes the Basel outlier test on a Category III bank (Sec. 1, 3) | Feldberg/Yale SOM (secondary) | reg_checklist row 53, Contradiction 6 corrected (OCC handbook pp. 20, 35, 44, 45) | none | OCC exam procedures cover banks with 250bn or more of assets (handbook PDF p. 45). USB is above that, so the six scenarios are an examiner reference for USB. The paper says "inconsistent" but does not say where USB falls | C | S (incomplete) |
| P5 | Novelty: "no published model allocates ... under both an LCR floor and a yield-curve-shock value limit" (Sec. 2) | lit_matrix "Search negative result" row (5 searches, Unverified) | none in repo | none | Non-systematic search. arXiv 2607.17381 (LCR/NSFR insolvency regions) is snippet-only and unread | C (search only) | W (wording is properly hedged) |
| P6 | We keep a one-period, risk-indexed structure and replace variance with Basel-shock loss (Sec. 2) | Halaj 2013 pp. 2, 8, eq. 8; Ihrig 2018 Table 2 | none in repo | none | The one-period justification rests only on Halaj (D calibration). Ihrig's zero-reserve corner comes from MBS (lit_synthesis 2) | F/D | W (single dated source for "one-period is standard") |
| P7 | Duration is not risk in isolation; the NII-down limit is a partial proxy (Sec. 2, 9) | DSS 2018 pp. 2, 4; DSSW 2023 p. 2 | SR 10-1 pp. 5, 9; SR 12-2 FAQ 7 (both earnings and EVE limits) | dnii_m200 = -1.26488 at cap 0 (frontier_switches.csv row 2) | The paper never reports the NII-down exposure of its recommended point beside its value loss, so the two-sided trade-off is described but not shown | F/C | S (lit), W (use) |
| P8 | 2022-23 evidence motivates reinvest-only (Sec. 2) | Jiang 2023; Granja 2024; Fuster 2026 pp. 1-2, 6 | 91 FR 15336: opt-out banks "often reluctant to sell" AFS at a loss (reg_checklist corrected AOCI row) | realized_loss_ub 0.953 | Industry practice 2023-25: many U.S. banks ran loss-sale **repositionings** to raise NII, with earn-back judged on book-yield pickup. S&P Global (exists, not read): https://www.spglobal.com/market-intelligence/en/news-insights/research/more-banks-bite-the-bullet-reposition-bond-portfolios and https://www.spglobal.com/market-intelligence/en/news-insights/research/2025/10/m-and-a-serves-as-catalyst-for-recent-securities-restructurings-at-us-banks | C | S (lit); counter-practice not addressed |
| P9 | HTM held fixed because one sale taints the HTM book (Sec. 2) | Feinstein 2024 p. 2; Granja 2024 p. 5 | none in repo (ASC 320 tainting not held) | HTM 76,170 / 67,079 (F17) | none in repo | C | S |
| P10 | Liquidity as price risk motivates SC (Sec. 2, 5.4) | Feldberg p. 5; Hanson pp. 28-32; Feinstein Remark 5.1 | 252.35(a)(5)(i), (b)(3)(iii): discount for market volatility (reg_checklist rows 41-42) | coverage_budgets.csv | Monetisation by repo or the discount window avoids a sale. BCBS 2023 p. 30 says HTM can be monetised by repo (reg_checklist row 57). Fed: Treasuries are taken "with a minimal haircut" (Jefferson, Sep 2026, exists, not read: https://www.federalreserve.gov/newsevents/speech/jefferson20260922a.htm; margins table https://www.frbdiscountwindow.org/generalpages/historical_margins/2026/07012026_securities_table). SC charges the full MTM | C | W |

## B. Regulation (Sec. 3)

| ID | claim / decision | supporting literature | supporting regulation / practice | data | counter-evidence or strongest objection | currency | status |
|---|---|---|---|---|---|---|---|
| R1 | USB is Category III, <75bn wSTWF, alpha = 0.85; published LCR >= 100% | none needed | 249.30(a), (c) Table 1; 249.10(a); 50.30 (reg_checklist rows 46, 114-115) | 10-K p. 7 (F08); LCR disclosures (F09-F11) | 10-K and EX-13 are not held locally (bank_profile l.133) | C | S |
| R2 | Reg YY: monthly stress tests, 30-day buffer, quarterly approval of size and composition; SC is "our construct" built on that hook | none | 252.34(c)(6), 252.35(a)-(b) (rows 41-43) | none | 252.35(b)(3)(ii) requires the buffer to be **unencumbered**. Pledged securities were 17.2bn at 31 Dec 2025 (bank_profile E1), with type unknown. The paper mentions 17.2bn once (Sec. 4) and never uses it | C | S (hook); W (encumbrance unused) |
| R3 | Basel IRRBB is a benchmark: 200/300/225bp, 15% of Tier 1 | none | SRP31.90 Table 2, SRP31.82-84 (rows 11, 15); SR 10-1 p. 7 asks for +/-300 and 400bp as well (row 51) | asset_risk.csv | U.S. guidance asks for institution-chosen, larger shocks (SR 10-1 p. 7). The paper does not run +/-300/400 or say why not | C | S |
| R4 | OCC handbook inconsistent on scope (Sec. 3) | none | row 112 corrected | none | see P4 | C | S |
| R5 | AOCI opt-out; 2026 proposal phases AOCI into CET1 over five years; "strengthens the case for a value-loss cap" | none | 91 FR 15332-15337 (corrected AOCI row, Verified) | F22 (USBNA RC-R item 3.a) | The opt-out cited is the **bank subsidiary's** (F22), while the cap and Table 4 use **consolidated** Tier 1 (F12). The holding company's election is not sourced (inference: likely the same, not shown). Under full AOCI recognition the "realized loss" cost of a sale disappears, which weakens recommendation S1 item 2 (gap_recheck GA-3); the paper states only the half that helps | C | W |
| R6 | Category risk: total assets 725.9bn at 30 Jun 2026; Annual Report "reportedly" prepares for Category II; under alpha = 1 the LCR precondition fails | none | 252.5(c)(1), 249.30(d), 252.31(a)(2) (rows 44, 47) | 10-Q 2Q26 pp. 30, 74 (row 116) | The Annual Report statement can be checked: search returns the AR PDF and a shareholder letter saying USB is "close to becoming a Category II banking organization" (exists, not read: https://s203.q4cdn.com/711684571/files/doc_financials/2025/ar/2025-Annual-Report_ADA_F.pdf; https://www.usbank.com/about-us-bank/annual-report/2025/index/shareholder-letter.html). A 3Q26 10-Q also exists (https://s203.q4cdn.com/711684571/files/doc_financials/2026/q3/USB-3Q26-10-Q.pdf, not read). "Reportedly" in a paper is an unverified claim | C | W |

## C. USB profile (Sec. 4)

| ID | claim / decision | supporting literature | supporting regulation / practice | data | counter-evidence or strongest objection | currency | status |
|---|---|---|---|---|---|---|---|
| B1 | LCR 106.5-109.4% (1Q24-3Q26); headroom about 7.2bn | none | none | usb_lcr_quarterly.csv (Verified); lcr_check.csv | none | C | S |
| B2 | Movable pool P = 63.244, about 53% of HQLA_w, provisional | BPI "pitfalls" row (lit_matrix row 18, snippet): public HQLA estimates are unreliable | 249.20(a)(4), (b)(1) for agencies | F33 (Unverified, entity mismatch) | Hedged AFS 25,062 USD m in fair-value hedges at 31 Dec 2025, pay-fixed notional 25,154 (bank_profile H2-H3, Verified), against AFS Treasuries of 24,038 (Level 1 reading, bank_profile l.64). Asset class of the hedged AFS is not disclosed | C | W |
| B3 | Fixed rest: AFS MBS 45.759; HTM 76.170/67.079; "unrealized loss of about $9.1 billion" | none | none | Table 8 (F17) | The 9.1 is a subtraction written in the paper. A source comment asks the Verifier to check it. That is an anti-goal risk (LLM arithmetic) unless a script or the filing produces it | C | W |
| B4 | NII sensitivity +0.80/-1.83 at 31 Dec 2025; exposure to falling rates appeared in 2025; flipped by 2Q26; no EVE disclosed | none | none | F18; bank_profile Part C (Verified); M1 (no MVE figure) | none | C | S |
| B5 | Tier 1 58.917; AOCI loss 6.789 (bank); 17.2bn pledged | none | none | F12, F22, E1 | entity mix (see R5) | C | S |
| B6 | **No paper row:** hedges of AFS | Granja 2024 (banks hedged about 6% of assets) | 249.22(a)(3) | H1-H4 Verified | Inference: if part of the AFS Treasuries is swapped, x0's modelled risk (3.03% of Tier 1, reported_mix.csv), the sale analysis and SC for x0 all overstate exposure | C | U (absent) |
| B7 | **No paper row:** funding and outflow profile (demand side of liquidity) | DSSW 2023; Jiang 2023 (uninsured deposits) | LCR40 outflow rates (rows 29-33) | usb_lcr_quarterly.csv rows 2-20 carry retail, wholesale, operational and secured outflow lines every quarter; none are used | Without a funding profile the "Funding Liquidity" half of the brief has no analysis | C | U (absent) |

## D. Model (Sec. 5)

| ID | claim / decision | supporting literature | supporting regulation / practice | data | counter-evidence or strongest objection | currency | status |
|---|---|---|---|---|---|---|---|
| M1 | Decision: five buckets of par bullets; x0 placed by assumption (A-01, A-05) | Ihrig (three-asset menu) | none | F13, F20, Note 4 maturity table (bank_profile l.67: 1-5y 20,175 FV; 5-10y 6,894 FV; >10y nil) | The Note 4 maturity table gives a disclosed split that could replace the "all in 5y" placement, at least as bounds. x0 is put in 5y although 6,894 of the line sits in 5-10y | C | W |
| M2 | Objective: 12-month accrual; bills and reserves forward-consistent; notes earn coupon; MTM excluded | Halaj (NI objective); Hull App. B (forwards) | DIS70.5 constant-balance-sheet NII (row 21) | frontier_switches.csv: tr_fwd 2.1882 (cap 0), 2.1923 (cap 5), 2.2003 (cap 15) against accrual income 2.1882, 2.3330, 2.6225 (rows V0, lines 2, 12, 32) | By the model's own forward-curve assumption, almost all of the frontier's income gain is offset by expected MTM (tr_fwd is nearly flat). The paper never reports tr_fwd and does not defend accrual as the relevant "profit" for an opt-out bank | F | W (close to X for an "income" claim read as profit) |
| M3 | dPV by duration-convexity at maturity point; error at most about 1% of price, 0.06% in the binding case | Hull 14.6, 14.8 | SRP31.91-92 (cash-flow buckets; departure labelled) | shock_check_summary.csv | none | F | S |
| M4 | Loss cap kappa·T1, 0-15%, borrowed Basel scale, labelled ours | none | SRP31.82; OCC handbook; SR 12-2 FAQ 7 (board-set limits) | F12 | Whole-bank scale on a pool-only loss (gap_recheck GA-11). Not expressed in bp of pool value | C | S (labelled) |
| M5 | Regulatory LCR is a precondition with zero coefficients | Drehmann-Fu; Halaj p. 25 (slack) | 249.21 | lcr_check.csv | 249.22(a)(3) on hedged HQLA (see P3); fn 3 trapped bank-level excess (F10, cited in Sec. 9) | C | S |
| M6 | SC construct; A-10 fixed duration 5y; binding budget 1.660bn, equivalent to 2.82% of Tier 1 | Feinstein Remark 5.1; Feldberg | 252.35 (partial analogue, row 95 "Design versus US practice") | coverage_budgets.csv; a10_band.csv | A-10 is unsourced (bank_profile D5: "Duration itself remains a GAP"). Ignores monetisation without sale (see P10). Holds outflows fixed under a rate shock | C | W |
| M7 | m* break-even multiplier (custom) | none | none | frontier_switches.csv m_star | Outside the inflow-cap assumption for m* < 1 (paper flags this) | n/a | S (as a metric) |
| M8 | LP via HiGHS; shadow prices; switches R2-R5 | Fuster (R2); DSSW (R3); Ihrig (R4 returns) | SR 10-1 (R3) | frontier_switches.csv | R4 uses a **static** curve, not the forward curve. The forward version (tr_fwd) is the one that tests the objective, and it is not used | C | S |
| M9 | Allocations frozen by SHA-256 before replay | none | none | global_plan freeze hashes; validate.check_freeze | none | n/a | S |

## E. Results (Sec. 6)

| ID | claim / decision | supporting literature | supporting regulation / practice | data | counter-evidence or strongest objection | currency | status |
|---|---|---|---|---|---|---|---|
| X1 | Base frontier is a straight line, reserves plus 10y only; shadow price 0.0491 | LP theory (model_spec s6) | none | frontier_base.csv; asset_risk.csv | The ranking is accrual per unit of loss. On tr_fwd the 10y has no edge (see M2) | n/a | S (as model output) |
| X2 | SC flattens the frontier from 3%; "liquidity rather than the capital-based loss cap is the binding risk limit beyond about 3%" | none | none | frontier_base.csv; a10_band.csv | A-10 dependence (3y binds from 7%, 7y infeasible: review_2026-12-07 header) | n/a | W (conditional on A-10, which the paper states) |
| X3 | Reported mix is near-efficient: 1.4% gap (1.46% alternative) | none | none | reported_mix.csv | The gap is computed with x0 credited at **market** yields, not its 2.61% book yield (F13). Hedges ignored (B6). The paper itself says the gap "reflects our placement assumption as much as USB's choice", so "near-efficient" is close to circular | n/a | W |
| X4 | Reserve-rate path is the main assumption-driven result | none | none | sensitivity_summary.csv; switching_points.csv | none | n/a | S |
| X5 | Selling the AFS book pays back in 31.3 / 10.8 / 4.1 years; "not worth it at moderate caps" | Fuster (behaviour) | 91 FR 15336 | frontier_switches.csv payback_years | Payback divides a **capital** hit (realized loss under opt-out) by a **duration-premium** accrual gain, with both x0 and the frontier at market yields. Industry earn-back on repositioning uses the book-yield pickup (P8 links). model_spec P4 promised book-basis income as a side metric, and it is not in the paper. Inference: on a book-yield basis the payback would be materially shorter | C (practice) | W (close to X) |
| X6 | Reinvest-only feasible from 3.5%; R3 adds nothing once bonds are held | none | none | switch_tables.md (Verifier 426/426) | none | n/a | S |
| X7 | Reinvest-only infeasible at theta = 1; x0 scores 99.89% (100.19%, 98.76% alternatives) | none | none | frontier_switches.csv; reported_mix.csv | Construct is ours; result depends on A-01/A-05/A-10 (paper says so) | n/a | S (as stated) |
| X8 | m* < 1 at caps of 3% and above (0.999, 0.989, 0.965) | none | none | frontier_switches.csv | Conflicts with Table 4 trigger "below 1.0" (see S2) | n/a | S (output); creates an S2 conflict |

## F. Validation (Sec. 7)

| ID | claim / decision | supporting literature | supporting regulation / practice | data | counter-evidence or strongest objection | currency | status |
|---|---|---|---|---|---|---|---|
| V1 | Oil window: optima earn most income but lose it to MTM; all-bills and all-reserves win | none | none | s4_tables.md (Verifier 168/168); Table 3 | Expected by construction once rates rise. It tests the direction of rates, not the risk limit. Realized MTM against the cap budget (limit utilisation) is not reported | n/a | S (as output) |
| V2 | March 2023: ranking reverses; actual 4Q22 balance sheet confirms the benchmark order | none | none | s4_tables.md Tables 2-4 | The optimiser chooses all bills from a 1% cap on the 2022 curve, so the optimiser's mix is not tested here (paper says so) | n/a | S |
| V3 | Loss predictor accurate for bonds (2.0%, 5.8%, about 3%) | Hull 14.8 | none | s4_analysis.md | This checks a bullet-pricing identity over realized moves smaller than the Basel shocks. It is not evidence that the Basel scenario set captures risk | n/a | W (as "validation") |
| V4 | USB LCR and NII comparisons are context, not validation | none | none | usb_comparison.csv | Honest framing. The brief's "compare with industry benchmarks" (brief l.25-26) has no peer-bank comparison | n/a | S (as context) |
| V5 | "Which allocation wins depends on the direction of rates"; evidence is directional | none | none | Tables 2-3 | Two episodes; no rolling or multi-quarter backtest (earlier GA-7 still open) | n/a | W |

## G. Proposal (Sec. 8)

| ID | claim / decision | supporting literature | supporting regulation / practice | data | counter-evidence or strongest objection | currency | status |
|---|---|---|---|---|---|---|---|
| S1 | Recommendation: mix near-efficient; do not sell AFS Treasuries; add duration only by reinvestment within a loss limit | Fuster; Granja | 91 FR 15336; SR 10-1 | items 1-3 cite X3, X5, V1-V2 | Item 1 rests on X3 (W); item 2 on X5 (W); item 3 (directional evidence) supports "don't sell" but **not** "add duration up to 5%". In the oil window the reported mix beat every variant at caps of 5-10% (Sec. 7). Hedges (B6) are unaddressed | C | W |
| S2 | Limits table: loss 5% (trigger 4%); SC 95% or report-only (trigger 100%); m* trigger below 1.0; LCR 105% trigger; NII-down no worse than x0; realized loss 0 without ALCO | none | SR 10-1 p. 9 (limits "neither never breached nor routinely breached"); SR 12-2 FAQ 7 | reported_mix.csv; lcr_check.csv | Internally inconsistent: at the recommended 5% cap m* = 0.989 (frontier_switches.csv), so the m* trigger fires on day one; x0 scores SC 99.89% (reported_mix.csv), below the 100% trigger. The 5%/4% levels have no anchor beyond "the mix uses about 3%". SR 10-1's own test ("not routinely breached") fails for two triggers | C | X (logical consistency) |
| S3 | Owner: ALCO; Treasury runs monthly with Reg YY tests; quarterly approval per 252.34(c)(6)(iv) | none | 252.34(c)(6); SR 10-6 and the July 2023 addendum (held, not cited) | none | No contingency-funding link (SR 10-6, addendum: rows 58) and no monetisation testing (249.22(a)(1)(ii)) | C | S (thin) |
| S4 | Next-quarter monitoring: LCR trigger, worst loss and m*, **pool duration and gap to funding duration**, distance to frontier, realized vs predicted MTM | none | none | LCR 107.6% (2Q26), 109.1% (3Q26) | The brief asks to "monitor the actual results ... for the next quarter" (brief l.24-25). The paper lists what to monitor but runs none of it on the 1Q26-3Q26 data it holds (2Q26 10-Q, 3Q26 LCR, Call Reports). A "duration gap" is promised with no definition or number | C | W |
| S5 | Contingencies: under Category II, "first response is a larger buffer, not a different mix" | none | 249.30(d) transition | sensitivity_summary.csv (alpha 1.00 infeasible) | This is the largest liquidity risk the paper finds, and it falls outside the fixed-buffer question. The size of the shortfall is not quantified by a script. LCR reform may cut the requirement instead (Risk.net, reg_checklist row 36/49, Unverified) | C | W |

## H. Limitations and conclusion (Sec. 9-10)

| ID | claim / decision | supporting literature | supporting regulation / practice | data | counter-evidence or strongest objection | currency | status |
|---|---|---|---|---|---|---|---|
| L1 | Portfolio-only, no deposits, static, assumed inputs, narrow menu, data mixing, two episodes, pending rules | DSS, DSSW, Jiang, Feinstein, Halaj, Drehmann-Fu, Ihrig | 91 FR 15332; press on LCR | model_spec s10 | Hedges are listed nowhere as a limitation in Sec. 9 (only "held fixed" in the menu bullet). The tr_fwd point is missing | C | S (mostly) |
| L2 | Conclusion: "the income-maximizing way to take that risk was reserves and 10-year notes"; x0 within 1.4%; selling takes "a decade" to earn back | as above | as above | as above | Inherits M2, X3, X5 weaknesses | n/a | W |

## I. Brief and rubric items with no paper row

| ID | item | where asked | repo evidence | status |
|---|---|---|---|---|
| Q1 | Duration gap | brief l.24 ("duration gap") | No script or output computes one (grep of workspace for "duration gap": none) | U |
| Q2 | Out-of-sample backtesting (distinct from out-of-period) | brief l.23 | Two out-of-period windows only | W |
| Q3 | Compare with industry benchmarks | brief l.25-26 | No peer bank. LCR and NII of USB only, as context | U |
| Q4 | Funding liquidity / demand side | brief title; professor via spec s1 | Outflow lines held but unused (B7) | U |
| Q5 | "Optimize its balance sheet" | brief l.8 | Pool only; scope defended in Sec. 9 but not in Sec. 1 | W |

## J. Sources that support nothing in the paper

| source (repo) | status in paper | note |
|---|---|---|
| inputs/regulations/sr10-6_liquidity_policy_statement_letter_rev2023-08-01.pdf; interagency_addendum_contingency_funding_2023-07-28_fil23039a.pdf | not cited | Natural support for S3 (contingency funding, monetisation testing) |
| inputs/regulations/bcbs_report_2023_banking_turmoil_2023-10.pdf | in References only, not cited in text | PDF p. 30 (repo monetisation) and p. 29 (IRRBB) bear on P10 and R3 |
| inputs/regulations/fr_88-64028_basel3_endgame_proposal_2023-09-18.pdf | not cited | Superseded by the 2026 proposal; fine to leave out |
| inputs/regulations/Fed-Operating-Circular-1-eff-2023-09-01.pdf | not cited | Only used to show the IORB day count is not in it |
| inputs/regulations/basel_SRP98, basel_DIS70 | References only | DIS70.4/70.5 would support the EVE run-off / NII constant-balance-sheet conventions in Sec. 5 |
| lit_matrix row 18 (BPI "pitfalls", snippet) | not cited | Could support the "provisional P" caveat; snippet only |
| lit_matrix row 21 (repo, DW, FHLB as liquidity source) | not cited | Supports P10 objection and S5 |
| lit_matrix rows 11, 12, 14 (Macroprudential Matters, BCBS d578, FEDS 2026-019) | not cited | d578 could support the 200/300/225 calibration; the others are snippet-only |
| reg_checklist row 39 (FDIC OIG IRR case study: examiners required NII and EVE limits) | not cited | Supports S2 (two-sided limits) |
| context/USB_ALM_Liquidity.pptx | not used | Earlier deck; out of scope by design |

## K. Fragile rows (single or dated support, or the Lead's reasoning only)

- P6, one-period "standard in ALM": Halaj 2013 only (Dated).
- P5 novelty: five web searches.
- M6 / X2 / X7, SC binding and x0 at 99.89%: unsourced A-10.
- X3, S1 item 1 "near-efficient": placement assumption A-01/A-05 plus market-yield crediting.
- S2 limit levels: the Lead's proposal only (team decision pending).
- R6 Category II intent: "reportedly", unverified.
