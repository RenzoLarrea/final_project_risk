# Design: Liquidity-Buffer Allocation Paper (U.S. Bancorp) and Its Research Workflow

Date: 2026-12-06. Status: APPROVED by user 2026-12-06.

## 1. Intent and why

Course: Duke risk course, Project D, "Funding Liquidity and Interest Rate Risk Management in Modern Banks: A Quantitative Modeling Approach" (`context/brief.txt`). Team of four; the user is building the research workflow and the paper.

Three purposes, in the user's priority order:
1. **The workflow and its execution.** A disciplined multi-agent research process (Anthropic agentic patterns) is the thing the user wants to do well. The grade is expected to follow from good work.
2. **Learning.** The user should come out able to talk about the project and to work the way a real bank risk team does.
3. **A strong paper.** Targets 4-5 on the rubric (`context/gradingRubric.xlsx`): objectives/problem formulation 20%, modeling soundness 30%, practicality of the risk strategy 30%, presentation 10% (not a focus), documentation 10%.

The professor asked for a narrower project than the current 25-slide deck (`context/USB_ALM_Liquidity.pptx`): (1) liquidity risk, maximize profit subject to Basel liquidity requirements, looking at demand and supply; (2) yield-curve impact via EVE, NII and liquidity under Basel IRRBB. The ChatGPT narrowing (`banking_convo_with_chatgpt.md`) is compatible: one decision where the liquidity floor is the constraint and yield-curve shocks are the stress.

## 2. Research question

> How should U.S. Bancorp allocate a fixed liquidity buffer across reserves, T-bills and longer-term Treasuries to maximize expected 12-month interest income, subject to a 30-day liquidity requirement (LCR >= 100%) and a limit on value loss under Basel yield-curve shocks?

Deliverable: a paper (Markdown rendered to PDF via pandoc or typst, about 12-15 pages, equations in LaTeX syntax) plus small supporting code that reproduces every table and figure. Slides are out of scope for now.

## 3. Goals, non-goals, anti-goals

**Goals**
- One decision (the buffer mix), a liquidity floor, DeltaNII and DeltaEVE/DeltaPV under Basel shocks, out-of-sample and out-of-period validation, and an efficient frontier of income against rate risk.
- A "revealed behavior" profile of what USB appears to do, from public data.
- A learning log with plain-language explanations and suggested readings.
- (Added 2026-12-11) A labeled whole-bank EVE estimate from cited filings, with deposit assumptions fixed in advance and reported as a range, so the buffer's loss can be read as a share of the bank's room against the Basel/OCC 15%-of-Tier-1 scale.

**Non-goals**
- Deposit forecasting (Ridge/XGBoost), the daily/60-90 day cash-survival engine, and comparisons of swaps, secured funding and deposit pricing.
- ~~Whole-bank EVE (needs full-balance-sheet cash flows).~~ Moved to goals 2026-12-11 (user decision, docs/decisions.md): built as a labeled estimate.
- Multi-period dynamic selling/funding response.
- Slides (for now).

**Anti-goals (failure even if it "works")**
- Claiming USB actually runs this optimization, or presenting inference as fact.
- Presenting synthetic or assumed numbers as USB estimates.
- An allocation chosen with knowledge of the shock it is tested on.
- A whole-bank EVE figure presented as USB's own, or as a regulatory outlier-test result, or built with behavioral (deposit) assumptions chosen after seeing the output. (Changed 2026-12-11 from "A whole-bank EVE claim without whole-bank cash flows"; labeled estimates from cited inputs are now a goal.)
- Any financial number produced by an LLM instead of a deterministic script.

## 4. Approaches considered

| Approach | Trade-off | Verdict |
|---|---|---|
| A. Keep the broad deck (deposit models, cash-survival engine, hedges) | Impressive, but too broad; professor asked to shorten | Rejected by professor's direction |
| B. Single-decision one-period buffer allocation (chosen) | Tractable, explainable, defended by Halaj (2013) as standard in bank ALM; income and risk measured at different horizons | **Chosen** |
| C. Multi-period dynamic liquidation/funding model | Realistic for unfolding runs; much larger | Out of scope; mentioned as extension |
| Objective: linear program (max expected 12m income) vs. mean-variance (Halaj-style, risk-aversion kappa) | LP matches "maximize profit subject to requirements" and is easy to explain; MV ties to the ECB paper and gives a frontier | **LP main; MV as optional robustness check (first to cut)** |

Source paper for the optimization idea: Halaj, G. (2013), "Optimal asset structure of a bank - bank reactions to stressful market conditions," ECB Working Paper 1533 (one-period, linear-quadratic, parallel curve shifts via basis-point value, LCR-style liquidity weights; does not compute EVE/NII). Its title and author were confirmed from the PDF itself.

**The 2013 paper (and the 2019 St. Louis Fed HQLA article) are starting points only (user instruction).** They are 13 and 7 years old respectively, and bank liquidity regulation, rate regimes and ALM practice have changed (post-2023 bank stress, revised IRRBB standard, current liquidity-buffer research). The Literature Triage agent must search for newer work on bank liquidity-buffer/HQLA optimization, ALM optimization under rate and liquidity stress, and current supervisory/practitioner approaches, then classify each source as Foundational, Current or Dated, per `setup.md`. The Lead decides from that triage whether the model design (section 5) keeps, adapts or replaces ideas from the 2013 paper. A change that alters the design's core (objective, constraints, one-period form) returns to the user before modeling. Dating is recorded in `lit_matrix.md`, and the paper cites the older work only for what it still supports.

**Update under 10b (2026-12-06, corrected):** USB, as a Category III bank with under $75bn weighted short-term wholesale funding, applies a reduced requirement: its public LCR disclosure applies an 85% 'Outflow Adjustment Percentage' to the denominator (total adjusted net cash outflow = 0.85 x total net cash outflow, row 34 = row 32 x 85%, every quarter 1Q24-3Q26), and the published LCR = HQLA / adjusted outflow must be at least 100% (it was 106.5% in 4Q25). The binding constraint is therefore HQLA >= 0.85 x TNCO, equivalently published LCR >= 100%. An earlier draft that read the 85% as a floor on the LCR ratio itself was wrong. If USB became Category II, the adjustment would be 100% (10-K p. 7, conditional); this is run as a sensitivity. Actual HQLA (4Q25 average, weighted) is $118.656bn, TNCO $131.123bn (`workspace/outputs/usb_lcr_quarterly.csv`, Verifier-confirmed against all 11 PDFs); these are quarterly averages of daily values for the holding company, not a point-in-time snapshot.

## 5. Method (decisions as made)

- **Model form:** one-period, single allocation decision, measured over different horizons (30-day liquidity coverage, 12-month income, instantaneous value change).
- **Decision variables:** reserves, T-bills, longer Treasuries, within a fixed buffer equal to USB's HQLA at the snapshot. Other HQLA (including any agency MBS) is held fixed. MBS is added as a fourth asset only if the data shows it is material and its yield/duration are readily obtainable.
- **Objective:** maximize expected 12-month interest income.
- **Constraints:** LCR: HQLA >= 0.85 x TNCO (USB's reduced Category III requirement; published LCR >= 100%; see the 10b update above); 30-day stress, USB-disclosed net outflows as base, plus a 1.5x outflow sensitivity labeled as our own); a cap on buffer DeltaPV/incremental DeltaEVE under the worst Basel shock as a percentage of Tier 1, swept from 0 to 15% (Basel outlier threshold) to trace a frontier; no HTM sales (only AFS and new/maturing money can move; report how much that shrinks the choice set).
- **Shocks (to choose the allocation):** Basel IRRBB standardized shocks: parallel up/down and a steepener at minimum; Basel gives six EVE scenarios and two NII (parallel) scenarios. Flattener and short-rate shocks optional. NII uses the constant-balance-sheet convention; state this.
- **Snapshot:** 31 Dec 2025 (last public disclosure before the 28 Feb 2026 shock; the industry-standard point-in-time/no-lookahead logic at quarterly granularity). The Q2 2026 10-Q is a post-hoc benchmark only.
- **Allocation frozen before any validation shock.**
- **Unknown inputs** (modified durations, deposit betas, hedge effects, runoff details) are labeled assumptions with ranges; results are shown across ranges.
- **Basel quantities (updated 2026-12-06 under section 10b; Verifier-confirmed in `memories/reg_checklist.md`):** USD shock sizes are parallel 200bp, short 300bp, long 225bp (SRP31.90 Table 2, effective 1 Jan 2026; the earlier 400/500/300 were the SRP98 derivation caps, not the shock sizes); EVE outlier test 15% of Tier 1 (confirmed); LCR haircuts Level 1 0%, Level 2A 15%, Level 2B 25% (RMBS) or 50% (corporate debt/equity), caps 40% Level 2 and 15% Level 2B (confirmed). Still open: the names of the two NII scenarios (whether NII is parallel only). USB's regime is settled for the snapshot: Category III, reduced 85% requirement (Verified).

## 6. Validation (decisions as made)

- **(i) 2026 oil-shock replay** (27 Feb-30 Jun 2026 curve): evaluate the frozen allocation on the realized curve move.
- **(ii) March 2023 banking-stress replay**, from the Dec 2022 snapshot, if time allows (first cut after the MV check).
- **(iii) Benchmarks:** USB's reported LCR; USB's reported NII sensitivity (10-Q Table 9, +/-50 and +/-200bp); and naive allocations (reported mix, all-reserves, all-bills, equal weight).
- Report in-sample (choice) and held-out results separately.

## 7. USB "revealed behavior" profile

A dedicated output of the Bank Data Extractor: HQLA composition over the ~10 disclosed LCR quarters, securities mix, HTM/AFS split, disclosed durations, how NII sensitivity moved. Each finding is tagged **Observed** (cited figure) or **Inferred** (our reading plus its evidence). The profile doubles as the baseline allocation (M0) in the comparison.

## 8. Compliance and practice audit (user requirement; a gate)

This audit is performed by the research workflow itself (user instruction), not during design; every Basel/industry-practice claim in this document is provisional until it passes. Before modeling starts, a Regulatory agent plus the independent Verifier must confirm, with source file/page/section and retrieval date, and update anything stale:
1. Basel IRRBB (SRP31, SRP98, DIS70): scenarios, USD shock sizes, outlier test, NII/EVE conventions, behavioral and optionality assumptions.
2. Basel LCR (LCR20 and related) and how U.S. rules (the U.S. LCR rule) differ for USB's category: HQLA levels, haircuts, caps, outflow rates, whether the U.S. modified/full LCR applies to USB and at what thresholds.
3. Whether the constraint set (LCR floor, EVE-based loss limit) and the point-in-time validation design match supervisory and industry practice (OCC liquidity handbook, FDIC IRR case study, USB 10-K/10-Q). Where our design departs from practice (for example, optimizing a buffer, or portfolio-only EVE), the paper must say so explicitly.
4. The numbers in section 5 flagged "not yet verified."
The audit's result goes in `/memories/reg_checklist.md`. If it contradicts this design, the Lead returns to the user before proceeding.

## 9. Workflow architecture (per `setup.md`)

- Orchestrator-workers: a Lead Researcher keeps the global state in `/memories/global_plan.md`; disposable subagents (Literature Triage, Regulatory Compliance, Bank Data Extractor, Quant & Backtester) report compressed findings back; subagents never talk to each other.
- **Added (my call):** an independent **Verifier** subagent that re-checks every regulatory or numeric claim against the primary source (citation + retrieval date) before it enters `/memories` or the paper.
- Four-part subagent boundaries: Objective, Output Format, Allowed Sources/Tools, Exclusions. Context resets over compaction. Code-first math: all numbers from Python scripts in `/workspace`.
- Directory tree per `setup.md` section 3, created inside the project root. Agents are built when first needed, not up front.
- **Anthropic patterns survey (my call):** an early research task writes `memories/anthropic_patterns.md`, listing which Anthropic publications' patterns we adopt and why, then the agent prompts follow them.
- **Learning log:** `memories/learning_log.md`; 5-10 lines per step ("what a risk team does here and why"), with suggested readings. The Lead explains each modeling step before it runs and pauses for the user's approval/questions at each major stage.
- Environment: `.venv` (uv) already has openpyxl, python-pptx, pandas, numpy, scipy, matplotlib, pypdf. A PDF toolchain (pandoc plus a PDF engine, or typst) is not installed; install under `~/.local/bin` with the user's OK before the first render (my call).

## 9a. Memory freshness and context handling (added at user's request; based on two Anthropic articles read 2026-12-06)

Sources: "Components of agent memory" (Anthropic, Nov 2026) and "Harness design for long-running apps" (Anthropic, Mar 2026). The S0 patterns survey re-reads them and checks for further sources. What the articles say vs. what we adapt is kept separate below.

**From the articles:** (a) memory is a hierarchy: transcripts (ground truth), notes, wiki-like representations, and a small injected layer loaded every session; (b) the injected layer must stay small, because a wrong note is carried into every session; (c) notes drift, and an offline "dreaming" pass that checks notes against sources, merges duplicates, fixes links, prunes, and moves detail down the hierarchy leaving links behind is one remedy; (d) a reset (fresh agent plus structured handoff) avoids context anxiety, though newer models need it less, and it costs handoff fidelity and overhead; (e) files are the communication channel between agents.

**Not in the articles, so our own adaptations (provisional):**
1. **Layers.** Injected layer: `memories/global_plan.md` (target: under ~150 lines; state, decisions, stage, pointers only). Notes layer: the other `/memories` files. Ground truth: `/inputs` sources and saved subagent transcripts or extraction logs.
2. **Entry metadata.** Every fact, rule or finding carries `source (file, page, section)`, `verified_on (date)`, and `status` (Unverified, Verified, Contradicted, Superseded). Superseded entries are kept in an archive file, not left in the active notes.
3. **Consolidation pass ("dream").** Run at each stage gate (not on idle time): a fresh agent compares notes to their sources, fixes or flags errors, merges duplicates, demotes detail into linked files, trims the injected layer, and reports a short change list to the user. The Verifier performs the source check.
4. **Handoff and resets.** Resets happen at stage gates by default, and mid-stage only if context becomes unwieldy. At a reset the Lead writes `memories/handoff.md` (stage, decisions made with reasons, open questions, next steps, file pointers, what NOT to redo). The fresh Lead reads `global_plan.md` plus `handoff.md`, then spot-checks a few handoff claims against sources before acting. The articles describe no recap-accuracy check; this check is our addition.
5. **Context efficiency.** Heavy documents (filings, regulations, papers) are read only inside disposable subagents. Subagents return a file path and 3 bullets. The Lead never loads raw sources. The learning log and the user's questions are appended, not re-summarized, until the next consolidation pass.
6. These mechanisms are tested early in S0/S1 on a small case (one regulation file plus one filing). If they cost more than they save, simplify.

## 10. Constraints

- Deadline: paper due 21 Dec 2026 (user-confirmed; the earlier 11 Dec target was extended).
- All public data. No LLM-computed financial math. Every figure in `bank_profile.md` and rule in `reg_checklist.md` carries source file, page, table/section.
- Project instructions and the user's direct instructions override any skill.

## 10a. Modeling clarifications (added after builder check; all are the Lead's calls, provisional until the section 8 audit)

1. **Movable pool.** Buffer total = USB's HQLA at the snapshot. Movable pool = reserves + AFS Treasuries/bills + maturing and new money; HTM and non-decision HQLA (including MBS) are fixed. The Bank Data Extractor reports the pool's size. If the movable pool is under about 10% of the buffer, the Lead stops and returns to the user (options: widen the pool, add MBS, or reframe as a marginal-reinvestment decision).
2. **How the liquidity constraint binds.** Under the regulatory LCR, all Level 1 assets have a 0% haircut, so the mix does not change the regulatory ratio; the LCR floor then fixes the minimum buffer size via outflows. This is stated in the paper rather than hidden. To make liquidity discriminate between assets, add a **stressed liquidity coverage** constraint: all HQLA valued at shocked market prices (after a Basel shock) divided by adjusted outflows; the 1.5x outflow case is reported, not imposed as a constraint (evidence: 1.5x outflows exceed total HQLA, so every mix would be infeasible; Level 1 alone is already below adjusted outflows, 108.5 vs 111.5, so it fails before any shock). See memories/model_spec.md. Regulatory LCR >= 100% and stressed coverage >= a threshold (swept, with 100% as the reference) are both reported.
3. **Objective.** Expected 12-month accrual income (carry plus reinvestment of maturing bills at the base forward curve), excluding mark-to-market gains and losses. Value risk enters through the loss cap, not the objective. Income under each shock (DeltaNII, constant balance sheet) is reported alongside. A corner solution (longest-duration asset until the cap binds) is expected; the frontier from sweeping the cap is the main result, not a single point.
4. **Loss-cap definition.** Cap applies to the buffer's DeltaPV under the worst of the Basel EVE scenarios (all six if verified), as a percentage of Tier 1 at the snapshot. The 0-15% sweep borrows Basel's whole-bank 15% outlier threshold as a scale; the paper labels it portfolio-only and not a regulatory test. Incremental DeltaEVE (rest of bank fixed) is reported separately.
5. **Audit gating.** The section 8 audit blocks modeling only; literature triage and data extraction run in parallel. A finding that changes shocks, constraints, or the applicable LCR regime (for example, USB under the modified rather than full LCR) counts as a contradiction and goes back to the user.
6. **Validation metrics.** For each replay: (a) realized mark-to-market change of each allocation over the window vs. the predicted DeltaPV for the realized shock; (b) accrued income over the window (about 4 months, not 12) for the chosen vs. benchmark allocations. The horizon mismatch with the 12-month objective is stated in the paper.
7. **Reproducibility.** A single command (for example, `make all`) regenerates every table and figure from `/workspace/scripts`. The 12-15 page target is soft.
8. **Stages and approval gates.** S0 setup and Anthropic-patterns survey; S1 compliance audit plus data extraction and literature triage (including a search for newer work than the 2013 and 2019 starting papers); S2 model specification; S3 build and run; S4 validation; S5 paper writing and final check. The Lead pauses for the user's approval after each stage.

## 10b. Standing authorization (user, 2026-12-06)

The user pre-approved design and numeric changes that are supported by evidence (a source marked Verified by the Verifier), without a prompt. The Lead applies such a change, logs it in `memories/global_plan.md` and `docs/decisions.md` (what changed, old and new value, evidence, date) and reports it at the next stage gate. This does NOT cover changes the evidence does not support, or changes that drop a stated goal or anti-goal; those still go to the user. The user also pre-approved adding tools (download, write, read, shell) to agents as the project needs them; downloads are untrusted data and are never executed.

## 11. Cut order if time is short

1. Mean-variance robustness check. 2. 2023 replay. 3. Optional extra shocks (flattener, short-rate). The USB inference profile and the compliance audit stay.

## 12. Left to the builder

Exact input sources and file formats (EDGAR parsing, LCR disclosure PDFs/Excel, Treasury/FRED yields); solver choice (e.g., scipy linprog); how to model yield and repricing of each asset; reserve yield proxy (e.g., IORB); T-bill and Treasury maturity buckets; figure and table design; paper outline; the PDF toolchain; the form of the learning log checks.

## 13. Open items needing the user

- None; approved.

## 10c. Reproducibility rule (user, 2026-12-06)
Every generated table, figure or spreadsheet has a row in `workspace/outputs/MANIFEST.md` giving the command, inputs and what it shows, and every formula carries a source or a 'custom' label (`memories/formula_provenance.md`). `make check-outputs` enforces the manifest and is part of `make all`. Agents report two lines on how to reproduce each output. A reader should be able to rerun from a clean clone and compare.
