# Output manifest: how to reproduce every file in this folder

Rule (user, 2026-12-06): every table, figure or spreadsheet an agent produces gets one row here, with the command that regenerates it, its inputs, the parameters that matter, and what it shows. A reader should be able to rerun it from a clean clone. `make check-outputs` fails if a file in this folder has no row, or a row has no file.

Reproduce everything: `make all` (about 10 s; needs `.venv` from `uv`, and the files in `inputs/`). The rerun in a clean clone gave byte-identical CSVs on 2026-12-06 (HiGHS is deterministic; no randomness).

| file | produced by | command | inputs | what it shows | model_spec | verified_on | status |
|---|---|---|---|---|---|---|---|
| usb_lcr_quarterly.csv | workspace/scripts/extract_lcr.py | `make lcr` | inputs/bank_filings/US-Bank-Public-LCR-Disclosure-*.pdf (11 quarters) | USB published LCR table, 1Q24-3Q26: HQLA, outflows, inflows, TNCO, 85% adjustment | F09, F10, F11 | 2026-12-06 | Verified |
| usb_snapshot_2025-12-31.csv | hand-transcribed by the Bank Data Extractor agent (no script) | not reproducible by command; each row cites its source and page in the `source` and `page` columns | USB FY2025 10-K exhibit 13 (sec.gov usb-20251231_d2.htm), pp.29 and 48 | Securities and reserves lines at 31 Dec 2025 used for the pool | F13, F14, F15 | 2026-12-06 | Verified (reserves and AFS Treasury lines); proxy rows Unverified |
| shock_check.csv | workspace/scripts/frontier.py `run_all` | `make all` | inputs/market_data/treasury_par_yield_2025.csv; curves.apply_shock | dPV of par bullets by maturity and scenario under duration-only, second-order, maturity-point and cash-flow zero repricing | s.3; Hull 14.8 | 2026-12-06 | Unverified |
| shock_check_summary.csv | frontier.py | `make all` | shock_check.csv | Largest repricing gap per maturity (about 1% of price at 10y; 0.06% in the binding scenario) | s.3 | 2026-12-06 | Unverified |
| asset_risk.csv | frontier.py | `make all` | curve, IORB, F-table inputs in assets.build_inputs | Per asset: income rate, duration, convexity, dPV in each of six scenarios, income per unit of worst loss | s.2, s.3 | 2026-12-06 | Unverified |
| coverage_budgets.csv | frontier.py | `make all` | HQLA, TNCO, fixed-asset durations (A-10) | Stressed-coverage dollar budget H(s) and implied cap by theta and scenario | s.4b | 2026-12-06 | Unverified |
| lcr_check.csv | frontier.py | `make all` | usb_lcr_quarterly.csv | Check that the regulatory LCR reproduces USB's published 106.5% and does not depend on the Level 1 mix | s.4a | 2026-12-06 | Unverified |
| frontier_base.csv | frontier.py `sweep` | `make all` | assets.build_inputs() base case | Base frontier: optimal weights, income, binding rows and shadow prices for caps 0-15% in 0.5 steps | s.5, s.6 | 2026-12-06 | Unverified |
| frontier_theta.csv | frontier.py | `make all` | base inputs, theta variants | Frontier with stressed coverage at several theta | s.4b, s.6 | 2026-12-06 | Unverified |
| stressed_coverage_selected.csv | frontier.py | `make all` | base inputs | Stressed coverage by scenario for selected caps and theta, m = 1 and 1.5, all-HQLA vs Level 1 only | s.4b | 2026-12-06 | Unverified |
| a10_band.csv | frontier.py | `make all` | fixed-HQLA duration 3y/5y/7y (A-10) | Band for where coverage binds, by assumed duration | A-10 | 2026-12-06 | Unverified |
| reported_mix.csv | frontier.py | `make all` | USB reported mix x0 (A-06, 5y or 2y/5y placement) | Income and loss of the reported mix vs the frontier | s.8, P4 | 2026-12-06 | Unverified |
| joint_grid.csv | frontier.py | `make all` | M_T grid x reserve path (A-01, A-03) | Income and weights over longer-Treasury maturity and reserve-path assumptions | A-01, A-03 | 2026-12-06 | Unverified |
| sensitivity_frontiers.csv | frontier.py `variants` | `make all` | one-at-a-time variants of the base (model_spec s.8) | Frontier for every sensitivity variant | s.8 | 2026-12-06 | Unverified |
| sensitivity_summary.csv | frontier.py | `make all` | sensitivity_frontiers.csv | One row per variant: kappa*, income at selected caps, where coverage binds | s.8 | 2026-12-06 | Unverified |
| switching_points.csv | frontier.py | `make all` | curve, IORB paths | First maturity whose yield exceeds the reserve rate, by reserve path | s.2, A-03 | 2026-12-06 | Unverified |
| fig_frontier.png | frontier.py `figures` | `make all` | frontier_base.csv, frontier_theta.csv | Income vs loss-cap frontier, with coverage kink | s.6 | 2026-12-06 | Unverified |
| fig_weights.png | frontier.py `figures` | `make all` | frontier_base.csv | Optimal weights along the cap sweep | s.6 | 2026-12-06 | Unverified |
| fig_sensitivity.png | frontier.py `figures` | `make all` | sensitivity_summary.csv | Sensitivity of kappa* and income to assumptions | s.8 | 2026-12-06 | Unverified |
| fig_shock_check.png | frontier.py `figures` | `make all` | shock_check.csv | Repricing gap by maturity and scenario | s.3 | 2026-12-06 | Unverified |
| replay_results.csv | workspace/scripts/validate.py `run_all` | `make validate` (part of `make all`) | frozen frontier_base.csv, frontier_theta.csv (hashes in global_plan.md, enforced by `check_freeze`), curves 2025-12-31/2026-02-27/2026-06-30, fred_IORB.csv, benchmarks | Each frozen allocation and four benchmarks replayed over three windows (Dec 31-Feb 27 drift, Feb 27-Jun 30 oil, full): income, clean MTM split into rate and aging, predicted dPV, model pro-rated income | s.9 | 2026-12-06 | Unverified |
| usb_comparison.csv | validate.py `run_all` | `make validate` | usb_lcr_quarterly.csv; bank_profile.md NII sensitivity and FY2025 NII ($16.765bn, Unverified) | USB reported LCR and NII sensitivity next to the model's pool-only equivalents; not like-for-like | s.9 | 2026-12-06 | Unverified |
| fig_replay.png | validate.py `_figure` | `make validate` | replay_results.csv | Oil-window return of the frozen optimum by loss cap vs the four benchmarks | s.9 | 2026-12-06 | Unverified |
