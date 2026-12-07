# Adversarial review (baseline commit 2dc13e2 plus docs/review/; written 2026-12-07)

This review was done by the Adversarial Reviewer in a clean context. It attacks the argument, not the citations; the Verifier checks those.

**Status and inputs.** S5 has not started, so there is no paper draft. The inputs are:
- the approved spec (`docs/specs/2026-12-06-liquidity-buffer-paper-design.md`);
- `memories/model_spec.md`, `docs/methodology.md`, `docs/s4_analysis.md` and `docs/s4_tables.md`;
- `workspace/outputs/MANIFEST.md`, plus these outputs: `frontier_base.csv`, `sensitivity_summary.csv`, `reported_mix.csv` and `asset_risk.csv`;
- `memories/reg_checklist.md`, `memories/bank_profile.md`, `memories/global_plan.md` and `docs/decisions.md`;
- the gap analyst's `docs/review/claim_evidence_matrix.md` (rows A1-C8) and `docs/review/gap_report.md` (findings GR-1 to GR-11).

**Rubric.** It was read from `context/gradingRubric.md`, a verbatim text copy of the .xlsx. The five lines are:
1. Objectives and problem formulation (20%)
2. Modelling soundness and results (30%)
3. Soundness and practical application of the risk-management strategy (30%)
4. Presentation quality (10%)
5. Documentation quality (10%)

The brief is `context/brief.txt`.

**Conventions.**
- Every number below is quoted from a named repo file. None was computed here.
- "Judgment" marks my own reading.
- Web items were retrieved on 2026-12-07 and are used only to show that a rule or guidance exists. They are listed at the end.
- Where I agree with the gap analyst, I cite the GR number and add only what this reader's view adds.

## Logic chain audit (question → objective → constraints → data → results → recommendation)

| link | does the next step follow? | where it breaks |
|---|---|---|
| Brief → question | Partly | The brief asks for a framework to "optimize its balance sheet while minimizing its exposure to liquidity and interest rate volatility" (brief l.7-9), with funding liquidity in the title. The question narrows this to the asset mix of a buffer. The professor's narrowing (spec s1) supports that, but the paper has not yet stated or defended it. The professor's own phrase "looking at demand and supply" (spec s1) has no demand side in the model (outflows are fixed; see P-4). |
| Question → objective | Partly | The question says "allocate a fixed liquidity buffer" (spec s2), but the decision covers the movable pool of 63.244 out of HQLA of 118.656 USD bn (model_spec s1). The objective is "12-month interest income", but it is computed on market yields, not book or NII yields, so it is neither accounting NII nor economic total return (GR-3). |
| Objective → constraints | No for liquidity; one-sided for rate risk | **Liquidity:** the regulatory LCR row has all-zero coefficients (model_spec s4a), so the "Basel liquidity requirement" in the question does not constrain the decision. Liquidity enters only through the project's own stressed-coverage row. **Rate risk:** only value loss is capped, while the earnings side is unconstrained (GR-1). |
| Constraints → data | Weak at the binding points | Stressed coverage depends on the unsourced A-10 duration (GR-5). The pool mixes holding-company averages with bank-level point-in-time balances (A-06, F33). Encumbrance is unchecked (GR-8). |
| Data → results | Results are driven by assumptions | The frontier holds only reserves and the 10y bucket (frontier_base.csv). This follows from the ranking of income per unit of worst loss in asset_risk.csv (10y 0.04914, 5y 0.03150, bills 0.02885, 2y 0.00267). That ranking rests on g_T = par yield with no roll-down or forward MTM (A-01, model_spec s2) and on the reserve path (A-03). Judgment: the shape of the result is set by the income definition more than by the data. |
| Results → recommendation | **Missing** | No decision rule, chosen point, limits or monitoring plan exists (GR-4). |

---

## Section 1: The professor (rubric plus brief, read literally)

### P-1. The paper does not answer its own question and has no risk-management strategy
- **Objection:** The question is "How should U.S. Bancorp allocate...". The planned answer is a frontier, "not a single point" (model_spec s0 item 10). Rubric line 3 asks for "logical consistency, feasibility, effectiveness, and real-world applicability of the proposed risk management approach". The brief lists a "risk management proposal" as one of three deliverables (l.20). A frontier with no rule for choosing a point is a menu, not a proposal. The professor would also note that the optimum underperforms the simplest benchmark in the only non-degenerate test (Table 1), so even an implicit "pick a mid-cap point" is undermined.
- **Reader:** Professor
- **Rubric line:** 3 (Strategy)
- **Damage:** High. A 30% line currently has no content to grade.
- **Where:** model_spec s0 item 10 and s6; s4_analysis "Findings" (descriptive only); spec s2.
- **What would answer it:** A recommendation section with:
  - a stated risk appetite anchored to USB data (for example, the 106.5-109.4% LCR range in F11, and USB's "relatively neutral" ±50bp NII stance in bank_profile l.34);
  - the chosen allocation, or a no-trade conclusion, with its sensitivity band;
  - who decides (ALCO or Treasury), the limits, the triggers and the monitoring.

  An honest conclusion such as "USB's reported mix is within 0.03136 USD bn of the no-coverage frontier (reported_mix.csv), so the case for reallocating is weak once realised losses are counted" is a legitimate answer if it is stated and defended. This agrees with GR-4. The professor-specific point is that the paper's conclusion must be stated in the paper's own question form ("USB should...").
- **Tag:** RETHINK

### P-2. "Out-of-sample and out-of-period backtesting" is redefined rather than done
- **Objection:**
  - Nothing in the model is estimated, so "out-of-sample" has no fitted sample to hold out. The repo calls the snapshot Basel shocks "in-sample" and the replays "held-out" (model_spec s9). A grader reading the brief literally may not accept that relabelling.
  - The out-of-period test (March 2023) is degenerate: the optimum is all bills from a 1% cap upward (s4_analysis), so it never tests the optimiser.
  - The 2026 window was selected after the event. The snapshot was chosen as the "last public disclosure before the 28 Feb 2026 shock" (spec s5). The allocation freeze is clean, but the choice of episode is ex post. Judgment: a grader could call this event-picking.
  - The window is not "the next quarter" in the brief's sense (l.24-25). It runs 27 Feb-30 Jun. The calendar 1Q26 and full 31 Dec-30 Jun windows exist in replay_results.csv but are "not tabulated" (s4_analysis "Not done").
- **Reader:** Professor
- **Rubric line:** 2 (Modelling)
- **Damage:** High. The brief names this as the validation requirement.
- **Where:** s4_analysis "Limits"; s4_tables Tables 1-4; model_spec s9.
- **What would answer it:**
  1. A rolling curve-only backtest: freeze at each quarter-end and evaluate over the next quarter (GR-7).
  2. Tabulate the calendar-quarter window (31 Dec-31 Mar) as "the next quarter".
  3. State plainly in the paper what "out-of-sample" means for a non-estimated optimisation model: the decision rule is fixed ex ante, and the outcomes come from unseen periods.
- **Tag:** ADAPT

### P-3. The "next quarter" comparison ignores what USB actually did, although the data are in the repo
- **Objection:** The brief offers "monitor the actual results ... for the next quarter" (l.24-25). The repo holds USB's 2Q26 position. Over the same window, the AFS Treasury-and-agencies line has almost unchanged cost (30,098 to 30,120) but its yield rose from 2.61% to 3.11% (bank_profile l.129, Observed). USB's down-200 NII sensitivity also moved from (1.83)% to +0.79% (bank_profile l.127, Observed). Inference, not fact: USB appears to have repositioned or reinvested its AFS Treasuries at higher yields, and its NII-down exposure reversed. The paper compares its frozen mixes with naive benchmarks but not with USB's revealed next-quarter move, which is the most natural "actual result" comparison available.
- **Reader:** Professor (and examiner)
- **Rubric line:** 3 (Strategy)
- **Damage:** Medium. It is a cheap, data-backed answer to a literal brief line.
- **Where:** bank_profile Part C; s4_analysis; usb_comparison.csv.
- **What would answer it:** A short "revealed next-quarter behaviour" paragraph: what USB's AFS line and NII sensitivity did, set against what the frontier would have implied. Each item should be tagged Observed or Inferred per spec s7. Any number derived from these rows must come from a script.
- **Tag:** FILL

### P-4. "Funding liquidity" and "demand and supply" are not modelled; the liquidity half is an own construct
- **Objection:**
  - The brief is titled "Funding Liquidity and Interest Rate Risk Management". The professor's narrowing asked for liquidity "looking at demand and supply" (spec s1).
  - Demand (outflows) is fixed at the disclosed figures. Deposit behaviour is a non-goal (spec s3).
  - The Basel LCR does not depend on the mix (model_spec s4a), so the only liquidity channel that moves the decision is the stressed-coverage row. That row is "our construct; ... not a regulatory test" (model_spec s4b).
  - A grader may conclude that the liquidity side of the project reduces to "the LCR is satisfied either way".
- **Reader:** Professor
- **Rubric line:** 1 (Formulation)
- **Damage:** High. It goes to "appropriate framing of the risk management issue".
- **Where:** spec s1-s3; model_spec s4a, s4b, s10.
- **What would answer it:**
  - (a) Present the invariance as a finding, not a footnote: the LCR fixes buffer size, not mix. Feldberg (F30) and Drehmann-Fu (lit_matrix) support this.
  - (b) Add a small demand-side analysis from data already in hand: a break-even outflow multiplier m at which coverage hits 100% for each frozen mix, and the outflow categories from the disclosure lines in usb_lcr_quarterly.csv (script-computed).
  - (c) Present the Category II infeasibility as a demand/supply finding: at α = 1 the buffer is too small before any mix choice (sensitivity_summary.csv row A-08).

  Item (b) is ADAPT; widening scope to deposit behaviour would be RETHINK.
- **Tag:** RETHINK (the framing decision on how much demand side to include); its parts (a) and (c) are FILL and (b) is ADAPT.

### P-5. The objective and the validation contradict each other
- **Objection:** In the oil window the 5% and 15% cap optima earn the most accrued income (0.8138, 0.8856) but have the lowest total return (0.0854, -1.2997). All-reserves returns 0.7779 and all-bills 0.7972 (s4_tables Table 1). A grader reads this as "the model optimises the wrong thing". The repo's answer is that the objective is accrual (NII view) and MTM goes to AOCI. That is defensible, but USB has elected the AOCI opt-out (F22), so MTM does not reach regulatory capital until sold. Meanwhile the model's own allocation requires selling (see E-3). This agrees with GR-3. The professor-specific point is that "validity of results" (line 2) is judged on whether the result survives its own test, and here it does not.
- **Reader:** Professor
- **Rubric line:** 2 (Modelling)
- **Damage:** High
- **Where:** model_spec s2 (g_T = y(M_T)); s4_tables Table 1; s4_analysis "Findings" bullet 1.
- **What would answer it:**
  - Report an expected total-return metric under the base forward curve next to accrual income for every frozen allocation (GR-3).
  - In the paper, explain why accrual is the right objective for a bank that holds to maturity, and show what the frontier looks like on a total-return basis.
  - If the two frontiers disagree, the recommendation must choose between them explicitly.
- **Tag:** ADAPT

### P-6. The optimisation is near-trivial: a straight-line frontier set by one ratio, with six shocks collapsing to one
- **Objection:**
  - Every non-zero cap row binds only on parallel_up (frontier_base.csv "binding" column), and the shadow price is constant at 0.04914 from 0.5% to 15%. The frontier is therefore a straight line, and the answer is "reserves plus 10y" for every cap.
  - The mean-variance check (spec s4) was the first item cut.
  - A professor grading "methodological rigor" may ask what the LP adds beyond sorting four ratios in asset_risk.csv.
  - Judgment: transparency is a virtue here, but it has to be presented as such, and a second binding dimension (NII-down, P-7/E-2) would turn the LP into a real trade-off.
- **Reader:** Professor
- **Rubric line:** 2 (Modelling)
- **Damage:** Medium
- **Where:** frontier_base.csv; asset_risk.csv; model_spec s6 (which predicted the corner).
- **What would answer it:**
  - Show the closed form (model_spec s6 already derives it) and state that the LP is used for its auditability and its duals.
  - Report which scenarios ever bind across all sensitivity variants.
  - Add the NII-down row or axis, so the optimiser has a non-trivial job (GR-1).
- **Tag:** ADAPT

### P-7. One side of interest-rate risk is invisible, so the "safe" end of the frontier is the most earnings-exposed
- **Objection:** I agree with GR-1. The professor's view adds a literal brief reading: the brief says "minimizing its exposure to liquidity and interest rate volatility" (l.8-9). The model measures volatility of value only. Reserves have dPV = 0 but carry the largest NII-down loss on the frontier:
  - dnii_m200 = -1.26488 at cap 0;
  - dnii_m200 = -0.0585 at cap 15;

  (frontier_base.csv, USD bn). Seen from the earnings side, the frontier runs the wrong way.
- **Reader:** Professor
- **Rubric line:** 2 (Modelling)
- **Damage:** High
- **Where:** model_spec s2 ("reported alongside, not in the objective") and s5.
- **What would answer it:** GR-1's fix: either a ΔNII-down constraint, or a two-axis frontier (worst ΔPV against worst ΔNII) for every frozen mix.
- **Tag:** RETHINK (the constraint); the reporting-only version is ADAPT.

### P-8. The brief names "duration gap"; the repo reports none
- **Objection:** The brief gives "liquidity coverage ratio, duration gap" as the example risk metrics (l.24). The repo reports the LCR but no duration or duration-gap figure for any allocation. A whole-bank duration gap would break the anti-goal on whole-bank EVE, which is a valid reason, but the paper must say so. Meanwhile pool durations are already computed (asset_risk.csv "duration" column).
- **Reader:** Professor
- **Rubric line:** 2 (Modelling)
- **Damage:** Medium. It is a literal miss of a named metric.
- **Where:** asset_risk.csv; s4_tables (no duration row).
- **What would answer it:**
  - Report pool modified duration for every frozen allocation, script-computed and labelled "portfolio duration, not a duration gap".
  - Add one paragraph explaining why a bank duration gap cannot be built from public data (no liability cash flows; GR-6 on deposits).
- **Tag:** ADAPT

### P-9. The research question promises the buffer; the model allocates half of it
- **Objection:** The question in spec s2 says "allocate a fixed liquidity buffer across reserves, T-bills and longer-term Treasuries". The model allocates a 63.244 pool within 118.656 of HQLA, with MBS, agencies, HTM and Level 2A fixed (model_spec s1). Stated this way, the question overstates the decision.
- **Reader:** Professor
- **Rubric line:** 1 (Formulation)
- **Damage:** Medium. It is easy to fix but visible in the first paragraph.
- **Where:** spec s2; global_plan l.6.
- **What would answer it:** Restate the question as "the movable part of the buffer (about half)", give the reason (the HTM and agency rules), and put the pool definition in the introduction. The scope against the whole balance sheet (row A1) also needs one sentence citing the professor's request to narrow.
- **Tag:** FILL

### P-10. The rubric grades a presentation; slides are out of scope
- **Objection:** The rubric is titled "Final Presentation Evaluation Form", and line 4 grades "delivery, time management" (gradingRubric.md l.7, l.17-18). The spec puts slides out of scope (spec s2, s3 non-goals) and treats line 4 as "not a focus" (spec s1). Judgment: if the course grades a talk, a paper-only deliverable loses line 4 almost entirely. If the paper is graded with this form, "presentation" will be read as the paper's visual and structural quality.
- **Reader:** Professor
- **Rubric line:** 4 (Presentation)
- **Damage:** Medium. It is 10%, but could fall to the lowest band by default.
- **Where:** spec s2 and s3; `context/USB_ALM_Liquidity.pptx` (the earlier 25-slide deck).
- **What would answer it:** The user confirms with the professor or team whether a talk is graded. If one is, plan a short deck generated from the paper's figures.
- **Tag:** RETHINK (it changes a stated non-goal, so it goes to the user).

### P-11. Documentation will inherit stale and contradictory notes
- **Objection:** I agree with GR-10. Concrete examples:
  - methodology.md f7 says the replay code was "not found";
  - methodology.md (e) calls Ihrig and Feinstein abstract-only;
  - reg_checklist Contradiction 3 is still "unresolved";
  - bank_profile l.13-15 still lists the LCR as a GAP;
  - s4_analysis "Not done" contradicts the handoff.

  The professor-specific point is that line 5 grades "coherence", and a grader who meets two different accounts of the LCR regime will mark it down.
- **Reader:** Professor
- **Rubric line:** 5 (Documentation)
- **Damage:** Low to Medium
- **Where:** as listed.
- **What would answer it:** The consolidation pass before S5 (GR-10).
- **Tag:** FILL

---

## Section 2: The OCC / Federal Reserve examiner (the work read as an internal ALM proposal)

Frame. An examiner would apply three tests:
- **Is the proposal lawful under the U.S. rules that bind USB?**
- **Is the model fit for its use?** The current interagency model-risk guidance is SR 26-2 / OCC Bulletin 2026-13 (April 2026), which replaced SR 11-7. Its pillars are conceptual soundness, outcomes analysis and benchmarking. This exists per search and was not read in full.
- **Can a governed limit structure be built from it?**

### E-1. The regulatory basis is not the one that binds USB's buffer
- **Objection:** I agree with GR-2. The examiner adds specifics from 12 CFR 252.35 (eCFR, fetched 2026-12-07):
  - USB's internal liquidity buffer must be "sufficient to meet the projected net stressed cash-flow need" over the 30-day horizon of its own stress test (252.35(b)(1)).
  - It "must consist of highly liquid assets that are unencumbered" (252.35(b)(3)).
  - The stress test runs overnight, 30-day, 90-day and one-year horizons (252.35(a)(4)), with assumptions approved by the CRO (252.35(a)(7)(ii)).

  The proposal instead:
  - sizes the "buffer" as LCR HQLA;
  - uses Basel SRP31 shocks, which the U.S. has not adopted as a rule;
  - uses one 30-day horizon.

  An examiner's first question is "which U.S. requirement does this limit implement?", and the current answer is "none".
- **Reader:** Examiner
- **Rubric line:** 3 (Strategy)
- **Damage:** High. A proposal that cannot be mapped to the governing rule is not actionable.
- **Where:** reg_checklist (no 252.35 row; rows 35-36 stale); spec s5; model_spec s4.
- **What would answer it:**
  - A "U.S. rule vs Basel benchmark" table. Note that the brief asks for Basel (l.6-7), so keep Basel as the analytical frame and say that U.S. rules bind.
  - Add 252.35 and SR 10-1 / SR 12-2 rows to reg_checklist from local files (GR-2).
- **Tag:** FILL. The framing choice (Basel as benchmark, U.S. as binding) is RETHINK-lite and goes to the user per GR-2.

### E-2. The buffer is optimised in isolation, although it exists to hedge the rest of the balance sheet
- **Objection:** This builds on GR-1 and GR-6. Examiners expect limits on both NII and EVE (reg_checklist row 40, FDIC OIG; SR 10-1). Beyond the missing NII limit, the examiner sees a structural problem: the buffer's duration is a hedge choice against deposits and loans. USB's own NII sensitivity moved from (1.83)% to +0.79% at down-200 in two quarters (bank_profile l.127). In USD bn, the model's ±0.8519 NII effect for the pool alone is far larger than and opposite in sign to USB's reported figures (Table 5). This shows that the rest of the balance sheet dominates. A pool-only optimum can raise whole-bank risk while lowering pool risk.
- **Reader:** Examiner
- **Rubric line:** 2 (Modelling)
- **Damage:** High
- **Where:** model_spec s3 (incremental ΔEVE only), s10; usb_comparison.csv.
- **What would answer it:**
  - At minimum, report the sign of each frozen mix's incremental ΔNII and ΔEVE next to USB's disclosed whole-bank sensitivity, and say whether the move adds to or offsets it. The model already reports incr_deve_worst; USB's NII table is in the repo.
  - A full fix would need whole-bank cash flows (anti-goal), so the limit must be stated.
- **Tag:** ADAPT (reporting); making the constraint whole-bank-aware is RETHINK.

### E-3. Every frontier point liquidates USB's entire AFS Treasury book at a realised loss that the objective ignores
- **Objection:** In frontier_base.csv, every row (cap 0 through 15, with or without coverage) has sold_usd_bn = 24.038 and realized_loss_ub_usd_bn = 0.953. Even the zero-risk point sells everything, because the optimum never holds the 5y bucket where x0 sits. USB has elected the AOCI opt-out (F22), so sales crystallise losses into regulatory capital. Against that, the income gain from moving x0 onto the frontier is 0.03136 USD bn in the base placement (reported_mix.csv). Transaction costs are zero in the base (A-11). An examiner and an ALCO would reject a proposal that books a capital loss immediately for a small accrual pickup, unless the trade-off is shown. Judgment: this is the single most "un-bank-like" feature of the result. Spec 10a.1 already lists "reframe as a marginal-reinvestment decision" as an option.
- **Reader:** Examiner (and practitioner)
- **Rubric line:** 3 (Strategy)
- **Damage:** High
- **Where:** frontier_base.csv (sold_usd_bn and realized_loss_ub columns); model_spec s2 and P4 ("a cap on realized loss would be a new constraint and needs the user"); spec 10a.1.
- **What would answer it:** One of:
  - (a) a realised-loss or turnover constraint, or a no-trade band around x0;
  - (b) reframing the decision as the reinvestment of maturing money and reserves only (M.2.d maturities are 3,390,727 $k, F20), with existing bonds held;
  - (c) a payback metric (realised loss against the annual income pickup, script-computed) reported for every point.
- **Tag:** RETHINK (it changes constraints or decision variables; P4 already routes it to the user).

### E-4. The proposal's own liquidity constraint flags USB's actual position as a breach, on an unsourced assumption
- **Objection:** USB's reported mix has stressed coverage sc_min_m1 = 0.9989 under the base placement and 1.0019 under the 2y/5y placement (reported_mix.csv). At the reference θ = 1, the bank's real position therefore fails or passes depending on how its Treasuries are bucketed. Whether the constraint binds at all depends on the A-10 fixed-HQLA duration: at 3y it binds from a 7% cap, and at 7y the problem is infeasible (sensitivity_summary.csv). An examiner would say a limit that the bank's current book breaches, calibrated on a number with no source, is not ready for use. This builds on GR-5; the new point is the x0 breach.
- **Reader:** Examiner
- **Rubric line:** 2 (Modelling)
- **Damage:** Medium to High
- **Where:** reported_mix.csv; sensitivity_summary.csv rows A-10; model_spec A-10, A-15.
- **What would answer it:**
  - Source an effective-duration proxy for agency MBS (GR-5).
  - Present θ as a calibrated trigger: for example, set relative to USB's observed LCR range (F11) rather than at 1.00.
  - State that x0 sits on the boundary.
- **Tag:** FILL (the duration source); re-basing θ is ADAPT.

### E-5. Reserves are treated as a choice; in practice they are the residual of deposit and loan flows
- **Objection:**
  - USBNA Fed balances were 52.2, 34.3, 35.8 and 51.6 USD bn across 3Q25-2Q26 (F21, F26, in $k as printed). A static x_R cannot be "held" for 12 months.
  - The base reserves floor is 0 (A-14, "not sourced"). That is not credible for a payments bank of USB's size.
  - Post-2023 guidance stresses operational readiness and monetisation (the July 2023 interagency addendum on contingency funding and the discount window; search-confirmed, not read in full).
  - Drehmann-Fu (lit_matrix) gives reserves a value outside the LCR, which an income-only objective ignores (row B15).
- **Reader:** Examiner
- **Rubric line:** 3 (Strategy)
- **Damage:** Medium
- **Where:** model_spec A-14, P9; sensitivity_summary.csv rows A-14 (floors 10 and 20 change income only at high caps).
- **What would answer it:**
  - Set a sourced operational reserves floor, for example the low point of the observed RC-A series, labelled as an assumption.
  - Report results on the RC-K average-balance pool (A-06 iii already exists).
  - Say in the paper that reserves are partly endogenous.
- **Tag:** ADAPT

### E-6. The "prediction accuracy" result validates a pricing identity, not the model's decision
- **Objection:**
  - The 2.0% rate-effect error (s4_analysis) compares duration-convexity pricing with full repricing, using the same realised curve move. It tests a Taylor approximation, not a forecast. The predicted ΔPV is computed from the realised Δy (model_spec s9), so nothing is predicted ex ante.
  - Realised moves were smaller than Basel shocks, so tail accuracy is untested (row C4).
  - Under SR 26-2 / SR 11-7, outcomes analysis for a limit-setting model asks whether realised outcomes stayed inside the ex-ante limits, and whether the decision beat alternatives. The repo has the inputs: for the 5% cap point, the ex-ante worst loss at the limit is 2.94585 USD bn (frontier_base.csv) and the realised oil-window MTM is -0.7284 (Table 1). It does not report limit utilisation.
  - Overclaim risk: s4_analysis says "Rate-effect prediction is close for bond-heavy allocations". That is true only for moves of the observed size.
- **Reader:** Examiner (also the professor's line 2)
- **Rubric line:** 2 (Modelling)
- **Damage:** Medium to High
- **Where:** s4_analysis "Findings" bullet 4; s4_tables column "Prediction error".
- **What would answer it:**
  - Rename the metric "approximation error for realised moves".
  - Add a limit-utilisation table: realised loss as a share of the ex-ante cap, for each frozen allocation and window, script-computed.
  - Add the rolling backtest (P-2).
- **Tag:** ADAPT

### E-7. No governance, limit hierarchy, triggers or contingency-funding link
- **Objection:** This builds on GR-4. An examiner reads an ALM proposal for:
  - **Owner:** board risk appetite, ALCO limit, Treasury execution.
  - **Metrics and frequency:** which metric is a limit and which an early-warning indicator, and how often each is measured.
  - **Escalation:** what happens on breach.
  - **CFP link:** for example, whether the 10y bonds are pre-positioned as discount-window collateral (the 2023 addendum).

  None exists. The cap κ is swept from 0 to 15% of Tier 1 with no anchor in USB practice (GR-11). At the 15% end, the buffer alone carries a worst loss of 8.83755 USD bn (frontier_base.csv), the full Basel whole-bank outlier threshold used up by a liquidity portfolio. Judgment: an examiner would read the upper half of the frontier as an SVB-style configuration and expect the paper to rule it out explicitly.
- **Reader:** Examiner
- **Rubric line:** 3 (Strategy)
- **Damage:** High
- **Where:** model_spec s5, s6; spec s5 (sweep 0-15%).
- **What would answer it:** A one-page limit framework containing:
  - the limit metric (for example, worst pool ΔPV in % of Tier 1, at a stated level);
  - early-warning indicators: LCR headroom against the F11 range, stressed coverage, ΔNII-down, and realised loss to date;
  - frequency, owner and breach actions;
  - the CFP and collateral link;
  - an explicit statement that the region above a stated κ is outside appetite, with the reason.
- **Tag:** RETHINK (it defines the paper's conclusion and appetite).

### E-8. Eligibility and data integrity of the pool are not established
- **Objection:** This builds on GR-8 and row B13. Under 252.35(b)(3) the buffer must be unencumbered. USB discloses 17.2bn of pledged securities (no split) and repo liabilities of 54,117m collateralised by "U.S. Treasury and agencies" (bank_profile l.73, Unverified). The pool:
  - mixes consolidated and bank-level figures (F33 "Unverified");
  - mixes quarterly averages and point-in-time values;
  - ignores trapped bank-level HQLA (F10 fn 3);
  - ignores USB's fixed-to-floating swaps on AFS (row B19).

  An examiner would not accept a movable-pool figure without an encumbrance and hedge reconciliation.
- **Reader:** Examiner
- **Rubric line:** 3 (Strategy)
- **Damage:** Medium
- **Where:** model_spec A-06, F33; bank_profile l.66-74.
- **What would answer it:** Show the pool as a range: base, less a plausible encumbered share, less a hedged share. Each step needs a cited source (GR-8).
- **Tag:** FILL

### E-9. Under Category II, or under the pending U.S. LCR reform, the model has no answer
- **Objection:** I agree with GR-2. The examiner adds that α = 1.00 is "infeasible" (sensitivity_summary.csv) because the buffer is already too small, so the proposal is silent in exactly the regime USB is reportedly preparing for (bank_profile l.41, Unverified). An examiner would ask for the buffer-size gap and how it would be closed, which is a funding question the model excludes.
- **Reader:** Examiner
- **Rubric line:** 3 (Strategy)
- **Damage:** Medium
- **Where:** sensitivity_summary.csv row A-08; spec 10b.
- **What would answer it:** Report the HQLA shortfall at α = 1 (script-computed from F09) as a finding. Name it as outside scope, with the funding levers listed but not modelled.
- **Tag:** FILL

### E-10. Overclaims and wording to fix before they reach the paper
- **Objection:** Each phrase below claims more than the evidence supports:
  - model_spec s0 item 1, "can realistically be moved around". This is contradicted by E-3 (realised loss) and E-8 (encumbrance, hedges).
  - model_spec s0 item 4, "Reserves never lose value". True for MTM only; reserves carry the largest NII-down loss (P-7).
  - s4_analysis, "Rate-effect prediction is close". Holds for observed move sizes only (E-6).
  - s4_analysis, "the realized ranking depends on the rate direction". One episode per direction, so it is an illustration, not a finding to generalise.
  - spec s2 / global_plan l.6, "LCR >= 100%" and "Basel yield-curve shocks". These present Basel and the reduced U.S. LCR as "the" requirement (E-1).
  - "Revealed behavior" (spec s7). Acceptable only with Observed/Inferred tags on every item; P-3's inference must stay labelled.
  - No text in the repo claims that USB runs this optimisation. The anti-goal holds (model_spec s10, row A6).
- **Reader:** Examiner and professor
- **Rubric line:** 5 (Documentation)
- **Damage:** Low to Medium
- **Where:** as listed.
- **What would answer it:** Reword these in the S5 draft; give the Verifier this list.
- **Tag:** FILL

---

## Combined ranking (judgment; by expected grade damage × likelihood a reader raises it)

| rank | id | objection (short) | rubric line | damage | tag |
|---|---|---|---|---|---|
| 1 | P-1 / E-7 | No answer to the question: no chosen point, appetite, limits, triggers or governance | 3 | High | RETHINK |
| 2 | E-3 | Every frontier point sells the whole 24.038 AFS Treasury book, with realised loss up to 0.953 to capital, for an x0 gap of 0.03136 | 3 | High | RETHINK |
| 3 | P-7 / E-2 | Rate risk is one-sided (no NII-down) and pool-only; the "safe" end is the most earnings-exposed | 2 | High | RETHINK (ADAPT if reporting-only) |
| 4 | P-5 / E-6 | The optimum loses on total return in the only real test; "accuracy" validates a pricing identity, not the decision | 2 | High | ADAPT |
| 5 | P-2 | Backtesting is redefined, one window is degenerate, the episode was picked ex post, and the next quarter is not tabulated | 2 | High | ADAPT |
| 6 | P-4 | Funding liquidity and the demand side are absent; LCR invariant to mix; liquidity rests on an own construct | 1 | High | RETHINK |
| 7 | E-1 | U.S. binding rules (252.35 buffer, SR 10-1/12-2) absent; Basel SRP31 not U.S. law | 3 | High | FILL (+ framing to user) |
| 8 | P-10 | The rubric is a presentation form; slides are a non-goal | 4 | Medium | RETHINK |
| 9 | E-4 | Stressed coverage flags USB's own mix as a breach (0.9989) on unsourced A-10 | 2 | Medium-High | FILL / ADAPT |
| 10 | P-6 | The LP collapses to one ratio and one binding scenario; straight-line frontier | 2 | Medium | ADAPT |
| 11 | P-8 | No duration (gap) metric, although the brief names it | 2 | Medium | ADAPT |
| 12 | E-5 | Reserves are a residual; base floor of 0 not credible | 3 | Medium | ADAPT |
| 13 | P-3 | USB's actual next-quarter move (AFS yield 2.61% to 3.11%, NII-down flip) unused | 3 | Medium | FILL |
| 14 | E-8 | Pool eligibility: encumbrance, hedges, entity mixing | 3 | Medium | FILL |
| 15 | P-9 | Question says "buffer"; model allocates about half of it | 1 | Medium | FILL |
| 16 | E-9 | Category II / LCR reform: model infeasible, silent | 3 | Medium | FILL |
| 17 | E-10 | Overclaim wording list | 5 | Low-Medium | FILL |
| 18 | P-11 | Stale and contradictory notes (GR-10) | 5 | Low-Medium | FILL |

## Score bands by rubric line (judgment, not a grade)

| line (weight) | current band (judgment) | why | what moves it up one band |
|---|---|---|---|
| 1. Objectives and formulation (20%) | 3 | The question and constraints are precise, and the narrowing follows the professor's request. But the question overstates the decision (P-9), the liquidity side does not discriminate (P-4), and the U.S. frame is missing (E-1). | Restate the question for the movable pool. Present the LCR invariance and the Category II result as findings. Add the Basel-vs-U.S. table. Add a minimal demand-side analysis (break-even outflow multiplier). |
| 2. Modelling soundness and results (30%) | 3 | Mechanics, provenance, freeze discipline and sensitivity grids are strong. But the objective is inconsistent across assets (P-5), rate risk is one-sided (P-7), the binding constraint rests on A-10 (E-4), and validation is thin (P-2, E-6). | Add the total-return metric and the NII-down axis. Add a rolling quarter-end backtest and a limit-utilisation table. Source A-10 or show coverage as a band. Report pool duration. |
| 3. Strategy soundness and practicality (30%) | 2 | There is no proposal yet. The implied trade (sell all AFS Treasuries at a realised loss) would not survive ALCO (E-3), and there are no limits, owner or monitoring (E-7). | To 3: write a recommendation with a chosen point or a no-trade conclusion, and a limit and trigger table. To 4: also handle turnover and realised loss (E-3), map to 252.35 (E-1), and add the next-quarter comparison with USB's actual moves (P-3). |
| 4. Presentation (10%) | Not assessable; 1-2 if a talk is graded and none is planned | Slides are a stated non-goal (P-10). | User decision. A short deck from the paper's figures, or confirmation that only the paper is graded. |
| 5. Documentation (10%) | 3-4 | The MANIFEST, `make all`, formula provenance and Observed/Inferred tagging are above the usual course standard. Stale and contradictory notes and the overclaim wording pull it down. | Run the consolidation pass (GR-10). Fix the E-10 wording. Use consistent names (κ = cap % Tier 1, θ, pool vs buffer) across spec, model_spec and paper. |

## Web sources (retrieved 2026-12-07; used only to ground objections)
- 12 CFR 252.35, liquidity risk-management requirements (buffer sizing, unencumbered, horizons, CRO approval), eCFR renderer: https://www.ecfr.gov/api/renderer/v1/content/enhanced/current/title-12?part=252&section=252.35 (fetched; text summarised by tool, quoted phrases as returned)
- SR 26-2, model risk management (replaces SR 11-7; issued 2026-04-17 per search): https://www.federalreserve.gov/supervisionreg/srletters/sr2602.htm (exists per search, not read)
- SR 11-7, outcomes analysis and backtesting definitions: https://www.federalreserve.gov/supervisionreg/srletters/sr1107.htm (exists per search, not read in full)
- Interagency addendum on funding and liquidity risk management, discount-window readiness, 2023-07-28: https://www.federalreserve.gov/newsevents/pressreleases/bcreg20230728a.htm and OCC Bulletin 2023-25, https://occ.gov/news-issuances/bulletins/2023/bulletin-2023-25.html (exist per search, not read in full)
