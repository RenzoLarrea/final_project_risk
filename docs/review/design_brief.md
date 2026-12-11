# Design brief for methodology review (pre-build; not a manuscript)

Course project: Duke, Project D, "Funding Liquidity and Interest Rate Risk Management in Modern Banks" (brief: `context/brief.txt`; rubric: `context/gradingRubric.md`; goals and integrity rules: `GOALS.md`). Bank: U.S. Bancorp (USB), public data only. Deliverable: a 12-15 page paper due 21 Dec 2026, with code that reproduces every number.

## §1 Professor's guidance (binding)
(1) Liquidity risk: maximize profit subject to the Basel liquidity requirements, looking at demand and supply. (2) Yield-curve impact on EVE, NII and liquidity under Basel IRRBB.

## §2 Integrity rules (binding)
No claim that USB runs any model built here. No assumed or model number presented as USB's. No allocation or policy chosen with knowledge of its test period. Every financial number comes from a deterministic script or a cited filing.
**Amended by the user on 2026-12-07:** whole-bank EVE, NII and duration-gap figures are allowed as labeled **estimates**, with every input backed by a cited filing or source. They are never presented as USB's actual cash flows. This replaces the GOALS.md rule "no whole-bank economic-value claim without whole-bank cash flows". The user also reports that the professor accepts a simple duration-based EVE/NII approach when a clear story goes with it (see the SVB star paper, `docs/review/course_standard.md` §B).

## §3 Candidate thesis (revised 2026-12-08 after round-1 review; not yet built)
On the calculation date, the LCR is blind to duration within Level 1 (Fed reserves and Treasuries are both 100%, 12 CFR 249.21(b)(1)). Duration re-enters only through other routes: fair-value HQLA after a shock, Reg YY buffer discounts, discount-window margins, and hedged HQLA (249.22(a)(3)). USB's real constraints are therefore two:
- **(a) Liquidity: the regulatory boundary where the LCR would start to bind.** At the 100% outflow adjustment (Category II at $700bn, or Category III with $75bn+ wSTWF; 249.30(c)), reported HQLA falls short of TNCO by 8.57-12.47 in every quarter 1Q24-3Q26 (`category2_shortfall.csv`). This is a forward-looking boundary, not a current breach. On the rule's basis (12 CFR 252.2, four-quarter average of quarterly-average assets), USB was at 686.6bn through 2Q26. Category II is expected around 2027, and 249.30(d)(1) then allows 85% until the first day of the third calendar quarter after the increase (`docs/review/fact_check_2026-12-08.md` A5-A8). Crossing also ends the AOCI opt-out (217.22(b)(2)). The profit question is then the cheapest way to close that gap. Supply levers: move MBS into reserves, shift L2A to L1. Demand levers: term out or reprice non-operational wholesale funding. The LCR shadow price measures the cost.
- **(b) Rate risk: a budget set at whole-bank level.** A labeled whole-bank ΔEVE/ΔNII estimate (§6.1) is compared with the SRP31.82 15%-of-Tier-1 outlier screen. That is a Basel standard, not a U.S. rule; the OCC uses it as an examiner reference at $700bn+. The movable-buffer limit is a stated share of that budget, fixed before any replay.

Managing the buffer is a trade-off, not insurance. Shortening duration protects EVE and HQLA value when rates rise, but costs carry and adds NII loss when rates fall, the side where USB already discloses its weakest NII sensitivity (§4.7). Hedging with pay-fixed swaps can deliver the same EVE protection without realizing losses, at the cost of carry and variation-margin outflows. Policy:
- a buffer rate-loss sub-limit derived from the whole-bank budget;
- swap-first remediation, with a realized-loss budget;
- tripwires on down-rate NII, HQLA-MTM headroom over the LCR target, and deposit outflows.

*Superseded version (kept for traceability):* "Under Basel, the LCR constrains how much liquidity USB holds, not what form the buffer takes … The binding discipline is interest-rate value loss under the six Basel IRRBB shock scenarios (SRP31) … The income at stake from stretching for yield is small … Policy: a Tier 1-denominated limit on rate loss in the movable buffer, plus tripwires on NII sensitivity and HQLA mark-to-market." Round 1 found it circular (the cap binds only because it is set below current exposure), unexercised on liquidity (the LCR never binds), and silent on NII (`docs/review/round1/editorial_decision.md`, DA C1-C3).

## §4 Existing evidence (team code; outputs in `workspace/outputs/`)
- §4.1 Model: a one-period LP (`workspace/scripts/optimize.py`). It maximizes accrual income of a "movable pool" (Fed reserves 39.206, T-bills 3.391, AFS Treasuries 20.647; USD bn, 31 Dec 2025; total 63.244). Constraints: sum = pool; worst loss over the six SRP31 scenarios <= cap x Tier 1 (cap 0-15%); optional custom stressed-coverage rows. The regulatory LCR carries no row, because all pool assets are Level 1 at a 0% haircut.
- §4.2 The rest of HQLA (reported 4Q25: HQLA 118.656, Level 1 108.529, Level 2A unweighted 11.913) is fixed, with an ASSUMED duration of 5y (3/5/7 band).
- §4.3 Reported mix: income 2.245 vs frontier 2.276 (gap 1.38%); worst loss 3.03% of Tier 1 (`reported_mix.csv`).
- §4.4 The frozen 2026 replay, oil window 27 Feb-30 Jun 2026: net return of all-reserves 0.778, all-bills 0.797, V0 cap 5% 0.085, cap 3% 0.362, reported mix 0.198 (`replay_windows.csv`). Allocations were hash-frozen before the replay.
- §4.5 Repositioning (selling AFS Treasuries): upper-bound realized loss 0.953 (1.84% of CET1) for about 0.2 per year of book income; earn-back about 4-5y (`repositioning.csv`). USB's actual 1H26 net securities losses were 0.084 (10-Q).
- §4.6 With a 100% outflow adjustment (vs USB's published 85%), HQLA would fall short of TNCO by 8.57-12.47 in every quarter 1Q24-3Q26 (`category2_shortfall.csv`). The file labels this "Category II", but 12 CFR 249.30(c) Table 1 also assigns 100% to Category III with $75bn+ wSTWF.
- §4.7 USB NII sensitivity (10-K Table 20; 10-Q Table 9): 31 Dec 2025 up200 +0.80%, down200 -1.83%; 30 Jun 2026 up200 +0.29%, down200 +0.79%. USB publishes no EVE figure, only that it uses "market value of equity modeling". The pool-only model's NII at +200 is +0.85bn vs USB's about +0.13bn (not like-for-like).
- §4.8 Pool-only ΔEVE (value change of the pool) is computed. No cash-flow-level whole-bank EVE or duration gap is possible; a labeled whole-bank estimate is planned (§6.1).

## §5 Proposed extension: AFS agency MBS in the movable pool
The full Decisions table D1-D11 is in `docs/superpowers/plans/2026-12-07-mbs-pool-extension.md`. Summary:
- D1: AFS agency MBS (residential FV 38.010, commercial 7.742; 10-K Note 4) join the pool.
- D2: HQLA split, pro rata. MBS-sourced Level 1 (= reported L1 - pool - agencies 4.732) and reported Level 2A are spread over all agency MBS (AFS + HTM 66.146) by fair value; the AFS remainder is non-HQLA (treated as encumbered). Sensitivities: AFS L2A = 0 and = 11.913.
- D3: Effective duration/convexity from Fuster, Paligorova & Vickery (2026) Table A.4 panel B (PDF p.59) (Y-14Q large banks, 2020-23): RMBS pool D 4.68, C -1.03; CMBS D 6.03, C -0.20. Convention C(years^2) = 100 x quoted. Shock read at USB's 5.8y WAM. Sensitivities: C = 0; D +/- 1y.
- D4: MBS yield = FRED MORTGAGE30US - 0.65pp (assumed wedge); sensitivities 0.40/0.90.
- D5: Sell-only base: MBS bounds (0, x0).
- D6: Buy sensitivity: new MBS asset, Level 2A, C = 2 x RMBS (assumption), bounded by the Level 2 cap row.
- D7: Realized loss = (cost - FV)/FV, upper bound.
- D8: MBS do not reprice in NII within 12 months.
- D9: LCR row HQLA_w(x) >= alpha x TNCO; Level 2 cap 0.85 x L2A <= 0.6667 x L1 (12 CFR 249.21(d)(1)); unwind adjustments ignored.
- D10: Backtest. MBS MTM = MBB ETF price return (unadjusted closes); accrual at the D4 yield; windows = 2026 drift/oil/full plus 2023 curve-only.
- D11: Frontier hashes frozen and committed before any replay code. I (the analyst) have already seen the Treasury-only 2026 replay results.

### §5.1 Status: BUILT (team build HEAD 439c363, synced 2026-12-07)
Code: `workspace/scripts/mbs.py`, `mbs_data.py`, and edits to `assets.py`, `optimize.py` and `validate.py`. 298 tests pass and 1 is skipped. All seven frozen-hash checks pass, including `FROZEN_MBS` and `FROZEN_MBS_2023`. The MBB data is a manual Yahoo export (`inputs/market_data/mbb_daily_yahoo.csv`). Results in USD bn are copied from the output files without recomputation.
- §5.1.1 With the MBS, the pool is about 109. At the reported mix (x0), the worst Basel-shock loss is 12.04% of Tier 1 (parallel up); the MBS alone account for 9.00% (`mbs_summary.csv`). Base income at x0 is 4.761.
- §5.1.2 Base M0 (sell-only), no coverage row:
  - Cap 3%: sell 30.51 of MBS (24.30 of it non-HQLA); income 4.082 (-0.679 vs x0); realized-loss upper bound 2.298 (MBS 1.345); LCR 1.289.
  - Cap 5%: sell 20.35; income -0.472 vs x0.
  - Cap 10%: no MBS sold; income -0.028.
  - The binding row is `cap:parallel_up` in every case.
- §5.1.3 Sensitivities (cap 5%): the income change vs x0 ranges -0.364 (D-1y) to -0.548 (D+1y); with C = 0 it is -0.378. The wedge (W40/W90) shifts income levels but leaves the sales unchanged. M_BUY buys new MBS (4.35) only at cap 10%, for +0.032 income.
- §5.1.4 Backtest, net (income + MTM) of M0 minus x0, no theta (`mbs_replay_summary.csv`):
  - 2026 drift window (31 Dec-27 Feb): cap 3 -0.842, cap 5 -0.632.
  - 2026 oil window (27 Feb-30 Jun): cap 3 +1.142, cap 5 +0.955, cap 10 +0.442.
  - 2026 full window: cap 3 +0.313, cap 5 +0.332.
  - 2023 curve-only stress window (28 Feb-31 Mar, when rates fell): cap 3 -1.098, cap 5 -0.901.
  - 2023 full window: cap 3 -1.035.
  - Rankings are broadly the same on an MBB total-return basis (`mbs_replay_tr_basis.csv`).
- §5.1.5 MBS prediction error (MBB-based MTM minus the D3 model's predicted dPV): +0.131 on an MTM of -0.376 (2026 oil window, cap 3) and -0.113 on +0.282 (2023 stress window, cap 3).

## §6 Additions agreed on 2026-12-07 (not yet designed in detail)
- §6.1 Whole-bank IRRBB layer, labeled as estimates: ΔEVE, ΔNII and ΔEquity/Tier 1 against the Basel 15% outlier threshold, built from cited balance-sheet lines and stated duration and repricing assumptions. Checked against USB's disclosed NII sensitivity (§4.7).
- §6.2 Liquidity demand side: outflow composition from USB's LCR disclosures (`funding_profile.csv`; retail, operational and non-operational wholesale, facilities) as the "demand" against HQLA "supply", in place of an invented deposit beta.
- §6.3 Presentation borrowed from the SVB star paper: a baseline-vs-strategy comparison and a governance and implementation section (outline section VI).
- §6.4 Open: a possible estimation model (statistical + ML) of MBS price sensitivity fitted on MBB daily data with out-of-sample tests, to meet the outline requirement and replace D3. Not yet decided.

## §7 Out of scope
HTM securities as movable; actual-4Q22 replays with MBS; whole-bank cash-flow-level EVE (only the labeled estimate in §6.1).
