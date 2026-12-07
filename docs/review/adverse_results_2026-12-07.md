# Adverse-results inventory: paper draft 2 (2026-12-07)

Rule: .claude/skills/gap-review/SKILL.md (pre-review step). Every computed result that bears on the recommendation, especially results against it, with where it appears in draft 2 or why it is set aside. Recommendation under test: keep the reported mix's duration; reposition in tranches behind a CET1 >= 10% and earn-back <= 3 years gate; add duration only within a 4% of Tier 1 buffer loss limit.

| # | Result (source) | Cuts against | In draft 2 | Status |
|---|---|---|---|---|
| 1 | Reinvest-only 5% point: oil-window net -0.080, rank 11 of 17 (replay_windows.csv) | Holding plus adding duration | Sec. 7 Table 3 and text | Reported |
| 2 | Full window 31 Dec-30 Jun: base 5% optimum 0.831 beats x0 0.776 (replay_windows.csv) | "Keep the reported mix's duration" | Sec. 7 Table 3 and text | Reported |
| 3 | Drift window: duration-heavy optima ranked first (replay_windows.csv) | Same | Sec. 7 Table 3 and text | Reported |
| 4 | tr_fwd almost flat along the frontier (frontier_returns.csv) | Duration add-on (supports the recommendation) | Sec. 5.2, 6.1 | Reported |
| 5 | AFS fair-value hedges about 25.1bn, asset class undisclosed (bank_profile H1-H4) | Modelled x0 risk and sale cost | Sec. 4, 8 (Table 4), 9 | Reported as limitation; not modelled (no data) |
| 6 | Coupon-reset earn-back 4.1y base, 4.5y 2y/5y, 2.9y all-10y (repositioning_split.csv) | Gate status depends on placement | Sec. 6.2 Table 2, Sec. 8 | Reported (all-10y case added to Sec. 8 during this inventory) |
| 7 | V0 book-basis earn-back 2.7y at 5% (repositioning.csv) | Suggests selling looks cheap | Not shown | Set aside: it mixes the coupon reset with a duration add-on; Table 2 separates them, which is the like-for-like comparison |
| 8 | Market-basis payback 10.8y at 5% (draft 1 headline) | Supports "don't sell" | Sec. 6.2 (one sentence) | Reported and explained as the wrong basis |
| 9 | x0 stressed coverage 99.89% < 100% base; 100.19% under 2y/5y (reported_mix.csv) | Coverage triggers; D1 | Sec. 6.2 D1 box; Table 4 triggers set as changes | Reported |
| 10 | m* < 1 at caps >= 3% (frontier_switches.csv) | Absolute m* trigger | Table 4 trigger as change; Sec. 5.4 | Reported; x0's own m* is not in any output file (gap; trigger defined as a change only) |
| 11 | Category II shortfall 12.5bn (4Q25), 10.0bn (3Q26) (category2_shortfall.csv) | Materiality of the mix decision | Sec. 4, 8, 10 | Reported |
| 12 | Model NII sensitivity vs USB's: far larger, sign differs (usb_comparison.csv) | Model realism | Sec. 7 | Reported |
| 13 | Limit utilization: realized oil-window loss 26% of the 5% cap (limit_utilization.csv) | Cap not tested at its edge | Sec. 7 | Reported |
| 14 | 2022 frontier degenerate (all bills from 1%) (frontier_2023_actual_base.csv) | Out-of-sample test power | Sec. 7 | Reported |
| 15 | Coverage binds from 3% only under A-10 = 5y; 3y binds from 7%, 7y infeasible (a10_band.csv) | Liquidity-binding claim | Sec. 6.1 (A-10 named) | Partly: band values not quoted; add if space allows |
| 16 | 10y is the longest bucket; corner at the menu edge (asset_risk.csv) | Frontier shape | Sec. 6.1, 9 | Reported; no >10y run (not computed) |
