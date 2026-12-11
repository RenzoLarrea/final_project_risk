# Planning session notes — 2026-12-10 (ARS plan mode)

Status: **planning only, nothing drafted.** Step 1 (thesis) is done as a working draft. Step 2 (chapter-by-chapter) has not started.
Due: 21 Dec 2026. Read this first in the next session; it records what was decided, why, and the traps found along the way.

## 1. Where the question ended up, and why

| Stage | Question | Why it changed |
|---|---|---|
| Start | "Is USB well defended against the oil/Iran-war shock?" | Descriptive. It only measures exposure, close to what the SVB star paper already did. |
| Team's tension | "Odd why they'd do that… it supposedly deteriorates their liquidity and interest-rate resilience." | This is the real research question in embryo. |
| Now | Evaluative: was USB's shift from Level 1 to Level 2A a good trade, and what limit should govern it? | The rubric weights modeling and strategy at 30% each. The original "defended?" question survives as the foundation. |

**Working thesis question** (team's version, corrected; the team still has to confirm it in their own words):

> The 2026 rate rise coincided with the Iran war. Starting from its 31 Dec 2025 position, how much room did USB have against the Basel liquidity and rate-shock standards? Did the shift from Level 1 toward Level 2A during the rise earn enough NII to justify the EVE and liquidity room it used up? What limit should govern that trade next quarter?

- **Type:** evaluative.
- **Scope:** USB, public data only. The securities buffer, plus a whole-bank EVE estimate only if one is built. No claims about USB's motives. The war is named as a cause only to the extent the checked sources say so.
- **Three parts:**
  1. Prepared? This is the 31 Dec 2025 snapshot.
  2. Good trade? This is the 2026 shift.
  3. The rule going forward: a 1Q27 limit plus tripwires.
- **Not yet a thesis *claim*.** It becomes one ("the shift earned X while using Y% of the limit; the limit should be Z") only after the results exist.
- **Action:** each team member writes down their expected answer *before* running the numbers. This is the hypothesis, and it guards against hindsight.

## 2. Decisions and their reasons

1. **One question, not two equal halves.** Liquidity and rate risk both stay because the professor asked for both. But rate risk (EVE versus NII) is the question, and liquidity is tied into it through the Level 1 → Level 2A shift. *Why:* round-1 review criticized two parallel analyses in which the LCR never binds.
2. **The backtest tests an ex-ante rule, not a hindsight-best balance sheet.** The rule is written using only information available before Feb 2026, then replayed (allocations are hash-frozen). It must include an opposite-direction window: 2023, when rates fell. *Why:* GOALS.md forbids choosing a policy with knowledge of its test period. Round 1 also noted "the sign of net minus x0 follows the sign of the rate move in every window," meaning a short-duration book looks smart whenever rates rise.
3. **The war's role is attributed by citation, not by our own analysis.** The wording is "the rise *coincided with* the war; [sources] attribute part of it to …", never "caused." *Why:* the integrity rule "do not present inference as fact." A causal claim would need its own event study.
   - Supporting fact from the repo: the Fed funds rate stayed flat at 3.63–3.64% from Feb to Aug 2026 (`fred_FEDFUNDS.csv`), while the 2Y rose from 3.38 to 4.14 and the 10Y from 3.97 to 4.44 between 27 Feb and 30 Jun. The rise was market-driven, which fits oil and inflation pricing but does not prove it.
4. **The rate-loss limit is both the yardstick and the recommendation.** It turns "what it cost" into "share of the allowed room used up," and it is also the 1Q27 rule.
   - Built: the LP in `workspace/scripts/optimize.py` treats the cap as a range, 0–15% of Tier 1.
   - **Open:** choose the cap from an anchor outside USB's own position (for example, a share of the Basel 15% outlier line) and fix it *before* the replay. *Why:* round 1 called it circular, since "the cap binds only because it is set below current exposure."
5. **Report what changed, never why USB did it.** "Consistent with a reach for yield" is allowed. "USB reached for yield" is not.

## 3. Gotchas (corrections made during the session)

- **EVE and NII are on opposite sides of the trade.** NII is what the shift *earned*. EVE (loss under the Basel shocks) plus lower buffer quality is what it *cost*.
- **The model is not "fitted."** It is an optimization (LP) on the 31 Dec 2025 balance-sheet snapshot. Fitting implies estimation, and none is done.
- **LCR units are USD millions.** TNCO rose by about **$5.7bn** (111,455 → 117,182, 4Q25 → 3Q26), not "5M."
- **TNCO is not a funding cost.** It is a regulatory estimate of stressed 30-day outflows. It says nothing about deposit betas; those come from deposit rates and NII in the 10-Q.
- **Level 2A is still HQLA** (15% haircut, Level 2 capped at 40%). The shift lowers buffer *quality*; it does not make the buffer illiquid. On the regulatory measure, liquidity improved.
- **Timing matters for rate risk.** MBS bought *after* rates rose lock in the higher yield. Losses fall on bonds held *while* rates rise. MBS also carry extension risk.
- **The LCR was already above 100%,** so "shifted to satisfy a higher LCR" asserts a motive that the data can't support.
- **Other stories fit the same LCR table:** reclassification (pledged securities becoming unpledged), or reserves leaving with deposits rather than Treasury sales. Name the data that would separate them: 10-Q purchases, Call Report holdings by type, deposit costs.
- **AOCI opt-out** (12 CFR 217.22(b)(2), relayed from the repo's fact check and not re-verified): AFS losses don't reach regulatory capital today. The opt-out ends if USB crosses into Category II ($700bn). So "didn't lose money" ≠ "no economic loss." The paper can make this point but must not claim hidden losses unless it measures them.
- **Gemini is not a citable source.**
- **A skeptic answer worth keeping:** risk management judges a decision by the risk it took, not by how it turned out. The trade is judged by (a) whether the extra NII was worth the extra loss under the Basel shocks, and (b) whether it stayed inside a limit that could have been set in advance.

## 4. Evidence already in hand

LCR decomposition from `workspace/outputs/usb_lcr_quarterly.csv` (USD mn; HQLA/TNCO reproduces the published LCR):

| Qtr | LCR | HQLA | Level 1 | Level 2A (wtd) | TNCO |
|---|---|---|---|---|---|
| 3Q25 | 107.3 | 115,707 | 109,833 | 5,874 | 107,868 |
| 4Q25 | 106.5 | 118,656 | 108,529 | 10,126 | 111,455 |
| 1Q26 | 107.9 | 121,767 | 102,714 | 19,053 | 112,862 |
| 2Q26 | 107.6 | 122,571 | 96,296 | 26,275 | 113,885 |
| 3Q26 | 109.1 | 127,872 | 99,948 | 27,924 | 117,182 |

Treasury par yields, 3M / 2Y / 10Y / 30Y:

| Date | 3M | 2Y | 10Y | 30Y |
|---|---|---|---|---|
| 31 Dec 2025 | 3.67 | 3.47 | 4.18 | 4.84 |
| 27 Feb 2026 | 3.67 | 3.38 | 3.97 | 4.64 |
| 30 Jun 2026 | 3.87 | 4.14 | 4.44 | 4.91 |
| 30 Sep 2026 | 4.20 | 4.88 | 5.29 | 5.64 |

Latest data, 3 Dec 2026: 2Y 4.86, 10Y 5.08.

## 5. Still missing before the thesis becomes a claim

1. The NII earned and the EVE/liquidity room used by the *actual* 2026 shift, computed by script. Only the LCR side exists now.
2. The anchor for the rate-loss limit, fixed before the replay.
3. Whether to build the whole-bank EVE estimate (labeled, cited inputs) with the days left. Without it, the conclusion is about the buffer only, and the thesis must say so.
4. The 1Q27 tripwires.

## 6. Sources

- **User-supplied, for the war/yields link. Not yet read or verified; check at the citation stage:**
  - Dallas Fed WP 2625 (strongest: research with a method; lead with it): https://www.dallasfed.org/research/papers/2026/wp2625
  - EC Autumn 2026 forecast (official, but EU-focused): https://economy-finance.ec.europa.eu/economic-forecast-and-surveys/economic-forecasts/autumn-2026-economic-forecast-shows-continued-growth-amid-higher-inflation_en
  - MSCI quick take (commentary, supporting only): https://www.msci.com/research-and-insights/quick-take/the-treasury-markets-iran-problem
  - Haver (commentary, supporting only): https://www.haver.com/articles/u-s-treasury-yields-and-oil-prices
- The essential literature map is still to be done (Literature chapter).

## 7. Resume here (next session)

### How to start

1. Run `/academic-research-skills:ars-plan`. This session ran in that skill's **plan mode**: the `academic-paper` skill, ARS plugin version 3.24.5. The next session needs the same skill loaded so it follows the same protocol:
   - `academic-paper/references/plan_mode_protocol.md`
   - `academic-paper/agents/socratic_mentor_agent.md`
   - Step 2.5 later also uses `deep-research/agents/socratic_mentor_agent.md` Layer 5.
2. Say: *"Resume plan mode from `docs/planning/plan_session_2026-12-10.md`. Step 0 and Step 1 are done; start Step 2 with Modeling."*
3. Claude should read this file plus `GOALS.md`, `docs/review/course_standard.md`, `docs/review/design_brief.md` and `docs/review/round1/editorial_decision.md` before asking anything.

### Protocol state

- **Step 0** (readiness) is done. The team has data and analysis but no settled question or literature map, so no deep-research referral was made.
- **Step 1** (thesis) is done as a working draft. See §1. The team still has to confirm the thesis in their own words. Convergence so far: C1 thesis clarity is partial; C4 owning limitations is yes.
- **Step 2** (chapter by chapter) is **not started**.
- **Step 2 order changed with the team's approval** (the protocol default is Introduction first). Plan in this order:
  1. Modeling (Method)
  2. Results
  3. Risk Management Strategy
  4. Discussion
  5. Literature
  6. Introduction and Executive Summary, last
- **Reason for the new order:** the Introduction depends on results that don't exist yet, and every open decision sits in Modeling. Write in roughly the same order.
- **Question pending to the team:** *"What part of the Modeling chapter do you expect to be hardest to get right, and why?"* Start there, then the chapter's main questions.
- **After Step 2:** structure outline, then Step 2.5 contribution sharpening, then Step 3 argument stress test. The final output is a Chapter Plan plus INSIGHT Collection.
- **Paper structure:** the course outline, sections I–VIII (`docs/review/course_standard.md`).

### Insights recorded so far

- `episode_framing`: the 2026 rise is a stress window that coincided with the war. Its cause is attributed by citation.
- `backtest_purpose`: the backtest tests an ex-ante rule and includes the 2023 falling-rate window.
- `lcr_decomposition`: from published data; motive unknown.
- `user_tension`: "odd why they'd do that… deteriorates liquidity and rate resilience."
- `thesis_statement`: see §1.

### Working style the team asked for

- **Stay in planning.** Do not draft paper text.
- **Push back** when something is weak, and give recommendations, not surveys.
- **The team are not experts.** Explain terms, and correct misreadings as brief planning notes.
- **Don't research sources unless asked.** The four links in §6 are checked at the citation stage.
- **Integrity rules in `GOALS.md` bind everything:** no inference stated as fact, no model numbers presented as USB's own, no policy chosen with knowledge of its test period, every number from a script or a cited filing.
