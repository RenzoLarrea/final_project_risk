# Formula provenance register

Rule (user, 2026-12-06): every formula used in the model or paper cites a part of Hull (2023, *Risk Management and Financial Institutions*, 6th ed., file in `context/`), or another named source (Basel, Hałaj, etc.), or is labeled **custom**. A human must be able to open the cited source and see how the agents followed it. Each new formula in `model_spec.md` adds a row here. Page numbers are PDF pages of the file in `context/`.

| formula | model_spec | provenance | citation | source | verified_on | status |
|---|---|---|---|---|---|---|
| Second-order bond value change dPV = -D·Δy + 0.5·C·Δy² | §3 | Hull | s.14.6 eq (14.8), PDF pp.483-486 | inputs/audits/hull-formula-audit.pdf (claimed, not yet opened in Hull) | 2026-12-06 | Unverified |
| Modified duration from compounding adjustment | §3 | Hull | s.14.5.1, PDF pp.478-486 | inputs/audits/hull-formula-audit.pdf | 2026-12-06 | Unverified |
| Bill (zero-coupon) duration and convexity | §3 | Hull, derived (not printed) | s.14.5-14.6, App B.1, PDF pp.478-486, 1007 | inputs/audits/hull-formula-audit.pdf | 2026-12-06 | Unverified |
| Par Treasury (semiannual) duration and convexity | §3 | Hull, derived (not printed) | s.14.5-14.6, App B.1, PDF pp.478-486, 1007 | inputs/audits/hull-formula-audit.pdf | 2026-12-06 | Unverified |
| Forward accrual factors from discount-factor ratios | §2 | Hull | App B eq (B.1), PDF pp.1005-1007; rate conversions App A, PDF pp.1000-1004 | inputs/audits/hull-formula-audit.pdf | 2026-12-06 | Unverified |
| Maturity-point par-rate shock applied to a coupon bond | §3 | Custom; Hull limits duration to parallel shifts and treats nonparallel moves with partial durations | Hull s.14.8, PDF pp.490-495 | inputs/audits/hull-formula-audit.pdf | 2026-12-06 | Unverified |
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
| Replay design (2026 oil shock) | §9 | Custom | none | memories/model_spec.md | 2026-12-06 | Unverified |
