# Gap report: paper draft 1 (docs/paper/paper.md, baseline c65a221; written 2026-12-07)

Gap Analyst, clean context. This file replaces the S0-S4 gap report (baseline 2dc13e2). Earlier reviews are kept in `review_2026-12-07.md` and `gap_recheck_2026-12-07.md`. Row IDs (P, R, B, M, X, V, S, L, Q) refer to `docs/review/claim_evidence_matrix.md`.

**Scope and limits:**
- I read the paper against the spec s2 question, `context/brief.txt` and `context/gradingRubric.md`. I weighted Sections 1, 5, 6, 7 and 8 most heavily.
- I did not re-check numbers. Every number below is quoted from a repo file named beside it; none was computed.
- "Inference" marks my reasoning. Web items were found by search on 2026-12-07. I did not read them, so each is labelled "exists, not read".

## Ranked findings (most damaging first)

### 1. By the model's own forward curve, the frontier's "income" gain is almost entirely expected mark-to-market, and the paper never says so
- **Gap:** The objective credits notes with their coupon and excludes expected price change. The total return under the 31 Dec 2025 forward curve (`tr_fwd`, already computed) is nearly flat along the frontier, but it is absent from the paper.
- **Why it matters:**
  - Modelling soundness (30%): "appropriateness of modeling assumptions ... validity of results".
  - Problem formulation (20%): the professor asked to "maximize profit".
  - Rows M2, M8, X1, X3, L2. Sections 5.2, 6.1 and 10 all present accrual as the thing maximised.
- **Evidence:**
  - `workspace/outputs/frontier_switches.csv`, V0 rows (lines 2, 12, 32):

    | cap | accrual income | tr_fwd |
    |---|---|---|
    | 0% | 2.1882 | 2.1882 |
    | 5% | 2.3330 | 2.1923 |
    | 15% | 2.6225 | 2.2003 |

  - `memories/model_spec.md` s12 R4: under the forward convention, tr_fwd "equals 1/D(1) - 1 for bills and Treasuries (no-arbitrage identity)".
  - Paper Sec. 5.5 uses only the **static-curve** total return (R4/V3).
  - Inference: the frontier is an accounting frontier. Its slope buys term premium only to the extent forwards overstate future rates. The oil-window result (optima lose on net return, Table 3) is what this predicts when rates rise.
- **Suggested fix:**
  - Report tr_fwd beside accrual income in Sec. 6.1 (one column; the data exist).
  - Add one paragraph to Sec. 5.2 defending accrual as the relevant measure for an AOCI opt-out bank: NII is what reaches earnings and regulatory capital, and MTM goes to AOCI (F22).
  - State plainly that the income pickup is a bet that the curve's term premium is positive, not a free gain.
  - Consider renaming "income-maximizing" in Sec. 10 to "accrual-maximizing".
- **Tag:** ADAPT (reporting and wording; the evidence is the model's own Verified output). Changing the objective itself would be RETHINK.

### 2. USB hedges about as much AFS as the whole AFS Treasury book, and the paper ignores it, so x0's risk, the sale analysis and the recommendation may be misstated
- **Gap:** The paper never mentions the AFS fair-value hedges. That leaves three open questions:
  - the modelled risk of the reported mix (3.03% of Tier 1);
  - the cost of "selling the whole AFS book", which would require de-designating swaps;
  - the "near-efficient" verdict.

  The U.S. LCR also has an explicit rule for hedged HQLA that the paper does not cite.
- **Why it matters:**
  - Practicality (30%): "real-world applicability". This is a practitioner's first question.
  - Modelling soundness (30%).
  - Rows B2, B6, P3, M5, X3, S1.
- **Evidence:**
  - `memories/bank_profile.md` H2-H4 (Verified), at 31 Dec 2025:
    - hedged AFS carrying amount in fair-value hedges 25,062 USD m;
    - pay-fixed swap notional 25,154 USD m.
  - Inferred AFS Treasuries (Level 1) are 24,038 USD m (bank_profile l.64). The asset class of the hedged AFS is undisclosed (H1, H4).
  - 12 CFR 249.22(a)(3): "The fair value of the eligible HQLA must be reduced by the outflow amount that would result from the termination of any specific transaction hedging eligible HQLA" (`inputs/regulations/ecfr_12cfr249_2026-12-01.txt` l.753).
  - Paper Sec. 9 lists hedges only as "held fixed" in the asset-menu bullet.
  - This was raised before (gap_recheck GA-8/N3, "rank up") and is still not in the paper.
- **Suggested fix:**
  - FILL: download the FY2025 10-K/EX-13 locally (still not held, bank_profile l.133) and search the hedge note for the hedged asset class.
  - ADAPT: add one paragraph to Sec. 4 with the H2-H3 figures. In Sec. 6.1, 6.2 and 8, report x0's worst loss and the sale analysis under a hedged-share band of 0% to 100% of the AFS Treasury line (reporting only, no new constraint).
  - Cite 249.22(a)(3) in Sec. 3. Inference: under it, a hedged Treasury is not fully equivalent to reserves in the LCR when rates fall.
  - Add hedges to the Sec. 9 limitations.
- **Tag:** FILL + ADAPT.

### 3. The "don't sell" evidence (payback of 10.8 years at 5%) compares a capital hit with a duration premium, omits book-yield pickup, and runs against 2023-25 industry practice
- **Gap:** Payback = realized loss / (frontier accrual - x0 accrual), with **both** at market yields (model_spec s2, "market-yield basis").
  - x0's existing bonds actually yield 2.61% (F13).
  - The payback therefore measures only the 5y-to-10y duration premium, not the coupon reset that motivates real repositioning trades.
  - model_spec P4 promised book-basis income as a side metric. It is not in the paper.
- **Why it matters:**
  - Practicality (30%): Sec. 8 recommendation item 2 rests on this number.
  - Logical consistency.
  - Rows X5, P8, S1, L2.
- **Evidence:**
  - frontier_switches.csv `payback_years` 10.789 (cap 5) and 4.089 (cap 10). Paper Table 2.
  - model_spec s2: "Book-yield accrual would reward selling low-coupon bonds simply to raise reported accrual. The book-basis income ... reported as side metrics (section 11, P4)".
  - Counter-practice (exists, not read): S&P Global on U.S. banks' loss-sale repositionings in 2023-25, reinvesting "into higher-yielding securities", e.g. https://www.spglobal.com/market-intelligence/en/news-insights/research/more-banks-bite-the-bullet-reposition-bond-portfolios ; https://www.spglobal.com/market-intelligence/en/news-insights/articles/2024/3/us-banks-still-executing-bond-loss-trades-to-boost-net-interest-margins-income-80709897 ; https://www.spglobal.com/market-intelligence/en/news-insights/research/2025/10/m-and-a-serves-as-catalyst-for-recent-securities-restructurings-at-us-banks
  - Supporting side, already Verified: Fuster et al. (underwater bonds rarely sold; the effect is stronger at opt-out banks); 91 FR 15336 (opt-out banks "often reluctant to sell").
  - Inference: on a book-yield basis the earn-back would be materially shorter. Economically, selling at fair value and buying at market is roughly NPV-neutral before costs. The real cost is the realized-loss hit to regulatory capital under the opt-out, plus any hedge unwind (finding 2).
- **Suggested fix:**
  - ADAPT: report book-basis earn-back (realized loss over book-yield pickup) beside the market-basis payback. Rest "don't sell" on the capital and hedge cost, and on the AOCI proposal (under full recognition the capital argument fades; R5), not on a decade of payback.
  - FILL: one practice source on repositioning earn-back, read, not snippet.
- **Tag:** ADAPT (metric is already in model_spec P4) + FILL. Whether the recommendation survives is for the team (RETHINK only if it flips).

### 4. The proposal breaches its own triggers on day one, and its limit levels have no anchor
- **Gap:** Table 4 has three problems:
  - It sets the m* early-warning at "below 1.0", but at the recommended 5% cap m* = 0.989 (0.999 even at 3%).
  - It sets the stressed-coverage trigger at 100%, but the model scores the reported mix at 99.89%.
  - The 5% limit and 4% trigger are justified only by "the mix uses about 3%". Under the base assumptions, coverage already fails beyond about 3% (Sec. 6.1).
- **Why it matters:**
  - Practicality (30%): "logical consistency, feasibility, effectiveness".
  - SR 10-1 p. 9 says limits should be "neither never breached nor routinely breached" (reg_checklist row 52). Two triggers that are breached from inception fail that test.
  - Rows S2, X2, X7, X8.
- **Evidence:**
  - frontier_switches.csv V0 cap 5 `m_star` 0.98926 (line 12).
  - reported_mix.csv row 1 `sc_min_m1` 0.99887.
  - Paper Sec. 6.2 "Break-even multiplier"; Table 4.
  - docs/team_decisions.md D1 (the threshold was chosen so that the preferred variants are feasible).
  - Inference: a reader will see the thresholds as tuned to fit the recommendation.
- **Suggested fix:**
  - Either re-base the triggers relative to the snapshot (e.g., trigger on a change in m* or SC from the 31 Dec 2025 level), or state that the recommended point starts in the warning zone and say what ALCO does about it.
  - Anchor the loss limit to something external: the OCC 15%-of-Tier-1 whole-bank reference with a stated share for the pool, or bp of pool value (gap_recheck GA-11).
  - Add an NII-down limit level that comes from USB's own "relatively neutral to 50bp" statement (bank_profile l.32).
  - Cite the FDIC OIG case study (reg_checklist row 39: examiners required NII and EVE limits).
- **Tag:** ADAPT (wording and levels are the team's call under D1; the conflict itself is a fact from the files).

### 5. The funding-liquidity (demand) side of the brief is absent although the data are in the repo, and the biggest liquidity risk found (Category II) sits outside the question
- **Gap:** The brief's title is "Funding Liquidity and Interest Rate Risk", and the professor asked for "demand and supply" (spec s1). Against that:
  - Sec. 4 has no funding profile: no outflow composition, no retail versus wholesale, no uninsured share.
  - Liquidity enters the model only through a zero-coefficient precondition and our own price-risk construct.
  - The one finding where funding liquidity bites is that under Category II (alpha = 1) HQLA falls below net outflows. The paper treats it as a contingency in one sentence.
- **Why it matters:**
  - Problem formulation (20%): "appropriate framing of the risk management issue".
  - Practicality (30%).
  - Rows P1, B7, R6, S5, Q4, Q5.
- **Evidence:**
  - `workspace/outputs/usb_lcr_quarterly.csv` carries row_2 to row_20 outflow lines (retail, unsecured wholesale, operational, secured, facilities) for 11 quarters, and none is used.
  - sensitivity_summary.csv "A-08, alpha 1.00 (Category II)": infeasible.
  - Paper Sec. 3: HQLA 118.656 below unadjusted TNCO 131.123.
  - USB says it is preparing for, and is "close to", Category II: 2025 Annual Report and shareholder letter (exists, not read: https://s203.q4cdn.com/711684571/files/doc_financials/2025/ar/2025-Annual-Report_ADA_F.pdf ; https://www.usbank.com/about-us-bank/annual-report/2025/index/shareholder-letter.html).
  - Earlier R5 (review_2026-12-07 #7) was answered only with m*.
- **Suggested fix:**
  - FILL/ADAPT: add a short funding profile to Sec. 4 from the LCR lines already extracted (script-produced shares, not prose arithmetic).
  - Quantify the Category II buffer shortfall by script and make it a second, sized result: "under alpha = 1, the buffer must grow by X before the mix question arises".
  - Optionally add the uninsured-deposit share from the 10-K.
  - Re-frame Sec. 1 so that size (funding side, regime) and mix (rate side) are the two halves of the answer.
- **Tag:** RETHINK (framing; goes to the user). The data and shortfall pieces are FILL/ADAPT.

### 6. Validation shows that rates moved, not that the risk framework worked: there is no limit-utilisation test and no next-quarter run of the proposal
- **Gap:** The replays rank allocations by net return. That ranking is fixed by the direction of rates, which the paper itself concludes. The replays never ask:
  - (a) did realized losses stay within each frozen point's cap budget?
  - (b) what would the Table 4 metrics have read at 31 Mar, 30 Jun and 30 Sep 2026?
  - (c) did USB's actual next-quarter behaviour match the recommendation?

  The "loss predictor accuracy" checks a bullet-pricing identity on moves smaller than the Basel shocks.
- **Why it matters:**
  - Modelling soundness (30%: "validity of results").
  - The brief's "Results Validation": "monitor the actual results of recommended risk management strategies for the next quarter. Compare ... with industry benchmarks or regulatory metrics" (brief l.22-26).
  - Rows V1, V3, V5, S4, Q2, Q3.
- **Evidence:**
  - Paper Sec. 7 "What the replays show".
  - Repo already holds the next-quarter data:
    - 1Q26-3Q26 LCR (usb_lcr_quarterly.csv);
    - 2Q26 AFS Treasury 30,120 / 28,755, essentially unchanged from 31 Dec 2025 (bank_profile l.127);
    - 2Q26 NII sensitivity (Part C);
    - 2Q26 and 3Q26 Call Reports.
  - The earlier GA-7 (rolling backtest) is still open.
- **Suggested fix (ADAPT, within spec goals, new output files only):**
  - Add a limit-utilisation column: realized MTM over the oil window as % of Tier 1 against each cap.
  - Add a "next-quarter monitoring" table: the Table 4 metrics recomputed at 31 Mar and 30 Jun 2026 with that date's curve and USB-reported balances.
  - Add one sentence observing that USB's AFS Treasury line was unchanged at 2Q26 (Observed), labelled as consistent with, not evidence for, the recommendation.
  - Re-label V3 as a pricing check, not validation of the scenario set.
  - A rolling quarterly curve-only backtest remains the stronger fix if time allows (cut-order permitting).
- **Tag:** ADAPT.

### 7. Stressed coverage charges the full MTM loss, though U.S. rules and Fed facilities let Treasuries be monetised without sale
- **Gap:** SC assumes buffer value is lost one-for-one with price. Repo, the discount window (Treasuries at "minimal haircut") and 249.22(a)(1) monetisation testing are not discussed. Nor is the pending LCR reform that would credit pre-positioned discount-window collateral.
- **Why it matters:**
  - Modelling soundness (30%).
  - Practicality (30%): a supervisor will ask why a 10y Treasury that can be repoed loses liquidity value.
  - Rows P10, M6, X2, S2, S5.
- **Evidence:**
  - BCBS 2023 report PDF p. 30: HTM assets "can be monetised by repo" (reg_checklist row 57). The file is in References but not cited in the text.
  - 12 CFR 249.22(a)(1)-(2) (local file l.741-751).
  - lit_matrix row 21 (DW/FHLB, snippet).
  - USB borrowing capacity 205,120 USD m (bank_profile l.14).
  - Web (exist, not read):
    - Fed discount-window securities margins table, effective 1 Jul 2026: https://www.frbdiscountwindow.org/generalpages/historical_margins/2026/07012026_securities_table
    - Jefferson, 22 Sep 2026: https://www.federalreserve.gov/newsevents/speech/jefferson20260922a.htm
    - Barr, Sep 2024 (securities' rate and liquidity risk; reserves and Treasury repo as near substitutes): https://www.bis.org/review/r241001b.htm
    - LCR reform still expected, not proposed: https://www.centralbanking.com/regulation/7977452/imminent-us-shake-up-of-lcr-slated-to-include-discount-window ; Treasury remarks: https://content.govdelivery.com/accounts/USTREAS/bulletins/40c6d87
  - The counter-argument, also in the repo: SVB "could not monetise securities quickly" (reg_checklist row 56), and Reg YY requires a volatility discount (252.35(b)(3)(iii)).
- **Suggested fix:**
  - FILL: read the DW margins table and one Fed source. Add a reg_checklist row.
  - ADAPT: in Sec. 5.4 and 9, state that SC is a sale-based upper bound on lost liquidity value, and that a repo or DW route would cut it to the haircut. Optionally add an SC variant that charges the DW haircut instead of MTM.
- **Tag:** FILL + ADAPT.

### 8. The reported-mix placement ignores a disclosed maturity split, and the near-efficiency verdict is close to circular
- **Gap:** x0 puts all 20.647bn of notes in the 5y bucket (A-01/A-05). EX-13 Note 4 gives a maturity split of the AFS Treasury-and-agency line, with 6,894 USD m fair value in 5-10y and nil above 10y (bank_profile l.67, Unverified). The paper itself says the 1.4% gap "reflects our placement assumption as much as USB's choice".
- **Why it matters:**
  - Modelling soundness (30%).
  - S1 item 1 rests on this verdict.
  - Rows M1, X3, S1.
- **Evidence:** reported_mix.csv rows 1-3 (gap 1.378%, 1.457%, 0.006%). bank_profile l.67.
- **Suggested fix:**
  - FILL: Verifier checks the Note 4 maturity rows.
  - ADAPT: build x0 from the disclosed buckets (1-5y and 5-10y), or present the three placements as a band and drop "near-efficient" as a headline. Combine with finding 1, since the verdict is on accrual only.
- **Tag:** FILL + ADAPT.

### 9. Regulatory and entity facts are left half-finished in the text
- **Gap:** Four items:
  - "USB's 2025 Annual Report reportedly says ..." is an unverified claim in a paper.
  - The OCC 250bn exam scope (which covers USB) is called "inconsistent" without saying where USB falls.
  - The AOCI opt-out cited is the bank subsidiary's, while the cap uses consolidated Tier 1.
  - The HTM "unrealized loss of about $9.1 billion" is a subtraction written in the prose, which runs against the anti-goal of LLM-produced numbers.
- **Why it matters:**
  - Documentation (10%).
  - Problem formulation (20%): the regulatory framing.
  - Rows R4, R5, R6, B3.
- **Evidence:**
  - Paper Sec. 3, "Category risk" and "Basel IRRBB" paragraphs.
  - reg_checklist rows 112, 116 (31 Dec 2025 total assets 692,345 USD m) and row 117 (category statement unresolved).
  - F22 (USBNA RC-R).
  - Paper l.71 comment (Verifier check pending).
  - Web: AR and 3Q26 10-Q exist, not read (finding 5 links; https://s203.q4cdn.com/711684571/files/doc_financials/2026/q3/USB-3Q26-10-Q.pdf).
- **Suggested fix:**
  - FILL: bank-data-extractor reads the AR page and the 3Q26 10-Q category text, and the consolidated AOCI election (FR Y-9C or 10-K).
  - Have a script produce the four-quarter average total assets from the 10-Qs.
  - Have a script emit the HTM difference, or drop it and keep the two reported cells.
  - ADAPT wording: "OCC exam procedures name the six scenarios for banks of USB's size (over 250bn)".
- **Tag:** FILL.

### 10. No duration or duration-gap metric, although the brief names it and Sec. 8 promises it
- **Gap:** Sec. 8 monitoring item (iii) is "the pool's duration and the gap to the duration of the funding it backs". No duration-gap definition, number or script exists.
- **Why it matters:**
  - The brief lists "duration gap" as an example risk metric (brief l.24).
  - Practicality (30%): a monitoring item nobody can compute.
  - Rows S4, Q1.
- **Evidence:** grep of `workspace/` for "duration gap" / "deposit": no hits. asset_risk.csv already holds per-asset durations.
- **Suggested fix:**
  - ADAPT: add pool modified duration for each frozen allocation and x0 (from asset_risk.csv weights; script).
  - Either define a pool-versus-30-day-outflow gap or delete the "gap to funding" phrase.
  - Say that a whole-bank duration gap needs deposit durations the paper does not have (DSS 2018).
- **Tag:** ADAPT.

### 11. Literature and regulatory sources held in the repo do no work in the paper; several claims rest on one dated source
- **Gap:** Sources that support nothing in the text:
  - SR 10-6 and the July 2023 contingency-funding addendum;
  - the BCBS 2023 report (References only);
  - DIS70 and SRP98 (References only);
  - the FDIC OIG case study (reg_checklist row 39);
  - BCBS d578.

  "One-period is standard" rests on Halaj 2013 alone. Novelty rests on five web searches.
- **Why it matters:**
  - Documentation (10%).
  - Problem formulation (20%).
  - Matrix sections J and K; rows P5, P6, S3.
- **Evidence:** claim_evidence_matrix.md section J; lit_matrix rows 15-16.
- **Suggested fix:**
  - FILL: cite SR 10-6 and the addendum in Sec. 8 (owner and process, contingency funding, monetisation tests).
  - Cite BCBS 2023 p. 29-30 in Sec. 3 and 5.4.
  - Cite DIS70.4/70.5 for the EVE and NII conventions in Sec. 5.
  - Cite the FDIC OIG case study for two-sided limits.
  - Add one current source for the static single-period form, or soften to "we use a one-period form for tractability, as Halaj (2013) and Ihrig et al. (2018) do".
  - Drop uncited items from References or cite them.
- **Tag:** FILL.

## Three readers: what each would ask that the repo does not answer

**Skeptical bank risk practitioner**
- Are these AFS Treasuries swapped to floating? If 25bn is hedged, your x0 risk and your "sell everything" frontier are wrong. (Finding 2)
- Your payback ignores the book-yield pickup. Why did dozens of banks reposition in 2023-25 if earn-back takes a decade? (Finding 3)
- Your "income" gain is all term premium under your own forwards. What is the expected total return? (Finding 1)
- I would repo the 10-year, not sell it. Why does your coverage measure charge the full MTM? (Finding 7)
- Your early-warning triggers are red on day one. What does ALCO do on Monday? (Finding 4)

**U.S. supervisor**
- 249.22(a)(3) adjusts hedged HQLA. Did you apply it? (Finding 2)
- 252.35(b)(3)(ii) requires the buffer to be unencumbered, and 17.2bn is pledged. Which part? (Matrix R2; the earlier E4 range exists but is unused)
- USB says it is close to Category II. Then your fixed buffer is short. By how much, and by when (249.30(d) transition)? (Finding 5)
- OCC exam procedures cover banks over 250bn. Your bank is inside that scope; say so. (Finding 9)
- Where are the contingency funding plan and the discount-window readiness that SR 10-6 and the 2023 addendum expect? (Finding 11)

**Course professor (rubric and brief)**
- The project is "Funding Liquidity and Interest Rate Risk". Where is funding liquidity: deposits, outflows, demand and supply? (Finding 5; 20%)
- You maximise accrual. Is that profit? (Finding 1; 30%)
- I asked you to monitor the strategy for the next quarter. You have 1Q26-3Q26 data. Where is the run? (Finding 6; 30%)
- The brief names duration gap and industry benchmarks. Where are they? (Findings 10 and 6, Q3)
- Is the recommendation consistent with your own limits table? (Finding 4)

## What is solid (do not redo)
- **LCR form and regime:** HQLA >= 0.85 x TNCO, published LCR >= 100%, from 249.30(c), 249.10(a) and 50.30. USB's inputs come from 11 local disclosures (R1, B1). The zero-coefficient argument for the regulatory LCR row is rule- and literature-backed (P3, M5); add only the hedged-asset caveat.
- **Basel IRRBB status in the U.S.:** a benchmark, not a rule. Shock sizes 200/300/225bp and the 15% threshold are correctly labelled as borrowed (P4, R3, M4).
- **Reg YY anchors** for quarterly approval of buffer composition and the volatility discount (R2).
- **Literature section:** accurately cited and balanced. Deposit-franchise caveat, post-SVB behaviour, HTM fixed, liquidity-as-price-risk (P2, P7-P10). It was Verifier-checked; only additions are needed.
- **Pricing method:** duration-convexity at maturity points, with the error measured against full repricing (M3).
- **No-lookahead discipline:** allocation freeze by hash, enforced in code (M9). In-sample and held-out results are kept separate.
- **Honest labelling throughout:** model figures are never called USB's; assumptions are tagged A-xx; the authors' choices are flagged (D1, Table 4); the comparisons with USB's LCR and NII are called context, not validation (V4).
- **Reinvest-only results and switch tables** (X6, X7), Verifier 426/426.
- **Reproducibility apparatus:** MANIFEST, `make all`, formula provenance and Appendix A (documentation, 10%).
