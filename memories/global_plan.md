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
- S0 Scaffold, memory rules, patterns survey, agent definitions: built, awaiting gate.
- S1a Compliance and practice audit (reg_checklist.md). S1b Bank data and USB profile (bank_profile.md); literature triage runs alongside.
- S2 Model spec. S3 Build and run. S4 Validation. S5 Paper and final check.

## Gate log
| stage | date | outcome |
|---|---|---|
| S0 | 2026-12-06 | built; dreaming pass and user approval pending |
