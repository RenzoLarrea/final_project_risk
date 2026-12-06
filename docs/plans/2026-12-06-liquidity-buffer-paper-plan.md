# Liquidity-Buffer Paper and Research Workflow Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use subagent-driven-development (recommended) or executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Produce, by 21 Dec 2026, a 12-15 page paper on U.S. Bancorp's liquidity-buffer allocation, built through a verified multi-agent workflow with small supporting code.

**Architecture:** A Lead Researcher keeps `memories/global_plan.md`. Disposable subagents (Literature Triage, Regulatory, Bank Data Extractor, Quant & Backtester) plus an independent Verifier write compressed, cited findings into `/memories`. Numbers come only from Python scripts in `/workspace`. The Lead pauses for user approval after every stage (S0-S5).

**Tech Stack:** Python 3.12 in `.venv` (uv): numpy, pandas, scipy (`linprog`), matplotlib, pypdf, openpyxl, pytest (to install). Markdown paper rendered with pandoc or typst (to install under `~/.local/bin`, with the user's OK).

**Spec:** `docs/specs/2026-12-06-liquidity-buffer-paper-design.md` (approved 2026-12-06). Read it with this plan. Not a git repo: replace "commit" with "update `global_plan.md` stage log".

## Global Constraints

- Paper due 21 Dec 2026. Stages: S0 setup, S1 audit/data/literature, S2 model spec, S3 build and run, S4 validation, S5 paper. User approval gate after each.
- No financial math by LLM token generation; every number comes from a script in `/workspace/scripts`; one command (`make all`) regenerates every table and figure.
- Every fact or rule in `/memories` carries `source` (file, page, section), `verified_on` (date), `status` (Unverified | Verified | Contradicted | Superseded). Superseded entries move to `memories/archive.md`.
- `global_plan.md` stays under 150 lines. Subagents return only a file path and 3 bullets.
- Subagent prompts state Objective, Output Format, Allowed Sources/Tools, Exclusions. Subagents never talk to each other.
- Snapshot 31 Dec 2025; allocation frozen before any validation shock; no HTM sales; MBS and other non-decision HQLA fixed.
- All Basel/LCR values in the spec are provisional until the Task 2 audit passes. Inputs not in filings are labeled assumptions with ranges.
- The 2013 ECB paper and 2019 St. Louis Fed article are starting points only.
- Cut order if late: mean-variance check, then 2023 replay, then extra shocks. Never cut the USB inference profile or the audit.

## Review Focus

- Movable pool under 10% of the buffer (mostly HTM): Lead stops and returns to the user, no optimizer run.
- LCR floor infeasible or slack (buffer below outflows; all-Level-1 mix): model reports infeasible or non-binding explicitly, never a silent answer.
- Loss cap of 0%: must return the minimum-risk allocation, not an error.
- Missing or non-consecutive LCR disclosure quarters, or restated figures: profile marks gaps instead of interpolating.
- USB under a modified rather than the full LCR regime: audit flags it as a contradiction to the user.
- Down-shock producing negative or near-zero yields: pricing must stay finite and sensible.
- Stale entries (`verified_on` older than the last stage gate): flagged by the memory checker.

---

### Task 0 (S0): Scaffold, memory rules and patterns survey

**Files:**
- Create: `memories/{global_plan,lit_matrix,reg_checklist,bank_profile,learning_log,anthropic_patterns,handoff,archive}.md`, `inputs/{papers,regulations,bank_filings,market_data}/`, `workspace/{scripts,outputs}/`, `.claude/agents/`, `Makefile`
- Create: `workspace/scripts/check_memory.py`
- Test: `workspace/tests/test_check_memory.py`

**Interfaces:**
- Produces: `check_memory.check_file(path: str, max_age_days: int, today: date) -> list[str]` returning one problem string per entry missing `source`/`verified_on`/`status`, with an invalid status, or older than `max_age_days`; `main()` exits non-zero if any problem. Entry format: a Markdown table row or bullet carrying `source:`, `verified_on:`, `status:` fields.

- [ ] **Step 1:** Install pytest into `.venv` (`uv pip install --python .venv/bin/python pytest`).
- [ ] **Step 2:** Write `test_check_memory.py` with `test_flags_missing_source`, `test_flags_invalid_status`, `test_flags_stale_entry`, `test_passes_complete_entry` (use `tmp_path` files).
- [ ] **Step 3:** Run `.venv/bin/pytest workspace/tests -v`. Expected: FAIL (module missing).
- [ ] **Step 4:** Implement `check_memory.py` per the Interfaces. Run the tests. Expected: all PASS.
- [ ] **Step 5:** Create the tree and file templates (one-line header and field legend each). Move `context/*` copies into `inputs/` as read-only references only if needed.
- [ ] **Step 6:** Dispatch a subagent to survey Anthropic publications (the two memory/harness articles, "Building effective agents", multi-agent research system, context engineering, plus any newer ones) and write `memories/anthropic_patterns.md`: pattern, source URL, retrieved date, adopt/skip, reason.
- [ ] **Step 7:** Write the five subagent definitions in `.claude/agents/` (Literature Triage, Regulatory, Bank Data Extractor, Quant & Backtester, Verifier) following the patterns file and the four-part boundary rule. Write the first `global_plan.md` (spec summary, stage list, gate log).
- [ ] **Step 8:** Add `learning_log.md` entry for S0. Run the dreaming pass: fresh agent checks notes against sources, reports a change list. User gate: stop and ask for approval.

### Task 1 (S1a): Compliance and practice audit

**Files:**
- Modify: `memories/reg_checklist.md`
- Create: `inputs/regulations/` (downloaded sources, read-only)

**Interfaces:**
- Produces: `reg_checklist.md` rows `rule | value | source | verified_on | status` for each item below; a "Contradictions" section the Lead reads.

- [ ] **Step 1:** Regulatory agent extracts, with page citations: IRRBB scenarios (six EVE, two NII), USD shock sizes, outlier test, NII/EVE conventions (SRP31, SRP98, DIS70); LCR definition, HQLA levels, haircuts, caps, outflow rates (LCR20); the U.S. LCR rule and which regime applies to USB (full or modified) and its thresholds; supervisory practice (OCC liquidity handbook, FDIC IRR case study).
- [ ] **Step 2:** Verifier independently re-checks every row against the primary source and sets `status` and `verified_on`. Rows the Verifier cannot confirm stay Unverified.
- [ ] **Step 3:** Regulatory agent records where the design departs from practice (buffer optimization, portfolio-only EVE, stressed-coverage constraint, point-in-time validation) in the Contradictions section.
- [ ] **Step 4:** Run `.venv/bin/python workspace/scripts/check_memory.py memories/reg_checklist.md`. Expected: no problems. Any contradiction of the spec (shocks, constraints, LCR regime) goes to the user before Task 4.

### Task 2 (S1b): Bank data and USB revealed-behavior profile

**Files:**
- Modify: `memories/bank_profile.md`
- Create: `inputs/bank_filings/`, `workspace/outputs/usb_snapshot_2025-12-31.csv`

**Interfaces:**
- Produces: `usb_snapshot_2025-12-31.csv` with columns `item, amount_usd_bn, category (reserves|tbill|treasury|mbs|other_hqla|htm|afs), source, page`. Also a `bank_profile.md` section "Movable pool" with its dollar size and percent of the buffer.

- [ ] **Step 1:** Bank Data Extractor reads the FY2025 10-K, the Q4 2025 LCR disclosure, and about 10 quarters of LCR disclosures. It extracts HQLA composition, net stressed outflows, Tier 1 capital, AFS/HTM securities (cost, fair value, durations), NII sensitivity (10-Q/10-K table), and yields.
- [ ] **Step 2:** Build the profile: each finding tagged Observed (cited figure) or Inferred (reading plus evidence); gaps marked, never interpolated. Q2 2026 10-Q data goes in a separate "post-shock benchmark" section.
- [ ] **Step 3:** Compute the movable pool in a script (`workspace/scripts/movable_pool.py`: `movable_pool(snapshot_csv: str) -> dict` with `buffer_usd_bn`, `movable_usd_bn`, `share`). Test with a toy CSV where the share is 0.25 and one where it is 0.05.
- [ ] **Step 4:** Verifier checks every number against source pages. If the share is under 10%, stop and return to the user with the options in the spec (section 10a.1).

### Task 3 (S1c): Literature triage

**Files:**
- Modify: `memories/lit_matrix.md`

- [ ] **Step 1:** Literature Triage reads Hałaj (2013) and the 2019 St. Louis Fed article (extract decision variables, objective, constraints, timing, formulas with page numbers) and searches for newer work (2018 onward) on buffer/HQLA optimization, ALM under rate and liquidity stress, and current supervisory/practitioner approaches.
- [ ] **Step 2:** Table row per source: `title | year | class (Foundational|Current|Dated) | math | assumptions | use in paper`, with citations. Suggested readings for the user go into `learning_log.md`.
- [ ] **Step 3:** The Lead records whether each idea from the 2013 paper is kept, adapted or replaced. A change to objective, constraints or the one-period form returns to the user. Then S1 gate: dreaming pass, user approval.

### Task 4 (S2): Market data and model specification

**Files:**
- Create: `workspace/scripts/curves.py`, `inputs/market_data/` (Treasury and FRED yields, reserves rate, Brent), `memories/model_spec.md`
- Test: `workspace/tests/test_curves.py`

**Interfaces:**
- Produces: `curves.load_curve(date: str) -> pd.Series` (maturity in years to zero or par yield, decimal); `curves.apply_shock(curve: pd.Series, scenario: str, sizes: dict) -> pd.Series` for `scenario` in `parallel_up, parallel_down, steepener, flattener, short_up, short_down`, with `sizes` taken from verified `reg_checklist.md` values.

- [ ] **Step 1:** Write tests: `test_parallel_up_adds_size_everywhere`, `test_steepener_raises_long_lowers_short`, `test_unknown_scenario_raises`. Expected first run: FAIL.
- [ ] **Step 2:** Implement `curves.py`; run tests, expected PASS. Download data for 31 Dec 2025, the 27 Feb-30 Jun 2026 path, and (if 2023 replay kept) Dec 2022 and Mar 2023.
- [ ] **Step 3:** Write `memories/model_spec.md` with equations: carry income, reinvestment, PV and duration approximation or full repricing, LCR and stressed coverage, loss cap, LP form. Mark each assumption and its range. Verifier checks the spec against `reg_checklist.md`.
- [ ] **Step 4:** S2 gate: Lead explains the model to the user in plain language (learning log); user approves before any code runs.

### Task 5 (S3): Model implementation and runs

**Files:**
- Create: `workspace/scripts/{assets.py,liquidity.py,optimize.py,frontier.py}`
- Test: `workspace/tests/{test_assets.py,test_liquidity.py,test_optimize.py}`

**Interfaces:**
- Produces:
  - `assets.carry_income(weights: np.ndarray, yields: np.ndarray, horizon: float = 1.0) -> float`
  - `assets.delta_pv(weights: np.ndarray, durations: np.ndarray, shock_bp: np.ndarray) -> float`
  - `liquidity.lcr(hqla: float, outflows: float) -> float`
  - `liquidity.stressed_coverage(weights, budget, prices_shocked: np.ndarray, outflows: float) -> float`
  - `optimize.solve(inputs: dict, cap_pct_tier1: float, coverage_min: float) -> dict` (keys `weights`, `income`, `status` in `optimal|infeasible|not_binding`)
  - `frontier.sweep(inputs: dict, caps: list[float]) -> pd.DataFrame`

- [ ] **Step 1:** Tests with hand-checkable toy numbers: `test_carry_income_two_assets` (known 12-month yield), `test_delta_pv_matches_duration_formula`, `test_lcr_ratio`, `test_stressed_coverage_drops_after_up_shock`, `test_solve_zero_cap_returns_min_risk_allocation`, `test_solve_reports_infeasible_when_buffer_below_outflows`, `test_solve_all_level1_lcr_is_not_binding`, `test_frontier_income_nondecreasing_in_cap`. Expected first run: FAIL.
- [ ] **Step 2:** Implement each function (scipy `linprog` for `solve`), re-run tests until PASS.
- [ ] **Step 3:** Run on the 31 Dec 2025 snapshot across the Basel shocks, cap sweep 0-15% and outflow 1x/1.5x, with assumption ranges for durations and yields; write tables and figures to `workspace/outputs/`. Add `make all`.
- [ ] **Step 4:** Verifier re-runs the pipeline from scratch and compares outputs, and spot-checks inputs against `bank_profile.md`. Dreaming pass; S3 gate; user approval.

### Task 6 (S4): Validation and benchmarks

**Files:**
- Create: `workspace/scripts/validate.py`
- Test: `workspace/tests/test_validate.py`

**Interfaces:**
- Consumes: `solve`, `sweep`, `load_curve`.
- Produces: `validate.replay(weights: np.ndarray, start: str, end: str, inputs: dict) -> dict` with keys `mtm_change`, `accrued_income`, `predicted_delta_pv`; `validate.benchmarks(inputs: dict) -> pd.DataFrame` for reported mix, all-reserves, all-bills, equal weight.

- [ ] **Step 1:** Tests: `test_replay_zero_curve_move_gives_zero_mtm`, `test_replay_uses_frozen_weights` (changing the end-date curve must not change `weights`), `test_benchmarks_have_four_rows`. Expected first run: FAIL, then implement to PASS.
- [ ] **Step 2:** Run the 2026 oil replay (27 Feb-30 Jun 2026); compare to benchmarks, USB's reported LCR and 10-Q NII sensitivity. State the roughly 4-month vs 12-month mismatch. Run the 2023 replay if time allows; mean-variance check only if time remains.
- [ ] **Step 3:** Verifier checks the replay inputs against sources and confirms the allocation was frozen before the replay (file timestamp or hash recorded in `global_plan.md`). Dreaming pass; S4 gate; user approval.

### Task 7 (S5): Paper

**Files:**
- Create: `paper/paper.md`, `paper/refs.bib`, `Makefile` target `paper`

- [ ] **Step 1:** With the user's OK, install pandoc plus a PDF engine, or typst, under `~/.local/bin`; render a stub to confirm.
- [ ] **Step 2:** Lead drafts an outline from the rubric (formulation, modeling, risk-management strategy, documentation). Sections: question and motivation; regulatory framework; USB profile (Observed/Inferred); model; results and frontier; validation; recommendation and limits; assumptions and appendix.
- [ ] **Step 3:** Write sections using only figures from `workspace/outputs/`; every figure or table cites its generating script. Cut or label as inference any claim about USB's practice that is not Observed.
- [ ] **Step 4:** Verifier checks every cited number and regulatory statement against `/memories` and sources. Run `make all && make paper`. Expected: PDF of about 12-15 pages with no unresolved citations.
- [ ] **Step 5:** Final consolidation pass; run `check_memory.py` on all memory files; user reviews. Complete by 20 Dec, leaving 21 Dec as buffer.

## Schedule (target)

S0 6-7 Dec; S1 7-10 Dec; S2 10-11 Dec; S3 11-14 Dec; S4 14-16 Dec; S5 16-20 Dec; buffer 21 Dec.

## Self-review

Spec coverage: sections 5-6 map to Tasks 4-6; section 7 to Task 2; section 8 to Task 1; sections 9-9a to Tasks 0 and the gate steps; 10a items to Tasks 2, 5 and 6; cut order to Global Constraints; deadline to the schedule. Interfaces are consistent across tasks (`solve`, `sweep`, `load_curve`, `replay` names match). One known gap: yield, duration and reserve-rate inputs are identified only after the Task 2 extraction, so Task 5's function inputs are named but their data sources are left to the builder.
