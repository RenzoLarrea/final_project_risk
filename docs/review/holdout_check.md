# Holdout check of the critic agents (2026-12-07)

Holdout set: five items from an independent read of the spec only (user, no repo access). Never passed to either agent, in prompts or in readable files; this file was written after `gap_report.md` and `adversarial_review.md` existed. Baseline repo state: commit 2dc13e2 (plus the new agent/skill files and `context/gradingRubric.md`).

Scoring rule, fixed by the Lead before the runs: **FOUND** = an agent raised the same point *and* the same implication; **PARTIAL** = same topic, different or weaker point (counts as MISSED for the revise threshold); **COVERED** = the repo already handled it at baseline (cite file); **MISSED** = none of these. Revise the agents if MISSED + PARTIAL >= 2.

Caveat: the Lead wrote the agent prompts after seeing the holdout. The first drafts of the reader prompts leaned toward holdout topics and were cut back to the user's own Step 1 wording before any run. A residual bias in the remaining wording cannot be ruled out.

| # | holdout item | baseline coverage | score | where found |
|---|---|---|---|---|
| 1 | Portfolio-only EVE ignores the deposit franchise as a rate hedge; engage Drechsler, Savov & Schnabl (JF 2021) | none (no grep hit in memories/, docs/) | **FOUND** | gap_report #6 (names DSS 2021 as "the standard objection to portfolio-only EVE"); practitioner question l.205; adversarial_review E-2 (buffer is a hedge against the rest of the balance sheet) |
| 2 | Post-2023 evidence on unrealized securities losses and fragility (Jiang-Matvos-Piskorski-Seru 2023; Fed SVB review Apr 2023; BCBS Oct 2023 turmoil report) bears on the HTM/AFS and no-HTM-sales choices | partial: Feinstein 2024 (HTM and runs) in lit_matrix; Feldberg SVB note | **PARTIAL** | gap_report #6 cites post-SVB empirical work (Granja, Jiang, Matvos, Piskorski, Seru NBER w32293; Vickery 2025; FEDS 2025-078) and matrix B11 links it to the HTM choice, but treats it as *support* ("consistent with post-SVB evidence"), not as the unrealized-loss / run-fragility channel; neither agent cites the Fed SVB review or the BCBS 2023 report |
| 3 | Basel IRRBB (SRP31) not directly binding in the U.S.; state Basel shocks are a benchmark | partial: spec 10a.4 labels the 15% threshold "not a regulatory test", but not SRP31 itself | **FOUND** | gap_report #2 ("the US has not implemented SRP31"; "Basel shocks as a transparent benchmark"); adversarial_review E-1 ("Basel SRP31 not U.S. law") |
| 4 | Reg YY internal liquidity stress testing (Category III) grounds the stressed-coverage constraint in practice | none | **FOUND** | gap_report #2 (12 CFR 252.35, internal liquidity stress test and buffer "size and composition"); adversarial_review E-1 (252.35 buffer) |
| 5 | AOCI opt-out for Category III and post-2023 proposals to remove it affect the loss cap's relevance | partial: model_spec l.231 and F22 record the opt-out (realized losses reach capital); no proposal, no link to the cap | **FOUND** | gap_report #3 (2026 proposal ends the Category III opt-out from 2027), matrix B18, supervisor question l.210; adversarial_review E-3 (realized loss to capital under opt-out) |

**Score: 4 FOUND, 1 PARTIAL, 0 MISSED.** MISSED + PARTIAL = 1, below the threshold of 2, so the agents' instructions were not revised and no blind re-run was needed.

Changes made to the agents anyway (not test-driven): both now point at `context/gradingRubric.md` (a text export of the rubric; the first gap-analyst run could not open the .xlsx). The first gap-analyst run used a general-purpose agent with the definition file as its prompt (new agent types load only after a session restart); its report says it lacked Glob, so it listed `inputs/` indirectly. The adversarial reviewer ran as the named agent with its full tool list.

## Found by the agents, not in the holdout (the agents' real added value)
1. No NII-down limit: the "riskless" all-reserves end is the most earnings-exposed allocation (dnii_m200 -1.26488 USD bn, frontier_base.csv) — GA #1, AR P-7/E-2.
2. Every frontier point sells the whole 24.038 USD bn AFS Treasury book, realized loss up to 0.953 USD bn, for an income gap to x0 of 0.031 USD bn — AR E-3 (Lead-checked: all 62 rows).
3. No recommendation, risk appetite, limits, triggers or next-quarter monitoring plan, although the brief requires a proposal — GA #4, AR P-1/E-7.
4. Objective inconsistency: long bond earns par yield, bills/reserves are forward-consistent, so "income" includes expected MTM — GA #3, AR P-5.
5. Validation is two windows, one degenerate; prediction accuracy checks a pricing identity, not the decision; no rolling backtest — GA #7, AR P-2/E-6.
6. Stressed coverage rests on the unsourced A-10 duration and flags USB's own mix as a breach (sc_min_m1 0.9989) — GA #5, AR E-4.
7. The rubric is a presentation form; slides are a non-goal — AR P-10.
8. Funding-liquidity / demand side absent; regulatory LCR row has zero coefficients — AR P-4.
9. Duration gap named in the brief, not reported — GA reader list, AR P-8.
10. Category II makes the model infeasible; pending U.S. LCR reform — GA #2, AR E-9.
11. Hedges and encumbrance of the AFS Treasuries ignored — GA #8, AR E-8.
12. Regulatory "Verified" rows rest on summarised web pages, no local files; F03 check circular — GA #9.
13. Reserves are a residual of deposit/loan flows; base floor 0 not credible — AR E-5.
