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
