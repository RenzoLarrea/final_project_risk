# Learning log

Plain-language notes: what a risk team does at each step and why. Append only; 5-10 lines per step, with suggested readings.

## S0 - Setup, memory rules, patterns survey (2026-12-06)
- A bank risk team keeps a documented, auditable trail: every number and rule is traceable to a source. We copied that habit by tagging each memory entry with its source, a verified date and a status.
- A "stale or unsourced note" is the research version of an undocumented model input; a small checker script flags them, much as model-validation teams flag undocumented assumptions.
- The verifier agent plays the role of independent model validation: it checks the work but does not rewrite it (the "second line of defence" idea).
- Code does all the arithmetic; the language model only reads and organizes. That keeps numbers reproducible, like a risk team's controlled model code.
- Each helper agent gets a narrow job, allowed sources and exclusions, like a scoped audit engagement, so work is not duplicated or silently widened.
- We surveyed Anthropic's published agent patterns and kept the ones that fit (small injected plan file, resets with handoff, separate verifier) and skipped the rest, with reasons in anthropic_patterns.md.
- Suggested readings: (1) Basel Committee, "Interest rate risk in the banking book" (BCBS d368), overview sections; (2) Basel Committee, "Basel III: The Liquidity Coverage Ratio and liquidity risk monitoring tools" (BCBS 238), the HQLA definition; (3) Fed SR 11-7 "Guidance on Model Risk Management", on independent validation.

## S1 - Audit, bank data, literature (2026-12-06)
- Shock sizes and haircuts are not things you remember; a risk team looks them up in the current rule text and cites the paragraph. Ours changed (USD 200/300/225bp, not 400/500/300) the first time an independent check ran.
- A bank's "LCR floor" depends on its size category: USB is Category III: the 85% reduction applies to the outflow side of the ratio (corrected in S2), so the published LCR is still held to 100%, and the constraint is HQLA >= 0.85 x net outflows.
- The HTM book is mostly MBS and cannot be sold in our rules, so only reserves and AFS Treasuries/agencies (about 53% of real HQLA after the S2 correction) can move. Real treasury teams call this the "movable" part of the buffer.
- Level 1 assets all have 0% haircut, so the regulatory LCR cannot tell reserves from Treasuries apart; the mix is decided by income and rate risk, with stressed coverage as the extra liquidity test.
- Suggested readings: (1) Ihrig et al., FEDS 2017-092r1 (model section): the closest model to ours. (2) Feinstein, Hałaj, Sojmark, arXiv 2407.03285: HTM optimization after SVB. (3) Feldberg, Yale SOM note on SVB and the LCR: why the Level 1 mix does not move the LCR. (4) BCBS d578 (July 2024): what changed in the IRRBB shocks and why. (5) BCBS SRP31 IRRBB chapter: how EVE and NII are defined. (6) Drehmann and Fu, BIS WP 1372: how the LCR interacts with reserve demand. (7) Hałaj (2013) sections 3.2-3.3: the objective and constraint set we adapt. (8) Barr speech, Sep 2024: the supervisory view of reserves and Treasuries as same-day liquidity (snippet only, unverified).

## S2-S3 - Model spec and first run (2026-12-06)
- A spec is reviewed by people who did not write it: a Verifier on sources, a second model on formulas (the Hull audit), then a code reviewer. Each found something the author missed (wrong LCR form, a negative-budget rule, a wrong-tenor shock). That layered review is the point of model validation.
- Every formula needs a pedigree: textbook (Hull), regulation (Basel), paper (Halaj) or custom. Custom formulas are fine if labeled; hiding them is not. See formula_provenance.md.
- Duration and convexity are exact only for parallel shifts. Basel's shocks are not parallel, so we measure the error against full repricing (about 1% of price at 10 years) instead of assuming it is small.
- One input can decide the result: the assumed duration of the fixed HQLA moves where stressed coverage binds from 3% to never (infeasible at 7 years). A risk team reports a band, not a point.
- Shadow prices (duals) answer "what is one more unit of risk budget worth"; in a degenerate case they are not unique, so we report NaN.
- Suggested readings: (1) Hull, Risk Management and Financial Institutions, ch. 14 (duration, convexity, partial durations) and ch. 26.2.5 (LCR). (2) BCBS SRP31 (IRRBB) paragraphs 31.82-31.93: how the six shocks are defined. (3) Tuckman and Serrat, Fixed Income Securities, on key-rate durations. (4) Fed SR 11-7 on model risk management: why independent review exists.

## Gap review - independent review / "second line" (2026-12-07)
- Banks separate who builds from who challenges. The first line (treasury/ALM) builds the model and runs the book; the second line (independent risk management, model risk management) challenges whether the model is fit for its purpose; the third line (internal audit) checks that the process was followed. U.S. supervisors expect this "effective challenge" from people with the competence, influence and independence to change the outcome (SR 11-7 model risk guidance; the review notes SR 26-2 replaced it in 2026, not yet read).
- Why: the builder checks work against their own spec, so a wrong spec passes every check. Our Verifier was a first-line check (does the source say it?). The gap analyst and adversarial reviewer are the second line: is the question, the evidence and the strategy right?
- What it found here that the first line could not: the "riskless" end of our frontier carries the most earnings risk if rates fall; every optimal mix sells the whole AFS Treasury book at a loss; the rules we cited are Basel, while U.S. law (Reg YY 252.35, SR 10-1) is what binds USB. None of these is a citation error; all are design questions.
- Test the reviewer too: a holdout set (questions the reviewer never saw) shows whether it finds real gaps or just restates the spec. Here it found 4 of 5 plus about a dozen the holdout lacked.
- Suggested readings: (1) Fed SR 11-7, "Guidance on Model Risk Management", section on effective challenge and validation. (2) OCC Comptroller's Handbook, "Interest Rate Risk", section on independent review. (3) BCBS, "Corporate governance principles for banks" (2015), principles on risk management and internal audit (three lines).

## S4b - Switches, freeze-before-replay, append-only corrections (2026-12-07)
- Options, not forks: R2-R5 became switches in one model (default off = base), so the team compares six variants on the same inputs instead of maintaining six models. A small grid (each switch alone + one combination) beats all 16 combinations: each extra variant must be frozen and replayed.
- Freeze before you look: every new allocation file got its SHA-256 recorded and committed before any replay touched it. This is how a risk team proves a backtest was not tuned to the outcome (anti-lookahead).
- Two windows, opposite answers: rates up (2026 oil) favored not holding duration; rates down (March 2023) favored keeping the bonds. A strategy that never loses much (reinvest-only) can beat one that wins in one regime. That is the case for limits and triggers over a point optimum.
- Append-only memory: executors add correction rows; the Verifier marks old rows Superseded; the Lead archives. Slower than editing, but the history shows who changed which fact and why (audit trail, like a bank's model change log).
- Suggested reading: Basel Committee (2005), "Studies on the Validation of Internal Rating Systems", WP 14, section on backtesting limits (few observations, regime dependence).

## Draft review - omitted adverse results and justified constraints (2026-12-07)
- The Verifier confirmed about 175 numbers in paper draft 1, yet the critics found the argument broken: the draft left out four results already computed in the repo that cut against its recommendation (the recommended point's oil-window loss, a window choice that reverses a ranking, total return on the forward curve, the AFS hedges). Checking what is written does not catch what is missing.
- How a risk team guards against this: model validation and internal audit ask for the full set of results, including adverse ones, and a documented reason for every exclusion. The project now requires an adverse-results inventory before any draft goes to review (gap-review skill).
- Constraints need a reason a risk team would accept: a risk appetite, a capital or earnings budget, a rule or documented practice. "Do not sell underwater bonds" is not a constraint a bank writes down; it writes a decision rule such as "sell only if the realized loss fits the capital budget and the earn-back on a book-yield basis is under N years". Banks did run loss-sale repositionings in 2023-25 when the earn-back was short.
- Suggested readings: (1) Fed SR 11-7, section V (validation: outcomes analysis and evaluation of conceptual soundness). (2) A bank's published risk appetite statement (e.g. in a 10-K risk-management section) to see how limits are tied to capital and earnings. (3) Industry notes on securities repositioning and earn-back (S&P Global Market Intelligence, 2023-25).
