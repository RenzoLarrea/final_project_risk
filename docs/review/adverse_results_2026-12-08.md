# Adverse-results inventory: thesis rewrite (2026-12-08, baseline 5174720)

Lead, before the gap review of the rewritten sections. Items 1-16 of adverse_results_2026-12-07.md carry forward. They are still reported in the places listed there, and the section numbers are unchanged. Item 6's numbers changed since that file: the base-placement earn-back is now 4.6y and 2y/5y is 5.1y (repositioning_split.csv). Paper Table 4 is now Table 5. New items below, with the ones that cut against the new thesis first.

Thesis under review: the Treasury mix matters little (gain 0.19% of NII). What matters is (1) buffer size, (2) the pool a loss limit covers, since the AFS MBS make the buffer's worst loss 2.4-4.0x the unhedged Treasury pool's, and (3) repositioning gated on capital and earn-back.

| # | Result (source) | Bears on | Where in the draft | Status |
|---|---|---|---|---|
| 17 | MBS shock model over-predicted the oil-window MBS loss by 1.35x at the 5% cap. It erred the other way in March 2023 (mbs_replay_summary.csv). | Thesis point 2: the 2.4-4.0x ratio rests on A-17 durations and convexity. If the model over-predicts, the ratio is overstated. | Sec. 6.3 "rough guide" paragraph | Reported, but not linked to the ratio claim in Sec. 1, the abstract or Sec. 10 |
| 18 | Full window: the 5% base optimum beat x0 by 0.831 vs 0.776 (replay_windows.csv), about 0.055bn or 0.3% of NII | "Keep the reported mix's duration" and "the mix matters little" | Sec. 7 Table 4 and text | Reported. Same order of size as the 0.19% gap, so consistent with "small" |
| 19 | x0 sits on the frontier under the all-10y placement (gap 0.00%; reported_mix.csv). The gap is 1.38% of pool income at base and 1.46% at 2y/5y. | The 0.19%-of-NII figure depends on placement | Sec. 6.1 | Reported in Sec. 6.1. The abstract and Sec. 1 quote only the base figure |
| 20 | Static-curve total return rises with duration (tr_static_vs_fwd.csv) | "Duration gain is a term-premium bet" | Sec. 6.1 | Reported (the two curves bound the outcome) |
| 21 | MBS-aware optimum gives up 4.05/2.81/0.16% of NII at 3/5/10% whole-buffer caps (income_gap_share.csv) | Cost of a pool-specific limit. Supports "pool matters" but is also a cost of the proposal | Sec. 6.3, Table 5 | Reported |
| 22 | MBS-aware low-cap allocations trail x0 in the 2023 stress and in the 2026 drift window. All bills and all reserves beat them in the oil window (mbs_replay_summary.csv). | A tight whole-buffer cap is not validated as better | Sec. 6.3 Table 3 and "Replay" | Reported |
| 23 | MBS yield proxy above MBB's payout. Our accrual exceeds MBB dividends on the x0 holding (mbs_dividend_check.csv). | x0 income flattered, so MBS-aware income costs (item 21) are overstated | Sec. 6.3 | Reported, but not linked to item 21 |
| 24 | Pledged MBS (17.2bn securities) cannot be sold without substitute collateral; the model ignores this | Feasibility of MBS sales under a tight cap | Sec. 6.3 (one sentence) | Reported |
| 25 | All hedges on the Treasuries: only 20.647 of 25.062 can be attributed (capped), giving a whole-buffer loss of 9.21% (mbs_hedged_band.csv) | Hedge-band endpoints | Sec. 6.3 | Reported |
| 26 | Lowest whole-buffer ratio is 2.18x (shorter MBS duration, all hedges on MBS), and the all_10y placement gives 1.83x (mbs_hedged_band.csv) | Thesis point 2 "at least 2.2x" | Sec. 1, Conclusion | Under Verifier re-check (scope of the 2.2 floor vs the all_10y placement) |
| 27 | 2Q26 gate: 1-5y bucket fails at 3.0y and passes at 3.5y at both dates (gate_2q26.csv) | Repositioning verdict depends on a level the authors chose | Sec. 6.2, 8, 10 | Reported. The level is team decision D2 |
| 28 | Line-level whole-line earn-back 5.01y (Dec 2025) and 5.13y (Jun 2026), vs 4.6y on the Treasury-only placement | Apparent worsening | Sec. 6.2 "gate six months on" | Reported with the reason |
| 29 | USB's 1H26 AFS sales of 8.146bn vs 3.525bn, with the <=1y bucket falling to 0.010bn: consistent with repositioning, but the amount sold is a GAP | Whether USB's revealed practice contradicts the gate | Sec. 6.2 | Reported. Not inferred |
| 30 | x0 m* below 1 in 2 of 3 placements (x0_m_star.csv) | Size thesis (thin margin) | Sec. 6.1 | Reported as a near-miss |
| 31 | Bills overstatement: capping bills raises x0's worst loss and moves m* (x0_bills_cap.csv) | x0 risk understated | Sec. 9 | Reported |

No item is neither reported nor set aside. Items 17, 19 and 23 are reported in the body but not carried into the thesis statements; the critics may judge whether they need to be.
