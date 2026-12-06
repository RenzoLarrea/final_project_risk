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

## Stages (user approval gate after each)
- S0 Scaffold, memory rules, patterns survey, agent definitions: approved.
- S1 Compliance audit (reg_checklist.md), bank data and USB profile (bank_profile.md), literature triage (lit_matrix.md): built and verified, awaiting gate.
- S2 Model spec (model_spec.md; Verifier-checked): approved.
- S3 Build and run (Task 5 built, 87 tests, Verifier input check and code review done, fix round 1 applied): awaiting user gate. S4 Validation. S5 Paper and final check.

## Gate log
| stage | date | outcome |
|---|---|---|
| S0 | 2026-12-06 | approved by user; consolidated: none (before this rule); Verifier checked patterns file 25/27 |
| S1 | 2026-12-06 | approved by user; consolidated: with S2 pass (due); Verifier-checked. Changes made under spec 10b: USD shocks 200/300/225bp; LCR floor 85% (Category III, reduced). Open: LCR HQLA/outflow series (user to download), NII scenario names, OCC handbook text |
| S2 | 2026-12-06 | approved by user; consolidated: 2026-12-06 (bank_profile movable share updated, lit_matrix F30 reworded, F11/F22/F26/F31 Verified, F30/F32 open). Changes under 10b: P1-P7, P9 (agencies removed from pool). User direction: expand asset set beyond 3 assets (ChatGPT narrowing was not firm); provenance rule for formulas; Hull audit added as extra check |
| S3 | 2026-12-06 | built and reviewed; awaiting user gate. Consolidated before gate: 2026-12-06 (learning_log S2-S3, F12-F15 Verified). Open: A-10 band to report, x0 placement sensitivity, F30/F32. User chose validation (S4) before any asset-expansion sensitivity; explicit S3 approval still to be confirmed |
