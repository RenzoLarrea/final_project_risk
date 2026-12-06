# Handoff

Written by the Lead at each stage gate or mid-stage reset. A fresh Lead reads `memories/global_plan.md` plus this file, then spot-checks 2-3 claims against sources (rule: spot-check, do not trust) before acting.

## Stage
UPDATE 2026-12-06 (later): S3 approved by user. S4 Task 6 built: allocation freeze hashes in global_plan.md, workspace/scripts/validate.py (replay, benchmarks, check_freeze), 100 tests, outputs replay_results.csv, usb_comparison.csv, fig_replay.png (MANIFEST rows added, `make all` includes `make validate`). Pending: Verifier check of replay inputs and FY2025 NII $16.765bn (bank_profile, Unverified, from a search excerpt), 2023 replay (optional, curve-only), user gate S4. Finding: oil window ranked allocations in reverse of the frontier (yields rose; all-reserves 0.778 bn total return vs 0.085 bn for the 5%-cap optimum; income-only ranking matches the model). Bills' predicted dPV (-0.031) is not realized because bills mature and roll.

(older stage text follows)
S3 built, reviewed, awaiting user gate (updated 2026-12-06 after fix round 1; commit 9aeae77). S0, S1, S2 approved by the user. Gate log in global_plan.md.

## What the project is
Duke risk course Project D paper (due 21 Dec 2026): allocate USB's liquidity buffer across reserves, T-bills, longer Treasuries to maximize 12-month accrual income under LCR (HQLA >= 0.85 x TNCO), stressed coverage, and a Basel-shock loss cap swept 0-15% of Tier 1. Design: docs/specs/2026-12-06-liquidity-buffer-paper-design.md. Plan: docs/plans/2026-12-06-liquidity-buffer-paper-plan.md. Model: memories/model_spec.md (approved). Decisions index: docs/decisions.md.

## Decisions made (with reasons)
- Standing authorization (spec 10b): apply evidence-backed design/number changes without asking, log them, report at the gate. Ask when evidence is missing or a goal/anti-goal would drop.
- Provenance rule: every formula cites Hull (context/, 6th ed.), another named source, or is labeled custom; register at memories/formula_provenance.md. Humans must be able to follow the sources.
- Asset set: the 3-asset pool came from ChatGPT's narrowing, not a firm requirement. The user wants it expanded (tenor buckets, agencies, HTM Treasuries, MBS later). Code must be asset-list-agnostic.
- Pool: base 63.244 (agencies removed, provisional), upper bound 67.976. HQLA 118.656 (4Q25 avg).
- Hull audit (inputs/audits/) triaged; applied items listed in docs/decisions.md.
- Compliance/practice audit is done by the workflow itself, not during design.

## Added after S3 build (2026-12-06)
- Reproducibility rule: every output has a row in workspace/outputs/MANIFEST.md; `make check-outputs` is part of `make all` (spec 10c). Agent definitions updated (reload needed; bank-data-extractor also gained WebSearch).
- docs/methodology.md: per-source methodology guide with equations (written by an agent; Verifier has NOT checked it yet). It lists 5 internal disagreements to fix: Hull B.1 continuous vs our simple forwards; Hull App B.4 bootstrap (linear zero interpolation vs our log-linear discount factors); reg_checklist LCR-category rows stale vs spec F08-F11; F03 shapes need Verifier reading of SRP31.91-92; lit_matrix row 1 says no Halaj copy (one exists).
- Asset expansion: 7 ranked rows in lit_matrix.md ("ASSET EXPANSION 1-7"); move to memories/asset_expansion.md at consolidation. Rank 1 = GSE agencies (Level 2A, 15%). Agency data check (bank_profile.md "GSE agency data check"): consolidated AFS agencies = 4,732 (EX-13 Note 21 p.121, Inferred), which likely resolves the A-06 entity mismatch; NOT public: GSE vs Ginnie split, bills vs notes, agency-only duration, Level 2A debt vs MBS split, pledged split. An agency extension therefore needs labeled assumptions with ranges. User said OK to do rank 1 before S4 if data suffices ("partly"): decide with the user.
- User decision (2026-12-06): asset-expansion sensitivity (agencies) is deferred; go to validation (S4, Task 6) first. The user did not explicitly say 'approve S3'; the new session should confirm S3 approval in its first message, then start Task 6.

## Open questions
- F30 (Feldberg claim) and F32 (Basel NII scenarios: SRP31.90 says two, DIS70 template shows six) Unverified; need raw text.
- Consolidated agency Level 1/2A split unknown; OCC handbook text; Brent data not downloaded; Hull s.26.2.5 and Basel shape paragraphs not yet Verifier-checked.
- Bank-subsidiary vs consolidated mismatch in the pool (A-06).

## Next steps
0. Confirm S3 approval with the user; then Task 6 (S4): validate.py (replay, benchmarks), 2026 oil replay 27 Feb-30 Jun 2026 with the allocation FROZEN first (record hash in global_plan.md), optional 2023 replay (curve-only), benchmarks (reported mix, all-reserves, all-bills, equal weight), compare with USB's reported LCR and NII sensitivity. Replay must keep December contractual bonds with coupons and quantities (audit item). Every output gets a MANIFEST row.
1. S3 gate: present results (workspace/outputs, report .superpowers/sdd/*/task-5-report.md): optimum is reserves + 10y bucket, parallel_up cap binds, income 2.188/2.333/2.623 USD bn at 0/5/15% cap, stressed coverage binds from ~2.8% implied cap (band 3y/5y/7y: 6.6%/2.8%/infeasible), x0 about 1.1-1.5% below frontier. Clean-clone rerun was byte-identical.
2. Verifier re-runs the pipeline from scratch (`make all`), compares outputs, spot-checks inputs against bank_profile.md.
3. Consolidation pass (add `consolidated:` to the S3 gate row, required by `make check-memory`), then user gate S3.
4. Task 6 (S4 validation/replay), Task 7 (S5 paper; pandoc/typst install needs the user's OK under ~/.local/bin), final whole-branch review.

## File pointers
memories/{global_plan,model_spec,formula_provenance,reg_checklist,bank_profile,lit_matrix,learning_log,anthropic_patterns,archive}.md; workspace/scripts; workspace/tests; SDD ledger .superpowers/sdd/*/progress.md (gitignored, local only); Makefile (`make test`, `make check-memory`, `make lcr`).

## Do NOT redo
Shock sizes (200/300/225bp, SRP31.90), LCR denominator form (85% adjusts outflows), agency treatment, LCR extraction (Verifier-confirmed), Hull citation check. Do not use the old 34.5% proxy buffer.
