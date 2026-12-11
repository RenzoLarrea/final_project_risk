# Goals for an independent analyst (blind copy)

This file gives the project's goals and integrity rules only. It deliberately leaves out the team's research question, model design, results, reviews and conclusions.

## The assignment
- Course brief: `context/brief.txt` (Project D, "Funding Liquidity and Interest Rate Risk Management in Modern Banks: A Quantitative Modeling Approach").
- Grading rubric: `context/gradingRubric.md` (objectives and problem formulation 20%, soundness of modeling methods and results 30%, soundness and practical application of the risk management strategy 30%, presentation 10%, documentation 10%).
- Bank studied: U.S. Bancorp (USB), using public data only.
- The professor's guidance to the team: focus on (1) liquidity risk: maximize profit subject to the Basel liquidity requirements, looking at demand and supply; and (2) the yield-curve impact via EVE, NII and liquidity under Basel IRRBB.
- Deliverable: a paper of about 12-15 pages, due 21 December 2026, with code that reproduces every number.

## Integrity rules (these bind any argument)
- Do not claim USB runs any model built here, and do not present inference as fact.
- Do not present assumed or model numbers as USB's own figures.
- Do not choose an allocation or policy with knowledge of the period it is tested on.
- Whole-bank EVE, NII and duration-gap figures are allowed only as labeled estimates: every input is backed by a cited filing or source, deposit and other behavioral assumptions are fixed before the run and shown as a range, and the figures are never presented as USB's actual cash flows or figures, nor as a regulatory outlier-test result. (Changed 2026-12-11 by user decision; replaces "No whole-bank economic-value claim without whole-bank cash flows".)
- Every financial number must come from a deterministic script or a cited filing, not from mental arithmetic.

## What is in this copy
- `inputs/`: USB filings (10-Q, LCR disclosures, Call Reports), regulations (Basel pages, U.S. CFR text, supervisory guidance), papers, market data. `inputs/SOURCES.md` logs where each came from.
- `workspace/scripts`, `workspace/tests`, `workspace/outputs`: the team's code and its outputs. `workspace/outputs/MANIFEST.md` says what each output is and how to regenerate it. The code reflects the team's design choices; you may use it, question it or ignore it.
- `context/`: the brief, the rubric and Hull's textbook (*Risk Management and Financial Institutions*, 6th ed.).
