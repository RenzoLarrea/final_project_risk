# Gap report (baseline commit 2dc13e2; scope S0-S4; written 2026-12-07)

Gap Analyst, clean context. The matrix is in `docs/review/claim_evidence_matrix.md` (row IDs A1-D below). Web items were retrieved 2026-12-07 by search only. They show that each item exists; none was read in full unless stated.

**Limits of this review:**
- I had no Glob or shell, so the contents of `inputs/papers/` and `inputs/regulations/` were taken from `inputs/SOURCES.md`, the handoff and direct reads.
- `context/gradingRubric.xlsx` is binary and could not be opened. Rubric weights are taken from spec section 1.
- Numbers are quoted from repo files only.

## Ranked findings

### 1. The model has no earnings-risk limit, so reserves count as "riskless" when they are the asset with the most NII-down risk
- **Gap:** The constraint set caps only value loss (EVE-style). Down-rate NII loss is reported but not constrained, so the zero-risk end of the frontier (all reserves) is the most earnings-exposed allocation.
- **Why it matters:**
  - Modelling soundness (30%) and practicality (30%).
  - The brief asks to minimise exposure to "liquidity and interest rate volatility" (`context/brief.txt` l.7-9).
  - Rows B10, C5, A2.
- **Evidence:**
  - `workspace/outputs/frontier_base.csv` row cap 0: dnii_m200 = -1.26488 USD bn, all reserves.
  - USB's own FY2025 NII is $16,765m (`memories/bank_profile.md` l.36).
  - USB reports targeting a "relatively neutral" 50bp NII profile (`inputs/bank_filings/USB-10-Q-2Q26.pdf` PDF p.20).
  - `memories/reg_checklist.md` row 40 (Verified): "examiners required limits on both NII and EVE".
  - DIS70 reports both (rows 20-22).
  - The 2012 US interagency FAQs frame IRR in both earnings and capital terms: https://www.federalreserve.gov/supervisionreg/srletters/sr1202.htm (exists, not read in full).
  - Inference: with an NII-down limit the frontier would become a genuine two-sided trade-off (bonds lock in income when rates fall), and the "reserves = safe" reading in the paper would be wrong.
- **Suggested fix:** Add a ΔNII-down constraint row, or at minimum a second frontier axis that reports worst ΔNII next to worst ΔPV for every frozen allocation. Discuss the trade-off explicitly. The data already exist in frontier_base.csv (dnii_* columns).
- **Tag:** RETHINK. It changes the constraint set. The reporting-only variant could proceed as ADAPT.

### 2. The regulatory base is Basel-centric. It omits the US rules that actually govern USB's liquidity buffer and IRR, and the outcome-determining LCR regime is not settled from rule text
- **Gap:** `memories/reg_checklist.md` has no row for:
  - Reg YY 12 CFR 252.35: the internal liquidity stress test and **liquidity buffer** for $100bn+ firms, whose "size and composition" senior management must approve;
  - the 2010 Interagency IRR Advisory and 2012 FAQs (the US IRR standard; the US has not implemented SRP31);
  - 12 CFR 249 subpart G / category thresholds (row 36 still a GAP).

  The Category II case makes the model **infeasible**.
- **Why it matters:**
  - Problem formulation (20%) and practicality (30%).
  - Spec s8 item 2 asked how US rules differ "for USB's category".
  - A US supervisor's first question is "under what US rule?".
  - Rows A1, B1, B2, B6, B7.
- **Evidence:**
  - reg_checklist rows 34-38 and Contradiction 3 (stale; still "unresolved" although bank_profile l.11 is Verified).
  - Process-gap row l.61: no regulation files were downloaded, and every row was read through a summarising tool.
  - `workspace/outputs/sensitivity_summary.csv` row "A-08, alpha 1.00 (Category II)": status infeasible.
  - bank_profile l.41: USB "preparing a move to Category II" (Unverified).
  - Web (exist, not read):
    - Reg YY subpart D, https://www.ecfr.gov/current/title-12/chapter-II/subchapter-A/part-252/subpart-D
    - Fed Reg YY FAQ, https://www.federalreserve.gov/supervisionreg/topics/faq-enhanced-prudential-standards-fbo.htm
    - SR 12-2, https://www.federalreserve.gov/supervisionreg/srletters/sr1202.htm
    - SR 10-1 advisory, https://www.federalreserve.gov/supervisionreg/srletters/SR1001.pdf
    - LCR reform expected Q4 2026, https://www.centralbanking.com/regulation/7977452/imminent-us-shake-up-of-lcr-slated-to-include-discount-window
    - LCR FAQ rescission Feb 2026, https://bankingjournal.aba.com/2026/02/banking-agencies-rescind-liquidity-coverage-ratio-rule-faqs/
- **Suggested fix:**
  - FILL: have the regulatory agent download into `inputs/regulations/` and extract 12 CFR 252.35, 12 CFR 249.30-249.32/subpart G, SR 10-1 and SR 12-2, plus SRP31/DIS70 as local files.
  - Fix stale rows 35-36 and Contradiction 3.
  - The paper needs a short "US vs Basel" table: Basel shocks as a transparent benchmark, US practice as board-set limits with ±200/300/400bp scenarios.
  - Present the Category II result as a finding: under the full LCR the binding question becomes buffer size, not mix.
- **Tag:** FILL. The framing change (presenting Basel shocks as a benchmark, not "the" rule) is RETHINK-lite and goes to the user.

### 3. The objective rewards the long bond's par yield on a basis that is inconsistent with the bills, so the frontier's "income gain" is partly an accounting reclassification of expected MTM
- **Gap:** The bills' income is forward-consistent (g_B = 1/D(1)-1), and reserves are adjusted to the same path (A-03a), but the bond gets g_T = y(M_T) with roll-down and forward-implied price change excluded (`memories/model_spec.md` s2).
  - Inference: under the same forward-curve expectation the spec applies to bills, part of the 10y bucket's pickup over reserves is offset by expected MTM.
  - The frontier's slope (shadow_cap 0.04914 USD bn income per USD bn worst loss, frontier_base.csv) therefore overstates the economic reward.
- **Why it matters:**
  - Modelling soundness (30%).
  - Rows A2, C2, B16.
  - The oil-window result (optima: highest income, lowest total return; `docs/s4_tables.md` Table 1) is exactly what a grader will read as "the objective is wrong".
- **Evidence:** model_spec s2 and A-03a (the spec itself argues for forward consistency between reserves and bills). frontier_base.csv: only reserves and the 10y bucket are ever held.
- **Suggested fix:**
  - Add an expected total-return metric under the base forward curve (carry plus forward-implied MTM) for every frozen allocation, and report it next to accrual income.
  - Defend the accrual objective explicitly as an NII/accounting view (AFS MTM goes to AOCI) and note that the 2026 capital proposal would end Category III's AOCI opt-out from 2027 (https://www.federalreserve.gov/newsevents/pressreleases/files/fact-sheet-20260319.pdf, exists, not read in full; not in reg_checklist).
- **Tag:** ADAPT (adding the metric and the AOCI row). Changing the objective itself would be RETHINK.

### 4. The paper has no answer to its own question: there is no decision rule for choosing the cap or theta, and no proposal or monitoring plan
- **Gap:** The spec makes "the frontier, not a single point" the main result (model_spec s0 item 10). Nothing in the spec, model_spec or s4_analysis says which point USB should choose, why, or what to monitor next quarter.
- **Why it matters:**
  - Practicality of the risk strategy (30%).
  - The brief lists a "Liquidity and interest rate risk management proposal" as a deliverable and "monitor the actual results of recommended risk management strategies for the next quarter" (`context/brief.txt` l.20, l.24-25).
  - Rows C8, A1.
- **Evidence:**
  - s4_analysis "Findings" are descriptive only.
  - reported_mix.csv: x0 is within 0.0314 USD bn (1.378%) of the no-coverage frontier under the base placement.
  - Inference: the honest answer may be "USB's mix is near-efficient; the income at stake is small relative to tail loss". That is a legitimate conclusion, but it has to be stated and defended.
- **Suggested fix:**
  - Add a recommendation section with:
    - a stated risk appetite anchored to USB data (e.g., NII neutrality, the 106.5-109.4% LCR range in F11);
    - the chosen allocation and its sensitivity band;
    - 3-5 monitoring triggers (LCR headroom, stressed coverage, worst ΔPV % Tier 1, ΔNII-down), with the next-quarter check the brief asks for (2Q26 data are already in the repo).
- **Tag:** RETHINK. It defines the paper's conclusion; the user decides.

### 5. Whether stressed coverage binds depends on an unsourced fixed-HQLA duration, and that drives the headline frontier
- **Gap:** The assumption is A-10 (fixed Level 1 and 2A duration 5y, "GAP: no disclosed duration").
  - At theta = 1, coverage binds from a 3% cap at 5y, from a 7% cap at 3y, and the problem is infeasible at 7y.
- **Why it matters:**
  - Modelling soundness (30%).
  - Rows B4, B5.
  - The theta = 1 frontier is flat from a 3% cap (frontier_base.csv rows theta 1.0), so its shape is an artefact of A-10.
- **Evidence:** `workspace/outputs/a10_band.csv`; model_spec A-10. The data only bound it: AFS MBS WAM 5.8y, HTM MBS 8.0y (bank_profile l.24, l.22).
- **Suggested fix:**
  - Source an effective-duration proxy for agency MBS (for example, index effective durations from a public index factsheet, or the Fed/FDIC Call Report RC-B M.2 buckets already in the repo) and record it as an F-row.
  - Otherwise present coverage as a band, not a kink.
- **Tag:** FILL. If evidence moves the base, it becomes ADAPT.

### 6. The literature base is thin, and its newest full-text work does not address the paper's core trade-off. Missing: deposits / rest of balance sheet, and post-SVB empirical IRR work
- **Gap:** Four full-text papers are held:
  - Halaj 2013 (Dated);
  - Ihrig 2018 (Foundational/Dated);
  - Feinstein 2024 (HTM, not allocation);
  - Drehmann-Fu 2026 (reserve demand, no IRR).

  Nothing covers:
  - the deposit franchise as a hedge of asset duration. This is the standard objection to portfolio-only EVE: Drechsler, Savov and Schnabl, JF 2021, https://www.nber.org/papers/w24582 (exists, not read);
  - post-SVB evidence on how banks managed securities rate risk: Granja, Jiang, Matvos, Piskorski and Seru, NBER w32293, https://nber.org/system/files/working_papers/w32293/revisions/w32293.rev2.pdf; Vickery, Philadelphia Fed WP 25-31, https://www.philadelphiafed.org/-/media/FRBP/Assets/working-papers/2025/wp25-31.pdf; Fed FEDS 2025-078 on SVB, https://www.federalreserve.gov/econres/feds/files/2025078pap.pdf (all exist, not read).
- **Why it matters:**
  - Problem formulation (20%) and documentation (10%).
  - Spec s4 required newer work to decide "keep, adapt or replace" Halaj.
  - Rows A3, A5, B6, B11; matrix section D.
- **Evidence:**
  - lit_matrix rows 9-28.
  - The one-period justification (A3) rests on Halaj p.2/p.8 alone.
  - Stressed coverage (B4) rests on Feldberg (F30 Unverified) plus two snippet-only sources.
  - The novelty claim (A5) rests on 5 web searches.
  - Matrix section D lists 7 sources that support nothing.
- **Suggested fix:**
  - Have literature-triage fetch and triage DSS 2021, Granja et al. 2024 and Vickery 2025 (and ideally Hanson et al. 2024 in full).
  - Drop or demote snippet-only rows.
  - Then run the planned Opus synthesis pass.
- **Tag:** FILL.

### 7. Validation does not meet "out-of-sample and out-of-period backtesting" in substance: two windows, and the out-of-period one never exercises the optimiser
- **Gap:**
  - The 2023 frontier is all bills from a 1% cap (s4_analysis "The 2022 frontier is degenerate"), so only the 2026 window tests a non-trivial mix.
  - No rolling historical backtest exists, although the curve-only machinery (validate.py --build-2023) could replay a frozen-rule-per-quarter over many years of public Treasury curves and IORB/fed-funds history.
- **Why it matters:**
  - Modelling soundness (30%).
  - The brief's "Results Validation" (l.22-25).
  - Rows C3, C7.
- **Evidence:** s4_tables Tables 2-4 (5% and 15% optima identical to all-bills); s4_analysis "Limits": "Two episodes, no statistical test".
- **Suggested fix:**
  - Add a curve-only rolling backtest: each quarter-end, solve and freeze on that date's curve, then evaluate over the next quarter.
  - Report the distribution of income and total return against benchmarks, labelled illustrative (4Q25 pool structure).
  - This respects the freeze anti-goal per window.
- **Tag:** ADAPT. It adds a validation step within spec goals; check the time budget against the cut order.

### 8. Rest-of-balance-sheet facts the repo already holds are not used: hedges, encumbrance and entity mismatch
- **Gap:**
  - USB swaps AFS securities from fixed to floating (10-Q 2Q26 PDF p.20).
  - USB has $17.2bn of pledged securities and repo liabilities collateralised by "U.S. Treasury and agencies $54,117m overnight" (bank_profile l.73, Unverified).
  - The pool mixes consolidated and bank-level figures and average and spot values (F33, A-06).
  - None of these enters the pool or the x0 risk.
- **Why it matters:**
  - Practicality (30%): a practitioner's first objection is "are those Treasuries unencumbered, and are they swapped?".
  - Rows B3, B13, B19, A4.
- **Evidence:** as cited. model_spec s10 lists "No hedges" as a limit without the USB fact.
- **Suggested fix:**
  - Have bank-data-extractor pull EX-13 Note 12/13 hedge notional on AFS (fair-value hedges) and the pledged-securities split.
  - State in the paper how much of the AFS Treasury line could be encumbered or hedged, as a range.
- **Tag:** FILL.

### 9. Verification is weaker than the "Verified" labels suggest for the regulatory facts
- **Gap:**
  - Every Basel and CFR row was read via a summarising WebFetch, with no local file and no page (reg_checklist l.61).
  - F03 (shock shapes) is "Verified" from the project's own curves.py tests, although reg_checklist row 13 says the source formulas were never transcribed.
  - F32 (NII scenarios) is open.
- **Why it matters:**
  - Documentation (10%) and the user's workflow purpose (spec s1 purpose 1).
  - Rows B7, B8, B9.
- **Evidence:** reg_checklist rows 9-33 and l.61; model_spec F03, F32; methodology.md summary item 3.
- **Suggested fix:**
  - Download the SRP31, SRP98, DIS70, LCR30 and LCR40 PDFs into `inputs/regulations/`.
  - Have the Verifier re-read SRP31.90-92 from the page images.
  - Relabel F03 until then.
- **Tag:** FILL.

### 10. Stale and contradictory memory and docs will leak into the paper
- **Gap:**
  - lit_matrix row 1 says `inputs/papers/` holds no Halaj copy, but it does (the PDF was read in this review, and methodology.md says so).
  - methodology.md s(e) says Ihrig and Feinstein are abstract-only with no equations, but lit_matrix rows 27-28 hold full text.
  - methodology.md f7 says the replay code was "not found", but validate.py exists.
  - reg_checklist rows 35-36 and Contradiction 3 are stale.
  - bank_profile l.12-15 still say the LCR series is a GAP.
  - model_spec s9 (ii) still says "GAP: no 2022 bank data".
  - s4_analysis "Not done" says the Verifier has not re-checked S4, but the handoff says it has.
- **Why it matters:** Documentation (10%); risk of an agent writing S5 from stale notes. Rows B1, B9.
- **Evidence:** as cited.
- **Suggested fix:** Clean these up in the S4 consolidation ("dream") pass before S5.
- **Tag:** FILL.

### 11. The cap scale borrows a whole-bank threshold for a pool-only loss, so "% of Tier 1" has no anchor in USB practice
- **Gap:** The 0-15% sweep uses Basel's whole-bank outlier threshold for a loss on about $63bn of assets. USB's own MVE limits are not disclosed in the 10-Q (PDF p.20 describes MVE modelling without limits), and the 10-K text was not checked for a policy limit.
- **Why it matters:** Practicality (30%); row B6.
- **Evidence:** model_spec s5; spec 10a.4; 10-Q 2Q26 PDF p.20.
- **Suggested fix:**
  - Check EX-13 (Market Risk / "market value of equity") for any disclosed MVE limit or scenario results and record them.
  - Otherwise express the cap also as the pool's share of USB's reported ΔEVE tolerance, or in bp of pool value, so readers can relate it to practice.
- **Tag:** FILL.

## Three readers: questions nothing in the repo answers

**Skeptical bank risk practitioner**
- Why would you sell $24bn of below-book AFS Treasuries (frontier_base.csv sold_usd_bn 24.038; realized_loss_ub 0.953 USD bn) for an income pickup of this size?
- Are the Treasuries unencumbered and unswapped? (Finding 8)
- Your safest point maximises my NII-down exposure. How do I explain that to ALCO? (Finding 1)
- Why only reserves and 10y bonds, when our AFS book has nothing over 10y? (row B16)
- Deposits hedge asset duration (DSS 2021). Doesn't a pool-only loss cap mismeasure my risk? (Finding 6)

**U.S. supervisor**
- Which US rule are you applying? The US has not adopted SRP31. Where is Reg YY 252.35, the actual liquidity-buffer requirement, and your internal stress test? (Finding 2)
- Under Category II your model is infeasible. What then? (Finding 2)
- What happens to AFS MTM in CET1 if the 2026 AOCI proposal is finalised? (Finding 3)
- Where are your NII limits? (Finding 1)

**Course professor (rubric and brief)**
- What is your recommended strategy, and how would you monitor it next quarter? (Finding 4; practicality 30%)
- Is two windows, one degenerate, a backtest? (Finding 7)
- Why does your optimum lose to all-reserves in the only real test? Is the objective right? (Finding 3)
- The brief says "optimize its balance sheet"; you optimise about a tenth of it. Defend the scope. (Row A1)
- The brief names duration gap as a metric. Do you report one? (none found in the repo; inference)

## What is solid (do not redo)
- **Allocation freeze and no-lookahead discipline:** hashes recorded before replay code existed, enforced in code (global_plan.md; row C1).
- **USB LCR inputs and the 85% denominator form:** taken from 11 local disclosure PDFs and Verifier-confirmed (F09-F11; row B1, by disclosure).
- **USD Basel shock sizes 200/300/225bp:** the correction from the 400/500/300 caps is right as Basel text (B7). Only its US applicability needs framing.
- **The claim that the regulatory LCR does not depend on the Level 1 mix:** rule-supported (LCR30.40) and backed by current theory (Drehmann-Fu 2026, full text) (B3; encumbrance aside).
- **No HTM sales and the HTM-fixed treatment:** supported by Feinstein 2024 and Ihrig fn 11, consistent with post-SVB evidence (B11).
- **Agency removal from the pool:** supported by 12 CFR 249.20 (B12), with the amount still provisional.
- **S4 description of results:** income vs MTM, ranking reversal, prediction accuracy within observed moves, and the NII and LCR comparisons labelled as context. All are accurately stated and table-backed (C2-C6).
- **Reproducibility machinery:** MANIFEST, make all, formula_provenance tags. This supports documentation (10%).
