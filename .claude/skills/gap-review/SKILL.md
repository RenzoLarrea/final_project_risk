---
name: gap-review
description: Critic layer for the USB liquidity-buffer project. Runs gap-analyst then adversarial-reviewer, merges their findings, routes FILL/ADAPT/RETHINK items, and re-checks changed areas. Run at every stage gate, alongside the consolidation ("dream") pass, or when the user asks for a review of the research base.
---

# Gap review

Purpose: the executor agents and the Verifier check work against the spec and the sources. This skill checks whether the spec, literature, regulation and data are sufficient for the research question and the rubric. The spec is a hypothesis; the anti-goals (spec s3) and authority rules (spec s10b) still bind.

Scope argument: `whole` (default; every stage so far) or a list of areas/files changed since the last review.

## Procedure

1. **Record the baseline.** Note `git rev-parse --short HEAD` in the review file header, so findings can be traced to a repo state.
2. **Run `gap-analyst`** (subagent). Prompt: the scope, the stage the project is at, and any stage to review hardest. Do not seed it with suspected findings; the agent's own method is the test. It writes `docs/review/claim_evidence_matrix.md` and `docs/review/gap_report.md`.
3. **Run `adversarial-reviewer`** (subagent) after step 2 finishes (it reads the gap report). It writes `docs/review/adversarial_review.md`.
4. **Lead spot-checks** 3 findings from each report against the cited file/line before trusting them ("any checks should be checked").
5. **Lead merges and deduplicates** into `docs/review/review_YYYY-MM-DD.md`: one ranked list, each item with tag, rubric line, origin (GA-n / AR-n), and routing. Keep the agents' wording for the gap; the Lead may re-tag with a reason.
6. **Route:**
   - **FILL** → the matching executor: sources and papers → `literature-triage`; rules and supervisory practice → `regulatory`; bank figures → `bank-data-extractor`; computations → `quant-backtester`. New facts enter `memories/` as Unverified rows, then `verifier` checks them.
   - **ADAPT** → the evidence must first exist as a row in `memories/` (run the FILL step if it does not); `verifier` confirms it; then the Lead applies the change under spec s10b and logs it in `docs/decisions.md` and `memories/global_plan.md` (what changed, old/new, evidence, date). Code changes go to `quant-backtester`.
   - **RETHINK** → the user, as a decision with options and the Lead's recommendation. Do not act until the user answers.
7. **Re-run `gap-analyst` on the changed areas only** (scope = files touched in step 6), to confirm the fixes closed the gaps and opened none.
8. **Log:** add the review to the gate row in `memories/global_plan.md`, and a short entry in `memories/learning_log.md` when the review taught something about how a risk team works.

## Pre-review step: adverse-results inventory (Lead, before step 2; added 2026-12-07)
Before a draft (paper, proposal, analysis note) goes to the critics, the Lead writes `docs/review/adverse_results_<date>.md`: every computed result in `workspace/outputs` or `docs/` that bears on the recommendation, especially results that cut against it (worse net return for the recommended point, windows or variants that reverse a ranking, metrics the spec promised but the draft omits, items an earlier review asked to "rank up"). For each: where it appears in the draft, or why it is set aside. The draft is not sent to review while any item is neither reported nor explicitly set aside. Reason: draft 1 of the paper omitted four already-computed adverse results (V1 oil-window loss, full-window reversal, tr_fwd, AFS hedges); the Verifier checks what is written, not what is missing.

## Constraint-justification rule (user, 2026-12-07)
A constraint, limit or decision rule in the model or the proposal stays only if it is justified the way a bank risk team would justify it: tied to a stated risk appetite, capital or earnings budget, regulatory requirement, or documented industry practice, with a source. A constraint chosen because it produces the preferred answer is not justified. If the justification is missing, gather the evidence first; if the evidence points the other way, the recommendation changes.

## Rules
- Neither critic edits outside `docs/review/` or computes financial numbers.
- Subagents return a path plus 5 one-line findings; the Lead reads the files, not raw sources.
- Holdout or evaluation sets for testing the critics are never passed to them, in prompts or in files they can read, until their run is complete.
