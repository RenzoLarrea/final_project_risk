# Adversarial review: S5 thesis rewrite (paper draft 3)

- **Baseline commit:** 5174720 ("Paper: thesis rewrite ..."). The working tree also had uncommitted gap-review files and the adverse-results inventory, which were read as inputs.
- **Reviewer and date:** Adversarial Reviewer, clean context, 2026-12-08.
- **This file replaces** the earlier adversarial review (in git history).
- **Scope:** the rewritten argument in `docs/paper/paper.md`, read as rendered in `docs/paper/build/paper.md`:
  - the YAML abstract;
  - Sec. 1 "Our argument" (points 1-3);
  - Sec. 6.2 "The gate six months on";
  - Sec. 6.3 "Hedges narrow the gap but do not close it" and "The MBS-aware optimum costs income";
  - Sec. 8 "Answer to the research question" and the Table 5 whole-AFS-buffer row;
  - Sec. 10 Conclusion.

  The rest of the paper was read as context.

**Conventions**
- "l." is a line in `docs/paper/build/paper.md`.
- G1-G10 are the findings in `docs/review/gap_report.md`. T/S/R rows are in `docs/review/claim_evidence_matrix.md`. "Adverse #" is an item in `docs/review/adverse_results_2026-12-08.md`.
- Where I agree with the gap analyst I cite the finding and add only the reader-specific angle.
- I computed no financial numbers. Every figure is quoted from the repo file named beside it. Where I write "on its face", the point is a comparison of two quoted numbers, not new arithmetic.
- **Judgment** marks my own reasoning.
- Tags:
  - **FILL:** sources, citations or data; an executor can do it.
  - **ADAPT:** a design or numeric change backed by evidence; it proceeds under spec 10b once the Verifier confirms.
  - **RETHINK:** changes the objective, constraints or framing, or drops a goal; it goes to the user.

**Does the thesis hold? Short verdict (judgment).**
- **What holds:**
  - The *direction* of each of the three claims holds on the repo's own evidence: the LCR is blind to the mix; the AFS MBS carry more modelled rate risk than the AFS Treasury pool; a coupon reset is value-neutral before tax.
  - Nothing implies that USB runs the model. The anti-goal checks pass: the abstract l.6 and Sec. 1 l.29 say so explicitly.
- **What would not survive questioning:**
  - (a) The thesis's general form, "the mix is not where the risk is". It rests on one axis, one curve date and one placement.
  - (b) The repositioning verdict ("just outside 3 years"). It turns as much on an undisclosed choice of earn-back *basis* as on the level the board picks.
  - (c) The practical half of point 2. The pool that "matters" has no limit level, no remedy that works on it, and a supporting model that fails the paper's own model-review threshold.
- **Examiner's view:** the governance shell (owners, 252.34 hooks, SR 10-6) is credible. The limits inside it are calibrated to today's position rather than to a stated risk tolerance.

---

## Part A. The professor (rubric `context/gradingRubric.md`, brief `context/brief.txt`)

The professor reads three things literally:
- **The brief's objective:** "design and validate a framework that a selected bank can use to optimize its balance sheet while minimizing its exposure to liquidity and interest rate volatility".
- **The validation requirement:** "monitor the actual results of recommended risk management strategies for the next quarter. Compare the results with industry benchmarks or regulatory metrics".
- **The professor's own narrowing** (spec s1): maximize profit subject to Basel liquidity requirements, looking at demand and supply; and the yield-curve effect via EVE, NII and liquidity.

### P1. The thesis tells the grader that the assigned optimization is small, and two of the three things that "matter more" do not come from the model
- **Objection:**
  - The research question (spec s2; Sec. 1 l.19) asks how to allocate among reserves, bills and notes. The answer (Sec. 8 l.285; Sec. 10 l.326) is "keep the reported mix's duration and govern elsewhere".
  - Tracing the three "matters more" claims to their sources:
    - **Size** comes from USB's disclosed LCR lines (category2_shortfall.csv). That is descriptive arithmetic, not the LP.
    - **Repositioning** comes from bucket arithmetic on disclosed maturities (bucket_earnback.csv, gate_2q26.csv), again not the LP.
    - Only **the pool** uses an optimizer, and that is the Sec. 6.3 *extension*, which rests on the weakest inputs (A-16 to A-18).
  - The main LP's contribution to the recommendation is therefore a negative result. A professor grading "problem formulation" and "soundness of modeling" will ask why the model was built around the decision the paper calls unimportant.
- **Reader:** Professor.
- **Rubric line:** 1 (Clarity of objectives and problem formulation, 20%); it spills into line 2.
- **Damage:** High. It is the first thing a grader checks (question → answer), and today the question and the answer do not match without an explicit re-scope.
- **Where:** abstract l.6; Sec. 1 l.19 and l.23-27; Sec. 8 l.285; Sec. 10 l.326-330. Builds on G1, G7 and matrix T14. The angle added here is the *provenance* of each "matters more" claim (model vs disclosure arithmetic), which neither of those covers.
- **What would answer it:** one of the following.
  - (a) Re-scope the question in Sec. 1 openly: "where in the buffer do allocation and limit-setting change income and risk materially?" The LP then becomes the instrument that measures each lever, and the paper says which levers it measured by optimization and which by disclosure arithmetic.
  - (b) Promote the MBS-aware LP to the main model, so that the optimizer answers the question the thesis cares about.

  Either option changes the framing.
- **Tag:** RETHINK.

### P2. "The Treasury mix matters little" is a one-date result stated as general
- **Objection:**
  - The 0.19%-of-NII gap (income_gap_share.csv row 2) is computed on the 31 Dec 2025 curve, whose front end is flat: income rates of 3.46% (reserves), 3.48% (bills) and 3.47% (2-year) (Sec. 5.2 l.112). The size of the result is mainly a property of that curve.
  - The paper's own sensitivities show how fragile it is:
    - Flat IORB moves the first maturity that out-earns reserves from 1.05 to 4.15 years (l.173).
    - On the inverted 4Q22 curve the optimizer chose all bills from a 1% cap (l.275).
  - The 30 Jun 2026 curve is already loaded (gate_2q26.csv uses it), but the x0 gap was not recomputed at that date.
  - The abstract and the Conclusion state the finding without a date qualifier.
- **Reader:** Professor ("validity of results").
- **Rubric line:** 2 (Soundness of modeling methods and results, 30%).
- **Damage:** Medium-High. A one-snapshot result promoted to a thesis is the classic generalization overclaim. G1 covers the axis and placement dependence, not the time dependence.
- **Where:** abstract l.6; Sec. 1 l.23; Sec. 10 l.326.
- **What would answer it:**
  - A script recomputes the x0-to-frontier gap on the 30 Jun 2026 curve and balance sheet (post-freeze monitoring, not a re-optimization).
  - Every statement of the result is qualified as "at the end-2025 curve".
  - If the 2Q26 gap is of the same order, the claim gains a second date. If it is not, the claim must shrink.
- **Tag:** ADAPT.

### P3. The optimizer is a ratio ranking, and a grader may see the modeling as thin
- **Objection:**
  - With one binding scenario the LP holds at most two assets (l.163).
  - The frontier is a straight line with a constant shadow price of 0.0491 (l.161).
  - The corner is "partly a product of the menu" (l.163).
  - A skeptical grader will say the optimization reduces to sorting assets by income per unit of worst loss, which needs no LP.
  - The richer parts (coverage rows, switches, the MBS-aware LP with the Level 2 cap) are where the method earns its keep, and they sit in variants and an extension.
- **Reader:** Professor ("methodological rigor").
- **Rubric line:** 2.
- **Damage:** Medium. The paper is candid about it, which helps, but candour does not add rigor.
- **Where:** Sec. 5.5, Sec. 6.1 l.161-163.
- **What would answer it:**
  - One paragraph in Sec. 5 saying what the LP adds beyond ranking: the shadow price as the marginal income price of risk appetite, joint feasibility under coverage plus the cap, and the Level 2 cap in the MBS-aware version.
  - Move the MBS-aware LP up, as in P1(b).
- **Tag:** ADAPT (wording). The structural fix is P1.

### P4. The *strategy* is not validated; only the allocations are
- **Objection:**
  - The brief asks for monitoring of "recommended risk management strategies" against "industry benchmarks or regulatory metrics". The recommended strategy is now a set of limits and triggers (Table 5), not an allocation.
  - The paper replays allocations (Sec. 7) and re-runs the earn-back gate at 2Q26. It never asks whether the triggers would have fired, or fired usefully, in a stress.
  - The LCR trigger is set at 106.5%, "the lowest of the last 11 quarters" (l.291). It is calibrated on the same history it would be tested on, so it cannot have fired in-sample.
  - There is no industry benchmark for USB's LCR headroom or buffer composition (for example Category III peers' disclosed LCRs). The only peer comparison is for repositioning.
- **Reader:** Professor (brief, "Results Validation").
- **Rubric line:** 3 (Soundness and practical application of the strategy, 30%); also line 2.
- **Damage:** Medium-High. It is a literal brief requirement, and the change of recommendation (from an allocation to governance) left the validation behind.
- **Where:** Sec. 7; Sec. 8 "Next-quarter monitoring" l.311; Table 5 l.291-297.
- **What would answer it:**
  - FILL: USB's 2022-23 LCR disclosures and two or three Category III peers' LCR disclosures for the same quarters.
  - ADAPT: a script replays the Table 5 triggers (LCR, uninsured share, Treasury-pool loss, m*) over 4Q22-1Q23 and 1Q24-3Q26 and reports when each would have fired.
  - Section 8 then states the triggers' hit record and how USB's LCR headroom compares with peers'.
- **Tag:** FILL (data), then ADAPT (script and text).

### P5. The headline repositioning verdict depends on an undisclosed choice of earn-back basis, not only on the level
- **Objection:**
  - The abstract, Sec. 1 point 3, Sec. 8 and Sec. 10 say the one-to-five-year bucket sits "just outside" a 3-year gate (3.26y at end-2025, 3.10y at mid-2026), so "the level the board chooses decides the answer".
  - The repo also computes a cost-basis earn-back (cost x (market - book yield)). On that basis the same bucket passes 3 years at both dates: 2.92 at 31 Dec 2025 (bucket_earnback.csv; MANIFEST l.64) and 2.75 at 30 Jun 2026 (gate_2q26.csv, `earnback_cost_basis_years`).
  - The paper argues for the proceeds basis (l.191) but never reports that the verdict flips on the other basis.
  - The accepted decision rule (`docs/decision_rule_repositioning.md`, rule 1(b)) says "earn-back on a **book basis**". The repo uses "book pickup" for both definitions (MANIFEST l.61: "HEADLINE book pickup (proceeds basis)"), so which basis the user accepted is ambiguous.
  - Mercer's definition ("equity hit divided by the after-tax earnings uplift", l.191) does not settle it.
  - Combined with G2 (the earn-back tracks remaining maturity), the verdict depends on three things: basis, level and maturity.
- **Reader:** Professor (logical consistency). A practitioner on the panel would ask the same.
- **Rubric line:** 3.
- **Damage:** High. It is one of the three thesis points, the claim is printed in the abstract, and the opposite answer sits in the repo's own output columns.
- **Where:** abstract l.6; Sec. 1 l.27; Sec. 8 l.305-307, Table 5 l.299 ("proceeds basis"); Sec. 10 l.328. The cost-basis columns are already in bucket_earnback.csv and gate_2q26.csv.
- **What would answer it:**
  - Report both bases beside each other in Sec. 8 and say plainly that the 1-5y verdict flips between them.
  - Have the user confirm which basis "book basis" meant in the accepted rule.
  - If the user meant the cost basis, the paper's verdict reverses, and that is a RETHINK of the accepted rule's wording.
- **Tag:** ADAPT (disclose both bases; numbers exist). This escalates to RETHINK only if the user's accepted basis turns out to be the cost basis.

### P6. Internal inconsistencies a careful grader will catch
- **Objection:** Four places where the paper contradicts itself or leaves something open.
  - Sec. 8 l.285 calls 4.6 years the earn-back "for the whole line under our base placement". l.307 then says the whole line is at 5.01/5.13 and that 4.6 is "on our Treasury-only placement". The same phrase is used for two figures.
  - Table 5 l.300 sets tranches at "about one fifth of the AFS Treasury book". Sec. 8 l.305 then applies the gate to "selling the one-to-five-year bucket alone" (20.649bn cost, most of the 30.098bn line; bucket_earnback.csv) and quotes its CET1 effect (-9.9bp). A bucket-sized sale is not a one-fifth tranche, so the gate and the tranche rule do not describe the same trade.
  - The capital gate (CET1 at least 10%) is met at every step, with the worst case 10.48% pre-tax (pro_forma_cet1.csv). Yet thesis point 3 calls repositioning "a capital decision". On the paper's own numbers, the binding test at USB is an earnings-timing test (earn-back); the capital test is slack.
  - Sec. 6.2 l.199 still prints the "Authors' choice (D1)" block with both options. Sec. 9 l.318 has a sentence starting in lower case ("the 10-year bucket is the longest offered").
- **Reader:** Professor (coherence).
- **Rubric line:** 5 (Documentation quality, 10%) for the wording; 3 for the tranche and capital-gate points.
- **Damage:** Medium. Each is small, but together they read as an argument that was rewritten faster than it was reconciled.
- **Where:** l.285, l.300, l.305, l.199, l.318; Sec. 1 l.27.
- **What would answer it:**
  - Fix the "whole line" wording.
  - Express the bucket results as tranche schedules, or say that the gate is evaluated per bucket and the tranche cap then limits each trade within it.
  - Restate point 3 as "a capital-for-earnings trade, gated on earn-back with a capital floor that does not bind today".
  - Resolve D1 and fix the typo.
- **Tag:** ADAPT.

### P7. Rubric line 4 is a *presentation*, and nothing is planned for it
- **Objection:**
  - The rubric sheet is titled "Final Presentation Evaluation Form". Line 4 grades "Organization, delivery, time management". The spec puts slides out of scope "for now" (spec s3 non-goals) and treats presentation as "not a focus".
  - The paper is about 25 pages against a 12-15 page target (G10).
  - Visible placeholders remain: "TEAM: author names", the D1 block.
- **Reader:** Professor.
- **Rubric lines:** 4 (10%) and 5 (10%).
- **Damage:** Medium. It is 20% of the grade, and line 4 cannot be scored on a paper alone.
- **Where:** spec s1, s3; paper front matter l.3; whole length.
- **What would answer it:**
  - The user decides whether a slide deck and talk are in scope before 21 Dec 2026.
  - The paper is cut to about 15 pages along G10's plan.
- **Tag:** RETHINK. Bringing slides into scope reverses a spec non-goal.

### P8. The brief's named metric "duration gap" and the professor's "EVE, NII" are answered only for the pool
- **Objection:**
  - The brief names "liquidity coverage ratio, duration gap". The paper gives pool duration (l.167) and a buffer-only NII effect (l.279), and calls the whole-bank gap out of scope (spec non-goal; Sec. 9).
  - A grader may accept that, but only if Sec. 1 says up front that the duration-gap metric is answered at buffer level and why. Today the point is spread across Sec. 7 and Sec. 9.
- **Reader:** Professor.
- **Rubric lines:** 1 and 2.
- **Damage:** Low. The out-of-scope call is defensible and already stated.
- **Where:** Sec. 1; Sec. 7 l.279; Sec. 9 l.315.
- **What would answer it:** one sentence in Sec. 1 mapping each brief metric to where it is answered, and to what it is replaced with where it is not.
- **Tag:** ADAPT.

---

## Part B. The examiner (OCC / Federal Reserve, reading the paper as an internal ALM/treasury proposal)

The examiner asks:
- Is the limit framework tied to a board-approved risk tolerance (12 CFR 252.34(a))?
- Are limits "neither never nor routinely breached" (SR 10-1 p. 9; reg_checklist row 52)?
- Does each trigger have an action and a time to cure?
- Is the model fit for the use it is put to (SR 26-2, which the paper itself cites)?

### E1. The proposal sets no remedy for the pool it says matters, and its "cost" of a pool limit assumes the bank would sell rather than hedge
- **Objection:**
  - Table 5 has a single remedy for a mix-limit breach: "letting bills mature into reserves and pausing reinvestment into notes, not by forced sales" (l.309). That works for the Treasury pool. It does nothing quickly for the AFS MBS, whose maturity runs about 5.8-6.3 years (bank_profile D1, D5; G8), and which the paper says carry most of the risk.
  - The tool USB already uses, pay-fixed swaps on 25.062bn of AFS (Sec. 4 l.90), appears in the analysis as a hedge *band* but not in the proposal as a remedy.
  - Sec. 6.3 l.217-219 then sizes the cost of a whole-buffer cap (4.05% / 2.81% / 0.16% of NII; income_gap_share.csv) and says "a tight cap forces MBS sales". That cost comes from a sell-only decision menu: hedges are excluded from the decision set by the spec (s3 non-goal: comparisons of swaps). It is an upper bound on the cost of complying, not the cost.
  - An examiner will ask what ALCO does on day one if the whole-AFS trigger fires, and how long the cure takes.
- **Reader:** Examiner; a practitioner on the grading panel would ask the same.
- **Rubric line:** 3 (practical application); also 2, for the cost figure.
- **Damage:** High. Thesis point 2 is the paper's main practical claim, and its limit has neither a level (G4) nor a workable remedy.
- **Where:** Sec. 6.3 l.217-219; Sec. 8 l.309; Table 5 l.295. G4 covers the missing level and the market-basis yield. This objection adds the missing remedy and the sell-only menu.
- **What would answer it:**
  - Add a remedy hierarchy for the whole-AFS row: (1) a swap overlay (labelled "not modelled; USB already hedges 25.062bn of AFS"); (2) MBS run-off and reinvestment into shorter assets; (3) sales, subject to substitute collateral for pledged lots (adverse #24). State a time to cure for each.
  - Qualify l.217-219 as "if met by sales alone, an upper bound".
  - Modelling the swap overlay would be RETHINK (spec non-goal); naming it as a remedy is not.
- **Tag:** ADAPT.

### E2. The model behind thesis point 2 already breaches the paper's own model-review threshold
- **Objection:**
  - Sec. 8 l.311 adopts an SR 26-2-style rule: "a prediction error above 10% of the realized rate effect for bond-heavy allocations triggers a model review (our threshold)".
  - Sec. 6.3 l.245 reports that the MBS shock model predicted an oil-window MBS loss 1.35 times the realized one, and erred the other way in March 2023. On its face, that exceeds the paper's own 10% threshold.
  - The 2.4-4.0x ratio and the "never below 2.2x" floor rest on that model, with cross-bank durations (A-17) rather than USB's book.
  - An examiner would say that, under the bank's own policy, the model supporting the headline is due for review before it is used to set a limit.
- **Reader:** Examiner (model risk).
- **Rubric line:** 2.
- **Damage:** High. It turns an acknowledged limitation (G5, adverse #17) into an internal-consistency failure that is easy to spot.
- **Where:** abstract l.6; Sec. 1 l.26; Sec. 6.3 l.215 and l.245; Sec. 8 l.311; Sec. 10 l.328. Builds on G5.
- **What would answer it:**
  - Apply the paper's own threshold in the text: say the MBS shock model fails it in the oil window, and present the ratio as an indicative model range pending review, not a floor.
  - Optionally (G5), report the ratio with the MBS shock scaled by the realized/predicted factor, computed by script.
  - Alternatively, justify why the threshold applies only to the Treasury allocations. That needs a stated reason, such as an MBS-specific tolerance.
- **Tag:** ADAPT.

### E3. The Category II readiness trigger appears to be live today, and no action is attached
- **Objection:**
  - Table 5 l.293 sets the trigger "four-quarter average assets within \$25 billion of \$700 billion". Sec. 3 l.65 reports Q2 2026 average total assets of \$694.7 billion and spot assets of \$725.9 billion. On its face the quarterly average is already inside the \$25 billion band. The four-quarter average is not computed (G6), so the trigger's status is unknown, and plausibly breached.
  - An examiner would ask four things:
    - Is the trigger breached?
    - What has ALCO done?
    - Where does the \$10.0-12.5bn of HQLA come from within the 249.30(d)(1) lag?
    - What is the CET1 effect of losing the AOCI opt-out (bank AOCI loss \$6.789bn; l.92)?
  - The paper's size remedy is one clause: "adding HQLA (term funding, slower loan growth)" (l.309).
- **Reader:** Examiner.
- **Rubric line:** 3.
- **Damage:** High. Thesis point 1 says size matters most, yet the size tier's one forward-looking trigger has no status and no plan. G6 asks for the four-quarter average and the AOCI sizing; this objection adds that the trigger is probably already firing, so the proposal is incomplete on its own terms.
- **Where:** Table 5 l.293; Sec. 8 l.309-311; Sec. 3 l.65; Sec. 4 l.75.
- **What would answer it:**
  - FILL: four-quarter average total assets from the 10-Qs held (G6).
  - ADAPT: state the trigger's status at 2Q26 and 3Q26, and give a sized contingency path for the HQLA shortfall within the 249.30(d)(1) lag (sources of HQLA, with a labelled carry cost) plus the pro forma CET1 including AOCI (script, labelled).
- **Tag:** FILL, then ADAPT.

### E4. The triggers are calibrated to today's position, not to a stated risk tolerance
- **Objection:** Three triggers are anchored on the current position.
  - **LCR:** the trigger is 106.5%, the 4Q25 value and the 11-quarter minimum (l.291). It sits at the edge on day one (matrix S1).
  - **Stressed coverage and m\*:** the triggers are re-based as "fall of 1 point from 99.89%" and "fall of 0.01 from 0.9989" (l.296-297). The accepted rule says this was done "so none is breached on day one" (decision_rule_repositioning.md, rule 3).
  - **Whole AFS buffer:** the trigger is "rise of 1 point from 12.04% unhedged" (l.295). That is anchored on a figure the paper itself calls an overstatement, since hedges lower it to 7.31-9.21%.

  An examiner reads this as limits fitted to the current book. 252.34(a) asks for a board-approved tolerance, and the limits should "reflect the capital structure and risk profile" (Sec. 3 l.59). Under base assumptions, the bank's own stressed-coverage construct sits below 100% at the start. A trigger that only measures drift from below 100% institutionalises that near-miss, so the examiner will ask what tolerance the board would actually accept.
- **Reader:** Examiner.
- **Rubric line:** 3.
- **Damage:** Medium-High. The paper anticipates it (the near-miss is reported as assumption-driven, l.171), but Table 5's justification column does not tie any level to a tolerance.
- **Where:** Table 5 l.291-297; decision_rule_repositioning.md rule 3; team_decisions.md D2 (no whole-buffer option).
- **What would answer it:**
  - For each trigger, one line in the justification column that ties its level to a tolerance statement. For example: "a board tolerance of X; the trigger sits at the level that leaves Y of room for a Z move".
  - For SC and m\*, say explicitly that an absolute 100% line is not used because the base reading is assumption-driven (A-05, A-10), and set an absolute floor at the most adverse tested placement as a second line.
  - Replacing the change-based design with absolute levels altogether would change the accepted rule (RETHINK).
- **Tag:** ADAPT.

### E5. Two mix limits in one table measure different pools: the coverage row includes HTM, the loss rows exclude it
- **Objection:**
  - Stressed coverage includes the value change of all fixed Level 1 and 2A holdings, at an assumed 5-year duration (A-10; Sec. 5.4 l.136), so HTM MBS that count as HQLA are inside it.
  - The two Basel-loss rows (Treasury pool; whole AFS buffer) exclude HTM entirely.
  - Table 5 thus applies three different perimeters, while the thesis's principle is "a loss limit means little unless it names its pool".
  - An examiner who remembers SVB (HTM losses; Sec. 1 l.17) will ask which perimeter goes into the board report, and why the one carrying the largest Level 1/2A block (HTM MBS, \$67.079bn FV against \$76.170bn cost; l.85) has no loss metric at all.
- **Reader:** Examiner.
- **Rubric lines:** 3 and 2.
- **Damage:** Medium-High. G3 shows the "whole AFS buffer" is mis-named. This objection adds that the proposal's own rows are mutually inconsistent in perimeter, which is the failure the thesis warns against.
- **Where:** Table 5 l.294-297; Sec. 5.4 l.136; Sec. 6.3 l.213.
- **What would answer it:**
  - A perimeter column in Table 5 (Treasury pool / AFS portfolio / all HQLA including HTM) for every mix row.
  - The reported-only HTM MBS loss row proposed in G3.
- **Tag:** ADAPT.

### E6. Buffer sub-limits on a whole-bank scale, without a cascade from the bank's existing IRR limits
- **Objection:**
  - USB already manages rate risk within ALCO guidelines approved by the board, centred on NII sensitivity (l.61; l.88).
  - The proposal adds two portfolio-loss limits on a Tier 1 scale borrowed from the whole-bank outlier test (Table 5 "OCC 15% whole-bank scale"), but never says how they cascade from, or interact with, the existing NII limits.
  - The interaction matters here: USB's NII fell under a 200bp *decline* at end-2025 (-1.83%; l.88). A tighter buffer loss limit pushes duration down, which worsens that exposure. The paper's R3 NII-down limit exists in the model (Sec. 5.5) but is not in Table 5.
  - Supervisory guidance asks for limits on earnings and economic value. The FDIC's guidance, for example, says limits should consider "the effect on the value of the investment portfolio" (web, see Sources); it does not ask for free-standing pool limits.
  - Judgment: an AFS-portfolio loss limit against capital is a recognizable practice once framed as a sub-limit, an "AOCI/capital-at-risk" limit cascading from the board's whole-bank tolerance. The paper does not frame it that way. A search for a published "AOCI at risk" limit standard found none (2026-12-08), so the framing is the authors' choice.
- **Reader:** Examiner.
- **Rubric line:** 3.
- **Damage:** Medium. Matrix R3 and the gap report's supervisor questions raise the scale point. This objection adds the missing cascade and the conflict with the NII-down exposure.
- **Where:** Table 5 justification column l.294-295; Sec. 8 l.309.
- **What would answer it:**
  - One paragraph and a Table 5 row: the board's whole-bank tolerance (USB's, undisclosed) → ALCO NII limit (USB's existing) → the authors' AFS capital-at-risk sub-limit, with the R3 NII-down check reported beside it.
  - Drop "OCC 15% whole-bank scale" as a *justification*; keep it as context.
- **Tag:** ADAPT.

### E7. Funding demand is monitored but not linked to buffer size
- **Objection:**
  - The uninsured share (52.20% → 53.09%; l.73) is the paper's own SVB lesson, but the only action is a +2-point trigger (l.292).
  - An examiner under the 2023 contingency-funding addendum would ask what share of uninsured deposits the buffer covers at each m\* reading. In other words: translate m\* into an uninsured-run coverage statement.
  - The paper has no behavioral link between rate shocks and outflows (Sec. 9). That limitation is stated, so this is a gap in usefulness, not in honesty.
- **Reader:** Examiner.
- **Rubric line:** 3.
- **Damage:** Medium. The demand side is half of the professor's narrowing ("looking at demand and supply").
- **Where:** Sec. 4 l.73; Table 5 l.292, l.297; Sec. 9 l.317.
- **What would answer it:** a script translating m\* into an implied uninsured-deposit runoff coverage, with a labelled assumption that the extra outflow comes from uninsured deposits, reported beside the trigger.
- **Tag:** ADAPT.

### E8. The capital half of the repositioning gate cannot bind
- **Objection:**
  - Pro forma CET1 after selling the whole line is 10.48% pre-tax, against a 10% floor (pro_forma_cet1.csv). The gate passes for every trade the paper considers.
  - A supervisor would ask for the gate on an AOCI-inclusive CET1 as well. After 2023 many boards look at that view, and it becomes the regulatory view under Category II or the 2026 proposal (l.63, l.65, l.311).
  - Without it the gate is decorative: "a capital-and-earn-back gate" is in effect an earn-back gate (see P6).
- **Reader:** Examiner.
- **Rubric line:** 3.
- **Damage:** Medium.
- **Where:** Table 5 l.298; Sec. 8 l.305.
- **What would answer it:** a script computes the pro forma CET1 including AOCI (holding-company AOCI if sourced, otherwise the bank figure, labelled; G6 asks for the same figure). The gate is stated on both views.
- **Tag:** ADAPT (with the FILL in G6 for the holding-company AOCI).

### E9. Entity perimeter of the limits is mixed
- **Objection:**
  - The limits are scaled on consolidated Tier 1 (\$58.917bn). The AOCI opt-out, the uninsured share and the agency amount are bank-level (USBNA).
  - The OCC supervises the bank and the Federal Reserve the holding company. Which entity's ALCO and board approve which row?
- **Reader:** Examiner.
- **Rubric line:** 3.
- **Damage:** Low. The data mixing is stated (Sec. 9 l.320); only the governance consequence is missing.
- **Where:** Table 5; Sec. 8 "Owner and process".
- **What would answer it:** an entity column in Table 5.
- **Tag:** ADAPT.

### E10. Currency of the IRRBB framing
- **Objection:**
  - On 9 November 2026 the Basel Committee opened a consultation on additional Pillar 2 guidance for IRRBB, which includes model risk management and governance (comments due 9 February 2027; web, see Sources). Nothing in `memories/reg_checklist.md` records it.
  - The paper's Basel-as-benchmark section (Sec. 3) and its SR 26-2 model-governance line (Sec. 8) are exactly what that consultation addresses.
  - The LCR discount-window item still cites "press reports" although the primary speeches are held locally (G9).
- **Reader:** Examiner (an up-to-date supervisor).
- **Rubric line:** 2 (and 5 for citations).
- **Damage:** Low.
- **Where:** Sec. 3 l.61; Sec. 8 l.311; Sec. 9 l.322.
- **What would answer it:** the regulatory agent reads the BIS consultation, adds a reg_checklist row, and the paper adds one sentence.
- **Tag:** FILL.

---

## Part C. Logic chain: question → objective → constraints → data → results → recommendation

| Link | Follows? | Driven by data or by an assumption? |
|---|---|---|
| Question (allocate reserves, bills and notes) → objective (12-month accrual) | Yes, defended for an opt-out bank (l.114) | Assumption, labelled. Total return is reported beside it |
| Objective → constraints (LCR, Basel loss cap, SC) | Yes. The LCR cannot bind on the mix (l.130), which the paper turns into a finding | The cap scale (0-15% of Tier 1) is borrowed and labelled |
| Constraints → data (movable pool 63.244, x0 placement) | Partly | x0's placement (A-01, A-05) drives the 0.19% (about 0 if all 10y; adverse #19), the 3.03% denominator and m\* below or above 1 |
| Data → result "the mix matters little" | Only at x0's risk, on 31 Dec 2025, base placement | Driven by the curve shape (P2) and the placement (G1) |
| Result → "three things matter more" | **Break.** Size and repositioning are not outputs of the model (P1); the pool comes from the extension with A-16 to A-18 | Size: data. Repositioning: data plus the earn-back basis and level (P5, G2). Pool: assumptions (A-17 durations), and the model fails its own review threshold (E2) |
| "Matter more" → "keep the reported mix's duration" | **Break.** No decision criterion (G7); positive term-premium estimates point the other way | Absence of evidence used as a reason |
| Recommendation → Table 5 limits | Partly | Levels calibrated to the current position (E4). The pool that matters has no level and no remedy (G4, E1). The perimeters are inconsistent (E5) |
| Table 5 → validation and monitoring | **Break.** Triggers are not backtested and not benchmarked (P4); the whole-AFS metric is not recomputed at 2Q26 (G8); the Category II trigger's status is not stated (E3) | n/a |

## Part D. Overclaims

| Claim (where) | Why it overclaims | Fix |
|---|---|---|
| "The Treasury mix turns out to matter little" (abstract l.6); "the mix is not where the risk is" (l.326) | One axis (G1), one date (P2), one placement | "At end-2025, at the reported mix's own risk, re-mixing Treasuries adds little accrual" |
| "never below 2.2 times" (l.26, l.328) | A floor stated for a model that fails its own accuracy threshold (E2); the all-10y placement gives 1.83x (adverse #26, under Verifier re-check) | "about 2-4 times under assumed MBS durations; a model range" |
| "That is why the choice of pool ... is the decision that matters" (l.217) | The cost of a chosen cap level on a sell-only menu (G4, E1) | Attribute the cost to the cap level and the remedy set |
| "just outside a three-year earn-back gate" (abstract; l.27; l.328) | Inside on the cost basis the repo also computes (P5) | Report both bases |
| "Repositioning ... does not add economic value" (Sec. 8 l.285) | Sec. 6.2 qualifies it "before tax and costs"; Sec. 1 and Sec. 8 drop the qualifier. Realizing a loss changes tax timing | Carry the qualifier into Sec. 1 and Sec. 8 |
| "replay the frozen 31 December 2025 allocations through 2026 and March 2023" (abstract) | The actual-balance-sheet 2023 test uses 4Q22 frontiers (G10) | Fix the sentence |
| "which is what a bet looks like" (l.326) | Any risky position looks like that; it is not evidence about the premium | Drop the phrase or soften it |
| USB runs the model / allocations are USB policy | **Not overclaimed.** The disclaimers at l.6, l.29 and l.330 hold, and "consistent with, but not evidence for" (l.279, l.307) is the right register | Keep |

---

## Part E. Combined ranking (most damaging first)

| Rank | ID | One line | Reader | Rubric line | Damage | Tag |
|---|---|---|---|---|---|---|
| 1 | P1 | The thesis says the assigned optimization is small; two of three "matters more" claims come from disclosure arithmetic, not the model; the question must be openly re-scoped or the MBS-aware LP made the main model | Professor | 1 | High | RETHINK |
| 2 | E1 | The pool that "matters" has no remedy that works on it, and its 4.05%-of-NII cost assumes sales on a sell-only menu while USB already hedges 25.062bn of AFS | Examiner | 3 | High | ADAPT |
| 3 | P5 | The repositioning verdict ("just outside 3 years") flips on the cost basis the repo already computes (2.92y / 2.75y); "book basis" in the accepted rule is ambiguous | Professor | 3 | High | ADAPT (RETHINK if the user meant the cost basis) |
| 4 | E2 | The MBS shock model behind the 2.4-4.0x ratio missed by 1.35x, which on its face breaches the paper's own 10% model-review threshold | Examiner | 2 | High | ADAPT |
| 5 | E3 | The Category II readiness trigger is probably already live (Q2 average 694.7bn), with no stated status, no sized HQLA plan and no AOCI-inclusive capital effect | Examiner | 3 | High | FILL, then ADAPT |
| 6 | P2 | "The mix matters little" is a one-curve-date result (flat front end) presented as general; not re-run on the 30 Jun 2026 curve already in the repo | Professor | 2 | Medium-High | ADAPT |
| 7 | E4 | Triggers are fitted to today's book (LCR at its 11-quarter minimum; SC and m\* re-based from below 100%; AFS trigger on an overstated figure), not tied to a tolerance | Examiner | 3 | Medium-High | ADAPT |
| 8 | P4 | The recommended strategy (triggers) is neither backtested through 2022-23 nor benchmarked against peers, as the brief asks | Professor | 3 | Medium-High | FILL, then ADAPT |
| 9 | E5 | Table 5's mix rows use three different perimeters (SC includes HTM; the loss rows do not) | Examiner | 3 | Medium-High | ADAPT |
| 10 | E6 | Buffer sub-limits on a whole-bank scale, with no cascade from USB's NII limits and no check against its falling-rate NII exposure | Examiner | 3 | Medium | ADAPT |
| 11 | P6 | Internal inconsistencies: "whole line" 4.6 vs 5.01; bucket-sized sales vs one-fifth tranches; a "capital decision" whose capital gate cannot bind; D1 block and a typo left in | Professor | 5 / 3 | Medium | ADAPT |
| 12 | E8 | The capital gate never binds (10.48% worst against a 10% floor); there is no AOCI-inclusive view | Examiner | 3 | Medium | ADAPT |
| 13 | P7 | Rubric line 4 grades a presentation, and slides are out of scope; the paper is about 25 pages against 12-15 | Professor | 4 / 5 | Medium | RETHINK |
| 14 | E7 | Uninsured-deposit share is monitored but not translated into buffer coverage | Examiner | 3 | Medium | ADAPT |
| 15 | P3 | The LP reduces to a ratio ranking; the paper should say what the LP adds | Professor | 2 | Medium | ADAPT |
| 16 | P8 | The brief's "duration gap" is answered only at pool level; say so up front | Professor | 1 / 2 | Low | ADAPT |
| 17 | E9 | Entity perimeter (holding company vs bank) of each limit is unstated | Examiner | 3 | Low | ADAPT |
| 18 | E10 | The BCBS IRRBB Pillar 2 consultation (Nov 2026) is not recorded; "press reports" are cited instead of the speeches held locally | Examiner | 2 / 5 | Low | FILL |

The gap findings G1-G10 stand alongside this list. G1 (one-axis claim), G2 (earn-back roughly equals remaining maturity), G3 (pool mis-named) and G4 (no whole-buffer level) are of the same rank as items 1-5 here. The objections above add to them and do not replace them.

---

## Part F. Score bands by rubric line (judgment, not a grade)

| Rubric line (weight) | Current band (judgment) | Why | What moves it up one band |
|---|---|---|---|
| 1. Clarity of objectives and problem formulation (20%) | 3 to 4 | The question is precise and well framed in regulation (Sec. 1, 3), but the thesis answers a broader question than the one posed (P1, G1, T14) | P1: re-scope the question openly in Sec. 1 and restate the central claim in its defensible form (G1) |
| 2. Soundness of modeling methods and results (30%) | 3 to 4 | Strong discipline: freeze by hash, labelled assumptions, reproducibility, the forward vs static curve bound. The headline results are one-date (P2), placement-sensitive (G1), and the MBS ratio fails the paper's own accuracy threshold (E2, G5) | P2 (second date) and E2 (apply own threshold; range, not floor), plus G3's perimeter fix |
| 3. Soundness and practical application of the strategy (30%) | 3 | The governance shell is credible (owners, 252.34, SR 10-6, monitoring). The decisive limit has no level or remedy (G4, E1), the repositioning verdict is basis-sensitive (P5, G2), triggers are fitted to the current book (E4), the Category II trigger has no plan (E3), and the strategy is not validated (P4) | E1 + P5 + E3 together. Then a level for the whole-AFS row (G4) and a trigger backtest (P4) would move it again |
| 4. Presentation quality (10%) | 2 to 3, if graded on the paper; not scorable without a talk | Slides are out of scope; the paper is too long (P7) | A user decision on a deck and talk (P7); cut to about 15 pages (G10) |
| 5. Documentation quality (10%) | 3 to 4 | Clear, sourced, well-labelled writing, but placeholders, the open D1 block, the "whole line" inconsistency, the abstract replay sentence and the length (P6, G10) | Fix P6 and G10's items; resolve D1; add author names |

---

## Sources (web; retrieved 2026-12-08, used only to ground objections)
- [FDIC Supervisory Insights, Winter 2014, interest rate risk article](https://www.fdic.gov/regulations/examinations/supervisory/insights/siwin14/siwinter2014-article01.html). Used for E6: limits should consider net income and EVE, "taking into consideration the effect on the value of the investment portfolio". Search snippet only; not read in full.
- [BIS, Interest rate risk in the banking book: additional Pillar 2 guidance (consultative document)](https://www.bis.org/publications/interest-rate-risk-banking-book-additional-pillar-2-guidance.pdf) and [BIS publication page](https://www.bis.org/publications/interest-rate-risk-banking-book---additional-pillar-2-guidance). Used for E10: published 9 Nov 2026, comments by 9 Feb 2027, includes model risk management and governance. Search summary only; not read in full.
- The search for a published "AOCI at risk" limit standard found none (E6). Results seen included the [OCC Comptroller's Handbook, Interest Rate Risk](https://www.occ.treas.gov/publications-and-resources/publications/comptrollers-handbook/files/interest-rate-risk/pub-ch-interest-rate-risk.pdf) (held locally) and [Risk.net AOCI topic page](https://www.risk.net/topics/accumulated-other-comprehensive-income-aoci?page=1) (headlines only).
