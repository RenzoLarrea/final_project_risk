# Formula provenance register

Rule (user, 2026-12-06): every formula used in the model or paper cites a part of Hull (2023, *Risk Management and Financial Institutions*, 6th ed., file in `context/`), or another named source (Basel, Hałaj, etc.), or is labeled **custom**. A human must be able to open the cited source and see how the agents followed it. Each new formula in `model_spec.md` adds a row here. Page numbers are PDF pages of the file in `context/`.

| formula | model_spec | provenance | citation | source | verified_on | status |
|---|---|---|---|---|---|---|
| Second-order bond value change dPV = -D·Δy + 0.5·C·Δy² | §3 | Hull | s.14.6 eq (14.8), PDF pp.483-486 | inputs/audits/hull-formula-audit.pdf (claimed, not yet opened in Hull) | 2026-12-06 | Verified |
| Modified duration from compounding adjustment | §3 | Hull | s.14.5.1, PDF pp.478-486 | inputs/audits/hull-formula-audit.pdf | 2026-12-06 | Verified |
| Bill (zero-coupon) duration and convexity | §3 | Hull, derived (not printed) | s.14.5-14.6, App B.1, PDF pp.478-486, 1007 | inputs/audits/hull-formula-audit.pdf | 2026-12-06 | Verified |
| Par Treasury (semiannual) duration and convexity | §3 | Hull, derived (not printed) | s.14.5-14.6, App B.1, PDF pp.478-486, 1007 | inputs/audits/hull-formula-audit.pdf | 2026-12-06 | Verified |
| Forward accrual factors from discount-factor ratios | §2 | Hull | App B eq (B.1), PDF pp.1005-1007; rate conversions App A, PDF pp.1000-1004 | inputs/audits/hull-formula-audit.pdf | 2026-12-06 | Verified |
| Maturity-point par-rate shock applied to a coupon bond | §3 | Custom; Hull limits duration to parallel shifts and treats nonparallel moves with partial durations | Hull s.14.8, PDF pp.490-495 | inputs/audits/hull-formula-audit.pdf | 2026-12-06 | Verified |
| Basis-point-value mechanism for shocks | §3 | Hałaj (2013) | eq 2 and 4, pp.11-12 | memories/lit_matrix.md; inputs/papers | 2026-12-06 | Verified |
| USD shock sizes 200/300/225bp; six scenarios | §3 | Basel IRRBB | SRP31.90 Table 2 | memories/reg_checklist.md | 2026-12-06 | Verified |
| Shock shapes (exp(-t/4), steepener, flattener weights) | §3 | Basel IRRBB | SRP31.91-31.92 | memories/model_spec.md F03 | 2026-12-06 | Verified |
| Outlier test 15% of Tier 1 | §5 | Basel IRRBB | SRP31.82-31.84 | memories/reg_checklist.md | 2026-12-06 | Verified |
| EVE run-off convention; NII constant balance sheet | §3 | Basel disclosure | DIS70.4; DIS70.5 | memories/reg_checklist.md | 2026-12-06 | Verified |
| Incremental DeltaEVE = sum (x_i - x0_i)·dPV_i | §3 | Custom; builds on Basel EVE definition | SRP31.28, DIS70.4 | memories/model_spec.md | 2026-12-06 | Unverified |
| LCR = HQLA / adjusted net outflows; haircuts 0/15/25/50%; caps 40%/15% | §4a | Basel LCR; U.S. rule; Hull general description | LCR30.31-45; 12 CFR 249.20; Hull s.26.2.5, PDF pp.876-877 | memories/reg_checklist.md; audit | 2026-12-06 | Unverified |
| Stressed coverage (all HQLA at shocked prices vs outflows) | §4b | Custom | none; motivation in Feldberg (2023), see F30 | memories/model_spec.md | 2026-12-06 | Unverified |
| Reserve income rule (IORB, additive annual return) | §2 | Custom | none | memories/model_spec.md A-03 | 2026-12-06 | Unverified |
| Loss cap as % of Tier 1 on the movable pool | §5 | Custom; motivated by Basel outlier test | SRP31.82 | memories/model_spec.md | 2026-12-06 | Unverified |
| One-period LP and its shadow prices | §6 | Custom; adapts Hałaj (2013) NI/E objective | Hałaj 2013 pp.11-25 | memories/model_spec.md | 2026-12-06 | Unverified |
| Replay design (2026 oil shock): contractual December bullets (coupon = Dec par yield, face = USD allocated), 3M bill ladder rolled at realized yields, daily IORB, MTM split into rate and aging | §9 | Custom | none; code workspace/scripts/validate.py `replay` | memories/model_spec.md | 2026-12-06 | Unverified |
| Clean price of an aged bullet (coupons counted back from maturity, linear accrued interest removed) | §9 (replay) | Convention: U.S. Treasury street rule (semiannual discounting with a stub fraction, linear accrued interest); Hull (context/) has no bond-pricing chapter. Custom approximation: the par-curve yield at the remaining maturity is used as the bond's yield, and days/365 replaces actual days in the half-year | 31 CFR 356 Appendix B (Verifier-confirmed convention 2026-12-06); code validate.py `clean_price` | workspace/scripts/validate.py | 2026-12-06 | Unverified |
| Cash-flow zero-curve repricing check (shock at each cash-flow time, full repricing) | §3 (Task 5 check) | Custom; Basel shocks are defined on zero rates, Hull limits duration to parallel shifts | Hull s.14.8, PDF pp.490-495; SRP31.91; implemented in workspace/scripts/assets.py `cashflow_repricing`, output shock_check.csv | workspace/scripts/assets.py (not opened in Hull by this agent) | 2026-12-06 | Unverified |
| Par-curve bootstrap (simple D = 1/(1+y t) to 1y, semiannual par bootstrap beyond), log-linear interpolation of D | §2 (A-09) | Custom implementation of standard bootstrap; Hull s.4.5 (bootstrap) cited from memory, page not checked | none verified | workspace/scripts/assets.py `bootstrap_discount` | 2026-12-06 | Unverified |
| Fixed-HQLA value change DeltaL1_fix + 0.85·DeltaL2A (duration-only, assumed 5y) | §4b (A-10) | Custom; duration form as in Hull s.14.6 eq (14.8) first-order term | Hull PDF pp.483-486 | workspace/scripts/assets.py `build_inputs` | 2026-12-06 | Unverified |
| Shadow price = negated linprog marginal on a loss-cap or coverage row | §6 | LP duality (standard); sign convention ours | scipy HiGHS `res.ineqlin.marginals` | workspace/scripts/optimize.py `solve` | 2026-12-06 | Unverified |
| Realized loss on AFS sold = (cost-FV)/FV x amount sold; book-basis income at 2.61% on retained securities | §11 P4 | Custom | none; inputs F13 | workspace/scripts/optimize.py `report_metrics` | 2026-12-06 | Unverified |
| DeltaNII = (reserves + rolled bills) x parallel shock, full pass-through | §2 | Custom; convention DIS70.5 (Unverified) | DIS70.5 | workspace/scripts/optimize.py `report_metrics` | 2026-12-06 | Unverified |
| Convexity share and duration-only vs second-order gap of the worst scenario | §3 | Custom report; terms from Hull eq (14.8) | Hull PDF pp.483-486 | workspace/scripts/optimize.py `report_metrics` | 2026-12-06 | Unverified |
