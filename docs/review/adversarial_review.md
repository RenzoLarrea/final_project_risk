# Adversarial review: paper draft 1 (docs/paper/paper.md, baseline c65a221; written 2026-12-07)

The Adversarial Reviewer wrote this review in a clean context. It replaces the pre-draft review (baseline 2dc13e2). It attacks the **argument**. Citations are the Verifier's job.

**Inputs read:**
- `docs/paper/paper.md` (all sections)
- `context/gradingRubric.md` and `context/brief.txt`
- the spec `docs/specs/2026-12-06-liquidity-buffer-paper-design.md` (s3 anti-goals, s10b)
- `docs/team_decisions.md`, `docs/s4_analysis.md` and `workspace/outputs/MANIFEST.md`
- the gap analyst's `docs/review/gap_report.md` (cited as GA-1 to GA-11) and `docs/review/claim_evidence_matrix.md` (rows P, R, B, M, X, V, S, L, Q)
- output CSVs I spot-read to ground objections: `replay_results.csv`, `replay_switches.csv`, `joint_grid.csv`
- `inputs/regulations/ecfr_12cfr252_subpartD_2026-12-01.txt` (lines cited)

**Conventions:**
- Every number below is quoted from a named repo file. I computed none of them. Where two numbers are set side by side, I compare their order only.
- "Judgment" marks my own reading.
- Where I agree with the gap analyst, I cite the GA number and add only what this reader's view adds.
- Web use: one search on 2026-12-07 to ground the model-risk guidance (listed at the end).

**What the draft does well (judgment).** These points are not attacked below:
- every assumption is labelled;
- there is no claim that USB runs the model;
- the freeze is enforced by hash;
- limitations are stated honestly;
- the proposal has an owner, limits and a monitoring list.

The first-draft review's top objection, "no proposal at all", is answered. The objections below are what remain.

---

## Logic-chain audit (question → objective → constraints → data → results → recommendation)

| link | does it follow? | where it breaks |
|---|---|---|
| Brief → question | Partly | The brief asks for a framework to "optimize its balance sheet while minimizing its exposure to liquidity and interest rate volatility", with funding liquidity in its title (brief l.1-9). The question covers the asset mix of half the buffer. The narrowing comes from the professor (spec s1), but Sec. 1 never says so (GA-5). |
| Question → objective | Yes, formally | The objective maximises 12-month accrual. Sec. 5.2 never defends accrual as "profit" (GA-1). |
| Objective → constraints | Partly | The regulatory LCR has zero coefficients (Sec. 5.4). This is stated, and it is a good finding. The only liquidity constraint that discriminates (SC) is our own construct. It rests on A-10, and Sec. 6.2 leaves its threshold undecided (D1). |
| Constraints → data | Weak at binding points | Several inputs rest on assumptions: P is provisional (Sec. 4), the placement of x0 is assumed (A-01/A-05), A-10 is unsourced, and hedges are ignored (GA-2). |
| Data → results | Results driven by assumptions | The frontier holds only reserves and 10y because of one ratio on one curve. The 10y is the longest bucket offered (PR-6). |
| Results → recommendation | **Breaks** | The question asks how to maximise income. The answer is "keep what you have; add duration up to a 5% limit if wanted". That answer rests on quantities outside the V0 objective: realized loss, MTM and payback. The cap level, which is the actual decision, is not derived (PR-1). The replay evidence quoted in support omits the recommended point's own result (PR-3). The headline replay comparison also depends on the window start (PR-2). |

---

## Section 1: The professor (rubric lines and brief, read literally)

### PR-1. The answer does not match the question; the one real decision (the cap) is not derived
- **Objection:**
  - Sec. 1 asks how to allocate to **maximise income** under three constraints, and promises "the whole frontier, not a single answer".
  - Sec. 8 answers with a status-quo policy plus an optional duration add-on capped at 5% of Tier 1. The only rationale for the 5% is "the reinvest-only frontier is feasible from 3.5%; the mix uses about 3%" (Table 4).
  - So the model's optimum (V0: sell everything, go to reserves plus 10y) is overruled by arguments the V0 objective does not contain. The paper never states the choice it actually makes: a point on the V1 frontier, picked by a rule nobody wrote down.
  - A grader reading "Clear statement of goals, well-defined problem" (rubric l.9) sees a question about maximising income and an answer about whether to sell bonds.
  - This builds on GA-1 and GA-4. The professor-specific point is that the **question itself** should be restated to fit the answer, for example: "Is USB's buffer mix efficient, and what limits should govern changes to it?"
- **Reader:** Professor
- **Rubric line:** 1 (Objectives and problem formulation)
- **Damage:** High. It is the first thing a grader checks, and a 20% line hinges on it.
- **Where:** paper Sec. 1 para 2; Sec. 8 "Recommendation" and Table 4 row 1; Sec. 10.
- **What would answer it:**
  - Restate the question in Sec. 1 as an efficiency-and-limits question, with income maximisation as the tool.
  - Make the reinvest-only frontier (V1) the main decision set in Sec. 6, with V0 as the benchmark that shows what selling would buy.
  - Write down the rule that picks the cap: an anchor to a risk tolerance (see EX-2), or to the point where SC or m* starts to bind.
- **Tag:** RETHINK (it changes the stated question and the main decision set; goes to the user).

### PR-2. The oil-window result depends on a window start chosen after the event; the full window reverses a comparison the paper relies on
- **Objection:**
  - Allocations are frozen at 31 Dec 2025, but Sec. 7 evaluates them from **27 Feb 2026**, the eve of the shock. The spec says the 31 Dec snapshot was chosen as "the last public disclosure before the 28 Feb 2026 shock" (spec s5). The freeze is clean, but the window was picked knowing when the shock came.
  - The full window from the freeze date to 30 Jun has already been computed. It is not reported (s4_analysis "Not done": "Drift windows and full windows are in replay_results.csv but not tabulated").
  - In `replay_results.csv`, net return (total_return_usd_bn):

    | allocation | oil window 27 Feb-30 Jun | full window 31 Dec-30 Jun |
    |---|---|---|
    | 5% cap optimum (line 33 / 34) | 0.0854 | 0.8312 |
    | reported mix (benchmark rows) | 0.1979 | 0.7758 |
    | all reserves | 0.7779 | 1.1447 |

    In the full window the 5% optimum ranks **above** the reported mix. In the oil window it ranks below. Sec. 7 and Sec. 8 item 3 rely on the oil-window order.
  - The brief's "for the next quarter" (l.24-25) would naturally mean 31 Dec-31 Mar. That window is tabulated nowhere either (GA-6).
- **Reader:** Professor (and examiner: outcomes analysis)
- **Rubric line:** 2 (Modelling soundness and validity of results)
- **Damage:** High. A grader who opens the CSV sees that the result hangs on a date choice. The brief makes backtesting a named requirement.
- **Where:** paper Sec. 7 "2026 oil window" and Table 3; Sec. 8 item 3; `docs/s4_analysis.md` "Not done".
- **What would answer it:**
  - Tabulate all three windows (drift, oil, full) from the existing CSVs via `s4_tables.py`, plus a calendar-quarter window if one can be added to the script.
  - Say plainly that the start date is a choice and that rankings depend on it.
  - Reword Sec. 8 item 3 to the claim that holds in both windows: all reserves and all bills beat every bond-holding allocation in both.
- **Tag:** ADAPT (outputs exist; reporting and wording).

### PR-3. The recommended policy point's own out-of-period result is not reported, and it is the worst of the set
- **Objection:**
  - Sec. 8 recommends reinvest-only (V1/V4) with a 5% loss limit. The V1 frozen allocation at a 5% cap returned **-0.0796** net in the oil window (`replay_switches.csv` line 198, total_return_usd_bn) and **0.6497** over the full window (line 199).
  - By comparison: the reported mix scored 0.1979 (oil) and 0.7758 (full), and the base 5% optimum 0.0854 (oil).
  - Sec. 7 says only that "the reported mix beats every variant at caps of 5-10%". The reader is never told that the recommended limit level, if used, produced a negative net return in the one rising-rate test.
  - Recommendation item 3 ("keeping the bonds paid off when rates fell") supports "don't sell". It does not support "add duration up to 5%" (matrix S1 says so too; this objection adds the number).
- **Reader:** Professor
- **Rubric line:** 3 (Soundness and practical application of the strategy)
- **Damage:** High. Selective reporting of the recommended point is the kind of finding that drops a line by a full band.
- **Where:** paper Sec. 7 "Variants in the replays"; Sec. 8 Recommendation and Table 4 row 1; Sec. 10 "within a buffer loss limit of 5% of Tier 1".
- **What would answer it:**
  - Report V1 at 3.5%, 5% and 10% in both windows beside x0.
  - Then either lower the recommended limit to the level the evidence supports (for example, the 3.5% feasibility point, which means "no new duration") or argue explicitly why a 5% limit is still right despite the replay.
- **Tag:** ADAPT (reporting). If the limit level or the "add duration" clause changes, it is ADAPT under 10b once the Verifier confirms the numbers. Dropping the add-duration option altogether would be a recommendation change and goes to the user.

### PR-4. The brief's "out-of-sample" requirement is never addressed in words
- **Objection:**
  - The brief lists "Out-of-sample and out-of-period backtesting" (l.23). The phrases "out-of-sample" and "in-sample" do not occur anywhere in `paper.md` (grep, 2026-12-07).
  - A literal grader ticks one of two boxes.
  - The March 2023 test is a backward-in-time hypothetical: the 2025 pool on the 2022 curve, plus the 4Q22 balance sheet. On that test the optimiser picks all bills, so it "tests the benchmarks ... more than the optimizer's mix" (Sec. 7).
  - This builds on GA-6 and matrix Q2. The professor-specific point is that the paper must **name** what out-of-sample means for a non-estimated LP, and show it.
- **Reader:** Professor
- **Rubric line:** 2 (Modelling)
- **Damage:** Medium. It is a literal brief item, but cheap to answer.
- **Where:** paper Sec. 7 opening paragraph.
- **What would answer it:**
  - Add one paragraph defining the terms. In-sample means the snapshot Basel shocks used to choose the allocation. Out-of-sample means realized curve moves the choice never saw. Out-of-period means the 2023 episode.
  - Map each replay to one of the three.
  - The rolling quarter-end backtest (GA-6) is the stronger fix.
- **Tag:** FILL (wording); the rolling backtest is ADAPT.

### PR-5. Unresolved team decisions and placeholders show in the rendered paper
- **Objection:** The following render visibly in the paper (HTML comments do not, but these are body text):
  - `author: "TEAM: author names"`;
  - the "Authors' choice (D1)" block quote, which offers *Option (a)* and *Option (b)*;
  - Table 4 "95% or reported only";
  - "(the reinvest-only policy, V1/V4)" as a placeholder.

  A grader reads this as an unfinished document. D1 is "deferred by the user to near the end" (`docs/team_decisions.md`), so it is a scheduled decision, not an oversight. It still blocks the final draft.
- **Reader:** Professor
- **Rubric line:** 5 (Documentation)
- **Damage:** Medium. A 10% line, but entirely in the team's control.
- **Where:** paper front matter; Sec. 6.2 D1 block; Sec. 8 Table 4 row 2.
- **What would answer it:** The team settles D1 and the variant, and the Lead removes the alternatives.
- **Tag:** RETHINK (team/user decision D1); removing the text afterwards is FILL.

### PR-6. The optimisation reduces to one ratio on one curve, and the corner sits at the longest maturity offered
- **Objection:**
  - Sec. 6.1 openly says the LP holds two assets because one scenario binds. A grader of "methodological rigor" will ask whether "10-year notes" is an economic result or the edge of the menu.
  - The bucket menu stops at 10y. The single-bucket sensitivity in `joint_grid.csv` runs M_T from 2 to 7 only.
  - Income per unit of worst loss rises with maturity on the 31 Dec 2025 curve (Sec. 6.1: 0.049 for 10y, 0.031 for 5y). Judgment: a 20y or 30y bucket could take the corner, and the paper does not show that it would not.
  - The 2022 curve picks all bills (Sec. 7), so "reserves plus 10-year" is specific to the curve.
  - The conclusion (Sec. 10) states it without that qualifier beyond "at 31 December 2025".
- **Reader:** Professor
- **Rubric line:** 2 (Modelling)
- **Damage:** Medium.
- **Where:** paper Sec. 6.1 "Why reserves and 10-year notes only?"; Sec. 10 sentence 3; `joint_grid.csv`.
- **What would answer it:** Either of:
  - one sentence explaining why the menu stops at 10y (USB discloses nil above 10y in the AFS Treasury line, bank_profile l.67, Unverified; GA-8 asks the Verifier to check it);
  - a 20/30y bucket sensitivity (script).

  Add "on this curve and this menu" to the Sec. 10 claim.
- **Tag:** FILL (justification) or ADAPT (sensitivity run).

### PR-7. The economic stakes of the decision are small next to the risks the paper finds but sets aside
- **Objection:**
  - The decision the model optimises is worth little in the paper's own figures:
    - x0's gap to the frontier is \$0.031 billion (Sec. 6.1);
    - the whole frontier runs from \$2.188 to \$2.623 billion between 0% and 15% caps (Sec. 6.1).
  - The risks that could actually hurt USB sit outside the model:
    - Category II (HQLA \$118.656 billion below unadjusted outflows \$131.123 billion, Sec. 3);
    - AFS hedges (GA-2);
    - AOCI recognition (Sec. 3).
  - A grader marking "appropriate framing of the risk management issue" (rubric l.9) may conclude that the paper optimised the small problem.
  - This builds on GA-5. The added point is materiality: the paper never says why a \$0.03 billion question deserves the headline over a funding-size question.
- **Reader:** Professor
- **Rubric line:** 1 (Formulation)
- **Damage:** Medium.
- **Where:** paper Sec. 1 para 3; Sec. 8 "Contingencies".
- **What would answer it:**
  - One framing paragraph in Sec. 1 saying the mix decision is small in income but large in tail value loss (cite the 15%-cap oil-window MTM of -2.1853, Table 3). That is the SVB lesson.
  - Promote the Category II size result to a second finding (GA-5).
- **Tag:** RETHINK (framing; goes to the user, as GA-5).

### PR-8. Generalising from one episode per rate direction, and other overclaims
- **Objection:** Each sentence below claims more than its evidence. Each needs rewording, not new work.
  - Sec. 7: "Keeping the existing bonds costs little when rates rise and pays when they fall." There is one episode per direction, and the falling-rate one is curve-only on the 2025 pool. "Costs little" holds against the frontier optima, not against the short benchmarks: Table 3 shows the reported mix at 0.1979 and all reserves at 0.7779.
  - Sec. 7: "The loss predictor is accurate for bonds." It was tested only on moves smaller than the Basel shocks (matrix V3).
  - Sec. 7: "USB's deposits, loans and hedges offset what the buffer alone would show." This is stated as fact. It is an inference from a mismatch with USB's reported NII sensitivity and should be labelled as one (anti-goal: inference as fact).
  - Sec. 6.1: "liquidity rather than the capital-based loss cap is the binding risk limit." Both are our constructs. Say "our coverage constraint binds before our loss cap".
  - Sec. 6.2: "Selling is not worth it at moderate caps." It rests on a market-basis payback (GA-3).
  - Sec. 8: "We recommend that USB treat its current buffer mix as near-efficient." The verdict depends on the placement (GA-8). Say "as placed in our buckets" here too, not only in item 1.
- **Reader:** Professor (and examiner)
- **Rubric line:** 5 (Documentation); the generalisation point also hits line 2.
- **Damage:** Low to Medium.
- **Where:** as listed.
- **What would answer it:** Reword. Give the Verifier this list.
- **Tag:** FILL.

### PR-9. The rubric grades a presentation; slides are still unplanned
- **Objection:** The rubric is a "Final Presentation Evaluation Form", and line 4 grades "delivery, time management" (rubric l.7, l.17-18). The gate log records "R6 slides = team, Lead may draft a rough deck from final figures" (global_plan l.33). There is no deck yet. This is unchanged from the pre-draft review (old P-10).
- **Reader:** Professor
- **Rubric line:** 4 (Presentation)
- **Damage:** Medium. It is 10%, and it defaults low if a talk is graded.
- **Where:** spec s3 non-goals; global_plan gate log S4.
- **What would answer it:** The team confirms whether a talk is graded. If one is, build a 10-12 slide deck from Figure 1, Tables 2-4 and the window comparison in PR-2.
- **Tag:** RETHINK (it changes a stated non-goal; team/user).

---

## Section 2: The OCC / Federal Reserve examiner (the paper read as an internal ALM proposal)

Frame (judgment). The examiner asks four questions:
1. Does each limit map to a requirement or to a board-approved tolerance?
2. Can each limit be acted on with the levers the proposal names?
3. Is the model fit for this use? The current interagency model-risk guidance is SR 26-2 / OCC Bulletin 2026-13 (17 Apr 2026), which supersedes SR 11-7 (search result, primary letter not read in full).
4. Does the evidence describe the bank's actual position?

### EX-1. The LCR limit and trigger have no lever in the proposal
- **Objection:**
  - The paper proves that the LCR does not depend on the mix (Sec. 5.4: "the LCR does not depend on x").
  - Table 4 still sets an LCR limit (100%) and trigger (105%) inside a buffer-mix limit table.
  - The only remediation the proposal names, "let bills mature into reserves, or stop reinvesting into notes" (Sec. 8), cannot move the LCR.
  - An examiner asks: "Your LCR trigger fires. What does Treasury do?" The paper has no answer, because the levers that move the LCR (buffer size, funding mix, outflow categories) are outside the model.
  - This is a logical-consistency failure that GA-4 does not cover.
- **Reader:** Examiner
- **Rubric line:** 3 (Strategy: "logical consistency, feasibility")
- **Damage:** High. It is a one-line demonstration that the limit framework is not actionable as written.
- **Where:** paper Table 4 row 4; Sec. 8 "Owner and process"; Sec. 5.4.
- **What would answer it:**
  - Split Table 4 into two tiers. **Mix limits** (value loss, SC, m*, realized loss) are owned by the buffer decision. **Size and regime indicators** (LCR headroom, Category II proximity) are escalated to the funding plan and contingency funding plan.
  - Name the size levers: add HQLA, term out wholesale funding, reduce outflow-heavy balances. Say they are not modelled.
  - This also absorbs the Category II contingency (GA-5).
- **Tag:** ADAPT.

### EX-2. Limits are set without a board-approved risk tolerance
- **Objection:**
  - Reg YY requires the board to "approve the acceptable level of liquidity risk ... (liquidity risk tolerance) at least annually" (12 CFR 252.34(a)(1)(i); local file `ecfr_12cfr252_subpartD_2026-12-01.txt` l.113-115).
  - It also requires the bank to "establish limits on liquidity risk that are consistent with the company's established liquidity risk tolerance" (252.34(g)(1), l.210).
  - SR 10-1 likewise places IRR limits under board-approved policy (reg_checklist row 52).
  - The paper makes ALCO the owner and never links the 5% / 4% levels to any tolerance. That is why the levels look arbitrary (GA-4).
  - The examiner adds that the governance chain itself is incomplete: there is no board level, no reporting frequency to the board (252.34(b)(2), l.129: quarterly), and no contingency-funding-plan link (GA-11).
- **Reader:** Examiner
- **Rubric line:** 3 (Strategy)
- **Damage:** Medium. It is easy to fix, but an examiner would raise it first.
- **Where:** paper Sec. 8 "Owner and process"; Table 4.
- **What would answer it:**
  - Add one governance sentence: the board sets liquidity and IRR tolerance; ALCO sets the mix limits inside it; quarterly reporting goes to the risk committee.
  - Express the 5% loss limit as a share of a stated tolerance, for example a pool share of the 15%-of-Tier 1 whole-bank reference (GA-4), with the share labelled as our choice.
  - Cite 252.34(a) and (g) from the local file.
- **Tag:** FILL (citations) + ADAPT (anchoring the level).

### EX-3. The stress design treats rate shocks and outflows as independent; Reg YY requires a combined scenario
- **Objection:**
  - SC combines a Basel price shock with **unchanged** regulatory outflows at m = 1. Outflows are scaled by m only as a separate sensitivity, uniform across scenarios (Sec. 5.4).
  - Reg YY requires a "scenario reflecting combined market and idiosyncratic stresses" (252.35(a)(3)(iii)(C); local file l.276).
  - The literature the paper cites says outflows and rate rises move together: deposit-franchise runs (Drechsler et al. 2023) and uninsured runs (Jiang et al. 2023), both in Sec. 2. SVB is the case in Sec. 1.
  - The worst case for a bond-heavy buffer is parallel-up **with** elevated outflows. The model can show that through m*, but it never names it as the joint scenario.
- **Reader:** Examiner
- **Rubric line:** 2 (Modelling: "appropriateness of modeling assumptions")
- **Damage:** Medium to High. It goes to the SVB lesson the paper opens with.
- **Where:** paper Sec. 5.4 SC definition; Sec. 9 "No deposit behavior or runs".
- **What would answer it:**
  - Re-label m* under parallel-up as the combined-scenario break-even ("how much extra run the buffer survives after the worst rate shock"), and report it for x0 and V1.
  - Optionally, a script-computed outflow uplift applied only to unsecured wholesale and uninsured retail lines from `usb_lcr_quarterly.csv` (GA-5's funding profile).
  - Cite 252.35(a)(3)(iii).
- **Tag:** ADAPT (relabel and report); a deposit-run model would be RETHINK (non-goal).

### EX-4. The "reported mix" replayed in Sec. 7 is not USB's bonds
- **Objection:** Sec. 7 replays every allocation as "notes bought at par on 31 December with coupon equal to that day's yield". The x0 benchmark therefore differs from USB's actual AFS Treasuries in three ways:
  - (i) it earns 3.73% (5y par) rather than the book yield of 2.61% (Sec. 4), so its accrual in Table 3 is overstated on the NII basis the paper uses to defend accrual (GA-1);
  - (ii) it carries no fair-value hedge, while hedged AFS is 25,062 USD m against an AFS Treasury line of 24,038 (GA-2);
  - (iii) it sits entirely in the 5y bucket (GA-8).

  If the hedged AFS is largely these Treasuries (undisclosed), the existing bonds have little net rate exposure. Both the rising-rate loss and the falling-rate gain in Sec. 7 would then belong to a hypothetical book. Recommendation item 3 rests on that evidence. GA-2 covers the risk figure and the sale. This objection extends it to the **validation**.
- **Reader:** Examiner
- **Rubric line:** 2 (Modelling: "validity of results")
- **Damage:** Medium to High.
- **Where:** paper Sec. 7 opening paragraph and Table 3 "Reported mix" row; Sec. 8 item 3.
- **What would answer it:**
  - Label the x0 replay as "a par-bond proxy for USB's AFS Treasuries".
  - Add a hedged-share band (0% and 100% hedged) to the x0 replay rows, by script.
  - State the book-yield difference in one sentence.
- **Tag:** ADAPT (+ FILL for the hedge asset class, as GA-2).

### EX-5. The m* trigger fires exactly where the formula stops being valid
- **Objection:**
  - Table 4 sets the m* early warning at "below 1.0".
  - Sec. 6.2 says "Values below 1 lie outside the inflow-cap assumption of the coverage formula (A-08) and are flagged in the data".
  - The trigger is therefore defined on the region where the paper itself calls the metric unreliable.
  - GA-4 shows that the trigger fires on day one (m* 0.989 at the 5% cap). The examiner adds that, once fired, the number cannot be trusted to measure how far into breach the bank is.
- **Reader:** Examiner
- **Rubric line:** 3 (Strategy)
- **Damage:** Medium.
- **Where:** paper Table 4 row 3; Sec. 6.2 "Break-even multiplier".
- **What would answer it:**
  - Replace the trigger with SC under the worst scenario at m = 1, which has no such validity edge.
  - Or set the m* trigger above 1 (a stated margin, our choice) so it fires while the formula still holds.
  - Either way, reconcile with GA-4's day-one breach.
- **Tag:** ADAPT.

### EX-6. The model has no performance thresholds or ongoing-monitoring criteria of its own
- **Objection:**
  - Model-risk guidance asks for ongoing monitoring and outcomes analysis with stated criteria (SR 26-2, which supersedes SR 11-7).
  - Sec. 8 item (v) promises "realized against predicted MTM", but gives no tolerance: what predictor error, or what gap between the reported LCR and the model, triggers recalibration?
  - Validation was done by the model builders. There is no independent challenge (judgment: the repo's Verifier and review agents are a partial analogue, but the paper does not mention them).
  - There is no limit-utilisation check: realized MTM against each frozen cap (GA-6).
- **Reader:** Examiner
- **Rubric line:** 3 (Strategy: "effectiveness")
- **Damage:** Low to Medium.
- **Where:** paper Sec. 8 "Next-quarter monitoring"; Sec. 7 "Accuracy of the loss predictor"; Appendix A.
- **What would answer it:**
  - Add a model-monitoring row to Table 4, for example "predicted vs realized rate effect, error above X% of realized for bond allocations → review" (X is our choice).
  - Add one sentence in Appendix A describing the independent verification step.
  - Cite SR 26-2 (FILL: read the primary letter first).
- **Tag:** FILL + ADAPT.

### EX-7. The size regime is the examiner's first question, not a contingency (reinforces GA-5)
- **Objection:**
  - USB's total assets passed \$700 billion at 30 Jun 2026 (Sec. 3).
  - The paper's own figures show HQLA below unadjusted outflows at 4Q25.
  - An examiner's first question is "what is the shortfall at alpha = 1, and what is the transition timeline?" The paper's answer is a sentence ("The first response is a larger buffer"), with no size or date.
  - I agree with GA-5. The examiner adds that EX-1's two-tier table is where this belongs: as a size indicator with a named owner, not a footnote.
- **Reader:** Examiner
- **Rubric line:** 3 (Strategy)
- **Damage:** Medium.
- **Where:** paper Sec. 3 "Category risk"; Sec. 8 "Contingencies".
- **What would answer it:**
  - Script-compute the shortfall at alpha = 1 (GA-5).
  - Cite the 249.30 transition text.
  - Place the size indicator in Table 4 tier 2.
- **Tag:** FILL + ADAPT (framing as a second result is RETHINK per GA-5).

### EX-8. Points where I agree with the gap analyst and the examiner adds nothing new
I do not repeat these:
- GA-1: tr_fwd is flat, so the frontier is a term-premium bet. The examiner wording would be "show the earnings-at-risk and value-at-risk of the term-premium bet".
- GA-3: market-basis payback.
- GA-7: monetisation without sale.
- GA-9: entity mixing and the "reportedly" Category II claim.
- GA-10: duration gap.

---

## Combined ranking (judgment: expected grade damage × likelihood a reader raises it)

| rank | id | objection (short) | reader | rubric line | damage | tag |
|---|---|---|---|---|---|---|
| 1 | PR-1 | The question (maximise income) does not match the answer (keep the bonds, optional 5% add-on); the cap choice is not derived | Prof | 1 | High | RETHINK |
| 2 | PR-3 | The recommended V1 5% point returned -0.0796 net in the oil window, worst of the set, and is not reported | Prof | 3 | High | ADAPT |
| 3 | PR-2 | Oil window starts 27 Feb, chosen ex post; the full 31 Dec-30 Jun window reverses 5% optimum vs reported mix (0.8312 vs 0.7758) | Prof / Exam | 2 | High | ADAPT |
| 4 | GA-1 (+PR-1) | Accrual "income" gain is a term-premium bet (tr_fwd flat); not stated | Both | 2 | High | ADAPT |
| 5 | EX-1 | LCR limit and trigger in a mix table with no mix lever; remediation cannot move the LCR | Exam | 3 | High | ADAPT |
| 6 | GA-2 + EX-4 | Hedges ignored; the replayed x0 is a par, unhedged, 5y proxy at market coupon, not USB's bonds | Exam | 2 | Med-High | ADAPT + FILL |
| 7 | EX-3 | Rate shock and outflows independent; Reg YY requires a combined scenario; SVB lesson | Exam | 2 | Med-High | ADAPT |
| 8 | GA-4 + EX-5 | Triggers breached on day one; the m* trigger sits in the formula's invalid region | Both | 3 | Medium | ADAPT |
| 9 | GA-5 + PR-7 + EX-7 | Funding side absent; materiality of a \$0.031bn decision vs the Category II size gap | Both | 1 | Medium | RETHINK |
| 10 | EX-2 | No board-approved tolerance; limits not anchored (252.34(a), (g)) | Exam | 3 | Medium | FILL + ADAPT |
| 11 | PR-9 | Rubric grades a presentation; no deck | Prof | 4 | Medium | RETHINK |
| 12 | PR-5 | D1, variant and author placeholders render in the paper | Prof | 5 | Medium | RETHINK (then FILL) |
| 13 | PR-4 | "Out-of-sample" never named or mapped | Prof | 2 | Medium | FILL |
| 14 | PR-6 | Corner at the longest bucket on one curve; no >10y check | Prof | 2 | Medium | FILL / ADAPT |
| 15 | GA-3 | Payback ignores the book-yield pickup | Both | 3 | Medium | ADAPT + FILL |
| 16 | EX-6 | No model performance thresholds; SR 26-2 | Exam | 3 | Low-Med | FILL + ADAPT |
| 17 | PR-8 | Overclaim wording list (one episode per direction, inference stated as fact) | Both | 5 | Low-Med | FILL |

---

## Score bands per rubric line (judgment, not a grade)

| line (weight) | current band (judgment) | why | what moves it up one band |
|---|---|---|---|
| 1. Objectives and formulation (20%) | 3 | The question is precise and well motivated (SVB; the LCR's indifference to mix is a real finding). But the answer does not match the question (PR-1), the funding side is missing (GA-5), and materiality is not argued (PR-7). | Restate the question as efficiency plus limits, with V1 as the decision set. Add the funding profile and the Category II size result as the second half of the answer. |
| 2. Modelling soundness and results (30%) | 3 | Mechanics, provenance, the hash freeze, labelled assumptions and sensitivity grids are above course standard. But the headline replay depends on the window (PR-2), the objective is undefended (GA-1), the x0 replay is a proxy (EX-4), the stress design is not joint (EX-3), and "out-of-sample" is unaddressed (PR-4). | Tabulate all windows. Add tr_fwd beside accrual. Label the x0 proxy and add a hedge band. Define in-sample, out-of-sample and out-of-period. Relabel m* under parallel-up as the combined-scenario break-even. |
| 3. Strategy soundness and practicality (30%) | 3 | A real proposal exists, with an owner, limits, monitoring and contingencies. But the recommended point's own test result is missing and negative (PR-3), the LCR trigger has no lever (EX-1), triggers fire on day one (GA-4, EX-5), and there is no board tolerance (EX-2). | Report V1 in the replays and set the limit level the evidence supports. Use a two-tier limit table (mix vs size). Fix the triggers. Add one governance sentence citing 252.34(a) and (g). |
| 4. Presentation (10%) | 2-3 if a talk is graded (no deck); 4 if only the paper's structure is judged | The paper is well organised, with clear section flow and tables. There is no deck. | The team confirms the format. If a talk is graded, a short deck from Figure 1 and Tables 2-4. |
| 5. Documentation (10%) | 3 (4 once placeholders are resolved) | Appendix A, the MANIFEST, `make all`, formula provenance and per-number source comments are strong. But team placeholders render (PR-5), and there are overclaims (PR-8) and a "reportedly" claim (GA-9). | Resolve D1, the variant and authors. Apply the PR-8 rewording. Drop or verify "reportedly". |

## Web sources (retrieved 2026-12-07; used only to ground objections)
- SR 26-2, interagency model risk management guidance (issued 17 Apr 2026; supersedes SR 11-7 and SR 21-8; OCC Bulletin 2026-13), per search result summary. Primary letter not read in full: https://www.federalreserve.gov/supervisionreg/srletters/sr2602.htm
- Secondary commentary confirming the supersession (exists, not read): https://www.sia-partners.com/en/insights/publications/sr-11-7-vs-sr-26-2-model-risk-management-modernization
