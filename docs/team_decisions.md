# Decisions for the team

These choices are ours, the authors', and not USB's or a regulator's. The model reports the consequences of each option; the team picks one. The paper must state the choice and say explicitly that it is our decision (S5: include each item below as a sidenote or footnote in the paper).

## D1. Stressed-coverage threshold for the reinvest-only variants (raised 2026-12-07)

**Issue.** Stressed coverage (model_spec §4b) is our own construct, not a regulatory test. At the reference threshold of 100%, every variant that keeps USB's existing bonds (V1 reinvest-only, V4 = R2 + R3, V5 = R2 + R3 + R4) is infeasible at every loss cap: the best such allocation reaches 99.64%, and the model's coverage of USB's reported mix is 99.89% (sources: `workspace/outputs/frontier_switches.csv`, column `sc_min_m1`; `reported_mix.csv` row 1). That 99.89% is a model figure, not USB's: it places all of USB's AFS Treasuries in our 5y bucket (assumption A-05/A-01) and uses an unsourced 5-year duration for the fixed MBS and Level 2A holdings (A-10). Under other placements the same mix scores 100.19% (1/3 in 2y, 2/3 in 5y) or 98.76% (all in 10y) (`reported_mix.csv` rows 2-3), so whether the mix passes 100% depends on our assumptions.

**Options (our decision, either is defensible):**
- **(a) Present the reinvest-only variants without the coverage constraint.** Report coverage as a metric instead, via the break-even outflow multiplier m* (R5). State in the paper that, under our base assumptions, the model scores USB's reported mix just below our 100% line, which shows the line is strict at those assumptions, not that the mix is unsafe. Lead's recommendation.
- **(b) Present them at a 95% coverage threshold.** This level is already on the sensitivity grid (model_spec A-15, 0.95-1.10). Say in the paper that 95% is our choice, made because 100% admits no allocation that keeps the existing bonds. Numbers (`frontier_switches_095.csv`, summary rows theta 0.95 in `docs/switch_tables.md`): at 95% the reinvest-only variants are feasible from a 3.5% cap, the same as without the constraint. Below a 12.5% cap the 95% constraint does not bind, so allocations and results equal option (a); it binds only at caps 12.5-15% (Lead check 2026-12-07, comparison of the two frozen files).

**What this means for the choice:** in the cap range we are likely to present (3-10% of Tier 1) the two options give the same numbers. The choice is about framing: (a) treats coverage as something to report, (b) keeps it as a constraint at a level we picked.

**Either way, the paper says:** the threshold is a modelling choice by the authors; it is not a USB limit or a regulatory requirement; and the result is sensitive to the A-10 duration assumption.

**Decision:** _pending (team); deferred by the user to near the end, when the work is presented to the team. The paper draft keeps both options until then._

## D2. Levels in the repositioning and duration rule (raised 2026-12-07)

**Context.** The user accepted the rule in `docs/decision_rule_repositioning.md` with the Lead's proposed levels: CET1 floor 10%, earn-back of 3 years or less, tranches of about one fifth, and a buffer loss limit anchored at the reported mix's use plus a margin. These are the authors' proposals for the board and ALCO (12 CFR 252.34 sets the structure, not the numbers). The team may choose other levels. The table below lists what the evidence supports and what each choice changes. All sources are Verified rows in memories/lit_matrix.md (REPOSITIONING 1-8) and memories/reg_checklist.md (capital rows), or outputs in workspace/outputs.

| Lever | Proposed | Other levels the evidence supports | What changes |
|---|---|---|---|
| Pro forma CET1 floor after a repositioning loss | 10% | 7.1% (USB requirement: 4.5% minimum + 2.6% SCB; no buffer, not advisable); 10.0-10.5% (Synovus target range); 10% (Comerica); USB's own 10.8% at 2Q26 (do not fall below current) | A full sale of the AFS Treasuries realizes up to 1.84% of CET1 capital, a 20% tranche 0.37% (repositioning_split.csv). The effect in ratio points needs RWA, which is not computed. |
| Book-basis earn-back threshold | 3 years | about 1-2.8 years (Mercer 2023 sample); 1, 2.1, 3.27, about 3 years (small banks); about 5 years (Synovus); "longer" accepted (Bank Director 2025) | Base placement earns back in 4.1 years (3.7 with bills; 4.5 under the 2y/5y placement; 2.9 if all were 10y). Threshold 3: no repositioning today. Threshold 4.5-5: the base placement qualifies now. |
| Tranche size | about one fifth of the AFS Treasury book | 5-57% of AFS (Mercer sample); about one fifth on average (Bank Director) | Earn-back does not depend on tranche size; only the capital hit scales (0.37% of CET1 per 20%). |
| Buffer loss limit (duration) | Reported mix's use (about 3% of Tier 1) plus a stated margin | about 2.8% (where stressed coverage at 100% starts to bind, coverage_budgets.csv); 3.5% (lowest cap where reinvest-only is feasible); 5% (draft 1); 15% (OCC/Basel whole-bank outlier scale; buffer is only part of the bank) | Duration add-on at 5%: +0.088bn income, +1.159bn worst Basel loss; at 10%: +0.233bn and +4.105bn (repositioning_split.csv). |
| Liquidity triggers | Changes from the 31 Dec 2025 values | Absolute levels (m* < 1, SC < 100%): breached on day one under base assumptions | Absolute levels would put the bank in the warning zone at the start. |

**Decision:** the Lead's levels are in the paper draft; the team may replace any of them before submission. The paper labels all levels as the authors' proposals.

## D3. EVE method: bucketed duration gap instead of Basel's 19-bucket cash-flow method (decided 2026-12-11)

**Issue.** Basel's standardised EVE method (SRP31.95-31.129) slots each position's contractual repricing cash flows into 19 time buckets and discounts them under each shock. Those cash flows are internal to USB. Public filings give balances in a few maturity or repricing bands (Call Report: <=3m, 3-12m, 1-3y, 3-5y, 5-15y, >15y; 10-K Table 7 and Note 13), not cash flows.

**Decision (user, 2026-12-11).** Use a duration-gap estimate computed band by band: each band's value change = -(band duration) x (amount) x (Basel shock at that maturity), summed over assets, liabilities and hedges. It keeps Basel's six shocks, the 15%-of-Tier-1 line, the exclusion of equity and the deposit caps; it replaces only the cash-flow slotting. The OCC handbook (2020, p.22) names duration-based EVE models as a standard approach. Method: [eve_method.md](eve_method.md) §2; departures from the standard: §7.

**Paper wording (sidenote, our decision):** "Because the contractual cash flows Basel's standardised method requires are not public, we apply Basel's shocks and deposit caps with a duration-based method on the maturity bands USB discloses. This is our choice, not a regulatory method, and the result is our estimate, not USB's figure."
