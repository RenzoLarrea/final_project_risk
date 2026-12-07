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
