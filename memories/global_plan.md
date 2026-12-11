# Global plan (injected layer; keep under 150 lines)

Narrative file, not parsed by check_memory.py (facts live in the checked notes files). Pointers and decisions only; detail lives in linked files.

## Spec summary (docs/specs/2026-12-06-liquidity-buffer-paper-design.md, approved 2026-12-06)
- Question: how should U.S. Bancorp allocate a fixed liquidity buffer across reserves, T-bills and longer Treasuries to maximize expected 12-month interest income, subject to LCR >= 100% and a cap on value loss under Basel yield-curve shocks?
- Deliverable: 12-15 page paper (Markdown to PDF) plus code; `make all` regenerates every table and figure. Due 2026-12-21.
- Snapshot 2025-12-31; allocation frozen before any validation shock; no HTM sales; MBS and other non-decision HQLA fixed.
- Validation: 2026 oil-shock replay; March 2023 replay if time; benchmarks (reported LCR, NII sensitivity, naive allocations).
- All Basel/LCR values are provisional until the S1 audit passes. 2013 ECB and 2019 St. Louis Fed papers are starting points only.
- Cut order: mean-variance check, 2023 replay, extra shocks. Never cut the USB profile or the audit.

## Rules
- No LLM-computed math; numbers come from /workspace scripts.
- Memory entries: source, verified_on, status (Unverified | Verified | Contradicted | Superseded); superseded go to archive.md. Check: `make check-memory`.
- Subagents get Objective, Output Format, Allowed Sources/Tools, Exclusions; return a path and 3 bullets; never talk to each other. Lead never loads raw sources.
- Resets at stage gates via memories/handoff.md. Patterns adopted: memories/anthropic_patterns.md.
- Critic layer: the `gap-review` skill (.claude/skills/gap-review; agents gap-analyst, adversarial-reviewer, Opus) runs at every stage gate alongside the consolidation ("dream") pass; output in docs/review/.

## Stages (user approval gate after each)
- S0 Scaffold, memory rules, patterns survey, agent definitions: approved.
- S1 Compliance audit (reg_checklist.md), bank data and USB profile (bank_profile.md), literature triage (lit_matrix.md): built and verified, awaiting gate.
- S2 Model spec (model_spec.md; Verifier-checked): approved.
- S3 Build and run (Task 5 built, 91 tests, Verifier input check and code review done, fix round 1 applied): approved. S4 Validation: approved 2026-12-07. S4b Switches R2-R5 (model_spec §12; user-approved 2026-12-07): built, replayed, Verifier-checked (docs/switch_tables.md). S5 Paper and final check: in progress (toolchain, skeleton, lit_synthesis done; prose not started; team decisions deferred to the end, docs/team_decisions.md).

## Gate log
| stage | date | outcome |
|---|---|---|
| S0 | 2026-12-06 | approved by user; consolidated: none (before this rule); Verifier checked patterns file 25/27 |
| S1 | 2026-12-06 | approved by user; consolidated: with S2 pass (due); Verifier-checked. Changes made under spec 10b: USD shocks 200/300/225bp; LCR constraint HQLA >= 0.85 x net outflows, published LCR >= 100% (Category III reduced outflow adjustment, 12 CFR 249.30(c); wording corrected 2026-12-07, reg_checklist Contradiction 4). Open: LCR HQLA/outflow series (user to download), NII scenario names, OCC handbook text |
| S2 | 2026-12-06 | approved by user; consolidated: 2026-12-06 (bank_profile movable share updated, lit_matrix F30 reworded, F11/F22/F26/F31 Verified, F30/F32 open). Changes under 10b: P1-P7, P9 (agencies removed from pool). User direction: expand asset set beyond 3 assets (ChatGPT narrowing was not firm); provenance rule for formulas; Hull audit added as extra check |
| S3 | 2026-12-06 | approved by user; built and reviewed. consolidated: 2026-12-06 (learning_log S2-S3, F12-F15 Verified). Open: A-10 band to report, x0 placement sensitivity, F30/F32. User chose validation (S4) before any asset-expansion sensitivity; S3 approved by user 2026-12-06 (stated at start of the validation session); S4 started |
| S4 | 2026-12-07 | built (oil window, curve-only and actual-balance-sheet 2023 replays, docs/s4_tables.md, docs/s4_analysis.md); approved by user 2026-12-07 on condition of reproducibility and traceability (Lead check: `make all` rebuild byte-identical to HEAD 3efb6dd, 145 tests pass, check-memory and check-outputs clean; decisions in docs/decisions.md, freeze hashes below, model_spec s9). User also approved switches R2-R5 with a six-variant table (model_spec §12); R1 = paper conclusion (S5); R6 slides = team, Lead may draft a rough deck from final figures; consolidated: 2026-12-07 (handoff, lit_matrix Drehmann-Fu, bank_profile 2022 rows Verified); gap review 2026-12-07 (docs/review/review_2026-12-07.md; RETHINK R1-R6 with user) |
| S5 | 2026-12-07 | in progress: paper draft 1 (Verifier ~175 numbers + post-pass check), gap review (docs/review/review_2026-12-07_paper.md). User accepted the decision rule (docs/decision_rule_repositioning.md) and the funding-side addition; logged in docs/decisions.md. Process fix: adverse-results inventory + constraint-justification rule (gap-review skill). |

## Allocation freeze (S4, recorded 2026-12-06 before validate.py exists)
Frozen allocations = the rows of `workspace/outputs/frontier_base.csv` and `frontier_theta.csv` computed on the 31 Dec 2025 snapshot at repo HEAD 02b5205 (no code changed since the S3 approval). SHA-256: frontier_base.csv b37ae06e99009bf6c8a38ff7ed6d675fa6b7085d96d5589426f02472c13e03b6; frontier_theta.csv abb8419afc1a2761b6bc2b646fa7e8b9098477d6512972de187d73c2103d9e4a; reported_mix.csv ddc56489524a56bd778533d5720854e79dba4d152a15e631693358979b147d97. `validate.py` must reload these files and fail if the hashes differ; any change to them after this point is a freeze violation.

Addendum 2026-12-06 (curve-only March 2023 replay, model_spec s9 item (ii)): frozen allocations for the 2023 replay = `workspace/outputs/frontier_2023.csv`, computed by `validate.py --build-2023` from `assets.build_inputs(snapshot_date="2022-12-30")` (2022-12-30 curve and IORB 4.40% on the 4Q25 pool structure, LCR inputs and Tier 1; no coverage row; caps 0-15 step 0.5). SHA-256: frontier_2023.csv fa54ae511eb5fcf2b3198ab02ca8129fd3ebc98a2aac19651c1099431918ea28. Recorded before any replay code (`run_2023`) existed or ran against it; `validate.FROZEN_2023` enforces it. Status Unverified.

Addendum 2026-12-06 (March 2023 replay on USB's ACTUAL 4Q22 balance sheet; base = USB N.A. 4Q22, variant = USB N.A. + Union Bank 4Q22): frozen allocations = `workspace/outputs/frontier_2023_actual_base.csv` and `frontier_2023_actual_with_union.csv`, computed by `validate.py --build-2023` from `assets.build_inputs_2022(variant)` (4Q22 Call Report pool, Tier 1, x0; consolidated 4Q22 LCR row; 2022-12-30 curve; IORB 4.40%; caps 0-15 step 0.5, no coverage row). SHA-256: frontier_2023_actual_base.csv 79b05f4169f7ff28e665c9a7798b51e90351915bf1074f610fcf26d6b23baf7a; frontier_2023_actual_with_union.csv bdf898e10ca7065f4dc8df8011f651ec5bda50c22cf2a68c023904b93ea38311. Recorded before any replay code (`run_2023_actual`) existed or ran against them; `validate.FROZEN_2023_ACTUAL` enforces it. Status Unverified.

Addendum 2026-12-07 (S4b switches, model_spec §12): frozen variant allocations = `workspace/outputs/frontier_switches.csv` (V0-V5 x theta {none, 1.0} x caps 0-15 step 0.5; 372 rows), computed by `workspace/scripts/switches.py` on the 31 Dec 2025 snapshot only. SHA-256: frontier_switches.csv b4b799ed794c3f66603b5117d840d8540e9eb116b00fc50e6d44f37bf0738aed (identical on three builds). Recorded before any replay ran on these rows; the phase-B replay code must enforce it like FROZEN_2023. Status Unverified.

Addendum 2026-12-07 (S4b, 2023 curve-only variants): frozen = `workspace/outputs/frontier_switches_2023.csv` (V0-V5 x caps 0-15 step 0.5, no coverage row, built from assets.build_inputs(snapshot_date="2022-12-30") with the same switch options). SHA-256: 5664726c15495041c317d389289dd9364c9ab0a4f132d1db270f061294e18680. Recorded before any replay ran on these rows. Status Unverified.

Addendum 2026-12-07 (S4b, theta 0.95 variants, team decision D1 option b): frozen = `workspace/outputs/frontier_switches_095.csv` (V0-V5 x caps 0-15 step 0.5, theta 0.95, 31 Dec 2025 snapshot). SHA-256: c1d646d69ee9bf4555ee5c71a184abb78ce84be8dd5e8eda13e7548523b8d762. Recorded before any replay ran on it (none planned: equal to theta-none rows below cap 12.5). Status Unverified.

Addendum 2026-12-07 (MBS pool extension, model_spec §13, plan docs/plans/2026-12-07-mbs-pool-extension.md): frozen = `workspace/outputs/frontier_mbs.csv` (variants M0, M_L2A0, M_L2AMAX, M_C0, M_Dp1, M_Dm1, M_W40, M_W90, M_BUY x theta {none, 1.0} x caps 0-15 step 0.5; 558 rows; 31 Dec 2025 snapshot) and `frontier_mbs_2023.csv` (M0 and M_BUY on the 2022-12-30 curve, curve-only, no coverage row; 62 rows), computed by `workspace/scripts/mbs.py`. SHA-256: frontier_mbs.csv 6a5f00cd296620e3f0924072e30e8051304bc055e48b1afee1d96b2f4c350f70; frontier_mbs_2023.csv 20ad94138ed79b679b04b1fb0addf8d4b5e1057289ec263ce10c8e1c7cb9f230 (identical on two builds and a full `make all`; lead re-hashed). Recorded before any MBS replay code existed and before the MBB price series was in the repo; assumptions A-16..A-19 use only sources dated on or before 31 Dec 2025 and are not changed after the replay. `validate.FROZEN_MBS` / `FROZEN_MBS_2023` enforce it. All pre-extension outputs byte-identical (docs/plans/2026-12-07-before_mbs.sha). Status Unverified.

Note 2026-12-07 to the MBS freeze addendum (lead): "assumptions A-16..A-19 use only sources dated on or before 31 Dec 2025" is too strong. The data are pre-freeze (Note 4; FRED value on or before 31 Dec 2025; Fuster et al. 2020-23 sample averages), but the Fuster et al. paper version used is dated 27 May 2026. The hashes and the before-replay ordering are unaffected. Status Unverified.

Addendum 2026-12-11 (whole-bank EVE assumptions, docs/eve_method.md s5): frozen = `workspace/inputs_model/eve_assumptions.csv` (104 rows, 16 cases; commit 8222787). SHA-256: d4c344435cd23ffb6eb9b761adb0ef5ece8ecc0d4ca8742f3883dd9ae1e3e43e. Recorded by the Lead after reviewing every assumption and before any EVE number (31 Dec 2025 or 2026) was computed. `validate.FROZEN_EVE`; every script computing a 2026 EVE number calls `validate.check_freeze(validate.FROZEN_EVE)` first. 30 Jun 2026 securities buckets and swap notionals are inputs (GAP rows), not part of this freeze. Status Unverified.
