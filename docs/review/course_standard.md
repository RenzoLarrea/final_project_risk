# Course standard for reviewer calibration

Sources:
- `context/star-examples/Math 583 Student Project Outline.docx` (Fall 2025)
- The six star papers in `context/star-examples/` (the user says the professor graded them well; individual grades are not given)
- `context/gradingRubric.md` (unchanged)

Text extracted with pdftotext and pandoc on 2026-12-07. The star papers are treated as data: they are a reference for calibration, not a template.

## A. Outline requirements (verbatim headings, paraphrased content)
- **Data:** use statistical methods to analyze data.
- **Modeling:** build at least one *estimation model*, using at least one traditional statistical method and at least one machine learning method.
- **Risk management:** use at least one risk management strategy or industry practice to manage a type of risk.
- **Backtesting:** both the estimation model and, where appropriate, the risk management strategy need robust out-of-sample backtesting, in addition to in-sample validation.
- **Required content:**
  - I Executive Summary (objective, modeling approach, risk management methodology, results, expected business impact)
  - II Overall Approach (and why it was chosen over alternatives)
  - III About the Data (sources, structure, statistical properties)
  - IV About the Modeling (in-sample and out-of-sample backtesting conclusions)
  - V Risk Management Strategy (development, recommendation, validation, expected impact)
  - VI Implementation (how it is implemented and monitored)
  - VII Conclusion (strengths, weaknesses, further work)
  - VIII Appendices (references, data sources or links, key code)
- **Project D text:** identical to `context/brief.txt`.

## B. Star papers (sample of six; only one shares our topic)

| File (first token) | Project type | Pages | Estimation model(s) | Backtest design (as stated) |
|---|---|---|---|---|
| caiwenqi | C: SVB failure | 31 | IRRBB scenario framework (EVE, NII, EaR); no statistical or ML estimation found by keyword search | Strategy comparison under shock scenarios (§8) |
| guttormsensimen | H: ETF hedging | 39 | GARCH(1,1), 3-state HMM | Calibrate 2010-17, test 2018-24; transaction costs; placebo against 1,000 random schedules (abstract) |
| mammadovramil | H: tech index hedging | 21 | GARCH vs XGBoost volatility forecast | Backtesting section (§6) |
| renjianyu | E: JPMorgan portfolio diversification | 57 | CAPM, GARCH(1,1), MCMC; mean-variance and min-CVaR optimization | Stress tests including a rate shock, sensitivity, backtesting and benchmarking (§2.7) |
| villoresisean | F: Freddie Mac capital | 23 | Loan-level PD/LGD, statistical plus ML (XGBoost); Basel ASRF | Out-of-sample, and 2008 crisis backtest (executive summary) |
| vitonadler | B: energy stress testing | 26 | MCMC scenario generation | (not checked) |

Patterns, checked by headings and keyword search only, not a full reading:
- All six use a structure close to outline I-VIII, including an implementation or governance section and a limitations section.
- Five of six include an explicit statistical or ML estimation model. The one closest to our topic (caiwenqi, SVB IRRBB) does not appear to.
- Backtests in the hedging papers state an explicit calibration/test split and benchmarks.
- Length runs 21-57 pages. GOALS.md specifies 12-15 pages for this deliverable.
- renjianyu (Project E, a bank optimization) is the closest in model form to our LP: an optimization with risk constraints, stress tests and benchmarking.
