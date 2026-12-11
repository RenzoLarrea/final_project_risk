# Editorial Decision Package: Round 1

Artifact: `docs/review/design_brief.md` (pre-build design brief, not a manuscript), together with `docs/superpowers/plans/2026-12-07-mbs-pool-extension.md`.
Panel: EIC (course examiner), R1 (methodology), R2 (bank regulation), R3 (treasurer/ALM), DA. Reports are in this folder. Date: 2026-12-08.

`calibration_status: NOT_CALIBRATED`

## Process disclosures (deviations from ARS full mode)
- **No sprint contract.** Every seat ran on the narrative template, so no scoring matrix or failure-condition arithmetic exists. Cards are `criteria_binding_unavailable`, and no venue-alignment claim is made.
- **The panel was re-run.** The first five seats were interrupted before writing anything and were re-dispatched on 2026-12-08 with the same cards. Seats did not see each other's outputs.
- **One model for all seats.** All seats, and this synthesis, are the same model. Role separation is not evidence of independent errors.
- **Omitted steps.** No cross-model decision check (`ARS_CROSS_MODEL` not set). No checker scripts, provenance artifact, or JSON `revision-roadmap/1.1` file; the roadmap below is the markdown form only.
- **Spot checks.** The synthesizer re-read two output files to settle DA C1 and C3, plus the R2 correction to §4.6 (`frontier_mbs.csv`, M0, θ none: `dnii_p200` 1.875 at cap 3, 1.672 at cap 5, binding `cap:parallel_up`; `category2_shortfall.csv`: shortfall range 8.566-12.467). These checks add no new review comments.
- **Unverified outside claims.** R3 marked several as UNVERIFIED (AOCI rule status, ASC 326-30 paragraph, the SVB hedge unwind). None of them drives the decision.

---

## Part 1: Editorial Decision Letter

### Decision: **Major Revision** (of the design, before drafting)

All four non-DA seats independently recommend Major Revision. None recommends Reject, and every seat says the core thesis survives and every blocking issue can be fixed before 21 Dec 2026 using data already in the repository. Two items would need new data, and each needs the user's permission (see "Decisions needed").

### Reviewer summary matrix

| | EIC | R1 | R2 | R3 |
|---|---|---|---|---|
| Recommendation | Major | Major | Major | Major |
| Confidence (self-reported) | 4 | 4 | 4 | 4 |
| Key strength | Validation discipline above the star papers; regulatory grounding | Well-posed LP, freeze enforced in code, 298 tests pass | SRP31 shocks, Level 2 cap and outflow table correct against source text | Right practitioner question; capital-denominated limit |
| Main concern | Guidance points not engaged by built work; no stat+ML model | Not out-of-sample; degenerate LP; liquidity rows never bind | D2 HQLA split contradicts the Call Report; 15% test misapplied | Sell-only (no swaps); "insurance" is a directional trade; no implementation design |

### Points of agreement

**[CONSENSUS-4] The MBS sale result is a solver artifact on the "encumbered" sleeve (SC-1).**
- EIC W8a, R1 W2, R2 W1 and R3 W4 all raise it, and the DA reports it too (M2).
- The three MBS sleeves have identical yield, duration and convexity, so the LP is indifferent among them. It happens to sell the sleeve the design calls encumbered (24.30 of the 30.51 sold at cap 3).
- The DA's re-solve with that sleeve held fixed makes caps 3% and 4% infeasible.
- R2 adds that the "encumbered" label itself is not supported. Pledged securities total about 18bn, against roughly 59bn treated as non-HQLA. Call Report RC-B splits the holdings into GNMA (Level 1) and FNMA/FHLMC (Level 2A), and USB's disclosure points to the 249.22(b)(3) subsidiary cap.
- *Severity split:* EIC rated this Minor; R1, R2 and R3 rated it Major. **Resolution: Major.** This is domain and method territory (R2, R1), and the headline cap-3 result depends on it.

**[CONSENSUS-3] The Basel liquidity constraint never binds, so guidance (1) is answered only negatively (SC-2).** Raised by EIC W2, R1 W3 and R2 W3; R3 is silent on the claim itself, and the DA reports it (C2).
- No LCR or Level 2 cap row binds in any of the 558 optimal rows.
- R1 found that a precondition check returns "infeasible" at a 100% outflow adjustment before the LP can act.
- R2 notes that the case where the LCR binds is real and current: USB's average assets are 694.7bn against the 700bn Category II line (10-Q 2Q26).

**[CONSENSUS-3] The backtest shows a directional duration trade, and there is no ex-ante cap rule (SC-3).** Raised by EIC W3, R1 W1 and R3 W3; R2 is silent, and the DA reports it (M3).
- The sign of net minus x0 follows the sign of the rate move in every window.
- No rule for choosing the cap exists that is independent of the replays.

**[CONSENSUS-3] The whole-bank IRRBB layer is undesigned, and the 15% test is being read against a pool figure (SC-4).** Raised by EIC W4, R2 W2/W8 and R3 W6; R1 is silent, and the DA reports it (C1, M6).
- SRP31.82 compares *whole-bank* maximum ΔEVE with 15% of Tier 1.
- The U.S. has not adopted it as a rule; the OCC Handbook uses it as an examiner reference at $700bn and above (R2).
- The 12.04% pool figure must never sit next to the 15% line.

### Below the consensus bar
- **[CORROBORATED] EIC W1, R1 W6: no stat+ML estimation model (SC-5).** DA-corroborated (M7). Both seats prescribe the same remedy: a pre-registered challenger to D3 on MBB data, entering only as a labeled, frozen variant (M_EST), never replacing M0.
- **[CORROBORATED] EIC W3d, R3 W1: swaps are missing as the alternative to selling (SC-6).** USB's 10-K discloses portfolio-layer hedges, with $9.2bn designated. `hedged_share_band.csv` already exists for Treasuries.
- **[CORROBORATED] R1 W9, R3 W2: realized loss and the capital regime are outside the objective (SC-7).** Opt-out and AOCI-recognized regimes give opposite readings of "sell".
- **[CORROBORATED] R1 W5, R2 W7b: D3 is mis-cited and its errors are under-reported (SC-8).** DA-corroborated (M5). The values are in Fuster et al. Table A.4 panel B, p.59, not Table 1. The prediction errors in all windows include a wrong sign in 2023 drift.
- **[CORROBORATED] EIC W7, R3 W5: Implementation (outline VI) is only a heading (SC-9).**
- **[SINGLE-REVIEWER] R2 W4: "LCR indifferent to duration within Level 1" is true only statically (SC-10).** Duration re-enters through fair-value HQLA, Reg YY buffer discounts, discount-window margins and the 249.22(a)(3) hedged-HQLA adjustment.
- **[SINGLE-REVIEWER] R1 W4: MBS carry and MBB MTM are on mismatched bases (SC-11).** Make the total-return basis primary.
- **[SINGLE-REVIEWER] R2 W7a: the §4.6 shortfall range is wrong (SC-12).** It should read 8.57-12.47, not 9.99-12.47. Confirmed by the synthesizer spot check; this was the brief author's transcription error.
- **[SINGLE-REVIEWER] R2 W6: D8 (MBS never reprice in NII) departs from the DIS70.5 constant-balance-sheet convention (SC-13).**
- **[SINGLE-REVIEWER] R2 W5: quarter-average LCR data is mixed with 31 Dec spot balances in D2 (SC-14).**
- **[SINGLE-REVIEWER] EIC W5: the scope exceeds 12-15 pages and there is no page map (SC-15).**
- **[SINGLE-REVIEWER] EIC W6: Section III has no statistical description of the data (SC-16).**
- **[SINGLE-REVIEWER] R1 W7: the 2023 drift window is omitted from §5.1.4 (SC-17).** DA-corroborated (m3).
- **[SINGLE-REVIEWER] R1 W8: the freeze timeline cannot be verified in this copy (SC-18).**
- **[SINGLE-REVIEWER] R3 W7, W8, W9 (SC-19 to SC-21).** W7: tie the HQLA-MTM tripwire to LCR headroom. W8: justify a buffer-level limit by run liquidation value. W9: wording that triggers intent-to-sell accounting, and the AFS-to-HTM escape.

### Points of disagreement
- **Is the replay "out-of-sample"?** EIC (S1, S2, criterion table "MEETS") calls the validation a strength above the star papers. R1 W1 says no window is out-of-sample: D11 was decided after the 2026 replay had been seen, and 2023 lies inside the D3 sample.
  - **Editor's resolution:** both hold, at different levels. The freeze discipline does exceed the course norm (EIC). The *label* must still follow R1, the methodology seat: "post-snapshot replay (allocation frozen, design not blind)".
  - The integrity rule in GOALS.md makes the stricter label binding. R1's prospective 30 Jun→30 Sep 2026 test is the way to earn a genuine out-of-sample claim.

### DA CRITICAL adjudication

`da_critical_adjudications: [C1=VALIDATED, C2=VALIDATED, C3=VALIDATED]`

**C1, circular thesis: VALIDATED (partly).**
- **DA's argument:** the pool cap is set by the analyst. SRP31's 15% is a whole-bank screen, and at a 15% pool cap the LP *adds* duration (income 4.878 vs 4.761).
- **Corroborated by:** R2 W2 (the outlier test is whole-bank, not a pool limit), EIC W3 (no ex-ante cap rule) and R3 W5 ("choose the cap from a stated principle").
- **Assessment:**
  - The circularity charge holds against the wording "the binding discipline is value loss". A cap binds because it is set below current exposure.
  - It does not hold against the existence of a limit. Some body must set a risk appetite, and showing what each level costs is legitimate.
  - The defect is the missing anchor.
- **Required response:**
  - Derive the pool cap as a stated share of a whole-bank 15% ΔEVE budget, using the §6.1 estimate, or from LCR headroom.
  - State the rule before showing replays.
  - Rename the axis "pool loss budget".

**C2, liquidity half hollow: VALIDATED.**
- **DA's argument:** pool size is fixed and every move raises HQLA, so the LCR can never bind.
- **Corroborated by:** EIC W2, R1 W3 and R2 W3 (CONSENSUS-3).
- **Assessment:** confirmed by R1's run of the code and by the binding column.
- **Required response:**
  - Make the 100% outflow (Category II / 700bn) case a main scenario.
  - Remove the precondition so the LCR row decides feasibility.
  - Add demand-side levers and stresses (§6.2) and report the LCR shadow price.
  - Fix the encumbered-sleeve rule first (SC-1), or the result will depend on an arbitrary sale.

**C3, EVE traded for unmodeled NII risk: VALIDATED.**
- **DA's argument:** de-risking to cap 3 raises the pool's ±200 NII sensitivity from 0.852 to 1.875bn. The increase lands on the down-rate side, where USB already reports −1.83%.
- **Corroborated by:** R3 W3. The synthesizer's spot check confirms 1.875 (cap 3) and 1.672 (cap 5).
- **Assessment:** valid. Guidance (2) names EVE *and* NII. The DA's "about 6% of FY2025 NII" is the DA's own arithmetic and must be regenerated by script before any use.
- **Required response:** present a two-axis frontier (ΔEVE parallel-up against ΔNII down-200), or add an NII row, and drop the bare "insurance" wording.

None of the three is grounds for rejection. Each blocks drafting until addressed.

### Decision rationale
Every seat agrees the engineering is unusually strong: frozen allocations, 298 tests, and SRP31 and 12 CFR 249 mechanics checked against source text. The insight "the static LCR does not see duration within Level 1" is a real one. The design fails at three joints, and these are where the grade is decided:
- **Guidance (1)** is never exercised: the LCR never binds.
- **Guidance (2)** is answered on a pool slice: there is no whole-bank EVE/NII, NII effects are ignored, and the 15% test is misapplied.
- **The strategy** rests on an arbitrary, possibly infeasible sale, with no swap alternative and no ex-ante cap rule.

Together these fall on the two 30% rubric criteria. The panel also points to one coherent repair, rather than a list of patches:
- whole-bank estimate as the spine;
- pool LP as the lever;
- the 100% outflow regime as the case where Basel liquidity binds;
- an EVE-vs-NII, sell-vs-swap trade-off as the strategy.

The current results stay as supporting evidence. Hence Major Revision, not Reject.

### Blocking issues

| Ref | Blocking issue | Sources | Evidence anchor | Roadmap |
|---|---|---|---|---|
| R1 | Liquidity constraint never binds; guidance (1) unexercised | EIC, R1, R2, DA-C2 | `table: frontier_mbs.csv binding column; optimize.py "if lcr_pub < 1.0"` | REV-2 |
| R2 | No whole-bank anchor: cap is circular, 15% misapplied, NII trade-off unmodeled | EIC, R2, R3, DA-C1/C3 | `text: §3 "binding discipline"; frontier_mbs.csv dnii_p200` | REV-3, REV-4 |
| R3 | Degenerate LP sells encumbered collateral; D2 split contradicts RC-B | EIC, R1, R2, R3, DA-M2 | `table: mbs_summary.csv M0 cap 3 mbs_sold_mbs_nonhqla 24.300` | REV-1 |

---

## Part 2: Revision Roadmap

### Required (must fix before drafting)

| Ref | Item | Sub-claims | Severity | Source | Cost scope | Acceptance criterion |
|---|---|---|---|---|---|---|
| REV-1 | Rebuild the D2 MBS HQLA split from Call Report RC-B (GNMA→L1; FNMA/FHLMC and CMOs→L2A). Relabel the residual "excluded under 249.22(b)(3) or encumbered". Pre-declare a tie-break: pro-rata sale, or encumbered sleeve immovable in the base. Widen the L2A sensitivity to 31-33bn. | SC-1, SC-14 | major | R1, R2, R3, EIC | re_analysis | A yield perturbation of 1e-6 leaves the sleeve split unchanged; LCR is monotone in cap; caps 3/4 are re-reported (may be infeasible) |
| REV-2 | Make Basel liquidity bind: drop the precondition when the LCR row exists; run α=1.00 as a main scenario; add demand-side levers and stresses from `funding_profile.csv` and `uninsured_share.csv`; report the LCR shadow price. | SC-2 | major | EIC, R1, R2 + DA-C2 | re_analysis | `"lcr"` appears in `binding` with a positive shadow price in at least one pre-declared scenario |
| REV-3 | Design and build the §6.1 whole-bank IRRBB estimate to R2's spec: DIS70.4 conventions; RC-B/RC-C/RC-E repricing buckets; SRP31 Table 4 NMD caps; USB swaps; six scenarios; ΔEVE/Tier 1 vs 15%; ΔNII; post-shock LCR; low/base/high band. Every output is labeled an estimate. | SC-4 | major | EIC, R2, R3 + DA-C1 | new section + re_analysis | Every input cites a filing line; modeled ±200 ΔNII is compared with USB Table 20/9 as a reasonableness check |
| REV-4 | Anchor the cap ex ante as a stated share of the whole-bank 15% budget, or of LCR headroom. Present a two-axis frontier (ΔEVE parallel-up vs ΔNII down-200). Replace "insurance" with "duration reduction with a known carry cost", plus a payoff-vs-Δy plot over all windows. | SC-3, DA-C1, DA-C3 | major / critical | EIC, R1, R3 + DA | re_analysis + section | Rule stated in the brief before replays are shown; dnii shown for every cap |
| REV-5 | Add swaps as a strategy (pay-fixed overlay with carry, VM outflow, no realized loss) and compare sell vs swap vs mix. Run x0 net of an existing-hedge band. | SC-6 | major | R3, EIC | re_analysis | Swap variant frozen with a hash; comparison table in §V |
| REV-6 | Relabel the replays as "post-snapshot replay (allocation frozen, design not blind)". Report every window (including 2023 drift) on the total-return basis as primary. | SC-17, SC-11, split resolution | major | R1, DA | section | No unqualified "out-of-sample"; replay table row count equals the CSV's (panel, window) pairs |
| REV-7 | Fix the factual errors: §4.6 range 8.57-12.47; D3 cite Table A.4 panel B p.59 (brief and plan); report D3 errors for all windows. | SC-8, SC-12 | major / minor | R1, R2 | sentence | grep finds no "Table 1" for D3; figures come from `paper_numbers.csv` |
| REV-8 | Design the Implementation section to R3's 7-point blueprint: limit hierarchy, traffic lights, numeric tripwires tied to LCR headroom and deposit outflows, realized-loss budget, roles, cadence, next-quarter monitoring. Thresholds are labeled illustrative. | SC-9, SC-19 | major | R3, EIC | section | Limit table with metric, limit, trigger, frequency, owner, action |

### Suggested (should fix)

| Ref | Item | Sub-claims | Source | Cost scope |
|---|---|---|---|---|
| REV-9 | Stat+ML estimation model as a pre-registered D3 challenger, per R1's §6.4 design: time-blocked split with 2026H1 as test; benchmarks D3, random walk, OLS; no ML extrapolation to 200bp; enters only as M_EST. | SC-5 | EIC, R1 | new_data (2024 yields) + re_analysis |
| REV-10 | Two capital lenses (opt-out vs AOCI-recognized) plus a realized-loss budget row or penalty. Verify AOCI and Category status against 12 CFR 217 before asserting. | SC-7 | R1, R3 | re_analysis |
| REV-11 | Qualify the thesis sentence: the LCR is duration-blind statically; duration re-enters via FV HQLA, Reg YY, DW margins and 249.22(a)(3). Add one NSFR paragraph. | SC-10 | R2 | sentence |
| REV-12 | D8: reprice 12-month MBS paydown in NII, or state it as a DIS70.5 deviation and bound it. | SC-13 | R2 | re_analysis |
| REV-13 | One-page map from content to outline I-VIII within 12-15 pages; cut the actual-4Q22 replays, switches and most sensitivity tables. | SC-15 | EIC | other: plan |
| REV-14 | Section III statistics: Δyield and MBB return statistics; LCR/outflow ranges. | SC-16 | EIC | section |

### Consider
- REV-15: prospective 30 Jun→30 Sep 2026 test against the actual 3Q26 LCR (R1 W1). Needs an MBB download past 30 Jun 2026.
- REV-16: freeze-timeline table in the appendix (R1 W8).
- REV-17: R3 W8/W9 wording (run liquidation value as the rationale; "restore via hedges or sales at ALCO's discretion"; an HTM-inclusive companion metric).

### Decisions needed from the user (not reviewer findings)
1. **Downloads (each needs permission):** 2024 Treasury par yields (REV-9); MBB after 30 Jun 2026 (REV-15); optionally MBB history back to 2007 (REV-9).
2. **Stat+ML requirement:** does it apply this year? This sets REV-9 as must or should.
3. **GOALS.md:** update its whole-bank rule to match the 2026-12-07 amendment.
4. **Scope cuts (REV-13):** needed to fit REV-1 to REV-8 into 13 days.
