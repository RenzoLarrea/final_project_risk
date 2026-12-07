# Decision rule: repositioning and duration (proposal for user review, 2026-12-07)

Status: ACCEPTED by the user 2026-12-07 (structure and levels). Being written into the paper. Replaces the draft-1 position "do not sell the AFS Treasuries", which failed the constraint-justification rule (.claude/skills/gap-review/SKILL.md).

## Two separate decisions
A bank risk team judges them separately; the draft-1 frontier mixed them.
1. **Repositioning:** sell low-coupon AFS Treasuries and buy back the same maturities at market yield. This is a capital-for-earnings trade, judged on capital and earn-back.
2. **Duration:** how much rate risk the buffer holds. This is judged on the buffer loss limit and the liquidity triggers.

## Evidence (all rows Verified 2026-12-07 unless marked)
- **Capital is the test practitioners state.** Each trade is framed as keeping CET1 at or above a target after the loss:
  - Synovus: CET1 target 10.0-10.5%, loss of about $275m on about $1.6bn sold, earn-back about 5 years.
  - Comerica: 10% strategic target.
  - Truist: CET1 12.4% to 11.4% pro forma.
  - Key: CET1 10.5% to 10.8%, with new equity.
  - Source: lit_matrix REPOSITIONING 1-4.
- **Earn-back is disclosed, not a required hurdle.**
  - Small banks reported about 1, 2.1, 3.27 and about 3 years; Synovus about 5 years.
  - Mercer's 2023 sample ran 1-2.8 years and defines earn-back as equity impact divided by after-tax earnings pickup.
  - Bank Director (2025) reports banks accepting longer earn-backs.
  - Source: lit_matrix REPOSITIONING 3, 5, 7, 8.
- **Trades are partial.** Banks sold 5-57% of AFS (Mercer); the average trade was about one fifth of the portfolio (Bank Director).
- **USB repositions in small steps:**
  - $(118)m in 4Q23 and $(140)m for 2023 (4Q23 release; lit_matrix REPOSITIONING 6);
  - 1H26 losses from repositioning a portion of the portfolio (10-Q 2Q26, PDF p. 25; reg_checklist).
- **USB's capital:**
  - CET1 requirement 7.1% (4.5% minimum + 2.6% SCB, held to 1 Oct 2027);
  - CET1 ratio 10.8% at 2Q26;
  - no numeric CET1 target, EVE limit or NII limit disclosed (phrase searches only; that negative claim stays Unverified).
  - Governance: the board approves the risk appetite, ALCO sets the IRR guidelines, and NII sensitivities are reviewed monthly (reg_checklist).
- **Rules give the structure, not the levels.** 12 CFR 252.34(a), (g) require a board-approved liquidity risk tolerance and limits. 252.34(f) requires early-warning indicators. No U.S. rule sets a realized-loss budget or a buffer price-loss limit (reg_checklist).
- **Liquidity value without sale.** Treasuries can be pledged at the discount window at 95-99% of market value, falling as duration lengthens (reg_checklist, DW rows).

## Model numbers (workspace/outputs/repositioning_split.csv)
Pre-tax; realized loss is the F13 upper bound; earn-back is tax-invariant when loss and pickup are taxed at the same rate.

| x0 placement | Loss, full sale (% CET1) | Earn-back, coupon reset only |
|---|---|---|
| 5y (base) | 1.84% | 4.1 years (3.7 if bills are included) |
| 1/3 2y + 2/3 5y | 1.84% | 4.5 years |
| all 10y | 1.84% | 2.9 years |

- A 20% tranche costs 0.37% of CET1 at the same earn-back.
- Duration add-on from the repositioned mix to the 5% cap point: +0.088bn income and +1.159bn worst Basel loss. At 10%: +0.233bn and +4.105bn.

## Proposed rule (levels are the authors' proposals, to be set by the board and ALCO under 252.34)
1. **Repositioning: allowed in tranches of up to about one fifth of the AFS Treasury book**, when all of these hold:
   - (a) pro forma CET1 after the loss stays at or above a management target. We propose 10%, the low end of peer targets: Synovus 10.0-10.5%, Comerica 10%.
   - (b) earn-back on a book basis is within the range peers disclose. We propose 3 years, the upper end of the Mercer sample and the small-bank cases.
   - (c) any fair-value hedge on the lots sold is unwound or re-designated, with its cost counted in the loss.
   - Under (b), the base placement (4.1 years) does not qualify today. Repositioning becomes eligible as the earn-back falls: higher market yields, or bonds rolling down toward maturity.
   - The trigger is reviewed quarterly by ALCO.
2. **Duration: a buffer loss limit set as a share of Tier 1, approved by the board.** We propose to anchor it at the reported mix's current use (about 3% of Tier 1) plus a stated margin, not at a level that makes our preferred variant feasible. A change of more than X in the pool's worst Basel loss triggers ALCO review.
3. **Liquidity triggers:**
   - stated as changes from the 31 Dec 2025 starting values (m*, stressed coverage), so none is breached on day one;
   - the LCR trigger sits in a separate "buffer size" table, with Category II readiness: HQLA shortfall of $12.5bn at 4Q25 under alpha = 1 (category2_shortfall.csv).

## Open points for the user
- Accept the two-decision split and the rule structure?
- Levels: 10% CET1 floor and 3-year earn-back (peer-anchored), or other levels the team prefers?
- The answer to the research question then reads: the income-maximizing policy is the reported mix plus opportunistic, capital-gated repositioning, with any duration added only within the board's loss limit.
