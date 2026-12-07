---
title: "Allocating a Liquidity Buffer Under Rate and Liquidity Stress: A Quantitative Framework Applied to U.S. Bancorp"
author: "TEAM: author names"
date: "December 2026"
---

<!-- Draft 1 (S5, 2026-12-07). Rules: every number comes from workspace/outputs or a Verified memory row, with the file cited in a comment; nothing implies USB runs this model; model figures are never called USB's; thresholds and limits are labeled as our choices (docs/team_decisions.md). Math: LaTeX, multi-letter symbols in \mathrm{}. Render: make paper. Status: Verifier gate check 2026-12-07 (about 175 numbers correct; 19 findings applied by the Lead); gap review pending. -->

# 1. Introduction and research question

A bank's liquidity buffer has two jobs. It must be large enough to meet regulatory liquidity tests, and it must not lose so much value when rates move that it weakens capital or stops being usable as liquidity. Silicon Valley Bank in March 2023 showed what happens when the second job is ignored: its securities were liquid in name but carried large unrealized losses, and selling them turned a funding problem into a capital problem (Federal Reserve 2023).

This paper asks how U.S. Bancorp (USB) could allocate the movable part of its liquidity buffer among three Level 1 assets, namely reserves at the Federal Reserve, Treasury bills and longer Treasury notes, so as to maximize 12-month interest income while (i) keeping the regulatory liquidity coverage ratio (LCR) at or above its requirement, (ii) keeping a stressed coverage measure of our own above a threshold, and (iii) limiting the worst value loss under the six Basel interest-rate shocks to a share of Tier 1 capital. We sweep that share from 0% to 15% and report the whole income-versus-risk frontier, not a single answer.

The question matters because the LCR treats reserves and Treasuries of any maturity as the same Level 1 asset. It therefore fixes how big the buffer must be but says nothing about what it should hold. Interest-rate risk in the buffer is left to banks and supervisors, and for a Category III bank such as USB no U.S. rule imposes the Basel interest-rate-risk outlier test (Section 3).

Our contribution is a transparent, reproducible single-bank framework built only from public data: a linear program with an income objective, an LCR precondition, a Basel-shock loss cap and a stressed coverage constraint. We freeze its allocations at 31 December 2025 and replay them out of period through the 2026 oil-shock rate rise and the March 2023 bank-stress rate fall. We then turn the results into a risk management proposal with limits, triggers and an owner. Throughout, the allocations are model outputs. We do not claim that USB runs this model or that any allocation here is USB's policy.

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
Level 1 assets (reserves and Treasuries) count at full fair value, net of the Regulation D reserve balance requirement; Level 2A assets count at 85% (12 CFR 249.21; Basel LCR30.40-30.43). This is the key fact for our design: swapping reserves for Treasuries of any maturity leaves the LCR unchanged at the moment of the swap.

**Reg YY adds internal stress tests and a buffer.** Under 12 CFR 252 Subpart D, a Category III holding company must run monthly internal liquidity stress tests over overnight, 30-day, 90-day and one-year horizons, under at least three scenarios, and hold a buffer of highly liquid assets that covers the 30-day stressed net need (252.35(a)-(b)). Senior management must approve the size and composition of the buffer at least quarterly (252.34(c)(6)). Assets used as cash-flow sources must be discounted for credit and market risk (252.35(a)). This is the closest U.S. hook for a stressed, price-sensitive view of the buffer, and it is the basis of our stressed coverage measure (Section 5.4), which is our construct, not the Reg YY test itself.

**Basel IRRBB is a benchmark, not U.S. law.** We found no U.S. rule implementing the Basel interest-rate-risk-in-the-banking-book standard (SRP31): neither 12 CFR 249 nor 12 CFR 252 Subpart D contains interest-rate-risk or economic-value provisions. The six Basel scenarios and the 15%-of-Tier-1 outlier test enter U.S. practice only through OCC examination guidance (OCC Comptroller's Handbook, *Interest Rate Risk*, 2020). The handbook is inconsistent on scope: its narrative refers to banks with \$700 billion or more of assets or \$75 billion of cross-jurisdictional activity (PDF pp. 20, 35, 44), while its examination procedures reach banks with \$250 billion or more of assets or \$10 billion or more of on-balance-sheet foreign exposure (PDF p. 45). The interagency advisory asks banks to use both earnings and economic-value measures (SR 10-1, p. 5; SR 12-2) and to set limits and triggers focused on the volatility of earnings and capital, without prescribing numbers (SR 12-2, FAQ 7). We use the Basel standard as a disciplined benchmark: six scenarios (parallel up and down, steepener, flattener, short rates up and down) with U.S. dollar shock sizes of 200 basis points (bp) parallel, 300bp short and 225bp long (SRP31.90, Table 2), and the outlier threshold of 15% of Tier 1 (SRP31.82-31.84). The outlier test applies to the whole bank; we apply the same scale to the buffer only and label it as our choice.

**Capital treatment of losses.** USB's bank subsidiary has elected to exclude accumulated other comprehensive income (AOCI) from regulatory capital (Call Report RC-R item 3.a, 4Q25)<!-- src: model_spec F22 -->. Unrealized losses on AFS securities therefore do not reduce regulatory capital today, but a sale realizes them and they then do. A 2026 capital proposal would phase AOCI into capital for Category III and IV firms over a five-year transition from the effective date of a final rule (91 FR 15337, Table 1 to section .300; the proposal's illustration assumes a start on 1 January 2027, with full recognition from 2032). If adopted, AFS value losses would reach capital whether or not the bonds are sold, which strengthens the case for a value-loss cap.

**Category risk.** USB's total assets were \$725.9 billion at 30 June 2026 (10-Q 2Q26, p. 30), above the \$700 billion Category II trigger, but average total assets were \$694.7 billion for the second quarter of 2026 (10-Q 2Q26, p. 74). The trigger uses four-quarter averages (12 CFR 252.5), which we have not computed, and the 10-Q makes no category statement. USB's 2025 Annual Report reportedly says it is preparing for Category II; we have not checked that statement against the primary page. Under Category II the outflow adjustment becomes 100%. At 4Q25 average values, weighted HQLA of \$118.656 billion is below unadjusted net outflows of \$131.123 billion (LCR disclosure 4Q25), so the LCR precondition of our model would fail without a larger buffer. We return to this in Sections 8 and 9.

# 4. Liquidity and interest-rate risk profile of U.S. Bancorp

<!-- Sources: memories/bank_profile.md (Verified rows), workspace/outputs/usb_lcr_quarterly.csv (Verified), model_spec F09-F23. All figures USB-reported unless labeled. -->

**Liquidity.** USB's average LCR ranged from 106.5% to 109.4% between 1Q24 and 3Q26 (Table 1). In 4Q25 the average weighted HQLA was \$118.656 billion, of which \$108.529 billion was Level 1 and \$10.126 billion weighted Level 2A; total net cash outflows were \$131.123 billion, including a maturity-mismatch add-on of \$2.685 billion; after the 85% adjustment, \$111.455 billion; LCR 106.5% (LCR disclosure 4Q25, lines 1-35). The headroom above the requirement is therefore thin: about \$7.2 billion of HQLA<!-- src: lcr_check.csv -->.

| Quarter end | 3/24 | 6/24 | 9/24 | 12/24 | 3/25 | 6/25 | 9/25 | 12/25 | 3/26 | 6/26 | 9/26 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Average LCR (%) | 109.4 | 107.5 | 106.9 | 106.6 | 108.3 | 108.3 | 107.3 | 106.5 | 107.9 | 107.6 | 109.1 |

: Table 1. USB average LCR, quarterly (USB public LCR disclosures). Outflow adjustment 85% in every quarter.

<!-- usb_lcr_quarterly.csv avg_lcr_pct column; F11. -->

**The movable pool.** At 31 December 2025 USB held \$39.206 billion of cash at the Federal Reserve and other central banks and \$28.770 billion (fair value) of AFS U.S. Treasury and agency securities, with amortized cost \$30.098 billion, weighted-average maturity 4.0 years and yield 2.61% (10-K EX-13, p. 48 and Table 8, p. 29). Of the AFS line, we read \$4.732 billion as agency debt (it is the Level 2 fair-value portion; the bank subsidiary reports the same amount of agencies), whose LCR level is not disclosed; we hold it fixed. The movable pool is therefore $P = 63.244$ billion, about 53% of weighted HQLA<!-- src: lcr_check.csv; model_spec F33 -->. This figure is provisional: it subtracts a bank-level agency amount (Call Report) from a consolidated line (10-K), and all income, loss and coverage results scale with $P$. The rest of the buffer is fixed for our purposes: AFS mortgage-backed securities (MBS) of \$45.759 billion fair value, and HTM securities of \$76.170 billion amortized cost and \$67.079 billion fair value, almost all MBS (Table 8, p. 29). The HTM book carried an unrealized loss of about \$9.1 billion (cost minus fair value as reported).

<!-- 9.1 = 76,170 - 67,079: VERIFIER check the subtraction against bank_profile 'HTM unrealized loss' row; if not accepted, drop the number and keep the two reported cells. -->

**Interest-rate risk.** USB reports earnings sensitivity, not economic value of equity. At 31 December 2025 an immediate 200bp rise would raise net interest income by 0.80% and a 200bp fall would lower it by 1.83%; the ±50bp moves are within 0.1% (10-K EX-13, Table 20, p. 45). A year earlier the down-200 figure was +0.01%, so exposure to falling rates appeared during 2025<!-- src: bank_profile, NII drift row -->. By 30 June 2026 both 200bp moves showed gains (+0.29% up, +0.79% down; 10-Q 2Q26, Table 9, p. 20). The filings give prepayment-adjusted maturities but no durations (Table 8, footnote a), so we assume durations where needed and label them (Section 5).

**Capital.** Consolidated Tier 1 capital was \$58.917 billion at 31 December 2025 (CET1 \$51.665 billion; Tier 1 ratio 12.3%) (4Q25 earnings release, capital table; EX-13 Table 1). The bank subsidiary's AOCI was a loss of \$6.789 billion, excluded from its regulatory capital under the opt-out (RC-R items 3, 3.a). Investment securities of \$17.2 billion fair value were pledged at 31 December 2025 (10-Q 2Q26, Note 4, p. 36)<!-- src: bank_profile row E1 (row says Note 3 p.37; Verifier 2026-12-07: Note 4, printed p.36) -->, and the filings do not split encumbrance by asset type.

# 5. Model

<!-- Source: memories/model_spec.md sections 1-6 and 12 (approved); formula provenance in memories/formula_provenance.md (row cited per equation). -->

## 5.1 Decision and data

The decision is the vector $x = (x_R, x_B, x_{T,2}, x_{T,5}, x_{T,10})$ of fair values, in USD billion, held at $t_0 = $ 31 December 2025 in reserves, 3-month bills, and 2-, 5- and 10-year par Treasury bullets, with
$$
\textstyle\sum_i x_i = P = 63.244, \qquad x_i \ge 0 .
$$
HTM securities, all MBS, other HQLA and all liabilities are fixed. Rates come from the Treasury par curve of 31 December 2025 (3-month 3.67%, 2-year 3.47%, 5-year 3.73%, 10-year 4.18%) and the interest rate on reserve balances (IORB) of 3.65% (Treasury and FRED data)<!-- src: model_spec F27 -->. The reported mix $x_0$ places USB's reserves in R, up to \$3.391 billion of the AFS Treasuries in bills (the bank's debt securities maturing within a year, an upper bound) and the rest, \$20.647 billion, in the 5-year bucket. That placement is our assumption (A-01, A-05), not USB's disclosure.

## 5.2 Objective: 12-month accrual income

Each asset earns a 12-month income rate $g_i$:
$$
g_B = \frac{1}{D(1)} - 1, \qquad g_R = g_B + \big(\mathrm{IORB}_0 - y(m_B)\big), \qquad g_{T,M} = y(M),
$$
where $D(t)$ is the discount factor bootstrapped from the par curve $y(t)$. Rolled bills earn the 12-month zero rate because forward factors telescope (Hull 2023, App. B, eq. B.1). Reserves keep their spread over the bill rate (our assumption A-03a; flat IORB is a sensitivity). Treasuries earn their coupon; mark-to-market is excluded from the objective and measured separately. The objective is $\max_x \mathrm{Inc}(x) = \sum_i g_i x_i$. Income rates are 3.46% (reserves), 3.48% (bills), 3.47%, 3.73% and 4.18% (2-, 5- and 10-year)<!-- src: asset_risk.csv -->. The flat front end means that only the 5- and 10-year buckets earn materially more than reserves.

## 5.3 Risk: Basel-shock value loss and the loss cap

For each Basel scenario $s$ the per-dollar value change of asset $i$ uses duration and convexity (Hull 2023, s. 14.6, eq. 14.8):
$$
\mathrm{dPV}_i(s) = -D_i\,\Delta y_i(s) + \tfrac{1}{2} C_i\,\Delta y_i(s)^2 ,
$$
with $D_R = C_R = 0$ and par-bond formulas for bills and notes<!-- src: formula_provenance rows 3-4 -->. The shocked curve follows SRP31.91-31.92, and the shift for each asset is read at its maturity (a labeled departure from Basel's cash-flow-bucket method; we measure its size below). The pool loss is $L(x,s) = -\sum_i x_i\,\mathrm{dPV}_i(s)$, and the loss cap is
$$
L(x,s) \le \frac{\kappa}{100}\,T_1 \quad \text{for all six } s, \qquad T_1 = 58.917,\ \kappa \in [0, 15].
$$
The cap is our portfolio-only analogue of the Basel outlier test (custom, motivated by SRP31.82)<!-- src: formula_provenance loss-cap row -->. A 10-year note loses 14.65% of its value in the parallel-up scenario, a 5-year note 8.57% and a bill 0.49%; the worst scenario is parallel up for all notes and short up for bills<!-- src: asset_risk.csv -->. Against full cash-flow repricing on the shocked zero curve, the maturity-point method errs by at most about 1% of price at 10 years and by 0.06% in the binding scenario<!-- src: shock_check_summary.csv -->.

## 5.4 Liquidity: the regulatory LCR and stressed coverage

**Regulatory LCR.** Every asset in the pool is Level 1 with a zero haircut, so $\partial\,\mathrm{HQLA}_w/\partial x_i = 1$ for every $i$. With the pool fixed, the LCR does not depend on $x$. It enters the program only as a precondition ($\mathrm{HQLA}_w \ge \alpha\,\mathrm{TNCO}$), which holds at 106.46%, reproducing the published 106.5%<!-- src: lcr_check.csv -->. This is the formal version of the point in Section 2: the LCR sets the buffer's size, not its mix.

**Stressed coverage (our construct).** Because HQLA is valued at fair value, a rate shock does move the ratio. We define
$$
\mathrm{SC}(x,s,m) = \frac{\mathrm{HQLA}_w + \Delta\mathrm{PV}(x,s) + \Delta\mathrm{HQLA}_{\mathrm{fix}}(s)}{\alpha\,\big[\mathrm{TNCO} + (m-1)\,O_w\big]} \ \ge\ \theta ,
$$
where $O_w = 140.824$ is weighted outflows, $m$ scales outflows, $\Delta\mathrm{HQLA}_{\mathrm{fix}}$ is the value change of the fixed Level 1 and Level 2A holdings (duration assumed 5 years, A-10, because none is disclosed), and $\theta$ is our threshold (reference 1.00). It is equivalent to a second loss cap with a dollar budget $H(s)$. At $m = 1$ and $\theta = 1$ the binding budget is \$1.660 billion in the parallel-up scenario, equivalent to a cap of 2.82% of Tier 1<!-- src: coverage_budgets.csv -->. At $m = 1.5$ every mix fails (coverage 69.3% with no shock)<!-- src: lcr_check.csv -->, so 1.5x outflows (our own sensitivity) is reported, not imposed.

**Break-even outflow multiplier.** For any allocation we report
$$
m^*(x) = \min_s \Big[\,1 + \frac{\mathrm{HQLA}_w^s(x)/\alpha - \mathrm{TNCO}}{O_w}\Big],
$$
the multiple of weighted outflows at which stressed coverage falls to 100% (custom)<!-- src: formula_provenance R5 row -->. Without a shock, $m^*_0 = 1.060$ for every allocation<!-- src: frontier_switches.csv -->. Liquidity therefore ranks allocations only through their price risk.

## 5.5 The linear program and its variants

Maximize $\mathrm{Inc}(x)$ subject to the budget, six loss-cap rows and, optionally, six coverage rows, solved with HiGHS via `scipy.optimize.linprog` for $\kappa = 0, 0.5, \dots, 15$. Shadow prices on the cap rows give the income gained per extra USD billion of allowed loss. Four switches address objections raised in our internal review<!-- src: model_spec §12 -->:

- **R2 reinvest-only.** Existing AFS Treasuries cannot be sold: each bucket's holding in $x_0$ is a lower bound. Base frontier points sell the whole AFS Treasury book, which Section 2 suggests is behaviorally implausible.
- **R3 NII-down limit.** Earnings loss under a 200bp fall may not exceed that of $x_0$. The anchor is ours.
- **R4 total-return objective.** Replace accrual with the 12-month holding-period return on an unchanged curve.
- **R5** adds $m^*$ to every row (no allocation change).

The variants are V0 base, V1 = R2, V2 = R3, V3 = R4, V4 = R2 + R3 and V5 = R2 + R3 + R4. Every allocation was computed on the 31 December 2025 snapshot and frozen by SHA-256 hash before any replay (Appendix A).

# 6. Results

<!-- Sources: frontier_base.csv, frontier_theta.csv, reported_mix.csv, sensitivity_summary.csv, switching_points.csv, docs/switch_tables.md (switch_summary.csv), frontier_switches.csv. -->

## 6.1 The base frontier

The base frontier is a straight line (Figure 1). At a zero cap the pool is all reserves and earns \$2.188 billion a year. Each extra percentage point of Tier 1 allowed as loss moves about \$4 billion from reserves into 10-year notes and adds about \$0.029 billion of income. The shadow price is 0.0491: each extra USD billion of allowed parallel-up loss buys \$0.049 billion of income. Income reaches \$2.333 billion at a 5% cap, \$2.478 billion at 10% and \$2.623 billion at 15%<!-- src: frontier_base.csv -->. The cap binds at every level up to 15%, because putting the whole pool in 10-year notes would cost 15.7% of Tier 1 in the parallel-up scenario<!-- src: asset_risk.csv -->.

Why reserves and 10-year notes only? The 10-year note earns the most income per unit of worst-case loss (0.049, against 0.031 for 5-year notes, 0.029 for bills and 0.003 for 2-year notes)<!-- src: asset_risk.csv -->. With one binding scenario, a linear program holds at most two assets: the riskless one and the best ratio. Bills and 2-year notes earn almost exactly what reserves earn on the 31 December 2025 curve, so they add risk without income.

![Base frontier: 12-month accrual income of the pool against the loss cap, without and with stressed coverage at 100%. The reported mix (assumed placement) is marked. Model output, not USB figures.](fig_frontier.png){width=80%}

**Stressed coverage flattens the frontier early.** With $\theta = 1$, the coverage constraint binds from a 3% cap: the allocation stops at \$51.912 billion of reserves and \$11.332 billion of 10-year notes, with income of \$2.270 billion at every higher cap<!-- src: frontier_base.csv; sensitivity_summary.csv -->. Under base assumptions, liquidity rather than the capital-based loss cap is the binding risk limit beyond about 3% of Tier 1. That conclusion depends on the assumed 5-year duration of the fixed holdings (A-10)<!-- src: a10_band.csv -->.

**The reported mix is close to the frontier.** We place USB's reported reserves and AFS Treasuries in our buckets by assumption (all Treasuries in 5 years, A-01 and A-05). So placed, the reported mix $x_0$ earns \$2.245 billion with a worst loss of 3.03% of Tier 1. The frontier at the same loss earns \$2.276 billion, a gap of \$0.031 billion or 1.4%<!-- src: reported_mix.csv -->. Under the alternative placement (one third of the Treasuries in 2 years) the gap is \$0.033 billion (1.46%). These are model figures, not USB's. If all were 10-year notes, the mix would sit on the frontier. The mix is near-efficient on accrual income. Most of the remaining gap comes from holding 5-year rather than 10-year duration, which reflects our placement assumption as much as USB's choice.

**Sensitivity.** The shape of the frontier depends on what reserves earn. If IORB stays flat at 3.65% instead of following the curve, all-reserves income rises from \$2.188 billion to \$2.308 billion, and the first maturity that out-earns reserves moves from 1.05 to 4.15 years<!-- src: sensitivity_summary.csv; switching_points.csv -->. With a single longer-Treasury bucket of 2 years, the frontier is flat from a 1% cap. With 7 years, it binds up to 12.5%. Bill maturity and the bill share of $x_0$ change income levels but not the shape. The ranking of reserves against longer Treasuries, and therefore the frontier's slope, is the main assumption-driven result.

## 6.2 Variants: should USB sell its AFS bonds?

Every base frontier point sells the entire AFS Treasury book (\$24.038 billion; realized-loss upper bound \$0.953 billion) to rebuild the mix at market yields<!-- src: frontier_base.csv -->. The payback is long: the extra accrual over $x_0$ recovers the realized loss in 31.3 years at a 3% cap, 10.8 years at 5% and 4.1 years at 10% (Table 2). Selling is not worth it at moderate caps.

| Variant | Lowest feasible cap (% T1) | Income at 3% | Income at 5% | Income at 10% | Payback yrs at 5% | Payback yrs at 10% |
|---|---|---|---|---|---|---|
| V0 base | 0.0 | 2.2751 | 2.3330 | 2.4778 | 10.79 | 4.09 |
| V1 reinvest-only (R2) | 3.5 | n/a | 2.3018 | 2.4465 | 0 | 0 |
| V2 NII-down limit (R3) | 1.5 | 2.2551 | 2.3317 | 2.4778 | 10.95 | 4.09 |
| V3 total-return objective (R4) | 0.0 | 2.2729 | 2.3311 | 2.4768 | 11.02 | 4.11 |
| V4 = R2 + R3 | 3.5 | n/a | 2.3018 | 2.4465 | 0 | 0 |
| V5 = R2 + R3 + R4 | 3.5 | n/a | 2.3003 | 2.4459 | 0 | 0 |

: Table 2. Switch variants, no coverage constraint. Income: 12-month accrual, USD billion. Payback: years of extra accrual over $x_0$ needed to recover the realized loss. Model output; source files in Appendix A.

The reinvest-only variant (V1) keeps the existing bonds, realizes no loss, and becomes feasible from a 3.5% cap because the held bonds already use about 3% of Tier 1. At a 5% cap it earns \$2.302 billion, \$0.031 billion less than the base, by keeping \$34.570 billion in reserves and the \$20.647 billion of 5-year notes, and adding \$8.027 billion of 10-year notes<!-- src: frontier_switches.csv -->. The NII-down limit (R3) matters only at low caps, where it forces bills or 2-year notes in place of reserves. Once the existing bonds are held it adds nothing: V4 equals V1. The total-return objective (V3) prefers bills to reserves, since bills earn slightly more on an unchanged curve, but changes income by less than \$0.003 billion.

**Coverage and the reinvest-only variants.** At $\theta = 1$ every variant that keeps the existing bonds is infeasible at every cap: the best reaches 99.64% stressed coverage, and the model scores the reported mix itself at 99.89%<!-- src: frontier_switches.csv; reported_mix.csv -->. Under other placements of USB's Treasuries the same mix scores 100.19% or 98.76%. Whether the mix passes 100% therefore depends on our assumptions, not on USB's risk. At $\theta = 0.95$ the reinvest-only variants are feasible from 3.5%, with the same allocations as without the constraint below a 12.5% cap<!-- src: docs/team_decisions.md, D1 -->.

> **Authors' choice (D1).** <!-- TEAM DECISION D1: keep one of the two sentences below. --> *Option (a):* We present the reinvest-only variants without the coverage constraint and report coverage through $m^*$. *Option (b):* We present them at a 95% coverage threshold. Either way the threshold is our modelling choice, not a USB limit or a regulatory requirement; at caps of 3-10% of Tier 1 both options give the same allocations.

**Break-even multiplier.** At caps of 3% and above, $m^*$ falls below 1 for every variant (0.999 at 3%, 0.989 at 5%, 0.965 at 10%): under the worst Basel shock, stressed coverage would fall below 100% even at today's outflows<!-- src: frontier_switches.csv -->. Because $m^*$ depends only on the worst-scenario loss, variants with the same binding cap have the same $m^*$. Values below 1 lie outside the inflow-cap assumption of the coverage formula (A-08) and are flagged in the data.

# 7. Validation: out-of-period replays

<!-- Sources: docs/s4_tables.md (Verifier 168/168), docs/s4_analysis.md, docs/switch_tables.md (Verifier 426/426), usb_comparison.csv. -->

We replay the frozen allocations through two real rate episodes without re-optimizing. Positions are contractual: notes bought at par on 31 December with coupon equal to that day's yield, bills rolled at realized 3-month yields, reserves earning daily IORB. We compare predicted and realized value changes, and rank allocations by income net of mark-to-market (MTM). Four benchmarks are replayed with them: all reserves, all bills, the reported mix and equal weights.

**2026 oil window (27 February-30 June 2026; yields rose).** The 2-year yield rose from 3.38% to 4.14% and the 10-year from 3.97% to 4.44%<!-- src: model_spec F27 -->. The frontier optima earned the most income but lost it to MTM (Table 3). The 5%-cap optimum earned \$0.814 billion and lost \$0.728 billion in value, for a net return of \$0.085 billion. All bills (\$0.797 billion) and all reserves (\$0.778 billion) beat it and the reported mix (\$0.198 billion).

| Allocation | Net return | Accrued income | MTM | Rate effect realized | Rate effect predicted |
|---|---|---|---|---|---|
| Loss cap 5% of Tier 1 | 0.0854 | 0.8138 | -0.7284 | -0.7639 | -0.7486 |
| Loss cap 15% of Tier 1 | -1.2997 | 0.8856 | -2.1853 | -2.2918 | -2.2458 |
| All reserves | 0.7779 | 0.7779 | 0.0000 | 0.0000 | 0.0000 |
| All bills | 0.7972 | 0.7921 | 0.0051 | 0.0051 | -0.0313 |
| Reported mix | 0.1979 | 0.7842 | -0.5864 | -0.5909 | -0.6254 |
| Equal weight | 0.1911 | 0.7883 | -0.5973 | -0.6020 | -0.6473 |

: Table 3. 2026 oil window, frozen allocations, USD billion. Model output; source files in Appendix A.

**March 2023 (28 February-31 March 2023; yields fell).** We replay twice. The first uses the 2022 curve on the 2025 pool structure (curve-only, illustrative). The second uses USB National Association's actual 4Q22 balance sheet, with and without MUFG Union Bank. The ranking reverses. The reported mix (\$0.760 billion) and equal weight (\$0.770 billion) beat all reserves (\$0.253 billion) and all bills (\$0.252 billion), because the bond sleeve gains value. The same order holds on the actual 4Q22 balance sheet: the reported-mix benchmark (our placement, a model replay, not USB's result) returns \$0.471 billion against all reserves \$0.177 billion. With Union Bank added: \$0.522 billion against \$0.207 billion<!-- src: docs/s4_tables.md, Tables 2-4 -->. On the inverted 2022 curve the optimizer chooses all bills from a 1% cap, so this window tests the benchmarks and the loss predictor more than the optimizer's mix.

![March 2023 stress window, curve-only replay: net return of frozen allocations by loss cap against the four benchmarks. Model output.](fig_replay_2023.png){width=75%}

**Variants in the replays.** In the oil window, the reported mix beats every variant at caps of 5-10%; at 3% the total-return variant V3 does best (net \$0.440 billion, rank 1 of 4 among variants and $x_0$). In March 2023 the reinvest-only variants tie the reported mix at a 3% cap (\$0.7600 against \$0.7599 billion) and beat the base optimum (\$0.2518 billion)<!-- src: docs/switch_tables.md -->. Keeping the existing bonds costs little when rates rise and pays when they fall.

**Accuracy of the loss predictor.** For bond-heavy allocations the predicted rate effect is close to the realized one. The error is 2.0% of the realized effect for the 5% and 15% optima in the oil window, 5.8% for the reported mix, and about 3% for the bond-mix rows in March 2023<!-- src: docs/s4_analysis.md -->. Bills are the exception: their predicted loss does not apply over a window in which they mature and roll.

**Comparison with regulatory and USB metrics.** From 4Q25 to 2Q26, USB's published LCR rose 1.1 points. The model's pool-only MTM effect on the reported mix is -0.34 points<!-- src: usb_comparison.csv -->. The two are not like-for-like: one is a bank-wide average, the other a buffer-only value effect. Likewise, the model's NII effect for the pool alone (±\$0.85 billion at ±200bp, full pass-through) is far larger than USB's reported whole-bank sensitivity and sometimes of the other sign. USB's deposits, loans and hedges offset what the buffer alone would show. These comparisons are context, not validation.

**What the replays show.** Which allocation wins depends on the direction of rates, not on the allocation rule alone. An accrual-maximizing frontier picks up duration and pays for it when rates rise. The loss predictor is accurate for bonds. Two episodes are not a statistical test; the evidence is directional.

# 8. Risk management proposal

<!-- TEAM DECISION (docs/team_decisions.md): chosen variant (Lead suggestion: reinvest-only V1/V4) and coverage option D1 (a) or (b). Text below is written for the Lead's suggestion; swap the bracketed variant name if the team decides otherwise. All limit levels are the authors' proposals, not USB limits. -->

**Recommendation.** We recommend that USB treat its current buffer mix as near-efficient and **not sell its AFS Treasuries to chase yield** <!-- TEAM: variant -->(the reinvest-only policy, V1/V4). New duration, if wanted, should come only from reinvesting reserves and maturing bills, within a loss limit. The evidence:

1. As placed in our buckets, the mix is within about 1.4% of the accrual frontier at its own risk (Section 6.1).
2. Moving to the frontier requires selling about \$24 billion of bonds and realizing up to \$0.95 billion of losses, with a payback of 11 years at a 5% cap (Table 2). Under the AOCI opt-out these losses reach regulatory capital only when realized.
3. Out of period, the extra income of the optima was lost to MTM when rates rose, and keeping the bonds paid off when rates fell (Section 7).

**Limits and triggers (authors' proposals).** <!-- TEAM: confirm levels. -->

| Metric | Definition | Limit | Trigger (early warning) | Rationale |
|---|---|---|---|---|
| Buffer value loss | Worst loss of the movable pool under the six Basel shocks, % of Tier 1 | 5% | 4% | The reinvest-only frontier is feasible from 3.5%; the mix uses about 3%<!-- src: reported_mix.csv --> |
| Stressed coverage | $\mathrm{SC}$ at $m = 1$, worst scenario | 95% <!-- D1 (b) --> or reported only <!-- D1 (a) --> | 100% | Our construct; sensitive to A-10 |
| Break-even multiplier | $m^*$ | none | below 1.0 | Flags when a Basel shock alone would push coverage under 100% |
| Regulatory LCR | Published average LCR | 100% | 105% | Headroom was \$7.2 billion of HQLA in 4Q25<!-- src: lcr_check.csv --> |
| NII down-200 | Pool earnings loss under -200bp vs $x_0$ | no worse than $x_0$ | n/a | Anchor is ours (R3) |
| Realized loss | Loss realized on AFS sales, % of Tier 1 | 0 without ALCO approval | any sale | AOCI opt-out; payback analysis |

: Table 4. Proposed limits and triggers for the buffer. All levels are the authors' choices, not USB limits or regulatory requirements.

**Owner and process.** The Asset-Liability Committee (ALCO) owns the limits; Treasury runs the monthly calculation alongside the Reg YY stress tests, and senior management approves the buffer's size and composition at least quarterly, as 252.34(c)(6)(iv) requires. A trigger breach goes to ALCO with a proposed action. A limit breach needs a remediation plan: let bills mature into reserves, or stop reinvesting into notes. It does not trigger a forced sale.

**Next-quarter monitoring.** Each quarter, recompute with the new curve and balance sheet: (i) the published LCR against the 105% trigger (it was 107.6% at 2Q26 and 109.1% at 3Q26)<!-- src: usb_lcr_quarterly.csv -->; (ii) the pool's worst Basel loss and $m^*$; (iii) the pool's duration and the gap to the duration of the funding it backs; (iv) the reported mix's distance to the frontier; and (v) realized against predicted MTM, as in Section 7. USB's AOCI and capital rules may change: if the 2026 proposal is adopted, AFS losses reach capital whether or not bonds are sold, and the loss limit should then be set against CET1 as well.

**Contingencies.** If USB moves to Category II, the outflow adjustment rises to 100% and, at 4Q25 averages, HQLA would fall short of net outflows (Section 3). The first response is a larger buffer, not a different mix. The model can then be rerun with $\alpha = 1$ and a larger pool. If short rates fall below IORB, reserves become the best riskless asset and the frontier shifts (Section 6.1). The proposal does not depend on that, because it keeps the existing bonds.

# 9. Limitations

<!-- Sources: model_spec s10; lit_synthesis s4; s4_analysis limits. -->

- **Portfolio-only.** The loss cap and $\Delta\mathrm{PV}$ cover the movable pool (\$63.2 billion), not the whole balance sheet. We make no whole-bank economic-value claim and run no regulatory outlier test. The deposit-franchise hedge (Drechsler et al. 2018, 2023) is outside the model; the NII-down limit is a partial proxy.
- **No deposit behavior or runs.** Outflows are the regulatory weighted figures, scaled as our own sensitivity. There are no betas, no run dynamics (Jiang et al. 2023; Feinstein et al. 2024) and no funding response.
- **Static, one period.** There is no rebalancing within the year and no dynamic liquidation (Hałaj 2013 names this as future work).
- **Assumed inputs.** USB discloses no durations. The duration of the fixed holdings (A-10, 5 years), the placement of USB's Treasuries in our buckets (A-01, A-05) and the reserve-rate path (A-03) are ours, and each changes results that we report (Sections 6.1-6.2).
- **Narrow asset menu.** MBS (with negative convexity), agency debt and hedges are held fixed. Reserves may have precautionary and payment value that the model ignores (Drehmann and Fu 2026; Ihrig et al. 2018), so it may undervalue them.
- **Data mixing.** LCR figures are quarterly averages of daily holding-company values. Securities and reserves are point-in-time 31 December figures, partly from the bank subsidiary. Excess HQLA at the bank is disregarded at the consolidated level (LCR disclosure, fn. 3).
- **Validation.** Two rate episodes and a curve-only 2023 illustration are directional evidence, not a statistical test. The IORB day count is not confirmed (act/365 used; act/360 changes reserve income by about 1.4% and no ranking).
- **Regulatory status.** USB's category may change (Section 3). A capital proposal that would recognize AOCI is pending (91 FR 15332), and press reports indicate the agencies are reviewing the LCR; we found no final rule on either as of December 2026.

# 10. Conclusion

The LCR fixes the size of USB's liquidity buffer but not its mix. The mix is an interest-rate risk decision. A transparent linear program on public data shows that, at 31 December 2025, the income-maximizing way to take that risk was to hold reserves and 10-year notes in proportions set by the loss cap. USB's reported mix, as placed in our buckets, sits within about 1.4% of that frontier. Moving onto it would mean selling bonds at a loss that takes a decade to earn back at moderate caps. Out of period, the extra income of the optima disappeared when rates rose, and the modelled reported-mix benchmark did well when they fell. We therefore recommend keeping the existing bonds, adding duration only through reinvestment within a buffer loss limit of 5% of Tier 1, and monitoring stressed coverage and the break-even outflow multiplier alongside the LCR. These limits are our proposals; the model is ours, not USB's.

# References

<!-- Build from memories/lit_matrix.md rows and inputs/regulations; Verifier to check each entry. -->

Basel Committee on Banking Supervision. *Basel Framework*: LCR20, LCR30, LCR40 (in force 15 Dec 2019); SRP31, SRP98 (in force 1 Jan 2026, published 16 Jul 2024); DIS70.

Basel Committee on Banking Supervision (2023). *Report on the 2023 banking turmoil*. October.

Board of Governors of the Federal Reserve System (2023). *Review of the Federal Reserve's Supervision and Regulation of Silicon Valley Bank*. 28 April.

Drechsler, I., Savov, A. and Schnabl, P. (2018). Banking on deposits: maturity transformation without interest rate risk. NBER Working Paper 24582.

Drechsler, I., Savov, A., Schnabl, P. and Wang, O. (2023). Deposit franchise runs. NBER Working Paper 31138.

Drehmann, M. and Fu, X. (2026). Hard to shift, easy to reshape: central bank reserve demand and frictions. BIS Working Paper 1372.

Feinstein, Z., Hałaj, G. and Søjmark, A. (2024). The not-so-hidden risks of 'hidden-to-maturity' accounting: on depositor runs and bank resilience. arXiv 2407.03285 (v3, 5 August 2026).

Feldberg, G. (2023). Lessons from applying the liquidity coverage ratio to Silicon Valley Bank. Yale School of Management, Program on Financial Stability, 27 March.

Fuster, A., Paligorova, T. and Vickery, J. (2026). Underwater: strategic trading and risk management in bank securities portfolios. Federal Reserve Bank of Philadelphia Working Paper 25-31 (October 2025, revised July 2026).

Granja, J., Jiang, E., Matvos, G., Piskorski, T. and Seru, A. (2024). Book value risk management of banks: limited hedging, HTM accounting, and rising interest rates. NBER Working Paper 32293.

Hałaj, G. (2013). Optimal asset structure of a bank: bank reactions to stressful market conditions. ECB Working Paper 1533.

Hanson, S., Ivashina, V., Nicolae, L., Stein, J., Sunderam, A. and Tarullo, D. (2024). The evolution of banking in the 21st century: evidence and regulatory implications. *Brookings Papers on Economic Activity*, Spring.

Hull, J. C. (2023). *Risk Management and Financial Institutions*, 6th ed. Wiley.

Ihrig, J., Kim, E., Kumbhat, A., Vojtech, C. and Weinbach, G. (2018). How have banks been managing the composition of high-quality liquid assets? Finance and Economics Discussion Series 2017-092r1 (revised 31 January 2018).

Jiang, E., Matvos, G., Piskorski, T. and Seru, A. (2023). Monetary tightening and U.S. bank fragility in 2023: mark-to-market losses and uninsured depositor runs? NBER Working Paper 31048.

Office of the Comptroller of the Currency (2020). *Comptroller's Handbook: Interest Rate Risk*. March.

U.S. regulations: 12 CFR Part 249 (Regulation WW, LCR); 12 CFR Part 50 (OCC LCR); 12 CFR 252.5 and Subpart D (Regulation YY); SR 10-1 (Interagency Advisory on Interest Rate Risk Management, 2010); SR 12-2 (IRR FAQs); 91 FR 15332 (capital proposal, 27 March 2026).

U.S. Bancorp. 2025 Form 10-K (Exhibit 13); Form 10-Q for 30 June 2026; Q4 2025 earnings release; public LCR disclosures 1Q24-3Q26. U.S. Bank N.A. Call Reports (FFIEC 031), 4Q22-2Q26.

# Appendix A. Reproducibility

All tables and figures are generated by Python scripts in `workspace/scripts` from public inputs in `inputs/`. One command, `make all`, rebuilds every output; the run is deterministic (HiGHS, no randomness): a clean-clone rerun on 6 December 2026 reproduced the CSV outputs byte for byte, and a full rerun on 7 December 2026, after the switch variants were added, left every committed output unchanged. Each output file has a row in `workspace/outputs/MANIFEST.md` giving its command, inputs and meaning; `make check-outputs` enforces this. Allocations used in the replays were frozen before any replay, and their SHA-256 hashes are recorded in `memories/global_plan.md` and checked by `validate.check_freeze` on every run. Every formula cites Hull (2023), a named regulatory or academic source, or is labeled custom (`memories/formula_provenance.md`). The test suite (`make test`, 165 tests) checks the formulas against textbook and Basel worked examples.

Every number in the text is traced to its source file in a comment in the paper's Markdown source (`docs/paper/paper.md`). Table 5 maps sections to the files they draw on; all output files are in `workspace/outputs` unless a path is given.

| Section | Source files |
|---|---|
| 3. Regulatory setting | `memories/reg_checklist.md`; `inputs/regulations/` (12 CFR 249, 50, 252; SR 10-1, SR 12-2; OCC handbook; 91 FR 15332) |
| 4. USB profile | `usb_lcr_quarterly.csv`, `lcr_check.csv`; `memories/bank_profile.md`; `memories/model_spec.md` (facts F09-F33) |
| 5. Model | `memories/model_spec.md` §1-6, §12; `memories/formula_provenance.md`; `asset_risk.csv`, `shock_check_summary.csv`, `coverage_budgets.csv` |
| 6.1 Base frontier | `frontier_base.csv`, `frontier_theta.csv`, `reported_mix.csv`, `sensitivity_summary.csv`, `switching_points.csv`, `a10_band.csv`, `fig_frontier.png` |
| 6.2 Variants | `frontier_switches.csv`, `frontier_switches_095.csv`, `switch_summary.csv`, `docs/switch_tables.md`, `docs/team_decisions.md` |
| 7. Validation | `replay_results.csv`, `replay_2023_results.csv`, `replay_2023_actual_*_results.csv`, `replay_switches*.csv`, `usb_comparison.csv`, `docs/s4_tables.md`, `docs/s4_analysis.md`, `fig_replay_2023.png` |
| 8. Proposal | `reported_mix.csv`, `lcr_check.csv`, `usb_lcr_quarterly.csv`; Sections 6-7 files |
| 2, 9. Literature, limitations | `docs/lit_synthesis.md`; `memories/lit_matrix.md`; PDFs in `inputs/papers/` |

: Table 5. Where the numbers come from.
