# Gap re-check, changed areas only (2026-12-07)

Gap Analyst, clean context. This is skill step 7: a scoped re-run. It does not rewrite `gap_report.md` or `claim_evidence_matrix.md`.

**Scope:** GA-2, GA-5, GA-6, GA-8, GA-9, GA-11 and the AOCI part of GA-3. Each is checked against the material added on 2026-12-07:
- `memories/lit_matrix.md` rows 29-34;
- `memories/reg_checklist.md` rows 41-64, Contradictions 4-6, "Design versus US practice" (l.97-103);
- `memories/bank_profile.md` "Gap-review additions 2026-12-07" (l.133-154);
- the S1 gate row in `memories/global_plan.md` l.30;
- the local files in `inputs/regulations/` and `inputs/papers/`.

**Method limits:**
- Numbers are quoted from repo files only; none were computed.
- "Inference" marks my own reasoning.
- I read FR 91 pp. 15332-15337 (PDF pp. 1-6 of `fr_91-15332_capital_proposal_2026-03-27.pdf`) directly. Every other source I take as the rows describe it.
- Web items were retrieved 2026-12-07 by search only (exist, not read).

## Summary

| orig. | verdict | old tag | new tag | one-line reason |
|---|---|---|---|---|
| GA-2 US regulatory base | **Largely closed** | FILL (+ RETHINK-lite framing) | residual FILL (small); framing now **ADAPT** | US rules are now held locally and Verified (rows 41-57, 63; Contradictions 4-6). Left open: 12 CFR 50, the Annual Report Category II statement, and USB's distance to the 700bn trigger |
| GA-3 (AOCI part) | **Narrowed, not closed** | ADAPT | **FILL** (replace the Contradicted row) + **ADAPT** (two capital regimes in reporting) | Row 58 is Contradicted and the repo records no reason. The source itself links AOCI recognition to reluctance to sell AFS at a loss |
| GA-5 A-10 duration | **Open** (USB-side FILL exhausted) | FILL, then ADAPT | **ADAPT** (present the band); optional external FILL | No duration is disclosed (D1-D5). Only maturities exist, and they bound A-10 no better than before |
| GA-6 literature | **Narrowed substantially** | FILL | FILL (smaller) | Five full-text papers fill the deposit-franchise and post-SVB gaps. Still to do: the synthesis pass, snippet-only rows, and A3 resting on Halaj |
| GA-8 hedges / encumbrance | **Narrowed on facts, worse on substance** | FILL | **FILL + ADAPT**; rank up | The hedged AFS carrying amount is the same order as the whole AFS Treasury book, and its asset class is undisclosed |
| GA-9 verification depth | **Narrowed** | FILL | FILL (lower priority) | Basel files are now local, but rows 9-33 have not been re-read from them. F03 is not relabelled; F32 could now be resolved but has not been updated |
| GA-11 cap anchor | **Narrowed to its floor** | FILL | **ADAPT** (wording/scale); one FILL left (10-K) | The absence of an MVE limit in the 10-Q is confirmed, and US guidance sets no number. The anchor has to be the OCC 15% whole-bank reference, stated as such |

The new material also opens or sharpens eight gaps (N1-N8 below).

## Per finding

### GA-2: US regulatory base. Largely closed

**What closed it:**
- Reg YY 252.30-252.35 (rows 41-44), category triggers in 252.5 (row 45), and 12 CFR 249.1, 249.21 and 249.30 (rows 46-49). All are read from local eCFR files and Verified.
- SR 10-1 and SR 12-2 (rows 51-54).
- "Is SRP31 a US rule? NO" (row 55), plus Contradiction 6.
- The stale Contradiction 3 is refreshed (l.91).
- The global_plan S1 row now states the 85% outflow form (global_plan.md l.30; decisions.md l.18).

**Still open:**
- **12 CFR 50 (OCC LCR for USBNA) was not downloaded** (row 46; process note l.107). See N5.
- The 2025 Annual Report statement that USB is preparing a Category II move is still unchecked (l.91, l.107; bank_profile l.41 Unverified).
- The Category II trigger is now Verified: 700bn average total consolidated assets, or 75bn cross-jurisdictional activity (row 45). But **USB's own consolidated total assets are not recorded in bank_profile**, so the repo cannot say how close the infeasible Category II case is. See N7.
- Rows 35-36 and Contradiction 3 are marked Superseded but have not been moved to `archive.md`. The header rule (reg_checklist l.5) says superseded rows move.
- Reform status: LCR changes (row 50) and the AOCI proposal (row 58) are not final. A search on 2026-12-07 found no published LCR NPRM: https://www.centralbanking.com/regulation/7977452/imminent-us-shake-up-of-lcr-slated-to-include-discount-window ("expected" Q4 2026), https://bankingjournal.aba.com/2026/03/regulators-set-sights-on-liquidity-coverage-ratio-reform/ (exists, not read).

**Tag change:**
- The framing fix ("Basel shocks are a benchmark, not the rule") is now supported by Verified evidence: Contradiction 6 and row 55. So it is **ADAPT under 10b**, not RETHINK-lite.
- Refinement from row 57: the OCC handbook's exam procedures list the six EVE scenarios for banks of 250bn or more, while its expectation text uses a 700bn threshold. USBNA alone had total assets of 585,135,605 USD thousand at 4Q22 (bank_profile l.94).
- Inference: USB is above 250bn. The accurate wording is therefore: "a benchmark, which OCC exam procedures also use for banks of USB's size; the handbook's thresholds are inconsistent".
- Presenting the Category II infeasibility as a finding stays inside user decision R1.

### GA-3, AOCI part. Narrowed, not closed

**What the new material adds:**
- reg_checklist row 58 cites the local FR file (91 FR 15334, 15337).
- **Its status is Contradicted. No file in `memories/` or `docs/` records why** (searched decisions.md, handoff.md and reg_checklist). The paper cannot cite row 58 as it stands.

**What the source says** (read directly, FR 91 pp. 15335-15337, PDF pp. 4-6):
- It is a proposal. Category III and IV firms would include most AOCI in CET1, except cash-flow-hedge gains and losses where the hedged item is not at fair value (p. 15336).
- There is a five-year phase-in "from the effective date of any final rule" (p. 15335).
- Table 1 is legible on PDF p. 6. It lists percentages of the AOCI adjustment amount by year from 2027 to 2032. Footnote 23 says the 2027 start is "for simplicity and illustrative purposes". Row 58's statement that the table is an image and was not transcribed is therefore wrong; the table can be transcribed.
- The agencies estimate a 3.0 percent net CET1-requirement reduction for Category III and IV holding companies, including an estimated 3.1 percent increase from AOCI (p. 15335). Row 58 states this correctly.
- **Correction to my own GA-3 wording:** "end Category III's AOCI opt-out from 2027" overstated it. 2027 is illustrative, and the rule is not final. A search on 2026-12-07 found no final rule: https://www.jonesday.com/en/insights/2026/04/us-banking-agencies-propose-sweeping-overhaul-of-capital-framework--part-ii-category-iii-and-iv-banking-organizations (exists, not read in full).

**New connection, the most useful item in this source for the paper:**
- On p. 15336 the agencies say that firms which do not include AOCI "are often reluctant to sell available-for-sale securities that have unrealized losses, as the losses would have to be recognized upon sale". Footnote 21 cites the 2010 IRR Advisory (SR 10-1).
- This is a primary US source behind the practitioner objection to the frontier selling the whole AFS Treasury book (merged review #2, R2). It agrees with Fuster et al. (lit_matrix row 33, Verified): the disposition effect is about twice as strong for banks that exclude unrealized losses. USB is such a bank (F22, opt-out = Yes). See N2.

**Fix:**
- FILL: the regulatory agent or Verifier writes a replacement row 58 that states the Contradicted reason, transcribes Table 1, notes "illustrative 2027", and quotes the p. 15336 reluctance sentence.
- ADAPT: report realized loss on AFS sales under two capital regimes, current (opt-out) and proposal fully phased in.
  - Inference: under full recognition the MTM is already in CET1 whether or not the bonds are sold, so the "realized loss to capital" cost of a sale disappears, and the value-loss cap becomes a CET1-volatility limit.
  - That changes how the paper should argue R2. The tag is ADAPT because it adds reporting only and uses existing outputs (realized_loss_ub).

### GA-5: A-10 fixed-HQLA duration. Open; USB-side FILL exhausted

**What the new material shows:**
- bank_profile D1-D5 (l.148-152): weighted-average maturities are 6.3y for AFS MBS and 8.1y for HTM MBS at 30 Jun 2026 (5.8 and 8.0 at 31 Dec 2025), plus about 101bn of pass-throughs in the >15y contractual bucket.
- D5 says plainly: "Duration itself remains a GAP for the Lead to label as an assumption". The 10-K/EX-13 is not held locally (l.135), so it was not searched.
- The bound on A-10 is therefore no tighter than in the first report.

**Indirect gains:**
- Reg YY 252.35(b)(3)(iii) requires buffer assets to be discounted for market price volatility (row 43). The "Design versus US practice" note (l.100) calls the stressed-coverage construct a "partial analogue" of the Reg YY buffer.
- This gives the stressed-coverage constraint (matrix B4) a US-rule anchor it lacked; before, it rested on Feldberg. It does nothing for the A-10 value itself.
- Fuster et al. (row 33) report that rising yields lengthened the effective duration of callable bonds, especially agency MBS.
- Inference: the duration of the fixed MBS block depends on the rate regime, so a single 5y figure is weaker than a band.

**Tag change: FILL, then ADAPT, becomes ADAPT now.**
- Make the a10_band.csv band (3y / 5y / 7y) the presented result rather than a sensitivity.
- Report the 0.9989 breach of USB's own mix (merged review #9) as conditional on A-10.
- An external FILL is optional: a public MBS-index effective duration as an F-row, with an as-of date. Search found only secondary pointers, none read: https://www.msci.com/research-and-insights/blog-post/managing-against-mbs-indexes-a-duration-perspective and https://www.ssga.com/uk/en_gb/institutional/etfs/state-street-spdr-portfolio-mortgage-backed-bond-etf-spmb.
- The 10-K/EX-13 duration search is part of N4.

### GA-6: literature base. Narrowed substantially

**What closed:**
- Full-text rows, Verified except Jiang (Unverified):
  - Drechsler-Savov-Schnabl 2018 (row 29);
  - Drechsler et al. 2023 (row 30);
  - Jiang et al. 2023 (row 31);
  - Granja et al. (row 32);
  - Fuster-Paligorova-Vickery (row 33).
- These cover the deposit franchise as a hedge, post-SVB unrealized losses, HTM reclassification and bank selling behaviour, which were the named gaps.
- HTM held fixed (matrix B11) now rests on Feinstein, Granja and Fuster rather than Feinstein alone.

**Still open:**
1. The planned Opus cross-paper synthesis has not been run (handoff l.45).
2. Hanson et al. 2024 is still snippet-only (row 20).
3. Snippet-only rows have not been demoted: Macroprudential Matters (row 13), FEDS 2026-019 (row 16), and the BPI/Bowman items in row 20.
4. The one-period justification (A3) still rests on Halaj p.2/p.8. Row 33's "map at a date, not a path" is the triager's reading, not a claim made by Fuster.
5. The novelty claim (A5) is still "5 searches" (row 17).
6. Row 9 still says "inputs/papers/ does not hold a copy" of Halaj. This is the stale note from GA-10.

**New issue:** the gap-fill summary (row 34) says "None contradicts a design choice". That understates rows 29 and 30, which say that holding reserves raises exposure to rate *falls*, "which the loss-cap-only objective does not price". See N6.

**Tag:** FILL stays, with a smaller scope (items 1-5).

### GA-8: hedges, encumbrance and entity. Narrowed on facts, worse on substance; rank goes up

**Hedges** (H1-H4, bank_profile l.139-142, Verified):
- USB converts fixed-rate AFS to floating.
- Hedged AFS carrying amount in fair value hedges: 25,062 USD m at 31 Dec 2025 and 22,882 at 30 Jun 2026.
- Pay-fixed swap notional: 25,154 and 23,270.
- **The hedged asset class (Treasury vs MBS vs other) is not disclosed** (H1, H4).
- The inferred Level 1 AFS Treasuries are 24,038 USD m (bank_profile l.66). Inference: the hedged AFS amount is the same order as the whole AFS Treasury line, which is the movable bond leg.
- If a material share of the hedged AFS is Treasuries:
  - x0's modelled ΔPV, and the reported-mix breach of 0.9989, overstate USB's economic exposure;
  - selling the bonds, which every frontier point does (sold_usd_bn 24.038), would also mean de-designating or unwinding hedges, a cost the model does not include.
- Neither case can be excluded from public data.

**Encumbrance** (E1-E4, l.143-146):
- Pledged securities total 17.2bn at 31 Dec 2025 (14.5bn at 30 Jun 2026), with no split by type. E4 sets the range from nil to the whole pledged total.
- Repo collateral of 54,117 USD m in Treasury and agencies (E2) may be matched-book reverse-repo receipts; the filing does not say (E2 is Unverified).
- Reg YY 252.35(b)(3)(ii) makes unencumbered status a condition for the buffer (row 43; departure (b), l.103). Encumbrance is therefore a rule condition, not just a practitioner objection.

**Entity:** the new rows show that Reg YY and 12 CFR 249 bind the BHC (row 41), while the USBNA side falls under 12 CFR 50, which is not held. See N5.

**Fix:**
- FILL: download the FY2025 10-K/EX-13 locally and read the derivatives and fair-value-hedge notes for a hedged-asset split. See N4.
- ADAPT: report x0's ΔPV and the frontier's sale volume under a hedged-share band of 0% to 100% of the AFS Treasury line, and under the E4 encumbrance range. Both bounds are already in bank_profile. No new constraint is needed for reporting.

### GA-9: verification depth. Narrowed

**What closed:**
- Local SRP31, SRP98, DIS70 and LCR30 HTML (row 64).
- Every new US row cites a local file with section or page.
- Row 56 settles the NII scenario names for US examiner practice: parallel up and down (OCC handbook PDF p. 20).

**Still open:**
- Rows 9-33 still cite chapter URLs with verified_on 2026-12-06. They have not been re-read against the local files.
- Row 64 itself says Table 2 shock values and the shape formulas "should be re-read by the Verifier".
- LCR40 (rows 28-33) is not held locally.
- model_spec F03 is still "Verified" from the project's own tests (model_spec l.254).
- F32 is still Unverified (l.283), although row 56 now resolves it for US practice.
- global_plan l.30 still lists "NII scenario names, OCC handbook text" as open.

**Priority drops:** 12 CFR 249 now governs USB's LCR (rows 46-49; Contradiction 5). Inference: the Basel LCR rows 23-33 are benchmark context only, so their verification depth matters less than in the first report.

**Tag:** FILL stays. The Verifier should re-read SRP31.90 Table 2 and SRP31.91-92 from the local HTML, then update F03 and F32.

### GA-11: cap-scale anchor. Narrowed to its floor

**What the new material shows:**
- M1 (bank_profile l.147): the 10-Q discloses no EVE/MVE limit or result, only a qualitative sentence. The 10-K was not searched because it is not held locally.
- US guidance prescribes no numeric limit; limits are board-set (SR 12-2 FAQ 7, row 54).
- The only numeric US reference is the OCC examiner expectation to highlight whole-bank ΔEVE above 15% of Tier 1 (row 55, row 101).
- Inference: no public USB anchor is likely to exist, so the further FILL has little value apart from the 10-K check in N4.

**Tag change: FILL becomes ADAPT** (wording and scale; the evidence is Verified rows 54, 55 and 101). State the cap sweep as the share of the OCC 15%-of-Tier-1 whole-bank reference that is allocated to the pool, and also give it in bp of pool value. Note that the reference is whole-bank, run-off ΔEVE (DIS70.4, row 20) and that the cap is pool-only.

## New or sharpened gaps

### N1. reg_checklist row 58 (AOCI proposal) is Contradicted, and the repo does not say why
- **Why it matters:** documentation (10%) and practicality (30%). The supervisor's question "what if AOCI enters CET1?" (gap_report l.210) has no citable row.
- **Evidence:** reg_checklist l.58, status Contradicted; no note in decisions.md or handoff.md. FR 91 p. 15337 Table 1 is legible, although the row says it is an image.
- **Fix:** write a replacement row (see GA-3 above) and log the reason.
- **Tag:** FILL.

### N2. R2 (selling all 24.038bn of AFS Treasuries) now has primary and literature evidence for a sale restriction
- **Evidence:**
  - FR 91 p. 15336: firms that opt out are reluctant to sell AFS at a loss.
  - Fuster et al. (row 33, Verified): large banks rarely sold underwater bonds; the disposition effect is about twice as strong for opt-out banks.
  - USB is an opt-out bank (F22).
  - Reg YY 252.35(b)(3)(ii): only unencumbered assets count.
- **Why it matters:** this moves R2 from "practitioner objection" to "evidence-backed".
- **Fix:**
  - A no-sale-below-book bound, or a sale-volume sensitivity, could be added as a sensitivity under 10b (ADAPT).
  - Making it the base constraint changes the decision variable's feasible set and the headline frontier, so the choice stays with the user in R2 (RETHINK).
  - Report the two capital regimes from GA-3 alongside it.
- **Tag:** ADAPT (sensitivity) / RETHINK (base). The R2 brief to the user should now cite this evidence.

### N3. The size of the hedged AFS book is comparable to the movable bond leg (see GA-8)
- **Why it matters:** modelling soundness (30%) and practicality (30%). It may change the measured risk of USB's actual mix, which is the point the paper compares against.
- **Tag:** FILL (asset-class split from the 10-K) + ADAPT (band reporting).

### N4. The FY2025 10-K/EX-13 is not held locally
- **Evidence:** bank_profile l.135, l.154.
- **Why it matters:**
  - The snapshot inputs (Table 8 at p. 29, the liquidity table at p. 48, the Category III statement at p. 7) were read through WebFetch summaries.
  - The searches for an MVE limit (M1), MBS duration (D5) and the hedged-asset split (H4) could not cover the 10-K.
  - Documentation (10%).
- **Fix:** bank-data-extractor downloads usb-20251231.htm and the EX-13 into `inputs/bank_filings/` with a SOURCES.md row, then re-runs the M1, D5 and H4 searches.
- **Tag:** FILL.

### N5. Entity scope of the rules versus the data
- **Gap:** Reg YY 252.35 applies to the BHC, not to USBNA (row 41), and 12 CFR 249 is the Fed rule. The OCC rule for USBNA (12 CFR 50) is not held (row 46). Meanwhile:
  - the 2022 replay uses USBNA balances against a holdco LCR row (handoff l.26);
  - the base pool mixes consolidated and bank figures (A-06).
- **Why it matters:** a supervisor's "under which entity's rule?" question.
- **Fix:** download 12 CFR 50 and add one paragraph stating which entity each constraint represents.
- **Tag:** FILL.

### N6. GA-1 / R3 (no NII-down limit) now has Verified US supervisory and literature support, which the gap-fill summary understates
- **Evidence:**
  - reg_checklist l.102 ("The design omission departs from practice", Verified);
  - SR 10-1 p. 5 and p. 9, and SR 12-2 FAQ 7 (rows 52, 54);
  - lit_matrix rows 29 and 30 (holding reserves raises exposure to rate falls);
  - the row 34 summary, which nonetheless says "None contradicts a design choice".
- **Fix:**
  - The reporting-only variant (worst ΔNII next to worst ΔPV per frozen allocation) is now plainly ADAPT under 10b.
  - The constraint itself stays with the user (R3), and the R3 brief should cite these rows.
  - Correct the row 34 wording in the next consolidation.
- **Tag:** no change (RETHINK for the constraint, ADAPT for reporting); the evidence is stronger.

### N7. USB's distance to the Category II trigger is unrecorded
- **Evidence:** row 45 gives 700bn total assets or 75bn cross-jurisdictional activity; bank_profile records no USB consolidated total assets or cross-jurisdictional activity.
- **Why it matters:** the infeasible Category II case (sensitivity_summary A-08) is either a near-term risk or a remote one. Without this the paper cannot say which. Transition timing is now citable (252.31(a)(2); 249.30(d), row 48).
- **Fix:** bank-data-extractor records the latest total consolidated assets and any FR Y-15 cross-jurisdictional figure, then checks the Annual Report Category II sentence.
- **Tag:** FILL.

### N8. Housekeeping that will leak into S5
These are all GA-10 class issues for the consolidation pass:
- reg_checklist rows 35-36 and Contradiction 3 are Superseded but not archived;
- model_spec F32 and global_plan l.30 "open" items are now resolvable;
- lit_matrix row 10 (Ihrig, article page) is Verified while full-text row 27 is Unverified;
- lit_matrix row 31 (Jiang) is Unverified;
- bank_profile E2 and R1 are Unverified.

**Tag:** FILL.

## What is now solid (do not redo)
- **US LCR form:** HQLA at least 0.85 times net outflows, and the published ratio at least 1.0, under 12 CFR 249.10(a) and 249.30(c). The US haircuts make the spec's single 50% for Level 2B correct for USB (rows 47, 49; Contradictions 4 and 5).
- **Status of the Basel IRRBB shocks:** no US rule; they enter only as OCC examiner guidance (row 55, Contradiction 6).
- **US IRR expectations:** both earnings and EVE measures, with board-set limits and no numeric limit (rows 52-54).
- **Reg YY buffer conditions:** unencumbered, discounted for market volatility, monetisable, with composition approved quarterly (rows 42-44). These also give the recommendation section (merged #1) a natural quarterly monitoring cadence. That is inference; the rule only sets the approval frequency.
- **Literature support for HTM held fixed and for reporting MTM beside book loss:** Granja, Fuster and Feinstein (rows 28, 32, 33).
- **Post-mortem anchors:** SVB HTM duration, failed internal stress tests, contingency-funding guidance (rows 60-63).
- **Bank-side facts:** hedge notional, pledged totals by quarter, USBNA Fed balances range (H2-H3, E1, E3, R1).

## Web items (retrieved 2026-12-07, search only, not read)
- AOCI proposal still described as a proposal: https://www.jonesday.com/en/insights/2026/04/us-banking-agencies-propose-sweeping-overhaul-of-capital-framework--part-ii-category-iii-and-iv-banking-organizations ; govinfo copy of the FR notice: https://www.govinfo.gov/content/pkg/FR-2026-03-27/pdf/2026-05960.pdf
- LCR reform expected, not issued: https://www.centralbanking.com/regulation/7977452/imminent-us-shake-up-of-lcr-slated-to-include-discount-window ; https://bankingjournal.aba.com/2026/03/regulators-set-sights-on-liquidity-coverage-ratio-reform/
- MBS duration proxies (secondary): https://www.msci.com/research-and-insights/blog-post/managing-against-mbs-indexes-a-duration-perspective ; https://www.ssga.com/uk/en_gb/institutional/etfs/state-street-spdr-portfolio-mortgage-backed-bond-etf-spmb
