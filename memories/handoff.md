# Handoff

Written by the Lead at each stage gate or mid-stage reset. A fresh Lead reads `memories/global_plan.md` plus this file, then spot-checks 2-3 claims against sources (rule: spot-check, do not trust) before acting.

## Stage (updated 2026-12-07)
S0-S4 approved (S4 gate 2026-12-07, after Lead reproducibility check: make all byte-identical, 145 tests). S4b in build: switches R2-R5 per model_spec §12 (user-approved six-variant table; quant-backtester phase A writes frontier_switches.csv; Lead records its SHA-256 in global_plan BEFORE replays run; then phase B replays oil window + 2023 curve-only; Verifier; R1 written as the S5 conclusion from the table; R6 slides by the team, Lead may draft a rough deck from final figures). Run `git log` for the latest commit. 145 tests; `make all` green. 2026-12-07 done: Verifier checked 2022 inputs (12 rows Verified, none Contradicted); Drehmann-Fu full text in lit_matrix (not Foundational; cite for LCR substitutability only); 2Q26 NII column in usb_comparison.csv; test gaps closed; docs/s4_tables.md (script-generated) and docs/s4_analysis.md written. Verifier checked s4_tables (168 of 168 values) and s4_analysis (one range corrected by the Lead); S4 gate taken 2026-12-07.

## Gap review 2026-12-07 (critic layer)
New agents gap-analyst and adversarial-reviewer (Opus) and skill .claude/skills/gap-review. Full review: docs/review/review_2026-12-07.md (merged), gap_report.md, adversarial_review.md, claim_evidence_matrix.md, gap_recheck_2026-12-07.md, holdout_check.md (4 FOUND, 1 PARTIAL). FILL done and Verifier-checked: lit_matrix (5 new papers), reg_checklist (U.S. rules local in inputs/regulations: 249, 252 Subpart D, SR 10-1/12-2, SVB review, BCBS 2023, 2026 capital proposal, OCC IRR handbook, Basel HTML), bank_profile ('Gap-review additions'). Pending: user decisions R1-R6 (see review file / chat); ADAPT code changes queued behind them (new outputs only; frozen files stay hash-locked). Follow-up 2026-12-07 (done, Verifier-checked): row corrections appended and old rows archived (memories/archive.md); Jiang deposit-liability caveat confirmed at PDF p.27 (first Verifier pass had missed it); 12 CFR 50 local; reg rows 9-34 re-checked against local Basel/eCFR files (no contradictions; LCR20/LCR40/d368 rows not locally checkable); F32 still open (SRP31.90 does not name the two NII scenarios; OCC handbook p.20 does). USB total assets 725,918 $m at 30 Jun 2026 (10-Q p.31) vs the 700bn Category II trigger (252.5 uses averages; not computed); 10-Q has no category statement (Lead pdftotext search: 0 hits for category/tailor; row stays Unverified for the Verifier). Consolidation fixes: methodology.md (Ihrig/Feinstein full text; replay code exists), model_spec s9(ii) 2022 data, s4_analysis Verifier status. Open: reg 'Departures' line on LCR 'at par' (LCR30.40 fn 6 says market value), row 27 cite, bank_profile pointer row (30 Jun 2026 liquidity table only partly filled).
Earlier fix-ups (now done): reg_checklist row 58 Contradicted (AOCI table is text, 91 FR 15337; locators), row 59 locator; lit_matrix Jiang row overstated caveat; bank_profile E2, R1 wording; reg row 35 still Unverified; FY2025 10-K not held locally (fetch list item 10).

## What the project is
Duke risk course Project D paper (due 21 Dec 2026): allocate USB's liquidity buffer across reserves, T-bills, longer Treasuries to maximize 12-month accrual income under LCR, stressed coverage and a Basel-shock loss cap swept 0-15% of Tier 1. Design: docs/specs/2026-12-06-liquidity-buffer-paper-design.md. Plan: docs/plans/2026-12-06-liquidity-buffer-paper-plan.md. Model: memories/model_spec.md (approved; s9 updated to the contractual replay). Decisions index: docs/decisions.md.

## User preferences (standing)
- Use the project's subagents (bank-data-extractor, literature-triage, regulatory, quant-backtester, verifier; literature-triage also downloads public papers, no separate fetcher needed) for the work they cover; the Lead plans, reviews, consolidates. See memory feedback_use_project_subagents.
- "Any checks should be checked": verify agent results yourself (rerun tests, hashes, spot-check sources) before accepting; no need to ask.
- Evidence-backed design/number changes are pre-approved (spec 10b); log them, report at gates. Ask when evidence is missing or a goal/anti-goal would drop.
- Commit when work is verified (user said yes to commits this session). Reproducibility rule: every output has a MANIFEST row; `make check-outputs`.

## S4 results (all in workspace/outputs; no write-up yet)
- Allocation freeze hashes are in global_plan.md ('Allocation freeze'); `validate.check_freeze` enforces them; frozen files unchanged since commit 9aeae77.
- 2026 oil window (27 Feb-30 Jun; yields rose): all-reserves total return 0.778 bn, all-bills 0.797, reported mix 0.198, 5%-cap optimum 0.085, 15%-cap -1.300. Optima earn the most income but lose it to MTM. Predicted vs realized rate effect within about 2-5%. Bills' predicted dPV (-0.031 on all-bills) is not realized because bills roll. Files: replay_results.csv, usb_comparison.csv, fig_replay.png.
- Curve-only March 2023 replay (frozen 2022-12-30 frontier, 4Q25 pool structure on 2022 curves; illustrative): stress window (28 Feb-31 Mar 2023; yields fell) reported mix 0.760 vs all-reserves 0.253, all-bills 0.252: ranking is the reverse of the oil window. Files: frontier_2023.csv, replay_2023_results.csv, fig_replay_2023.png.
- USB reported NII sensitivity (Table 9, 2Q26 10-Q p. 20): 30 Jun 2026 down50 +0.49%, up50 0, down200 +0.79%, up200 +0.29% vs 31 Dec 2025 -0.02, -0.07, -1.83, +0.80. Not yet in usb_comparison.csv.
- Conventions open (model_spec s9): IORB day count unverified (act/365 used; act/360 = +1.4% reserve income, ranking unchanged); Operating Circular 1 has no interest text; bill MTM counted in rate effect.
- Verifier confirmed: FY2025 NII $16,765m, clean-price convention (31 CFR 356 App. B), yields/IORB/LCR inputs. Hull has no bond-pricing chapter.

## 2023 replay on USB's actual 2022 balance sheet: BUILT (base + variant), Verifier check pending
Built via assets.build_inputs_2022(variant) and validate.run_2023_actual; frontiers frozen (hashes in global_plan.md); files frontier_2023_actual_<base|with_union>.csv, replay_2023_actual_<variant>_results.csv, fig_replay_2023_actual_<variant>.png. Base pool $44.170bn (Fed balances 32.152 + AFS Treasury FV 12.017; Tier 1 47.127); variant pool $51.792bn (adds Union Bank 6.530 reserves + 1.093 Treasuries; Tier 1 58.015). Frontier is non-binding from 1% cap (2022 curve inverted: optimum = all bills). Stress window (28 Feb-31 Mar 2023) total return USD bn: base all-reserves 0.177, all-bills 0.176, reported mix 0.471, equal weight 0.538; variant 0.207 / 0.206 / 0.522 / 0.631. Assumptions to check: bills split = RC-B M.2.d upper bound (35.6m USBNA, 250m Union Bank); Treasury placement = 5y bucket (labeled assumption, range 2-10y); reserves = spot RC-A item 4 (no 2022 averages); LCR row is holdco consolidated average daily (not like-for-like with quarter-end bank balances); book_yield carried from 4Q25 (report columns only). Lead verified: tests, hashes, RC-A item 4 and RC-B item 1 against the 4Q22 Call Report. Not verified: M.2 maturity buckets (page-image check), Union Bank figures.

(Original decision text:)
Do BASE + VARIANT: base = USB N.A. alone as of 4Q22 (Call Report USBNA-Call-Report-4Q22, LCR 4Q22); variant = USB N.A. plus MUFG Union Bank N.A. as of 4Q22 (Union Bank's 4Q22 Call Report; U.S. Bancorp is its "new parent", push-down date 1 Dec 2022; the merger date itself is a GAP in the files). Up to the Lead whether the variant is too much; if dropped, say so at the gate. New 2022 frontier must be frozen (hash in global_plan.md) before any replay; 2025 frozen hashes must not change.

## Added 2026-12-06 (inputs)
inputs/bank_filings: LCR 3Q22-2Q23 (extracted to usb_lcr_quarterly_2022_23.csv, 4Q22 LCR 122.1%, consolidated eligible HQLA 126,134 $m (line 29; weighted total HQLA line 1 is 134,819)); USBNA Call Reports 3Q22-2Q23; MUFG Union Bank Call Reports 4Q22, 1Q23; USB 10-Q 2Q26. inputs/regulations: Fed Operating Circular 1 (eff. 2023-09-01). bank_profile.md has a new section 'Pre-shock 2022-23 and 2Q26 additions' (all Unverified; maturity buckets came from pdftotext layout, need a page-image check; USBNA not like-for-like 1Q23 to 2Q23 because of the merger: total assets 590 to 670 bn).
Papers: literature-triage downloaded Ihrig et al. (FEDS 2017-092r1) and Feinstein et al. (arXiv 2407.03285) to inputs/papers with FULL TEXT rows in lit_matrix.md (Unverified; Ihrig eqs 3-5 are images, Verifier must check in the PDF). Drehmann-Fu (BIS WP 1372) download was blocked by a bot challenge: user to save it as inputs/papers/drehmann2026_bis1372.pdf (fetch list item 9). Downloads log: inputs/SOURCES.md.

## Open questions
- IORB day count (Fed Board/Reserve Banks interest-on-balances docs; user fetch list item 3).
- F30 (Feldberg) and F32 (Basel NII scenarios: two vs six) Unverified; OCC handbook text; Brent data; Hull s.26.2.5 and Basel shape paragraphs.
- Literature: only Halaj is full text in inputs/papers; others read from abstracts/snippets. Feinstein and Ihrig now full text (see above); Drehmann-Fu still needs the user's download.
- reg_checklist LCR-category rows are stale (S1 settled Category III, reduced 85%); fix in consolidation. The regulatory agent has not been re-run since S1: run a final compliance check before the paper.
- Bank-subsidiary vs consolidated pool mismatch (A-06). Asset expansion (agencies etc.) deferred by the user until after validation.
- docs/methodology.md (agent-written) not checked by the Verifier; lists 5 internal disagreements to fix.

## Next steps
1. S4b switches: phase A build -> record hash -> phase B replays -> Verifier on docs/switch_tables.md -> user picks the variant(s) to present.
2. Remaining literature: finish the review, then an Opus cross-paper synthesis pass (user wants it after the literature review; call the literature-triage or a general agent with model opus, Verifier checks it) before the paper's literature section.
3. Task 7 (S5 paper; pandoc/typst install needs the user's OK under ~/.local/bin), final regulatory re-check (reg_checklist LCR rows stale), final whole-branch review.
4. Minor: unchecked Unverified rows in bank_profile (3Q22, 1Q23, 2Q23 USBNA; MUB 1Q23); docs/methodology.md not Verifier-checked; Ihrig eqs 3-5 not checked against the PDF images.

## File pointers
memories/{global_plan,model_spec,formula_provenance,reg_checklist,bank_profile,lit_matrix,learning_log,anthropic_patterns,archive}.md; docs/user_fetch_list.md (what the user may download); workspace/scripts (validate.py, frontier.py, assets.py, optimize.py, extract_lcr.py); workspace/tests; workspace/outputs/MANIFEST.md; Makefile (`make test`, `make all`, `make validate`, `make check-memory`, `make check-outputs`, `make lcr`).

## Do NOT redo
Shock sizes (200/300/225bp, SRP31.90), LCR denominator form (85% adjusts outflows), agency treatment, LCR extraction (Verifier-confirmed), Hull citation check, freeze/hash check, clean-price convention, NII FY2025 level. Do not use the old 34.5% proxy buffer.
