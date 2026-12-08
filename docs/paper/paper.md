---
title: "Allocating a Liquidity Buffer Under Rate and Liquidity Stress: A Quantitative Framework Applied to U.S. Bancorp"
author: "TEAM: author names"
date: "December 2026"
header-includes: |
  ```{=typst}
  #show figure: set block(breakable: true)
  ```
---

<!-- Page cites to the 10-Q 2Q26 are printed pages. Draft 2 (S5, 2026-12-07): rewritten after the gap review (docs/review/review_2026-12-07_paper.md) and the accepted decision rule (docs/decision_rule_repositioning.md). Model numbers are double-brace key tokens filled from workspace/outputs/paper_numbers.csv by make paper. Earlier header: Draft 1. Rules: every number comes from workspace/outputs or a Verified memory row, with the file cited in a comment; nothing implies USB runs this model; model figures are never called USB's; thresholds and limits are labeled as our choices (docs/team_decisions.md). Math: LaTeX, multi-letter symbols in \mathrm{}. Render: make paper. Status: Verifier gate check 2026-12-07 (about 175 numbers correct; 19 findings applied by the Lead); gap review pending. -->

# 1. Introduction and research question

A bank's liquidity buffer has two jobs. It must be large enough to meet regulatory liquidity tests, and it must not lose so much value when rates move that it weakens capital or stops being usable as liquidity. Silicon Valley Bank in March 2023 showed what happens when the second job is ignored: its securities were liquid in name but carried large unrealized losses, and selling them turned a funding problem into a capital problem (Federal Reserve 2023).

This paper asks how U.S. Bancorp (USB) could allocate the movable part of its liquidity buffer among three Level 1 assets, namely reserves at the Federal Reserve, Treasury bills and longer Treasury notes, so as to maximize 12-month interest income while (i) keeping the regulatory liquidity coverage ratio (LCR) at or above its requirement, (ii) keeping a stressed coverage measure of our own above a threshold, and (iii) limiting the worst value loss under the six Basel interest-rate shocks to a share of Tier 1 capital. We sweep that share from 0% to 15% and report the whole income-versus-risk frontier, not a single answer. Because USB's existing bonds carry unrealized losses, the answer has two parts that a bank risk team judges separately: how much duration the buffer should hold, and whether to *reposition*, that is, sell low-coupon bonds at a loss and buy back at today's yields. The first part is decided by a loss limit; the second by capital and earn-back.

The question matters because the LCR treats reserves and Treasuries of any maturity as the same Level 1 asset. It therefore fixes how big the buffer must be (the funding side: stressed outflows against the supply of liquid assets) but says nothing about what it should hold (the rate side). We address both: Section 4 profiles USB's funding outflows and the size of its buffer, including the shortfall it would face under the stricter Category II rule, and Sections 5-8 address the mix. Interest-rate risk in the buffer is left to banks and supervisors, and for a Category III bank such as USB no U.S. rule imposes the Basel interest-rate-risk outlier test (Section 3).

Our contribution is a transparent, reproducible single-bank framework built only from public data: a linear program with an income objective, an LCR precondition, a Basel-shock loss cap and a stressed coverage constraint. We freeze its allocations at 31 December 2025 and replay them out of period through the 2026 oil-shock rate rise and the March 2023 bank-stress rate fall. We then turn the results into a risk management proposal: a duration limit, a capital-gated repositioning rule anchored in peer practice, and liquidity triggers, each with a stated justification and an owner. Throughout, the allocations are model outputs. We do not claim that USB runs this model or that any allocation here is USB's policy.

The paper runs as follows. Section 2 places the model in the literature. Section 3 sets out the rules that bind USB. Section 4 profiles USB's liquidity and interest-rate risk. Section 5 presents the model and Section 6 the results. Section 7 validates them out of period. Section 8 gives the proposal, Section 9 the limitations, and Section 10 concludes.

# 2. Literature

<!-- Source: docs/lit_synthesis.md section 5 (Verifier-checked 2026-12-07). Feldberg and Hanson full-text rows Verified 2026-12-07. -->

**The LCR does not pin down composition.** The LCR treats reserves and Treasuries of any maturity as equivalent Level 1 assets, so it constrains the size of a bank's liquid-asset buffer but not its composition. Drehmann and Fu (2026, pp. 7-8) show that a liquidity requirement that non-reserve HQLA can satisfy has no major effect on banks' demand for reserves and may move its satiation point inward. Feldberg (2023, p. 1) makes the practical point for SVB: the LCR "does not distinguish securities by their maturity". <!-- Feldberg full-text row, Verified 2026-12-07. -->

**Composition as a risk-return choice.** Earlier work frames the buffer mix as a risk-return problem. Hałaj (2013, eq. 8, p. 17) maximizes a risk-adjusted return on equity with a basis-point-value shock to securities (eq. 2, p. 11), and finds that the liquidity constraint does not bind (p. 25). Ihrig et al. (2018, Table 2, p. 15) obtain reserve shares from 0% to 79% of HQLA depending on risk aversion. We keep their one-period, risk-indexed structure but replace return variance with the Basel-shock value loss, and we maximize 12-month income.

**Duration is not risk in isolation.** Drechsler, Savov and Schnabl (2018, PDF pp. 2, 4) argue that low-beta deposits make long assets a hedge for banks. Drechsler et al. (2023, PDF p. 2) show that shortening duration protects against deposit-franchise runs but exposes the bank to falling rates. Our loss cap covers only the buffer, so we add an optional limit on earnings exposure to falling rates, anchored at the reported mix, and state that it is our own choice.

**What 2022-23 showed.** Marking bank assets to market cut their value by about 10%, roughly \$2 trillion (Jiang et al. 2023, PDF p. 2). Banks hedged about 6% of assets (Granja et al. 2024, PDF p. 2) and shifted nearly \$1 trillion of securities into held-to-maturity (HTM) (PDF p. 5). Large banks rarely sold bonds trading below book value (Fuster, Paligorova and Vickery 2026, PDF pp. 1-2). This motivates our reinvest-only variant and our reporting of realized losses beside market-value losses. Because selling any HTM security forces the whole HTM portfolio to be reclassified (Feinstein, Hałaj and Søjmark 2024, PDF p. 2), we hold HTM fixed and optimize only reserves and available-for-sale (AFS) Treasuries.

**Liquidity as price risk.** A post-2023 strand argues that liquidity rules should reflect the price risk of long securities. Feldberg (2023, p. 5) lists options such as a penalty for securities that cannot be sold without a loss, or a requirement to hold reserves and short bills for banks with concentrated uninsured deposits. Hanson et al. (2024, p. 28) note that Treasuries count as unlimited HQLA at current market value and that, because a long security may have a lower market value in the bad state, longer-duration securities are, from a social perspective, an inefficient way to back uninsured deposits. Their model favors backing uninsured deposits with bills and reserves (pp. 25, 32), but they judge a strict version unrealistic (p. 28); they suggest tightening the 40% agency-MBS limit and limiting the share of long Treasuries that count as HQLA or, alternatively, a haircut that rises steeply with duration (p. 29). <!-- Feldberg and Hanson full-text rows (+ Hanson correction row), Verified 2026-12-07. --> Feinstein et al. (2024, Remark 5.1, PDF p. 20) model buffers that lose funding capacity under a price shock and treat the shock threshold as a risk-tolerance parameter. Our stressed coverage constraint (Section 5.4) follows this idea.

**Where our model sits.** To our knowledge, and based on a non-systematic search, no published model allocates a buffer across reserves, bills and Treasury tenors under both an LCR floor and a yield-curve-shock value limit. Every approach we found is static, as is ours. Our contribution is a transparent single-bank frontier, not a claim about how any bank manages its buffer.

# 3. Regulatory setting: what binds U.S. Bancorp

<!-- Source: memories/reg_checklist.md rows cited inline; F-ids from memories/model_spec.md table F. -->

**The U.S. LCR binds, at a reduced level.** USB reports that it is a Category III banking organization with less than \$75 billion of weighted short-term wholesale funding (2025 Form 10-K, p. 7). It is therefore subject to the reduced LCR, in which total net cash outflows are multiplied by an outflow adjustment percentage of 85% (12 CFR 249.30(a), Table 1 to 249.30(c); the bank subsidiary has the same treatment under 12 CFR 50.30). The published ratio must still be at least 100% (12 CFR 249.10(a); USB LCR disclosure 4Q25). In formula form, with weighted HQLA $\mathrm{HQLA}_w$ and total net cash outflows $\mathrm{TNCO}$,
$$
\mathrm{LCR} = \frac{\mathrm{HQLA}_w}{\alpha\,\mathrm{TNCO}} \ge 1, \qquad \alpha = 0.85 .
$$
Level 1 assets (reserves and Treasuries) count at full fair value, net of the Regulation D reserve balance requirement; Level 2A assets count at 85% (12 CFR 249.21; Basel LCR30.40-30.43). This is the key fact for our design: swapping reserves for Treasuries of any maturity leaves the LCR unchanged at the moment of the swap. One qualification: the fair value of HQLA that is hedged must be reduced by the outflow that terminating the hedge would cause (12 CFR 249.22(a)(3)), so a hedged Treasury is not quite equivalent to a reserve balance.

**Reg YY adds internal stress tests and a buffer.** Under 12 CFR 252 Subpart D, a Category III holding company must run monthly internal liquidity stress tests over overnight, 30-day, 90-day and one-year horizons, under at least three scenarios, and hold a buffer of highly liquid assets that covers the 30-day stressed net need (252.35(a)-(b)). Senior management must approve the size and composition of the buffer at least quarterly (252.34(c)(6)(iv)). The board must approve a liquidity risk tolerance, the firm must set limits that reflect its capital structure and risk profile, and it must monitor early-warning indicators (252.34(a), (f), (g)). None of these rules sets a number: limit levels are the firm's. Assets used as cash-flow sources must be discounted for credit and market risk (252.35(a)). This is the closest U.S. hook for a stressed, price-sensitive view of the buffer, and it is the basis of our stressed coverage measure (Section 5.4), which is our construct, not the Reg YY test itself.

**Basel IRRBB is a benchmark, not U.S. law.** We found no U.S. rule implementing the Basel interest-rate-risk-in-the-banking-book standard (SRP31): neither 12 CFR 249 nor 12 CFR 252 Subpart D contains interest-rate-risk or economic-value provisions. The six Basel scenarios and the 15%-of-Tier-1 outlier test enter U.S. practice only through OCC examination guidance (OCC Comptroller's Handbook, *Interest Rate Risk*, 2020). The handbook is inconsistent on scope: its narrative refers to banks with \$700 billion or more of assets or \$75 billion of cross-jurisdictional activity (PDF pp. 20, 35, 44), while its examination procedures reach banks with \$250 billion or more of assets or \$10 billion or more of on-balance-sheet foreign exposure (PDF p. 45). USB's bank subsidiary is within the procedures' reach, and near the narrative's \$700 billion line (Section 3, "Category risk"). USB itself manages rate risk within guidelines set by its Asset Liability Management Committee (ALCO) and approved by the board, reviews NII sensitivities monthly, and also models market value of equity (10-K Exhibit 13). The interagency advisory asks banks to use both earnings and economic-value measures (SR 10-1, p. 5; SR 12-2) and to set limits and triggers focused on the volatility of earnings and capital, without prescribing numbers (SR 12-2, FAQ 7). We use the Basel standard as a disciplined benchmark: six scenarios (parallel up and down, steepener, flattener, short rates up and down) with U.S. dollar shock sizes of 200 basis points (bp) parallel, 300bp short and 225bp long (SRP31.90, Table 2), and the outlier threshold of 15% of Tier 1 (SRP31.82-31.84). The outlier test applies to the whole bank; we apply the same scale to the buffer only and label it as our choice.

**Capital treatment of losses.** USB's bank subsidiary has elected to exclude accumulated other comprehensive income (AOCI) from regulatory capital (Call Report RC-R item 3.a, 4Q25)<!-- src: model_spec F22 -->. Unrealized losses on AFS securities therefore do not reduce regulatory capital today, but a sale realizes them and they then do. A 2026 capital proposal would phase AOCI into capital for Category III and IV firms over a five-year transition from the effective date of a final rule (91 FR 15337, Table 1 to section .300; the proposal's illustration assumes a start on 1 January 2027, with full recognition from 2032). If adopted, AFS value losses would reach capital whether or not the bonds are sold, which strengthens the case for a value-loss cap.

**Category risk.** USB's total assets were \$725.9 billion at 30 June 2026 (10-Q 2Q26, p. 30), above the \$700 billion Category II trigger, but average total assets were \$694.7 billion for the second quarter of 2026 (10-Q 2Q26, p. 74). The trigger uses four-quarter averages (12 CFR 252.5), which we have not computed, and the 10-Q makes no category statement. Category II would change two things. First, the outflow adjustment becomes 100%, after a lag: a firm whose percentage rises may keep the lower one until the first day of the third calendar quarter after the increase (12 CFR 249.30(d)(1)). Section 4 sizes the resulting shortfall. Second, and under current law rather than the 2026 proposal, a Category II organization is an advanced approaches institution and may not opt out of AOCI (12 CFR 217.22(b)(2)(i) read with 217.100(b)(1)); USB's 10-K names the same consequence of a move (10-K, Item 1, "Capital Requirements"). The rule text gives no transition for an existing election<!-- src: reg_checklist AOCI 6 rows, Contradiction bullet (Verified); Capital 1 row 133 -->. Unrealized AFS losses would then reach CET1 whether or not the bonds are sold.

# 4. Liquidity and interest-rate risk profile of U.S. Bancorp

<!-- Sources: memories/bank_profile.md (Verified rows), workspace/outputs/usb_lcr_quarterly.csv (Verified), model_spec F09-F23. All figures USB-reported unless labeled. -->

**Liquidity.** USB's average LCR ranged from 106.5% to 109.4% between 1Q24 and 3Q26 (Table 1). In 4Q25 the average weighted HQLA was \$118.656 billion, of which \$108.529 billion was Level 1 and \$10.126 billion weighted Level 2A; total net cash outflows were \$131.123 billion, including a maturity-mismatch add-on of \$2.685 billion; after the 85% adjustment, \$111.455 billion; LCR 106.5% (LCR disclosure 4Q25, lines 1-35). The headroom above the requirement is therefore thin: about \${{lcr.headroom_usd_bn}} billion of HQLA.

**Funding outflows (the demand side).** Weighted 30-day stressed outflows were \${{review.funding.4q25.total_outflows_usd_bn}} billion in 4Q25 and \${{review.funding.3q26.total_outflows_usd_bn}} billion in 3Q26. Unsecured wholesale funding accounts for about half ({{review.funding.4q25.unsecured_wholesale_share}}% in 4Q25: operational deposits {{review.funding.4q25.operational_share}}%, non-operational {{review.funding.4q25.non_operational_share}}%), additional requirements such as committed facilities and derivatives {{review.funding.4q25.additional_requirements_share}}%, retail deposits {{review.funding.4q25.retail_share}}% and secured funding {{review.funding.4q25.secured_share}}%. The mix was stable from 1Q24 to 3Q26 (unsecured wholesale {{review.funding.1q24.unsecured_wholesale_share}}% to {{review.funding.3q26.unsecured_wholesale_share}}%). Retail outflows were flat (\${{review.funding.1q24.retail_usd_bn}} billion in 1Q24, \${{review.funding.3q26.retail_usd_bn}} billion in 3Q26) while total outflows grew, so the retail share fell to {{review.funding.3q26.retail_share}}%.<!-- src: funding_profile.csv; usb_lcr_quarterly.csv; line mapping in MANIFEST.md --> Estimated uninsured deposits at the bank subsidiary were \${{review.uninsured.usd_bn_4q25}} billion, {{review.uninsured.share_4q25}}% of its domestic deposits, at 31 December 2025, and {{review.uninsured.share_2q26}}% at 30 June 2026 (Call Reports, Schedule RC-O Memorandum 2 and Schedule RC item 13.a; bank-level, as the holding company does not disclose a consolidated figure)<!-- src: uninsured_share.csv; bank_profile X4, X5-corrected, X6-corrected -->. Uninsured deposits were the funding that ran at SVB (Section 2), so this share is the natural early-warning indicator for the demand side.

**Buffer size under the stricter rule.** If USB moved to Category II, the 85% adjustment would no longer apply. At 4Q25 averages its HQLA would then cover only {{review.cat2.4q25.lcr_alpha100_pct}}% of net outflows, a shortfall of \${{review.cat2.4q25.shortfall_alpha100_usd_bn}} billion; at 3Q26, {{review.cat2.3q26.lcr_alpha100_pct}}% and \${{review.cat2.3q26.shortfall_alpha100_usd_bn}} billion<!-- src: category2_shortfall.csv; 12 CFR 249.30(c) Table 1 -->. This is a counterfactual computed from USB's disclosed lines, not a USB figure, but it is large relative to the mix decision: a one-off need for about \${{review.cat2.4q25.shortfall_alpha100_usd_bn}} billion of additional HQLA, against \${{reported_mix.gap.base}} billion a year of income at stake between the reported mix and the frontier.

| Quarter end | 3/24 | 6/24 | 9/24 | 12/24 | 3/25 | 6/25 | 9/25 | 12/25 | 3/26 | 6/26 | 9/26 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Average LCR (%) | 109.4 | 107.5 | 106.9 | 106.6 | 108.3 | 108.3 | 107.3 | 106.5 | 107.9 | 107.6 | 109.1 |

: Table 1. USB average LCR, quarterly (USB public LCR disclosures). Outflow adjustment 85% in every quarter.

<!-- usb_lcr_quarterly.csv avg_lcr_pct column; F11. -->

**The movable pool.** At 31 December 2025 USB held \$39.206 billion of cash at the Federal Reserve and other central banks and \$28.770 billion (fair value) of AFS U.S. Treasury and agency securities, with amortized cost \$30.098 billion, weighted-average maturity 4.0 years and yield 2.61% (10-K EX-13, p. 48 and Table 8, p. 29). By maturity, the line holds \$1.725 billion (amortized cost) due within one year, \$20.649 billion in one to five years, \$7.724 billion in five to ten years at the lowest yield (2.30%), and nothing beyond ten years (EX-13 Note 4, p. 80)<!-- src: bank_profile X13 (Verified) -->. Of the AFS line, we read \$4.732 billion as agency debt (it is the Level 2 fair-value portion; the bank subsidiary reports the same amount of agencies), whose LCR level is not disclosed; we hold it fixed. The movable pool is therefore $P = 63.244$ billion, about 53% of weighted HQLA<!-- src: lcr_check.csv; model_spec F33 -->. This figure is provisional: it subtracts a bank-level agency amount (Call Report) from a consolidated line (10-K), and all income, loss and coverage results scale with $P$. The rest of the buffer is fixed for our purposes: AFS mortgage-backed securities (MBS) of \$45.759 billion fair value, and HTM securities of \$76.170 billion amortized cost and \$67.079 billion fair value, almost all MBS (Table 8, p. 29).


**Interest-rate risk.** USB reports earnings sensitivity, not economic value of equity. At 31 December 2025 an immediate 200bp rise would raise net interest income by 0.80% and a 200bp fall would lower it by 1.83%; the ±50bp moves are within 0.1% (10-K EX-13, Table 20, p. 45). A year earlier the down-200 figure was +0.01%, so exposure to falling rates appeared during 2025<!-- src: bank_profile, NII drift row -->. By 30 June 2026 both 200bp moves showed gains (+0.29% up, +0.79% down; 10-Q 2Q26, Table 9, p. 19). The filings give prepayment-adjusted maturities but no durations (Table 8, footnote a), so we assume durations where needed and label them (Section 5).

**Hedges.** USB uses swaps to convert fixed-rate AFS securities to floating (10-Q 2Q26, p. 19). At 31 December 2025, AFS securities with a carrying amount of \$25.062 billion were in fair-value hedges, against pay-fixed swap notional of \$25.154 billion; the asset class of the hedged securities is not disclosed (10-Q 2Q26, derivative notes; EX-13 Note 19, p. 113; bank_profile H1-H4, X9). The cumulative fair-value hedging adjustment on the hedged AFS securities was \$75 million at 31 December 2025 and \$(257) million at 30 June 2026, small against the carrying amounts. Part of the hedging uses the portfolio layer method: of \$20.7 billion of closed portfolios, \$9.2 billion was designated as hedged at 31 December 2025 (EX-13 Note 19, p. 113; 10-Q 2Q26, p. 58)<!-- src: bank_profile X10 (Verified) -->. The hedged amount is about the size of the AFS Treasury book we model as unhedged, so the modelled rate risk of the reported mix, and the cost of selling it, may be overstated. Because the hedged asset class is unknown, we do not choose a hedged share; Section 6.2 reports results across the possible range.

**Capital.** Consolidated Tier 1 capital was \$58.917 billion at 31 December 2025 (CET1 \$51.665 billion; Tier 1 ratio 12.3%) (4Q25 earnings release, capital table; EX-13 Table 1). The CET1 ratio was 10.8% at 31 December 2025 and 30 June 2026, against a requirement of 7.1% (4.5% minimum plus a 2.6% stress capital buffer, in effect until a new requirement takes effect, expected 1 October 2027); USB states no numeric CET1 target beyond exceeding the well-capitalized threshold (Fed large-bank capital requirements, June 2026, Table 1; 10-Q 2Q26, Table 10; 10-K). The bank subsidiary's AOCI was a loss of \$6.789 billion, excluded from its regulatory capital under the opt-out (RC-R items 3, 3.a). Investment securities of \$17.2 billion fair value were pledged at 31 December 2025 (10-Q 2Q26, Note 4, p. 36)<!-- src: bank_profile row E1 (row says Note 3 p.37; Verifier 2026-12-07: Note 4, printed p.36) -->, and the filings do not split encumbrance by asset type.

# 5. Model

<!-- Source: memories/model_spec.md sections 1-6 and 12 (approved); formula provenance in memories/formula_provenance.md (row cited per equation). -->

## 5.1 Decision and data

The decision is the vector $x = (x_R, x_B, x_{T,2}, x_{T,5}, x_{T,10})$ of fair values, in USD billion, held at $t_0 = $ 31 December 2025 in reserves, 3-month bills, and 2-, 5- and 10-year par Treasury bullets, with
$$
\textstyle\sum_i x_i = P = {{inputs.pool_usd_bn}}, \qquad x_i \ge 0 .
$$
HTM securities, all MBS, other HQLA and all liabilities are fixed. Rates come from the Treasury par curve of 31 December 2025 (3-month 3.67%, 2-year 3.47%, 5-year 3.73%, 10-year 4.18%) and the interest rate on reserve balances (IORB) of 3.65% (Treasury and FRED data)<!-- src: model_spec F27 -->. The reported mix $x_0$ places USB's reserves in R, up to \$3.391 billion of the AFS Treasuries in bills (the bank's debt securities maturing within a year, an upper bound) and the rest, \$20.647 billion, in the 5-year bucket. That placement is our assumption (A-01, A-05), not USB's disclosure.

## 5.2 Objective: 12-month accrual income

Each asset earns a 12-month income rate $g_i$:
$$
g_B = \frac{1}{D(1)} - 1, \qquad g_R = g_B + \big(\mathrm{IORB}_0 - y(m_B)\big), \qquad g_{T,M} = y(M),
$$
where $D(t)$ is the discount factor bootstrapped from the par curve $y(t)$. Rolled bills earn the 12-month zero rate because forward factors telescope (Hull 2023, App. B, eq. B.1). Reserves keep their spread over the bill rate (our assumption A-03a; flat IORB is a sensitivity). Treasuries earn their coupon; mark-to-market is excluded from the objective and measured separately. The objective is $\max_x \mathrm{Inc}(x) = \sum_i g_i x_i$. Income rates are {{asset.reserves.income_rate}}% (reserves), {{asset.tbills.income_rate}}% (bills), {{asset.treasuries_2y.income_rate}}%, {{asset.treasuries_5y.income_rate}}% and {{asset.treasuries_10y.income_rate}}% (2-, 5- and 10-year). The flat front end means that only the 5- and 10-year buckets earn materially more than reserves.

Why accrual? For a bank that excludes AOCI from regulatory capital, interest income is what reaches earnings and capital; mark-to-market on AFS bonds goes to AOCI. Accrual is therefore the measure ALCO manages, and USB's own disclosures are NII sensitivities. But accrual is not total return. Under the model's own forward curve, longer bonds are expected to lose in price what they gain in coupon, so the frontier's extra accrual is a bet that the term premium is positive (Section 6.1 reports both). At the freeze date, two standard estimates put the 10-year term premium at 0.75 percentage points (Adrian, Crump and Moench, NY Fed) and 0.57 points (Kim and Wright, Federal Reserve Board): positive and below one point, but model-dependent; by 30 June 2026 the two estimates had swapped order at every tenor<!-- src: lit_matrix "TERM PREMIUM at the 31 Dec 2025 freeze, corrected"; make acm (workspace/scripts/read_acm.py) -->.

## 5.3 Risk: Basel-shock value loss and the loss cap

For each Basel scenario $s$ the per-dollar value change of asset $i$ uses duration and convexity (Hull 2023, s. 14.6, eq. 14.8):
$$
\mathrm{dPV}_i(s) = -D_i\,\Delta y_i(s) + \tfrac{1}{2} C_i\,\Delta y_i(s)^2 ,
$$
with $D_R = C_R = 0$ and par-bond formulas for bills and notes<!-- src: formula_provenance rows 3-4 -->. The shocked curve follows SRP31.91-31.92, and the shift for each asset is read at its maturity (a labeled departure from Basel's cash-flow-bucket method; we measure its size below). Following the Basel disclosure conventions, value changes are measured on a run-off basis and earnings changes on a constant balance sheet (DIS70.4-70.5). The pool loss is $L(x,s) = -\sum_i x_i\,\mathrm{dPV}_i(s)$, and the loss cap is
$$
L(x,s) \le \frac{\kappa}{100}\,T_1 \quad \text{for all six } s, \qquad T_1 = 58.917,\ \kappa \in [0, 15].
$$
The cap is our portfolio-only analogue of the Basel outlier test (custom, motivated by SRP31.82)<!-- src: formula_provenance loss-cap row -->. A 10-year note loses {{asset.treasuries_10y.loss_parallel_up}}% of its value in the parallel-up scenario, a 5-year note {{asset.treasuries_5y.loss_parallel_up}}% and a bill {{asset.tbills.loss_parallel_up}}%; the worst scenario is parallel up for all notes and short up for bills<!-- src: asset_risk.csv -->. Against full cash-flow repricing on the shocked zero curve, the maturity-point method errs by at most about {{shock.maxgap_10y_pct}}% of price at 10 years and by {{shock.gap_10y_parallel_up_pct}}% in the binding scenario.

## 5.4 Liquidity: the regulatory LCR and stressed coverage

**Regulatory LCR.** Every asset in the pool is Level 1 with a zero haircut, so $\partial\,\mathrm{HQLA}_w/\partial x_i = 1$ for every $i$. With the pool fixed, the LCR does not depend on $x$. It enters the program only as a precondition ($\mathrm{HQLA}_w \ge \alpha\,\mathrm{TNCO}$), which holds at {{lcr.model_4q25_pct}}%, reproducing the published {{lcr.published_4q25}}%. This is the formal version of the point in Section 2: the LCR sets the buffer's size, not its mix.

**Stressed coverage (our construct).** Because HQLA is valued at fair value, a rate shock does move the ratio. We define
$$
\mathrm{SC}(x,s,m) = \frac{\mathrm{HQLA}_w + \Delta\mathrm{PV}(x,s) + \Delta\mathrm{HQLA}_{\mathrm{fix}}(s)}{\alpha\,\big[\mathrm{TNCO} + (m-1)\,O_w\big]} \ \ge\ \theta ,
$$
where $O_w = 140.824$ is weighted outflows, $m$ scales outflows, $\Delta\mathrm{HQLA}_{\mathrm{fix}}$ is the value change of the fixed Level 1 and Level 2A holdings (duration assumed 5 years, A-10, because none is disclosed), and $\theta$ is our threshold (reference 1.00). It is equivalent to a second loss cap with a dollar budget $H(s)$. At $m = 1$ and $\theta = 1$ the binding budget is \${{coverage.theta1.parallel_up.H_usd_bn}} billion in the parallel-up scenario, equivalent to a cap of {{coverage.theta1.parallel_up.implied_cap_pct}}% of Tier 1. At $m = 1.5$ every mix fails (coverage {{lcr.cov_m1_5_pct}}% with no shock), so 1.5x outflows (our own sensitivity) is reported, not imposed. SC charges the full price loss, as if bonds had to be sold. The Basel Committee's review of the 2023 failures notes that the LCR does not distinguish the accounting classification of HQLA and that HTM assets can be monetized by repo (BCBS 2023, p. 30). A bank can instead pledge Treasuries at the discount window at 95-99% of market value, falling with duration (Federal Reserve discount window margins table, effective 1 July 2026), so SC is a sale-based upper bound on lost liquidity value.

**Break-even outflow multiplier.** For any allocation we report
$$
m^*(x) = \min_s \Big[\,1 + \frac{\mathrm{HQLA}_w^s(x)/\alpha - \mathrm{TNCO}}{O_w}\Big],
$$
the multiple of weighted outflows at which stressed coverage falls to 100% (custom)<!-- src: formula_provenance R5 row -->. Without a shock, $m^*_0 = {{switch.V0.m_star_0.cap0}}$ for every allocation. Liquidity therefore ranks allocations only through their price risk. Because the worst scenario is a rate rise applied together with scaled outflows, $m^*$ is a combined rate-and-funding stress, the kind Reg YY's combined scenario asks for (252.35(a)(3)), although our two stresses are not linked behaviorally.

## 5.5 The linear program and its variants

Maximize $\mathrm{Inc}(x)$ subject to the budget, six loss-cap rows and, optionally, six coverage rows, solved with HiGHS via `scipy.optimize.linprog` for $\kappa = 0, 0.5, \dots, 15$. Shadow prices on the cap rows give the income gained per extra USD billion of allowed loss. Four switches address objections raised in our internal review:<!-- src: model_spec §12 -->

- **R2 reinvest-only.** Existing AFS Treasuries cannot be sold: each bucket's holding in $x_0$ is a lower bound. Base frontier points sell the whole AFS Treasury book; this switch shows what keeping it costs.
- **R3 NII-down limit.** Earnings loss under a 200bp fall may not exceed that of $x_0$. The anchor is ours.
- **R4 total-return objective.** Replace accrual with the 12-month holding-period return on an unchanged curve.
- **R5** adds $m^*$ to every row (no allocation change).

The variants are V0 base, V1 = R2, V2 = R3, V3 = R4, V4 = R2 + R3 and V5 = R2 + R3 + R4. Every allocation was computed on the 31 December 2025 snapshot and frozen by SHA-256 hash before any replay (Appendix A).

# 6. Results

<!-- Sources: frontier_base.csv, frontier_theta.csv, reported_mix.csv, sensitivity_summary.csv, switching_points.csv, frontier_returns.csv, pool_duration.csv, docs/switch_tables.md, frontier_switches.csv, repositioning.csv, repositioning_split.csv. All numbers are double-brace key tokens (workspace/outputs/paper_numbers.csv). -->

## 6.1 The duration decision: the base frontier

The base frontier is a straight line (Figure 1). At a zero cap the pool is all reserves and earns \${{frontier.base.income.cap0}} billion a year. Each extra percentage point of Tier 1 allowed as loss moves about \${{frontier.base.reserves_moved_per_cap_point}} billion from reserves into 10-year notes and adds about \${{frontier.base.income_per_cap_point}} billion of accrual income; the shadow price is {{frontier.base.shadow_cap.cap5}} per USD billion of allowed parallel-up loss. Income reaches \${{frontier.base.income.cap5}} billion at a 5% cap, \${{frontier.base.income.cap10}} billion at 10% and \${{frontier.base.income.cap15}} billion at 15%. The cap binds up to 15%, because the whole pool in 10-year notes would cost {{asset.treasuries_10y.all_in_cap_pct_tier1}}% of Tier 1 in the parallel-up scenario.

Only reserves and 10-year notes are held because the 10-year note earns the most income per unit of worst-case loss ({{asset.treasuries_10y.income_per_unit_loss}}, against {{asset.treasuries_5y.income_per_unit_loss}} for 5-year notes, {{asset.tbills.income_per_unit_loss}} for bills and {{asset.treasuries_2y.income_per_unit_loss}} for 2-year notes). With one binding scenario, a linear program holds at most two assets. The 10-year note is also the longest bucket we offer, so the corner is partly a product of the menu.

![Base frontier: 12-month accrual income of the pool against the loss cap, without and with stressed coverage at 100%. The reported mix (assumed placement) is marked. Model output, not USB figures.](fig_frontier.png){width=78%}

**Accrual is not total return.** Under the 31 December 2025 forward curve, the 12-month total return of the frontier is almost flat: \${{review.ret.V0.tr_fwd.cap3}}, \${{review.ret.V0.tr_fwd.cap5}} and \${{review.ret.V0.tr_fwd.cap10}} billion at caps of 3, 5 and 10%, against accrual of \${{review.ret.V0.income.cap3}}, \${{review.ret.V0.income.cap5}} and \${{review.ret.V0.income.cap10}} billion. The extra accrual from duration is earned only if rates rise by less than the forwards imply. If instead the curve stays where it is, total return does rise with duration: \${{review.static.x0.tr_static}} billion for the reported mix against \${{review.static.V0.cap5.tr_static}} and \${{review.static.V0.cap10.tr_static}} billion at caps of 5 and 10%<!-- src: tr_static_vs_fwd.csv -->. The two curves bound the outcome; which one is closer is the term-premium question. Pool duration rises from {{review.dur.x0}} years for the reported mix to {{review.dur.V0.cap5}} years at a 5% cap and {{review.dur.V0.cap10}} at 10%.

**Stressed coverage flattens the frontier early.** With $\theta = 1$, coverage binds from a {{sens.base_cov1.coverage_binds_from_cap}}% cap: the allocation stops at \${{frontier.cov1.w_reserves.cap5}} billion of reserves and \${{frontier.cov1.w_treasuries_10y.cap5}} billion of 10-year notes, with income \${{frontier.cov1.income.cap5}} billion at every higher cap. This depends on the assumed 5-year duration of the fixed holdings (A-10).

**The reported mix is close to the frontier on accrual.** Placed in our buckets (all AFS Treasuries in 5 years; A-01, A-05), the reported mix $x_0$ earns \${{reported_mix.income.base}} billion with a worst loss of {{reported_mix.worst_loss_pct.base}}% of Tier 1. The frontier at the same loss earns \${{reported_mix.frontier_income.base}} billion, a gap of \${{reported_mix.gap.base}} billion ({{reported_mix.gap_pct.base}}%). Under the alternative placement (one third in 2 years) the gap is {{reported_mix.gap_pct.third2y}}%; with all in 10 years the mix sits on the frontier. These are model figures on our placement, not USB's. On the combined rate-and-funding stress, the reported mix's break-even outflow multiplier is $m^* = {{review.mstar.base_5y.m_star}}$ under the base placement, {{review.mstar.split_2y_5y.m_star}} under the 2y/5y placement and {{review.mstar.all_10y.m_star}} with all in 10 years; the parallel rise binds in each<!-- src: x0_m_star.csv -->. In two of three placements, a parallel 200bp rise at regulatory outflow weights would leave our stressed coverage just under 100%. The margin is smaller than the placement uncertainty, so we report this as a near-miss to monitor, not a finding that USB's buffer is short.

**Sensitivity.** If IORB stays flat at 3.65% instead of following the curve, all-reserves income rises from \${{sens.base.income_0}} billion to \${{sens.iorb_flat.income_0}} billion, and the first maturity that out-earns reserves moves from {{switching.path_a.first_maturity}} to {{switching.path_b.first_maturity}} years. With a single longer bucket of 2 years, the cap stops binding at {{sens.bucket2y.kappa_star}}%; with 7 years at {{sens.bucket7y.kappa_star}}%. The ranking of reserves against longer Treasuries is the main assumption-driven result.

## 6.2 The repositioning decision

Every base frontier point sells the whole AFS Treasury book (\${{frontier.base.sold_treasuries.cap5}} billion, realized-loss upper bound \${{frontier.base.realized_loss_ub.cap5}} billion). That combines two trades a risk team would judge separately: a **coupon reset** (sell low-coupon bonds, buy back the same maturities at market yield) and a **duration add-on** (move from the reported mix toward the frontier). Table 2 separates them.

| | Realized loss (USD bn) | Loss, % of CET1 | Extra income (USD bn/yr) | Earn-back (years) | Extra worst Basel loss (USD bn) |
|---|---|---|---|---|---|
| Coupon reset, full book, 5y placement | {{review.split.base_5y.full.loss}} | {{review.split.base_5y.full.loss_pct_cet1}} | {{review.split.base_5y.full.pickup}} | {{review.split.base_5y.full.earnback}} | 0 |
| Coupon reset, 20% tranche | {{review.split.base_5y.t20.loss}} | {{review.split.base_5y.t20.loss_pct_cet1}} | {{review.split.base_5y.t20.pickup}} | {{review.split.base_5y.t20.earnback}} | 0 |
| Coupon reset, full, 2y/5y placement | {{review.split.split_2y_5y.full.loss}} | {{review.split.split_2y_5y.full.loss_pct_cet1}} | {{review.split.split_2y_5y.full.pickup}} | {{review.split.split_2y_5y.full.earnback}} | 0 |
| Duration add-on to the 5% cap point | 0 | 0 | {{review.split.addon.income_market.cap5}} | n/a | {{review.split.addon.worst_loss.cap5}} |
| Duration add-on to the 10% cap point | 0 | 0 | {{review.split.addon.income_market.cap10}} | n/a | {{review.split.addon.worst_loss.cap10}} |

: Table 2. Repositioning split into a coupon reset and a duration add-on. Pre-tax; realized loss is an upper bound (line-average loss rate on every bond sold); extra income for the coupon reset is on a proceeds basis (fair value reinvested at market yield, minus the book income given up, amortized cost times book yield) and on a market basis for the duration add-on; earn-back = realized loss / extra income, which is unchanged by tax if both are taxed at the same rate. Model output; source files in Appendix A.

<!-- src: repositioning_split.csv -->

A coupon reset does not create value: before tax and costs, selling at fair value and buying back at market leaves the portfolio's economic value unchanged, and the higher coupon repays the realized loss over the bonds' remaining life. What it changes is the timing of reported income and capital, and, under the AOCI opt-out, when the loss reaches regulatory capital. That is why banks judge it on capital and earn-back. In our model the 12-month forward total return of keeping and of resetting the base-placement book is the same (\${{review.reset.base_5y.full.tr_fwd_keep}} billion), while the first-year book result of a full reset, extra income less the realized loss, is USD {{review.reset.base_5y.full.book_pnl_year1}} billion<!-- src: reset_forward_return.csv -->. Four results follow. First, the coupon reset earns back in {{review.split.base_5y.full.earnback}} years under our base placement ({{review.split.split_2y_5y.full.earnback}} under the 2y/5y placement). On a line-average loss rate the earn-back does not depend on tranche size, but that is an artifact of averaging. Second, USB's disclosed maturity buckets (Section 4) give very different earn-backs: {{review.bucket.le1y.earnback}} years for the \${{review.bucket.le1y.cost}} billion due within a year, {{review.bucket.1_5y.earnback}} years for the \${{review.bucket.1_5y.cost}} billion in one to five years, and {{review.bucket.5_10y.earnback}} years for the \${{review.bucket.5_10y.cost}} billion in five to ten years, where the loss is {{review.bucket.5_10y.loss_pct_cost}}% of cost<!-- src: bucket_earnback.csv; line-level figures including agency debt -->. These cover the whole "Treasury and agencies" line, including agency debt we otherwise hold fixed, and use the Treasury curve for both, so they are indicative rather than Treasury-only. The peer habit of selling the lowest-yielding lots first would sell the five-to-ten-year bucket early, the worst choice here. Third, the duration add-on is a separate bet: at a 5% cap it adds \${{review.split.addon.income_market.cap5}} billion a year of accrual for \${{review.split.addon.worst_loss.cap5}} billion more worst-case loss. Fourth, the draft-style "market-yield payback" ({{review.repos.V0.payback_market.cap5}} years at 5%) misstates the case for selling, because it credits the retained bonds at market rather than at their 2.61% book yield. Mercer Capital (2023, p. 4) defines earn-back as the equity hit divided by the after-tax earnings uplift. We measure the uplift as the income on the proceeds actually reinvested minus the book income given up; crediting the full amortized cost at market would assume cash the sale does not raise.

**Hedges change the reported mix's risk, not the decision.** If part of the \$25.062 billion of hedged AFS securities is the pool's Treasuries, that part reprices like a floating asset. Attributing 0, 50% and 100% of the hedged amount to them (capped at the pool's Treasuries) cuts the reported mix's worst Basel loss from {{review.hedge.base_5y.bills.h0.worst_loss_pct_tier1}}% to {{review.hedge.base_5y.bills.h50.worst_loss_pct_tier1}}% and {{review.hedge.base_5y.bills.h100.worst_loss_pct_tier1}}% of Tier 1, lowers accrual from \${{review.hedge.base_5y.bills.h0.accrual}} billion to \${{review.hedge.base_5y.bills.h100.accrual}} billion, and leaves forward total return unchanged at \${{review.hedge.base_5y.bills.h0.tr_fwd}} billion<!-- src: hedged_share_band.csv; convention: hedged notional reprices like bills, no swap spread or basis -->. The hedged share is undisclosed, so this is a range, not an estimate. Any hedging makes the reported mix safer than our unhedged figures show.

**What peers do.** U.S. banks that ran loss-sale repositionings in 2023-25 framed them as capital decisions: Synovus kept CET1 within its 10.0-10.5% target after a loss of about \$275 million, Comerica stayed above its 10% strategic target, Truist financed the loss from the gain on an insurance-unit sale, and Key from an equity investment by Scotiabank. Earn-backs were disclosed rather than required: about 1, 2.1, 3.27 and 3 years at smaller banks and about 5 years at Synovus; a 2023 industry sample ran 1-2.8 years. Trades were partial: 5-57% of AFS in one sample, about one fifth on average (lit_matrix REPOSITIONING 1-8). USB itself lists repositioning losses among its notable items for 4Q22 (\$399 million), 2Q23 (\$22 million) and 4Q23 (\$118 million) (1Q26 earnings call presentation, notes to slides 45-46). It attributes a decline in first-half 2026 noninterest income in one segment primarily to losses from repositioning a portion of the portfolio (10-Q 2Q26, p. 24); net securities losses were \$35 million in 1Q26 and \$49 million in 2Q26 (1Q26 and 2Q26 earnings releases; 10-Q 2Q26, p. 37)<!-- src: bank_profile X7 (Verified), X7-corrected (Verified), X8-locator-corrected; X8 no-amount/no-earn-back claims confirmed by Verifier 2026-12-07 -->. Partial repositioning is therefore part of USB's revealed practice. USB disclosed neither the amount sold in 2026 nor an earn-back, and did not label the 2026 losses a notable item, so our gate cannot be applied to its trade directly.

**Variants.** The reinvest-only variant (V1) keeps the existing bonds and is feasible from a {{switch.V1.lowest_cap}}% cap; at 5% it earns \${{switch.V1.income.cap5}} billion by holding \${{switch.V1.w_reserves.cap5}} billion of reserves, the \${{switch.V1.w_treasuries_5y.cap5}} billion of 5-year notes and \${{switch.V1.w_treasuries_10y.cap5}} billion of 10-year notes. The NII-down limit (V2) matters only at low caps; once the bonds are held it adds nothing (V4 = V1). The total-return objective (V3) prefers bills to reserves but changes income very little.

> **Authors' choice (D1).** <!-- TEAM DECISION D1: keep one of the two sentences below. --> *Option (a):* We present the reinvest-only variants without the coverage constraint and report coverage through $m^*$. *Option (b):* We present them at a 95% coverage threshold. Either way the threshold is our modelling choice, not a USB limit or a regulatory requirement. Under base assumptions the model scores the reported mix at {{reported_mix.sc_min_m1_pct.base}}% stressed coverage ({{reported_mix.sc_min_m1_pct.third2y}}% or {{reported_mix.sc_min_m1_pct.all10y}}% under other placements), so under the base placement a 100% threshold admits no allocation that keeps the existing bonds.

## 6.3 Extension: the whole AFS buffer, including agency MBS

<!-- Sources: frontier_mbs.csv, frontier_mbs_2023.csv, mbs_summary.csv, replay_mbs.csv, replay_mbs_2023.csv, mbs_replay_summary.csv, mbs_replay_tr_basis.csv, mbs_dividend_check.csv; model_spec §13 (A-16 to A-19); bank_profile MBS-1 to MBS-7; lit_matrix Fuster row; reg_checklist MBS-1 to MBS-8. -->

The base pool leaves out USB's \${{mbs.pool.afs_mbs_fv_usd_bn}} billion of AFS agency MBS (EX-13 Note 4, p. 79). Here we add them as holdings that can be sold but not increased, which raises the pool to \${{mbs.pool.p_mbs_usd_bn}} billion. Three inputs are assumptions:

- **LCR level (A-16).** USB does not disclose the LCR level of each security, so we spread its reported Level 1 and Level 2A amounts over all its agency MBS, AFS and HTM, in proportion to fair value. That gives \${{mbs.x0.l1_usd_bn}} billion of Level 1, \${{mbs.x0.l2a_usd_bn}} billion of Level 2A (counted at 85%) and \${{mbs.x0.nonhqla_usd_bn}} billion treated as non-HQLA. The non-HQLA remainder stands in for the \$17.2 billion of securities USB reports as pledged (Note 4, p. 79).
- **Shock response (A-17).** Effective duration ({{mbs.pool.duration_used}} years) and negative convexity come from Fuster, Paligorova and Vickery (2026, Table A.4). These are 2020-23 averages over the bank portfolios in the Federal Reserve's FR Y-14Q data, not USB's book.
- **Yield (A-18).** The 30-year mortgage rate at 31 December 2025 ({{mbs.pool.mortgage30us_pct}}%) less a 0.65-point servicing and guarantee-fee wedge, giving {{mbs.pool.g_mbs_pct}}%.

Two new rows enforce the LCR and the Level 2 cap of 12 CFR 249.21(d)(1). The rule deducts excess Level 2 assets from HQLA rather than forbidding them, so our hard row is the stricter form. Every input is data dated on or before 31 December 2025, with one qualification: the Fuster et al. averages cover 2020-23, but the version of the paper we use is dated 2026. The MBS allocations were hashed before any replay code existed (Appendix A).

**Most of the buffer's rate risk sits in the MBS.** In the parallel-up shock the AFS MBS alone lose {{mbs.x0.mbs_worst_loss_pct_tier1}}% of Tier 1. With the Treasury pool, the reported buffer loses {{mbs.x0.pool_worst_loss_pct_tier1}}%, against {{reported_mix.worst_loss_pct.base}}% for the Treasury pool alone. The 4% ceiling in Table 5 was set for the Treasury pool and does not carry over: a loss limit means nothing without the pool it applies to.

**A tight cap forces MBS sales, which cost income and capital.** At a 3% cap the model sells \${{mbs.M0.cap3.mbs_sold}} billion of MBS and earns \${{mbs.M0.cap3.income}} billion, against \${{mbs.x0.income_usd_bn}} billion for the reported mix. The realized loss is \${{mbs.M0.cap3.realized_loss}} billion, of which \${{mbs.M0.cap3.realized_loss_mbs}} billion is on MBS (loss rate {{mbs.pool.realized_loss_rate_pct}}% of fair value). At 5% it sells \${{mbs.M0.cap5.mbs_sold}} billion and earns \${{mbs.M0.cap5.income}} billion. From a {{mbs.M0.min_cap_keeps_all_mbs}}% cap upward, all MBS are kept. Allowing purchases of new MBS (A-19) helps only at the 10% cap, where the model buys \${{mbs.M_BUY.cap10.mbs_bought}} billion and earns \${{mbs.M_BUY.cap10.gain}} billion a year more than the reported mix.

The liquidity rows never bind. The lowest LCR on the frontier is {{mbs.frontier.min_lcr_pct}}%, and the Level 2 cap has at least \${{mbs.frontier.min_l2_slack_usd_bn}} billion of room, because reserves and Treasuries supply ample Level 1. The MBS's LCR treatment therefore does not move the allocation; the loss cap does. The three MBS sleeves share a yield and a shock, so how sales split among them is not determined. We report totals only.

Sales at a 5% cap depend on the shock assumptions:

- With zero convexity the model sells \${{mbs.sens.M_C0.cap5.mbs_sold}} billion.
- One year more duration raises sales to \${{mbs.sens.M_Dp1.cap5.mbs_sold}} billion; one year less cuts them to \${{mbs.sens.M_Dm1.cap5.mbs_sold}} billion.
- The Level 2A split and the yield wedge do not change sales.

Selling pledged MBS would first require substitute collateral, which the model ignores.

| | 2026 drift | 2026 oil | 2026 full | 2023 stress |
|---|---|---|---|---|
| Cap 3% | {{mbs.r26.drift.M0.cap3.net_minus_x0}} | {{mbs.r26.oil.M0.cap3.net_minus_x0}} | {{mbs.r26.full.M0.cap3.net_minus_x0}} | {{mbs.r23.stress.M0.cap3.net_minus_x0}} |
| Cap 5% | {{mbs.r26.drift.M0.cap5.net_minus_x0}} | {{mbs.r26.oil.M0.cap5.net_minus_x0}} | {{mbs.r26.full.M0.cap5.net_minus_x0}} | {{mbs.r23.stress.M0.cap5.net_minus_x0}} |
| Cap 10% | {{mbs.r26.drift.M0.cap10.net_minus_x0}} | {{mbs.r26.oil.M0.cap10.net_minus_x0}} | {{mbs.r26.full.M0.cap10.net_minus_x0}} | n/a |
| Cap 10%, purchases allowed | {{mbs.r26.drift.M_BUY.cap10.net_minus_x0}} | {{mbs.r26.oil.M_BUY.cap10.net_minus_x0}} | {{mbs.r26.full.M_BUY.cap10.net_minus_x0}} | {{mbs.r23.stress.M_BUY.cap10.net_minus_x0}} |
| MBB total-return basis, cap 5% | {{mbs.tr.r26.drift.M0.cap5.net_minus_x0}} | {{mbs.tr.r26.oil.M0.cap5.net_minus_x0}} | {{mbs.tr.r26.full.M0.cap5.net_minus_x0}} | {{mbs.tr.r23.stress.M0.cap5.net_minus_x0}} |

: Table 3. MBS extension: net return (accrual plus mark-to-market) of the frozen allocations minus that of the reported mix, USD billion. MBS are marked with iShares MBB closes (unadjusted for dividends) and accrue at the A-18 yield. The last row instead uses MBB's total return (price change plus dividends). Windows as in Table 4; 2023 is curve-only on the 31 December 2025 pool. At a 10% cap in 2023 no constraint binds, so there is no row. Model output, not USB figures.

<!-- src: mbs_replay_summary.csv, mbs_replay_tr_basis.csv -->

**Replay.** The replay shows the same pattern as the base model. The MBS-aware allocations trail the reported mix before the oil shock, while yields fell. They lead it in the oil window, while yields rose. Over the full 2026 window they lead by \${{mbs.r26.full.M0.cap10.net_minus_x0}} to \${{mbs.r26.full.M_BUY.cap10.net_minus_x0}} billion (Table 3). Against all six subjects, though, the oil-window ranks are only {{mbs.r26.oil.M0.cap3.rank_vs_bench}} to {{mbs.r26.oil.M0.cap10.rank_vs_bench}} of {{mbs.r26.oil.M0.cap5.n_bench}}: all bills and all reserves did better. In the March 2023 stress the reported mix kept its MBS through the rally and the low-cap allocations had sold them, so those allocations trail.

The MBS shock model is a rough guide. In the oil window, at a 5% cap, it predicted an MBS value change of USD {{mbs.r26.oil.M0.cap5.mbs_mtm_predicted}} billion against a realized USD {{mbs.r26.oil.M0.cap5.mbs_mtm_realized}} billion: the predicted loss was {{mbs.r26.oil.M0.cap5.pred_over_realized}} times the realized one. In the 2023 stress it erred the other way.

**The yield assumption flatters the reported mix.** Over the full 2026 window MBB paid distributions at {{mbs.div.full.annualized_yield_pct}}% a year, against our {{mbs.pool.g_mbs_pct}}%. On the reported holding, our accrual exceeds MBB's dividends by \${{mbs.div.full.gap_usd_bn}} billion. The reported mix holds the most MBS, so it gains most from this. On MBB's total return, the 5%-cap allocation's full-window lead over the reported mix rises to \${{mbs.tr.r26.full.M0.cap5.net_minus_x0}} billion.

The extension does not change the decision rule. It changes the size of the risk and the definition every limit must carry. The part of the buffer the base model held fixed carries most of its rate risk, and it is the part a tight cap would sell first.

# 7. Validation

<!-- Sources: replay_windows.csv (all three 2026 windows), docs/s4_tables.md, docs/switch_tables.md, limit_utilization.csv, usb_comparison.csv. -->

We use three kinds of test. *In-sample:* every allocation is chosen on the 31 December 2025 snapshot under the six Basel shocks. *Out-of-period:* the frozen allocations are replayed, without re-optimizing, through realized 2026 rates. *Out-of-sample:* the same rules are applied to a different balance sheet and curve, USB National Association's 4Q22 position, and replayed through March 2023. Positions are contractual: notes bought at par on the freeze date, bills rolled at realized yields, reserves earning daily IORB.

**2026: three windows.** The oil-shock window starts on 27 February 2026, a date we chose after the shock was known. We therefore also report the window from the freeze date (Table 4). Ranks are among 17 allocations.

| Allocation | 31 Dec-27 Feb | 27 Feb-30 Jun (oil) | 31 Dec-30 Jun (full) |
|---|---|---|---|
| All bills | {{review.net.drift.all_bills}} ({{review.rank.drift.all_bills}}) | {{review.net.oil.all_bills}} ({{review.rank.oil.all_bills}}) | {{review.net.full.all_bills}} ({{review.rank.full.all_bills}}) |
| All reserves | {{review.net.drift.all_reserves}} ({{review.rank.drift.all_reserves}}) | {{review.net.oil.all_reserves}} ({{review.rank.oil.all_reserves}}) | {{review.net.full.all_reserves}} ({{review.rank.full.all_reserves}}) |
| Reported mix $x_0$ (our placement) | {{review.net.drift.x0}} ({{review.rank.drift.x0}}) | {{review.net.oil.x0}} ({{review.rank.oil.x0}}) | {{review.net.full.x0}} ({{review.rank.full.x0}}) |
| Base optimum, 5% cap | {{review.net.drift.V0.cap5}} ({{review.rank.drift.V0.cap5}}) | {{review.net.oil.V0.cap5}} ({{review.rank.oil.V0.cap5}}) | {{review.net.full.V0.cap5}} ({{review.rank.full.V0.cap5}}) |
| Base optimum, 10% cap | {{review.net.drift.V0.cap10}} ({{review.rank.drift.V0.cap10}}) | {{review.net.oil.V0.cap10}} ({{review.rank.oil.V0.cap10}}) | {{review.net.full.V0.cap10}} ({{review.rank.full.V0.cap10}}) |
| Reinvest-only, 5% cap | {{review.net.drift.V1.cap5}} ({{review.rank.drift.V1.cap5}}) | {{review.net.oil.V1.cap5}} ({{review.rank.oil.V1.cap5}}) | {{review.net.full.V1.cap5}} ({{review.rank.full.V1.cap5}}) |
| Total-return objective, 3% cap | {{review.net.drift.V3.cap3}} ({{review.rank.drift.V3.cap3}}) | {{review.net.oil.V3.cap3}} ({{review.rank.oil.V3.cap3}}) | {{review.net.full.V3.cap3}} ({{review.rank.full.V3.cap3}}) |

: Table 4. Net return (accrued income plus mark-to-market), USD billion, with rank of 17 in parentheses. Frozen 31 December 2025 allocations. Model output; source files in Appendix A.

The ranking depends on the window. Before the shock, when yields fell, the duration-heavy optima led. Over the oil window, when yields rose (2-year from 3.38% to 4.14%, 10-year from 3.97% to 4.44%), all bills and all reserves led and the optima fell to the lower half, the 15% cap last: the reinvest-only point at 5% returned {{review.net.oil.V1.cap5}} billion net. Over the full window the 5% base optimum beat the reported mix ({{review.net.full.V0.cap5}} against {{review.net.full.x0}} billion), but more duration did worse, and the short allocations still ranked first and second. No allocation wins in every window; the reported mix ranks between 5th and 14th of 17 across the three windows.

**Realized losses against the caps.** This is a comparison, not a limit test. Realized rate losses stayed well inside each allocation's cap: the 5% base optimum used {{review.limit.V0.oil_pct_tier1.cap5}}% of Tier 1 in the oil window, {{review.limit.V0.oil_over_cap.cap5:pct0}}% of its cap; the reinvest-only point used {{review.limit.V1.oil_pct_tier1.cap5}}%. The caps bound instantaneous Basel shocks, which are larger than the 2026 moves, so this confirms the cap is conservative rather than tested at its edge.

**Out of sample: March 2023 (yields fell).** On USB National Association's 4Q22 balance sheet the reported-mix benchmark (our placement; a model replay, not USB's result) returned \${{replay.mar23_actual.net.reported_mix}} billion over 28 February-31 March 2023, against \${{replay.mar23_actual.net.all_reserves}} billion for all reserves; with Union Bank added, \${{replay.mar23_union.net.reported_mix}} against \${{replay.mar23_union.net.all_reserves}} billion. On the inverted 2022 curve the optimizer chose all bills from a 1% cap, so this test checks the benchmarks and the loss predictor more than the optimizer's mix.

**Loss predictor.** For bond-heavy allocations the predicted rate effect is within {{replay.oil.pred_err_pct.cap5}}% of the realized one for the 5% optimum and {{replay.oil.pred_err_pct.reported_mix}}% for the reported mix in the oil window, and about {{replay.mar23_actual.pred_err_pct.reported_mix}}% in March 2023. Bills are the exception, since they mature and roll within the window.

**Regulatory and USB metrics.** From 4Q25 to 2Q26 USB's published LCR rose {{usb.lcr.change_4q25_2q26.usb_pp}} points; the model's buffer-only MTM effect on the reported mix is {{usb.lcr.change_4q25_2q26.model_pp}} points. The model's buffer-only NII effect (±\${{usb.nii.4q25.p200.model_usd_bn}} billion at ±200bp, full pass-through) is far larger than USB's whole-bank sensitivity, because deposits, loans and hedges offset it. These are context, not validation. USB's AFS Treasury and agency line was essentially unchanged at 30 June 2026 (cost \$30.120 billion, fair value \$28.755 billion; 10-Q 2Q26, Table 4), consistent with, but not evidence for, the policy below.

# 8. Risk management proposal

<!-- Decision rule accepted by the user 2026-12-07 (docs/decision_rule_repositioning.md); alternative levels for the team in docs/team_decisions.md D2. All levels are the authors' proposals. -->

**Answer to the research question.** Under the stated constraints, the income-maximizing policy that a risk team could defend is: keep the reported mix's duration, **reposition opportunistically in tranches when a capital-and-earn-back gate is met**, and add duration only within a board-approved buffer loss limit. The case against adding duration rests on what was known on 31 December 2025: the extra accrual is matched by an expected price decline under the forward curve, so it is a bet that the term premium is positive (Section 6.1). The 2026 replays do not decide it: duration lost over the oil window and won over the full window (Section 7). Repositioning raises reported net interest income without adding rate risk, but it does not add economic value: it trades capital today for earnings later. Its earn-back today ({{review.split.base_5y.full.earnback}} years under our base placement, a model figure) is at the slow end of peer practice.

**Limits and triggers (authors' proposals; levels set by the board and ALCO under 12 CFR 252.34).** <!-- TEAM: alternative levels in docs/team_decisions.md D2. -->

| Tier | Metric | Limit or gate | Trigger (early warning) | Justification |
|---|---|---|---|---|
| Size | Published LCR | 100% (rule) | below {{lcr.min_avg}}%, the lowest of the last 11 quarters | 12 CFR 249.10; 252.34(f) early-warning indicators |
| Funding | Uninsured share of bank deposits | report quarterly | rise of 2 points from 31 Dec 2025 ({{review.uninsured.share_4q25}}%) | 12 CFR 252.34(g)(2)(i) funding-concentration limits; SVB; level ours |
| Size | Category II readiness: HQLA shortfall at 100% outflows | report quarterly | four-quarter average assets within \$25 billion of \$700 billion | 12 CFR 252.5; shortfall \${{review.cat2.4q25.shortfall_alpha100_usd_bn}} billion at 4Q25 |
| Mix | Buffer worst Basel loss, % of Tier 1 (Treasury pool) | 4% (ceiling, not a target) | 3.5% | reported mix uses {{reported_mix.worst_loss_pct.base}}% (unhedged); with the AFS MBS added it uses {{mbs.x0.pool_worst_loss_pct_tier1}}%, so the level holds only for this pool (Section 6.3); coupon resets add no loss, and roll-down lowers it ({{review.drift.base_5y.2026-06-30.repriced.worst_loss_pct_tier1}}% by 30 Jun 2026), so the margin is room for a curve move, not for adding duration; OCC 15% whole-bank scale |
| Mix | Stressed coverage (worst scenario, $m=1$) | report <!-- D1 (a) --> or 95% <!-- D1 (b) --> | fall of 1 point from 31 Dec 2025 ({{reported_mix.sc_min_m1_pct.base}}%) | our construct; A-10 sensitive |
| Mix | Break-even outflow multiplier $m^*$ | report | fall of 0.01 from 31 Dec 2025 ({{review.mstar.base_5y.m_star}}, base placement) | combined rate-and-funding stress |
| Repositioning | Pro forma CET1 ratio after the loss | at least 10% | n/a | peer targets 10.0-10.5% (Synovus), 10% (Comerica); USB {{review.cet1.unadjusted.t0}}% (reported 10.8%) |
| Repositioning | Earn-back of each tranche (proceeds basis) | at most 3 years | reviewed quarterly | peer disclosures 1-3.3 years at smaller banks, about 5 at Synovus; sample 1-2.8 years |
| Repositioning | Tranche size | about one fifth of the AFS Treasury book | n/a | peer average; USB's own small trades |
| Repositioning | Hedges on lots sold | hedge unwind gain or loss counted in the loss | n/a | 12 CFR 249.22(a)(3); \$25.1 billion of AFS in fair-value hedges, cumulative adjustment \$75 million at 31 Dec 2025 |

: Table 5. Proposed limits, gates and triggers. Size limits act on the amount of HQLA; mix limits act on duration; the repositioning gate acts on capital. All levels are the authors' proposals, not USB limits or regulatory requirements.

Today the gate is not met under our base placement: the earn-back is {{review.split.base_5y.full.earnback}} years against 3 ({{review.split.split_2y_5y.full.earnback}} under the 2y/5y placement, {{review.split.all_10y.full.earnback}} with all in 10 years, a placement USB's disclosed buckets rule out). By bucket, only the \${{review.bucket.le1y.cost}} billion due within a year passes ({{review.bucket.le1y.earnback}} years), and it would mature within the year anyway. The one-to-five-year bucket is close at {{review.bucket.1_5y.earnback}} years, inside the 1-3.3 years peers disclosed, and the five-to-ten-year bucket is far off at {{review.bucket.5_10y.earnback}} years. We apply the gate to each tranche on its own: selling the short and middle buckets together shows {{review.tranche.lowest_earnback_first.step2_1_5y.cum_earnback}} years only because the near-free short bucket pulls the average down, and bundling to clear a threshold is what a gate should prevent. The capital gate is met at every step: selling the whole line would take the CET1 ratio from {{review.cet1.unadjusted.t0}}% to {{review.cet1.full_sale_x13_line.t0}}% before tax ({{review.cet1.full_sale_x13_line.t21}}% after a 21% tax), and selling the one-to-five-year bucket alone changes the CET1 ratio by {{review.cet1.bucket_1_5y.chg_bp_t0}} basis points before tax<!-- src: bucket_earnback.csv, pro_forma_cet1.csv; RWA held constant; opt-out regime -->. So the binding condition is earn-back, and the decision turns on its level: at a 3.5-year gate the one-to-five-year bucket would pass. The gate opens as yields rise or bonds roll toward maturity, or if the team accepts a longer earn-back as Synovus did (docs/team_decisions.md, D2).

**Owner and process.** ALCO owns the mix limits and the repositioning gate. Treasury runs the calculation monthly alongside the Reg YY stress tests. Senior management approves the buffer's size and composition at least quarterly (252.34(c)(6)(iv)), and the board's Risk Management Committee approves the risk tolerance (USB's existing governance; 10-K Exhibit 13). A trigger goes to ALCO with a proposed action. A mix-limit breach is remedied by letting bills mature into reserves and pausing reinvestment into notes, not by forced sales. A size trigger is remedied by adding HQLA (term funding, slower loan growth), since the mix cannot move the LCR. Contingency funding follows the 2023 interagency addendum: test discount-window access and pre-pledge Treasuries (SR 10-6, revised 2023).

**Next-quarter monitoring.** Each quarter, recompute with the new curve and balance sheet: the LCR against its trigger (107.6% at 2Q26 and 109.1% at 3Q26); the Category II shortfall (\${{review.cat2.3q26.shortfall_alpha100_usd_bn}} billion at 3Q26); the buffer's worst Basel loss, pool duration, stressed coverage and $m^*$; the repositioning earn-back; and realized against predicted MTM as in Section 7. Model governance follows SR 26-2 (2026), which asks for ongoing monitoring against established performance thresholds: here, a prediction error above 10% of the realized rate effect for bond-heavy allocations triggers a model review (our threshold). If the 2026 AOCI proposal is adopted, or if USB becomes Category II (Section 3), AFS losses reach capital whether or not bonds are sold. The capital gate then no longer separates selling from holding, the capital argument against repositioning weakens, and the loss limit should be set against CET1 as well.

# 9. Limitations

- **Portfolio-only.** The loss cap covers the movable pool (\${{inputs.pool_usd_bn}} billion, a provisional figure), not the whole balance sheet. The deposit-franchise hedge (Drechsler et al. 2018, 2023) is outside the model; the NII-down limit is a partial proxy. A whole-bank duration gap needs deposit durations we do not have.
- **Hedges.** About \$25 billion of AFS securities are in fair-value hedges of undisclosed asset class. Our headline reported-mix risk and repositioning losses treat the Treasuries as unhedged; Section 6.2 gives the range across hedged shares, with no swap spread or basis risk.
- **Funding behavior.** Outflows are the regulatory weighted figures, scaled as our own sensitivity. There are no deposit betas, no run dynamics (Jiang et al. 2023; Feinstein et al. 2024) and no behavioral link between rate shocks and outflows.
- **Static, one period, narrow menu.** No rebalancing within the year. In the base, MBS, agency debt and hedges are held fixed. Section 6.3 adds the AFS agency MBS on assumed LCR levels (A-16), cross-bank average durations (A-17) and a mortgage-rate yield proxy (A-18); HTM MBS stay fixed. the 10-year bucket is the longest offered, which matches USB's AFS Treasury and agency book, with nothing beyond ten years (EX-13 Note 4, p. 80). Reserves may have payment value the model ignores (Drehmann and Fu 2026; Ihrig et al. 2018).
- **Assumed inputs.** Durations of the fixed holdings (A-10), the placement of USB's Treasuries (A-01, A-05) and the reserve-rate path (A-03) are ours, and each changes reported results. The realized loss is an upper bound and pre-tax. Our bill amount for the reported mix (\$3.391 billion, A-05) is an upper bound that exceeds USB's disclosed AFS Treasury and agency holdings due within one year (\$1.701 billion fair value; EX-13 Note 4). Capping bills at that line raises the reported mix's worst loss from {{bills.base_5y.base_a05.worst_loss_pct_tier1}}% to {{bills.base_5y.x13_le1y_fv.worst_loss_pct_tier1}}% of Tier 1 and moves $m^*$ from {{bills.base_5y.base_a05.m_star}} to {{bills.base_5y.x13_le1y_fv.m_star}}; the income gap to the frontier barely changes (\${{bills.base_5y.base_a05.gap_usd_bn}} to \${{bills.base_5y.x13_le1y_fv.gap_usd_bn}} billion)<!-- src: x0_bills_cap.csv; frozen x0 kept (user decision 2026-12-08, option a) -->. Our reported-mix risk is, if anything, slightly understated.
- **Data mixing.** LCR figures are quarterly averages of holding-company values; securities and reserves are point-in-time, partly bank-level.
- **Validation.** Three 2026 windows and one 2023 episode are directional evidence, not a statistical test; the oil window's start was chosen after the event. The IORB day count is not confirmed (act/365 used).
- **Regulatory status.** USB's category may change. A capital proposal that would recognize AOCI is pending (91 FR 15332). Press reports indicate an LCR review that could give credit for discount-window capacity, which would bear on the stressed-coverage argument. Federal Register searches on 7 December 2026 found no such proposal and no final rule on either<!-- src: reg_checklist "Discount window 8 CORRECTION: rule or proposal status, saved search" (Verified); inputs/regulations/dw_lcr_search_2026-12-07/ -->.

# 10. Conclusion

The LCR fixes the size of USB's liquidity buffer but not its mix, and on size USB's margin is thin: about \${{lcr.headroom_usd_bn}} billion above the reduced requirement, and a \${{review.cat2.4q25.shortfall_alpha100_usd_bn}} billion shortfall if the full Category II rule applied. The mix is an interest-rate risk decision with two parts. On duration, a transparent linear program shows that more accrual is available only by holding 10-year notes, and that this extra income is a term-premium bet with an almost flat expected total return under the forward curve. Out of period it was lost when rates rose and earned when they first fell, which is what a bet looks like. On repositioning, selling low-coupon bonds and buying back at market raises reported income without adding rate risk; before tax and costs it leaves economic value roughly unchanged, so it is a trade of capital today for earnings later, which peers accepted when the earn-back was short; for USB's book under our assumptions it is {{review.split.base_5y.full.earnback}} years today. We therefore propose keeping the reported mix's duration, repositioning in tranches when a CET1 and earn-back gate is met, and governing both with board-set limits and early-warning triggers. These are our proposals; the model is ours, not USB's.

# References

<!-- Build from memories/lit_matrix.md rows and inputs/regulations; Verifier to check each entry. -->

Bank Director (2025). Banks reposition securities portfolios. 21 March.

Basel Committee on Banking Supervision. *Basel Framework*: LCR20, LCR30, LCR40 (in force 15 Dec 2019); SRP31, SRP98 (in force 1 Jan 2026, published 16 Jul 2024); DIS70.

Basel Committee on Banking Supervision (2023). *Report on the 2023 banking turmoil*. October.

Board of Governors of the Federal Reserve System (2023). *Review of the Federal Reserve's Supervision and Regulation of Silicon Valley Bank*. 28 April.

Comerica Inc. (2025). Fourth quarter 2024 earnings presentation, 22 January.

Drechsler, I., Savov, A. and Schnabl, P. (2018). Banking on deposits: maturity transformation without interest rate risk. NBER Working Paper 24582.

Drechsler, I., Savov, A., Schnabl, P. and Wang, O. (2023). Deposit franchise runs. NBER Working Paper 31138.

Drehmann, M. and Fu, X. (2026). Hard to shift, easy to reshape: central bank reserve demand and frictions. BIS Working Paper 1372.

Federal Reserve: Board of Governors (2026). Large bank capital requirements, June; stress capital buffer letter to U.S. Bancorp, 4 February; SR 26-2, Revised Guidance on Model Risk Management, 17 April. Federal Reserve discount window, securities valuation and margins table, effective 1 July 2026. SR 10-6, Interagency Policy Statement on Funding and Liquidity Risk Management (revised 1 August 2023), with the July 2023 interagency addendum on contingency funding.

Feinstein, Z., Hałaj, G. and Søjmark, A. (2024). The not-so-hidden risks of 'hidden-to-maturity' accounting: on depositor runs and bank resilience. arXiv 2407.03285 (v3, 5 August 2026).

Feldberg, G. (2023). Lessons from applying the liquidity coverage ratio to Silicon Valley Bank. Yale School of Management, Program on Financial Stability, 27 March.

Fuster, A., Paligorova, T. and Vickery, J. (2026). Underwater: strategic trading and risk management in bank securities portfolios. Federal Reserve Bank of Philadelphia Working Paper 25-31 (October 2025, revised July 2026).

Granja, J., Jiang, E., Matvos, G., Piskorski, T. and Seru, A. (2024). Book value risk management of banks: limited hedging, HTM accounting, and rising interest rates. NBER Working Paper 32293.

Hałaj, G. (2013). Optimal asset structure of a bank: bank reactions to stressful market conditions. ECB Working Paper 1533.

Hanson, S., Ivashina, V., Nicolae, L., Stein, J., Sunderam, A. and Tarullo, D. (2024). The evolution of banking in the 21st century: evidence and regulatory implications. *Brookings Papers on Economic Activity*, Spring.

Hull, J. C. (2023). *Risk Management and Financial Institutions*, 6th ed. Wiley.

Ihrig, J., Kim, E., Kumbhat, A., Vojtech, C. and Weinbach, G. (2018). How have banks been managing the composition of high-quality liquid assets? Finance and Economics Discussion Series 2017-092r1 (revised 31 January 2018).

Jiang, E., Matvos, G., Piskorski, T. and Seru, A. (2023). Monetary tightening and U.S. bank fragility in 2023: mark-to-market losses and uninsured depositor runs? NBER Working Paper 31048.

KeyCorp (2024). Form 8-K, 9 September; third quarter 2024 earnings release.

Mercer Capital (2023). *Bank Watch*, November (securities repositioning).

Office of the Comptroller of the Currency (2020). *Comptroller's Handbook: Interest Rate Risk*. March.

Smaller-bank repositioning releases (2024): Bank of Marin Bancorp, The First Bancshares, SR Bancorp, Union Bankshares (Form 8-K exhibits).

Synovus Financial Corp. (2024). Form 8-K and mid-quarter update, 6 May.

Truist Financial Corp. (2024). Form 8-K, Exhibit 99.1, 7 May.

U.S. regulations: 12 CFR Part 249 (Regulation WW, LCR); 12 CFR Part 50 (OCC LCR); 12 CFR 252.5 and Subpart D (Regulation YY); 12 CFR 217 and 12 CFR 3 (capital); SR 10-1 (Interagency Advisory on Interest Rate Risk Management, 2010); SR 12-2 (IRR FAQs); 91 FR 15332 (capital proposal, 27 March 2026).

U.S. Bancorp. 2025 Form 10-K (Exhibit 13); Form 10-Q for 30 June 2026; Q4 2023 and Q4 2025 earnings releases; public LCR disclosures 1Q24-3Q26. U.S. Bank N.A. Call Reports (FFIEC 031), 4Q22-2Q26.

# Appendix A. Reproducibility

All tables and figures are generated by Python scripts in `workspace/scripts` from public inputs in `inputs/`. One command, `make all`, rebuilds every output; the run is deterministic (HiGHS, no randomness): a clean-clone rerun on 6 December 2026 reproduced the CSV outputs byte for byte, and a full rerun on 7 December 2026, after the switch variants were added, left every committed output unchanged. Each output file has a row in `workspace/outputs/MANIFEST.md` giving its command, inputs and meaning; `make check-outputs` enforces this. Allocations used in the replays were frozen before any replay, and their SHA-256 hashes are recorded in `memories/global_plan.md` and checked by `validate.check_freeze` on every run. Every formula cites Hull (2023), a named regulatory or academic source, or is labeled custom (`memories/formula_provenance.md`). The test suite (`make test`, 212 tests) checks the formulas against textbook and Basel worked examples.

Model numbers in the text are not typed: the Markdown source holds tokens (registry keys in double braces, such as `frontier.base.income.cap5`), and `make paper` fills them from `workspace/outputs/paper_numbers.csv`, which records each value's source file, row and column; an unknown token stops the build. Facts quoted from filings and rules are cited in the text. Table 6 maps sections to the files they draw on; all output files are in `workspace/outputs` unless a path is given.

| Section | Source files |
|---|---|
| 3. Regulatory setting | `memories/reg_checklist.md`; `inputs/regulations/` (12 CFR 249, 50, 252; SR 10-1, SR 12-2; OCC handbook; 91 FR 15332) |
| 4. USB profile | `usb_lcr_quarterly.csv`, `lcr_check.csv`, `funding_profile.csv`, `category2_shortfall.csv`; `memories/bank_profile.md`; `memories/model_spec.md` (facts F09-F33) |
| 5. Model | `memories/model_spec.md` §1-6, §12; `memories/formula_provenance.md`; `asset_risk.csv`, `shock_check_summary.csv`, `coverage_budgets.csv` |
| 6.1 Duration decision | `frontier_base.csv`, `frontier_theta.csv`, `reported_mix.csv`, `sensitivity_summary.csv`, `switching_points.csv`, `a10_band.csv`, `frontier_returns.csv`, `pool_duration.csv`, `fig_frontier.png` |
| 6.2 Repositioning | `frontier_switches.csv`, `frontier_switches_095.csv`, `switch_summary.csv`, `docs/switch_tables.md`, `repositioning.csv`, `repositioning_split.csv`, `docs/team_decisions.md`; peer sources in `memories/lit_matrix.md` (REPOSITIONING rows) |
| 6.3 MBS extension | `frontier_mbs.csv`, `frontier_mbs_2023.csv`, `mbs_summary.csv`, `replay_mbs.csv`, `replay_mbs_2023.csv`, `mbs_replay_summary.csv`, `mbs_replay_tr_basis.csv`, `mbs_dividend_check.csv`; `memories/model_spec.md` §13; `inputs/market_data/fred_MORTGAGE30US.csv`, `mbb_daily_yahoo.csv` |
| 7. Validation | `replay_windows.csv`, `limit_utilization.csv`, `replay_results.csv`, `replay_2023_results.csv`, `replay_2023_actual_*_results.csv`, `replay_switches*.csv`, `usb_comparison.csv`, `docs/s4_tables.md`, `docs/s4_analysis.md`, `fig_replay_2023.png` |
| 8. Proposal | `docs/decision_rule_repositioning.md`, `docs/team_decisions.md` (D1, D2), `repositioning_split.csv`, `category2_shortfall.csv`, `reported_mix.csv`; Sections 6-7 files |
| 2, 9. Literature, limitations | `docs/lit_synthesis.md`; `memories/lit_matrix.md`; PDFs in `inputs/papers/` |

: Table 6. Where the numbers come from.
