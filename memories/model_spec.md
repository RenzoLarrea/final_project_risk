# Model specification (S2, Task 4 Step 3)

Draft 2026-12-06 for the S2 gate. Design document only: equations, definitions, assumption ranges. No numbers in this file are model outputs; every result comes from `/workspace/scripts` (Task 5). Facts carry `source | verified_on | status` (table F below). Assumptions are labeled A-xx and carry status Unverified by construction. The design it implements is `docs/specs/2026-12-06-liquidity-buffer-paper-design.md` (approved); section 11 lists the evidence-backed design changes; P1, P2, P3, P4, P5, P6, P7 and P9 are accepted per docs/decisions.md, and the pool (P7) and LCR-form (P3) changes are applied in this file.

## 0. Plain-language walkthrough (for the user)

1. USB holds about $119bn of liquid assets that regulators count for the LCR. About $63bn of that (reserves plus AFS Treasuries, excluding agency securities whose LCR level is unknown) can realistically be moved around. That $63bn is our decision.
2. We choose how much of it sits in three places: reserves at the Fed, T-bills, and longer Treasuries.
3. Each choice earns interest over the next 12 months. Reserves earn the Fed's IORB rate, bills are rolled over at the rates the curve implies today, and longer Treasuries earn their yield.
4. Longer Treasuries usually pay more but lose value when rates rise. Reserves never lose value. Bills lose very little.
5. We hit the portfolio with the six Basel rate shocks and measure the value lost in each, using duration plus a small convexity correction.
6. Rule one: the worst of those six losses may not exceed a set share of Tier 1 capital. We sweep that share from 0% to 15%.
7. Rule two: the regulatory LCR must stay at or above 100%. USB's version shrinks the net outflows it is measured against to 85%, and the published ratio must still be at least 100%. Swapping reserves for Treasuries does not change the regulatory LCR, because both count at full value. So this rule checks the buffer's size, not its mix.
8. Rule three, our own: after a shock, the LCR recomputed at the shocked bond prices must stay above a threshold. Here the mix matters, because Treasuries lose value and reserves do not.
9. The computer then picks the mix with the highest income that obeys the rules. This is a linear program, and its answer is usually "as much of the best-paying asset as the loss limit allows."
10. Repeating this for every loss limit traces a frontier of income against risk. The frontier, not a single point, is the main result.
11. We freeze the chosen mixes at 31 Dec 2025 and replay them through the real 2026 rate move (27 Feb to 30 Jun). We compare predicted against actual value change, and income against simple benchmarks.
12. Limits: this covers only the movable portfolio. Deposits do not react, the balance sheet stays constant, and it does not claim USB actually runs this model.

## 1. Decision variables, sets, units

- Assets in the movable pool, i in I = {R (reserves), B (T-bills), T (longer Treasuries)}. Optional extension: split T into tenor buckets (section 11, P5).
- x_i: fair value held in asset i at t0 = 31 Dec 2025, in USD bn. x = (x_R, x_B, x_T) >= 0.
- Budget: sum_i x_i = P, with P the movable pool in USD bn. Base P = P_base = 67.976 - 4.732 = 63.244 (F33, provisional; entity mismatch, see A-06). The upper-bound sensitivity P = 67.976 (F15) keeps agencies in the pool. Other pool definitions are in A-06.
- Fixed (not decision variables): HTM securities (no HTM sales; F17), all MBS (AFS and HTM, including Level 1 GNMA and Level 2A agency MBS), other HQLA, and every liability. Fixed items enter only as constants: fixed Level 1 and Level 2A in the coverage constraint, and the rest-of-bank term in incremental DeltaEVE.
- Scenarios S6 = curves.SCENARIOS = (parallel_up, parallel_down, steepener, flattener, short_up, short_down) (F02, F01, F03).
- Units: money in USD bn; rates, yields and shocks as decimals (0.02 = 200bp); time in years; durations in years; convexity in years^2. Call Report figures are reported in USD thousands, and scripts convert them (divide by 1e6).
- Buffer: total eligible HQLA, weighted, Q4 2025 average = USD 118.656bn (F09). This replaces the proxy buffer of 197.123 (bank_profile "Proxy buffer" row). Movable share is 63.244/118.656, about 53% (upper-bound pool 67.976/118.656, about 57%; Task 5 recomputes both). The spec 10a.1 stop rule (<10%) is not triggered. Caveat: HQLA is a quarterly average of daily holding-company values, while the pool is a point-in-time 31 Dec figure from the 10-K (F09, F14, F13).

## 2. Carry income over 12 months (objective), excluding MTM

Base curve: Treasury par curve y(t) on 2025-12-31 from `curves.load_curve("2025-12-31")` (F27). Zero/discount curve D(t) is bootstrapped from the par curve. For t <= 1y, take D(t) = 1/(1 + y(t)·t) (A-09). Beyond 1y, bootstrap standard semiannual coupons. Interpolation is linear in t on y(t) (A-09).

Conventions (audit item, Hull App A/B): y(t) are par yields (Treasury CMT, bond-equivalent, semiannual); D(t) is a discount factor; g_i are simple annual returns per USD. Bills use the simple-rate D(t) = 1/(1+y·t); the forward factors below are the discount-factor form of Hull eq (B.1) for simple forwards. Reserve income is an additive annual-return approximation (IORB spread added to the bill return), not a compounded path.

Income per USD of fair value over h = 1 year, g_i (decimal per year):

- Bills (maturity m_B, rolled n = 1/m_B times at base forward rates):
  - 1 + f_k·m_B = D(k·m_B) / D((k+1)·m_B), for k = 0..n-1
  - g_B = prod_k (1 + f_k·m_B) - 1 = 1/D(1) - 1
  - Under the forward-curve assumption, the product telescopes. Rolled bill income therefore equals the 12-month zero rate, whatever m_B is (m_B must divide 1y).
- Reserves (yield proxy IORB; F27 gives IORB 3.65% on 2025-12-31):
  - Base, forward-consistent path (A-03a): the IORB spread over the bill rate is held at its t0 value, so g_R = g_B + (IORB_0 - y(m_B)). This treats the policy-rate path exactly as the bill forwards do, which avoids a built-in bias between reserves and bills.
  - Sensitivity, flat IORB (A-03b): g_R = IORB_0. Further sensitivity: spread +/- 0.25% (A-03c).
- Longer Treasuries (bullet, maturity M_T > 1, bought or held at the market par yield):
  - g_T = y(M_T). This is 12-month coupon accrual only. Pull-to-par, roll-down and all MTM are excluded (spec 10a.3).
  - Market-yield basis, not book yield. Existing AFS Treasury and agencies carry a 2.61% book yield (F13). Book-yield accrual would reward selling low-coupon bonds simply to raise reported accrual. The book-basis income and the realized loss from reallocating are reported as side metrics (section 11, P4).
- Objective: maximize Inc(x) = sum_i g_i·x_i (USD bn per year). Pre-tax, with no transaction costs in the base case (A-11).
- Reported alongside, not in the objective: DeltaNII under constant balance sheet (DIS70.5 convention, F31):
  - DeltaNII_s(x) = x_R·Delta IORB_s + x_B·(g_B^s - g_B) + x_T·0
  - g_B^s is recomputed on the shocked curve.
  - Delta IORB_s = the shock at the shortest curve tenor (A-03d: full pass-through).
  - T does not reprice within 12 months when M_T > 1.
  - Scenarios: parallel +/-200bp (F01) and +/-50bp, to line up with USB's 10-K Table 20 (F18). Which two scenarios Basel uses for NII is Unverified (F32), so the choice is labeled ours.

## 3. Value change under the Basel shocks, and incremental DeltaEVE

Shocked curve: y^s(t) = curves.apply_shock(y, s, sizes), with sizes = {parallel: 0.0200, short: 0.0300, long: 0.0225} (F01) and shapes from curves.py (F03). Asset shock: Delta y_i(s) = y^s(M_i) - y(M_i), linearly interpolated at the asset's tenor M_i (M_R: not applicable; M_B = m_B; M_T).

Per-USD value change (decimal), second-order:

- dPV_i(s) = -D_i·Delta y_i(s) + 0.5·C_i·Delta y_i(s)^2
- Reserves: D_R = C_R = 0, so dPV_R(s) = 0.
- Bill (zero coupon, simple yield y_B = y(m_B)): D_B = m_B/(1 + y_B·m_B); C_B = 2·m_B^2/(1 + y_B·m_B)^2.
- Longer Treasury (par bullet, semiannual coupon y_T = y(M_T)):
  - D_T = [1 - (1 + y_T/2)^(-2·M_T)] / y_T (modified duration, years)
  - C_T = sum_k CF_k·t_k·(t_k + 1/2) / [P·(1 + y_T/2)^(2·t_k + 2)], over coupon dates t_k = 0.5, 1, ..., M_T, with P = 100
- Convexity is justified because it costs nothing and the shocks are large (200-300bp). Task 5 reports the convexity term's share of dPV and the gap against full repricing of the bullet, P(y + Delta y) - P(y). The duration-only form is kept as a reported check, matching the `assets.delta_pv(weights, durations, shock_bp)` signature. Task 5 adds an optional `convexities=None` argument (interface note, not a design change).
- This adapts the basis-point-value mechanism in Halaj (2013), eq 2 and eq 4, p.11-12 (F28), from a parallel shift only to all six Basel shapes. HTM is held fixed, consistent with Halaj's HTM uBPV = 0 (F28).
- Departure, labeled: Basel shocks a risk-free zero curve at 19 bucket midpoints. curves.py shocks the par curve at its own tenors, and we read the shock at the bond's maturity rather than per cash flow. The size of this effect is not assumed. Hull (s.14.8) says duration measures only parallel shifts, and partial durations or bucket deltas are the textbook treatment of nonparallel moves. Task 5 measures the gap against cash-flow zero-curve repricing for every maturity used and all six scenarios, and reports it before any result is relied on.

Portfolio and incremental measures (USD bn):

- Pool DeltaPV: DeltaPV(x, s) = sum_i x_i·dPV_i(s)
- Pool loss: L(x, s) = -DeltaPV(x, s). A gain is a negative loss.
- Incremental DeltaEVE against the reported mix x0 (rest of bank fixed): DeltaEVE_incr(x, s) = sum_i (x_i - x0_i)·dPV_i(s)
- Whole-bank DeltaEVE(x, s) = DeltaEVE_rest(s) + DeltaPV(x, s). DeltaEVE_rest is a GAP: no whole-bank cash flows, and no USB-disclosed EVE has been retrieved. Hence only the incremental term is reported (anti-goal: no whole-bank EVE claim). [2026-12-11: user decided to build DeltaEVE_rest as a labeled estimate; spec §3 anti-goal changed; design pending in plan mode Step 2.] The Basel EVE convention is run-off, excluding own equity (DIS70.4, F31). For a fixed pool of bullet bonds, our repricing is run-off by construction.

## 4. Liquidity: regulatory LCR and stressed coverage

### 4a. Regulatory LCR (corrected form, coordinator direction 2026-12-06, evidence F09/F10)

- USB's reduced requirement is applied to the denominator. Published LCR_pub = HQLA_w / (alpha·TNCO), with minimum 100%. Equivalently, HQLA_w >= alpha·TNCO.
- alpha = 0.85, the Outflow Adjustment Percentage (F09; consistent with the Category III 85% calibration, F08). Category II sensitivity: alpha = 1.00.
- The floor is HQLA_w >= 0.85 x TNCO, i.e. published LCR >= 100%. It is not "LCR >= 85%". Reported against 100% (section 11, P3).
- HQLA_w = L1 + (1 - 0.15)·L2A_unweighted + L2B terms, subject to caps (Level 2A haircut 15%, F05; caps per reg_checklist). At 4Q25 these are L1 = 108.529, L2A weighted = 10.126, L2B = 0, giving HQLA_w = 118.656, all USD bn (F09).
- TNCO at 4Q25 = 131.123 USD bn, including the maturity-mismatch add-on of 2.685 (F09). Published LCR = 106.5% (F09).
- Why the Level 1 mix does not move it: R, B and T are all Level 1 with a 0% haircut (F05), so dHQLA_w/dx_i = 1 for every i in I. With sum_i x_i = P fixed, HQLA_w and LCR_pub do not depend on x. At t0, selling an AFS Treasury at fair value yields the same dollars of reserves. The constraint therefore fixes the minimum buffer size, not the mix (spec 10a.2; Halaj's 2013 liquidity constraint was also slack, F28; same point for SVB in Feldberg, F30). In the LP it is a precondition: if HQLA_w < alpha·TNCO, then status = infeasible.
- Caveats:
  - Agencies inside the 28.770 line may be Level 2A (A-12). They are removed from the movable pool and held fixed (P7), which restores exact invariance for the pool. A sensitivity treats them as Level 2A at 15% haircut (A-12).
  - HQLA is valued at fair value, so the regulatory LCR does move after a rate shock. Section 4b uses this.
  - Footnote 3 of the disclosure says excess HQLA at the bank subsidiary is disregarded at the consolidated level (F10). A dollar moved inside USBNA may therefore not move the consolidated ratio one-for-one.

### 4b. Stressed liquidity coverage (our construct; F30 motivates it; it is not a regulatory test)

- TNCO(m) = TNCO + (m - 1)·O_w, for m in {1, 1.5}.
  - O_w = total weighted cash outflow = 140.824 USD bn at 4Q25 (F09).
  - Inflows (12.809, F09) and the add-on are held at their disclosed values (A-08).
  - The inflow cap (75% of outflows, F07) is not binding at m >= 1 (A-08).
  - At m = 1 this reproduces the disclosed TNCO exactly. Netting lines 19 and 28 directly does not reproduce line 30, presumably because the disclosed figures are averages of daily values, so the incremental form is used.
- Shocked HQLA (base definition, section 11 P1): HQLA_w^s(x) = HQLA_w + DeltaPV(x, s) + DeltaL1_fix(s) + 0.85·DeltaL2A(s).
  - DeltaL1_fix(s) = L1_fix·dPV_fix(s). L1_fix = L1 - (Level 1 part of x0) is the fixed Level 1, mainly GNMA MBS (F19 context). Its duration is assumed (A-10).
  - DeltaL2A(s) = L2A_unweighted·dPV_2A(s), duration assumed (A-10).
- SC(x, s, m, alpha) = HQLA_w^s(x) / (alpha·TNCO(m)). Constraint: SC >= theta, with theta swept and 1.00 as the reference.
- Spec-literal variant (Level 1 only), reported: SC_L1 = [L1 + DeltaPV(x, s) + DeltaL1_fix(s)] / (alpha·TNCO(m)).
- Linear form: SC >= theta if and only if L(x, s) <= H(s, m, alpha, theta), where H = HQLA_w + DeltaL1_fix(s) + 0.85·DeltaL2A(s) - theta·alpha·TNCO(m), in USD bn.
- So stressed coverage is a second loss cap on the same pool loss L(x, s), with a dollar budget H instead of kappa·T1. It binds only when H(s) < kappa·T1/100 for the binding scenario. Task 5 reports the implied cap 100·H/T1.
- Feasibility: all-reserves gives L = 0 in every scenario, so H(s) >= 0 for every s is sufficient for feasibility. It is not necessary: a mix with gains in a scenario can satisfy L <= H(s) < 0 there. So a negative H(s) is not rejected up front; the LP decides feasibility (audit item, Hull-audit triage 2026-12-06).
  - The disclosed figures already show m = 1.5 infeasible for every mix at theta = 1: 1.5 times the weighted outflows exceed total HQLA, so 1.5x is a reported metric, not a constraint (section 11, P2).
  - At m = 1, theta = 1, the headroom HQLA_w - alpha·TNCO is small (published LCR 106.5%), and fixed-asset losses in the up scenarios reduce it further.

## 5. Loss cap (EVE-style, portfolio-only)

- For every s in S6: L(x, s) <= (kappa/100)·T1, for kappa in [0, 15], grid step 0.5 (A-13).
  - T1 = 58.917 USD bn, consolidated Tier 1 at 31 Dec 2025 (F12). Sensitivity: USBNA bank-level 61.820 (F23).
  - "Worst of six" means all six rows are imposed (the max of linear functions <= c is equivalent to each one <= c).
  - The 15% scale borrows Basel's whole-bank outlier threshold (F04). It is labeled portfolio-only and not a regulatory test (spec 10a.4; reg_checklist departures).
- Scope: the cap applies to the movable pool's L(x, s). Fixed buffer components (HTM, MBS) add a constant that does not depend on x and has an unknown duration (F16), so they are reported separately and not inside the cap (section 11, P6).

## 6. LP formulation (scipy.optimize.linprog) and expected corner behavior

Variables x in R^n (n = 3 base; n = 2 + number of Treasury buckets under P5). linprog minimizes c^T x.

- c = -g, where g = (g_R, g_B, g_T), decimal per year. Optimal income = -fun, in USD bn per year.
- A_ub, b_ub (rows stacked):
  - Loss cap, 6 rows: A[s, i] = -dPV_i(s); b[s] = kappa·T1/100.
  - Stressed coverage, 6 rows for the chosen (m, alpha, theta), included only when coverage_min is given and m = 1: A[s, i] = -dPV_i(s); b[s] = H(s, m, alpha, theta).
- A_eq = [1, ..., 1] (1 x n); b_eq = [P].
- bounds = [(lb_i, ub_i)], default (0, P). Optional reserves floor lb_R > 0 (operational cash; A-14, base 0).
- Regulatory LCR: no row, because its coefficients are identically zero (section 4a). It is checked as a precondition.
- Status:
  - infeasible: linprog status 2, or the LCR precondition fails. A negative H(s) alone does not mean infeasible (section 4b).
  - not_binding: solved, and every cap and coverage row has slack > 1e-9·P, meaning the unconstrained income maximum is reached.
  - optimal: otherwise.
  - Duals (`res.ineqlin.marginals`) are for a minimizing objective (c = -g). Report the negated marginal as the income gained per extra USD bn of allowed loss. A row can be active (binding) without being economically restrictive when its dual is zero (degeneracy); report both.

Expected corners are expectations, not guarantees: binding coverage rows, a reserves floor, degenerate vertices or extra Treasury buckets can change them. Task 5 reports which rows bind. (From LP theory: a vertex has at most 1 + #binding rows nonzero x_i):

- With one equality and one binding cap row, at most two assets are held.
- If g_R >= max(g_B, g_T), the answer is all reserves for every kappa (not_binding; flat frontier). This is plausible at the snapshot. The front end of the 31 Dec 2025 curve sits near or below IORB: 3M 3.67%, 1Y 3.48%, 3Y 3.55%, 5Y 3.73%, 10Y 4.18%, IORB 3.65% (F27). So the sign of g_T - g_R depends on M_T (A-01) and on the IORB path (A-03).
- If g_T > g_R >= g_B:
  - kappa = 0 gives all reserves. Bills carry a small loss in the up scenarios, so they are excluded at a zero cap.
  - Then x_T = kappa·T1/(100·(-dPV_T(s*))), where s* = argmax_s(-dPV_T(s)) (parallel_up is expected for medium tenors), and x_R = P - x_T.
  - This continues until x_T = P at kappa* = 100·P·(-dPV_T(s*))/T1. Beyond kappa* the result is not_binding.
  - The frontier Inc(kappa) is a straight line up to kappa*, then flat. With several Treasury buckets (P5) it becomes piecewise-linear concave, with kinks where the best income-per-unit-of-worst-loss bucket changes.
  - Stressed coverage replaces kappa·T1/100 by H(s) whenever H is smaller.

## 7. `inputs` dict consumed by `optimize.solve(inputs, cap_pct_tier1, coverage_min)` (interface for Task 5)

`cap_pct_tier1`: float, percent of Tier 1 (5.0 means 5%), in [0, 15]. `coverage_min`: float ratio theta (1.0 = 100%) or None (no coverage rows). Array order follows `inputs["assets"]` (assets) and `inputs["scenarios"]` (rows).

| key | type | unit | source / builder |
|---|---|---|---|
| `assets` | tuple[str] | - | ("reserves","tbills","treasuries"); extended under P5, e.g. "treasuries_2y" |
| `scenarios` | tuple[str] | - | `curves.SCENARIOS` |
| `snapshot_date` | str | YYYY-MM-DD | "2025-12-31" |
| `pool_usd_bn` | float | USD bn | P; F15 (A-06 variants) |
| `reported_mix_usd_bn` | np.ndarray (n,) | USD bn | x0; F14, F13, F20; split per A-05 |
| `income_rate` | np.ndarray (n,) | decimal/yr | g_i, section 2; built from `curves.load_curve` and fred_IORB.csv (F27) |
| `maturity_years` | np.ndarray (n,) | years | (0, m_B, M_T); A-01, A-02 |
| `durations` | np.ndarray (n,) | years | D_i, section 3 |
| `convexities` | np.ndarray (n,) | years^2 | C_i, section 3 |
| `dpv_per_usd` | np.ndarray (6, n) | decimal | dPV_i(s), section 3; rows = scenarios |
| `tier1_usd_bn` | float | USD bn | T1; F12 (F23 sensitivity) |
| `hqla_weighted_usd_bn` | float | USD bn | HQLA_w; F09 |
| `level1_usd_bn` | float | USD bn | L1; F09 |
| `level2a_unweighted_usd_bn` | float | USD bn | F09 |
| `tnco_usd_bn` | float | USD bn | TNCO; F09 |
| `outflows_weighted_usd_bn` | float | USD bn | O_w; F09 |
| `outflow_adjustment` | float | ratio | alpha = 0.85 (F09); 1.00 sensitivity |
| `outflow_multiplier` | float | ratio | m, 1.0 base (1.5 report-only, P2) |
| `fixed_hqla_dpv_usd_bn` | np.ndarray (6,) | USD bn | DeltaL1_fix(s) + 0.85·DeltaL2A(s); A-10 |
| `bounds_usd_bn` | list[tuple[float, float or None]] | USD bn | default (0, P); A-14 |
| `provenance` | dict[str, str] | - | per key: source and status (from this file's F/A IDs) |

Return (plan interface): dict with `weights` (np.ndarray, USD bn), `income` (USD bn/yr), and `status` in {optimal, infeasible, not_binding}. Task 5 also adds `binding` (list of row labels), `shadow_price`, `worst_scenario`, `lcr_pub`, `sc_min`.

## 8. Assumptions, ranges, sensitivity design

All A rows are our assumptions (kind = Assumption). `status` is Unverified by construction. `source` gives the basis.

| id | assumption | base | range / variants | source | verified_on | status |
|---|---|---|---|---|---|---|
| A-01 | Longer-Treasury maturity M_T (bullet, par) | 4.0y | 2-7y grid 1y; P5 buckets 2/5/10y | AFS Treasury and agencies wtd-avg maturity 4.0y (F13); prepayment-adjusted maturity, not duration (F16); RC-B M.2.a buckets mix Treasury with munis, ABS, agencies (F20), so they only bound it | 2026-12-06 | Unverified |
| A-02 | Bill maturity m_B | 0.25y | 1/12, 0.5, 1.0y (g_B is invariant to m_B under the forward-curve assumption, but g_R = g_B + IORB_0 - y(m_B) and dPV_B both move with m_B, so total income is not invariant) | RC-B M.2.d: all debt securities with remaining maturity <= 1y = 3,390,727 ($k) (F20), so actual bill holdings are small | 2026-12-06 | Unverified |
| A-03 | Reserve yield path | a: forward-consistent IORB spread | b: flat IORB_0 = 3.65%; c: spread +/-0.25%; d: Delta IORB_s = short-tenor shock | IORB from fred_IORB.csv (F27) | 2026-12-06 | Unverified |
| A-04 | Duration/convexity from par-bond formulas at y(M) | section 3 | duration-only; full repricing check | design choice; Halaj bpv (F28) | 2026-12-06 | Unverified |
| A-05 | Bill vs Treasury split of reported AFS Treasury line (for x0) | bills = 3.391bn (upper bound) | 0 to 3.391bn | F20 (M.2.d covers all debt securities, so it is an upper bound; bank-level, not consolidated) | 2026-12-06 | Unverified |
| A-06 | Movable pool definition | P_base = 63.244 = 67.976 (reserves 39.206 + AFS Treasury and agencies 28.770, consolidated) - 4.732 (USBNA agencies FV, F19). Provisional: 4.732 is the bank subsidiary's Call Report figure subtracted from a consolidated holding-company line; the true consolidated agency amount is unknown | upper bound 67.976 (agencies kept in the pool); (i) exclude agencies: reserves + bank-level AFS UST 23,375,035 $k; (ii) add maturing money <= M.2.d; (iii) RC-K Q4 averages for reserves | F15, F14, F13, F19, F20, F24 | 2026-12-06 | Unverified |
| A-07 | Tier 1 for the cap | 58.917 consolidated | 61.820 USBNA | F12, F23 | 2026-12-06 | Unverified |
| A-08 | Outflow stress | m = 1; inflows and add-on fixed | m = 1.5 report-only; alpha 0.85 / 1.00 | F09; 1.5x is ours (spec 5) | 2026-12-06 | Unverified |
| A-09 | Curve treatment | linear interpolation on par yields; D(t) = 1/(1 + y·t) for t <= 1 | bootstrapped zero curve shocked at cash-flow times (one check) | F27; curves.py | 2026-12-06 | Unverified |
| A-10 | Duration of fixed Level 1 (GNMA MBS etc.) and Level 2A | D_fix = 5y, D_2A = 5y, no convexity | 3-7y; negative-convexity variant | GAP: no disclosed duration (F16); HTM MBS 8.0y and AFS MBS 5.8y wtd-avg maturity (bank_profile Table 8 rows) bound it loosely | 2026-12-06 | Unverified |
| A-11 | Taxes and transaction costs | pre-tax, zero cost | bid-ask 0-2bp on AFS sold | not sourced | 2026-12-06 | Unverified |
| A-12 | Agencies in the 28.770 line: LCR level unknown, Level 1 treatment unsupported; removed from the movable pool and held fixed | fixed (excluded from P) | sensitivity: treat as Level 2A (15% haircut) | 12 CFR 249.20(a)(4): only fully-faith-and-credit agency securities (Ginnie Mae-type, SBA, Maritime) are Level 1; 249.20(b)(1): GSE debt (FHLB, FHLMC, FNMA, FCS) is Level 2A; filings do not split the $4.732bn (F19) | 2026-12-06 | Unverified |
| A-13 | Cap grid | kappa 0-15%, step 0.5 | finer near kinks | spec 10a.4; F04 | 2026-12-06 | Unverified |
| A-14 | Reserves floor (operational cash) | 0 | 10, 20 USD bn | not sourced | 2026-12-06 | Unverified |
| A-15 | Coverage threshold theta | 1.00 | 0.95-1.10 grid 0.05 | ours (spec 10a.2) | 2026-12-06 | Unverified |

Sensitivity design:

- One-at-a-time variation of A-01, A-02, A-03, A-05, A-06, A-07, A-10 and A-15 around the base, plus a joint grid (M_T x IORB path x kappa).
- Report each frontier band (min/max income at each kappa) and the switching points: the kappa at which the cap stops binding (kappa*), and the M_T at which g_T = g_R.
- How the model degrades without data:
  - LCR inputs are no longer a GAP (F09). If the Verifier rejects them, the regulatory LCR becomes "not evaluated" and the optimal x is unchanged (section 4a: the row is zero). Stressed coverage would then be reported only through the implied-cap form, with H swept as a free parameter.
  - Fixed-asset durations (A-10) affect only H. With A-10 unknown, coverage is shown as a band.

## 9. Validation design

- Frozen allocations: for each kappa on the grid (and theta = 1 where feasible), x*(kappa) is computed on the 31 Dec 2025 snapshot and frozen. Nothing from after 31 Dec 2025 enters the choice (anti-goal).
- (i) 2026 oil replay, window 27 Feb-30 Jun 2026. Curves are `load_curve("2026-02-27")` and `load_curve("2026-06-30")` (F27). Updated 2026-12-06 (spec 10b; handoff audit item): positions are CONTRACTUAL December holdings, not repriced at 27 Feb. Treasury bullets are bought at par on 31 Dec with coupon = 31 Dec par yield at the bucket maturity and face = USD allocated; bills are 3M (91-day ladder) bought at the 31 Dec yield and rolled at realized yields; reserves earn daily IORB. The 31 Dec to 27 Feb drift is reported as its own window, and the full 31 Dec to 30 Jun window as a third. Conventions: income and IORB accrue act/365 (the IORB day count is NOT confirmed from a primary source: 12 CFR 204.10 and the Fed reserve-balances page state none, Operating Circular 1 not retrieved; act/360 would add about 1.4% to reserve income, +0.011 bn in the oil window, and does not change the all-reserves vs all-bills ranking, which would flip only above about 2.5%; Operating Circular 1 (eff. 2023-09-01, 19 pages read 2026-12-06) contains no interest or day-count text, so it does not close it; the Board's IORB / Reserve Banks' interest-on-balances documentation would. Bills' simple yield on days/365 and bond accrual days/365 are defensible approximations of 31 CFR 356 App. B, which uses 365 or 366 for bills and actual days in the half-year for bonds); bond clean price per 31 CFR 356 App B (formula_provenance); bills' MTM is counted in the rate effect, so the rate/aging split exists for bonds only, and bills' predicted dPV is a static-bill figure while the realized bill rolls.
  - (a) Realized MTM per allocation: reprice each bullet at 30 Jun with remaining maturity M - tau (tau = window length in years) on the 30 Jun curve, minus its 27 Feb price. Bills mature and roll at realized bill yields. Reserves have zero MTM.
  - Predicted: DeltaPV for the realized shock Delta y_i = y_30Jun(M_i) - y_27Feb(M_i), using section 3.
  - Report realized minus predicted, split into rate effect and roll/aging.
  - (b) Accrued income over the window: reserves at the daily IORB series, bills rolled at realized 3M yields, Treasuries at y(M_T) on 27 Feb.
- Benchmarks: reported mix x0 (A-05 split), all-reserves (x_R = P), all-bills (x_B = P), equal weight (P/3 each).
  - Context only, not comparable to a portfolio model: USB published LCR 4Q25 106.5%, 1Q26 107.9%, 2Q26 107.6% (F11); USB NII sensitivity Table 20 (F18).
- Horizon mismatch: the window is about 4 months, against a 12-month objective. Window income is compared with the model's pro-rated prediction over the same window (base forwards at 27 Feb), and the claims are limited to (1) DeltaPV prediction accuracy and (2) the ranking of allocations by window income and by income net of MTM. No 12-month income claim is validated.
- (ii) March 2023 replay (optional; first cut after the MV check): snapshot curve 2022-12-30, IORB 4.40% (F27), window 28 Feb-31 Mar 2023 (treasury_par_yield_2023.csv).
  - Update 2026-12-07: the 4Q22 filings were obtained (USBNA and MUFG Union Bank Call Reports, LCR 3Q22-2Q23; bank_profile "Pre-shock 2022-23"). Built: a curve-only replay (2022 curves on the 2025 pool) and replays on the actual 4Q22 balance sheet, base and variant (validate.run_2023_actual; frozen hashes in global_plan.md).
- In-sample (choice, Basel shocks at the snapshot) and held-out (replays) results are reported in separate tables.

## 10. What the model cannot claim

- Portfolio-only. The DeltaPV and loss cap cover the movable pool. No whole-bank EVE, and no regulatory outlier test (F04, F31). [2026-12-11: a labeled whole-bank EVE estimate will be added; still no regulatory outlier-test claim.]
- No deposit behavior. Outflows are the regulatory weighted figures (F09), scaled 1.5x as our own sensitivity. There are no betas, runoff dynamics or funding responses.
- Constant balance sheet for NII and a one-period decision. There is no rebalancing during the year and no dynamic liquidation (spec non-goals).
- It does not say that USB runs this optimization or that x* is USB's policy (anti-goal). The revealed mix x0 is one point compared against the frontier.
- No hedges. USB's swaps and hedge accounting are not modeled. The basis adjustments in the AFS totals (F13) are ignored.
- Accounting and capital effects of selling AFS below book are outside the objective. AOCI opt-out = Yes (F22), so realized losses would reach regulatory capital. They are reported, not optimized (P4).
- Holding-company HQLA and trapped bank-level excess (F10). Average-of-daily LCR figures are mixed with point-in-time securities balances.
- The validation is a single replay window of about 4 months. It is not a statistical test.

## 11. Proposed design changes (evidence only; NOT applied to the design doc; Lead decides, and changes to the objective, constraints or decision variables go to the user per spec 10a.5)

- P1 (constraint definition; accepted per docs/decisions.md): the stressed-coverage numerator should be all eligible HQLA at shocked prices, not Level 1 only. Evidence: 4Q25 Level 1 108.529 < adjusted TNCO 111.455 (F09), so a Level-1-only coverage of 100% fails before any shock, for every mix. The spec-literal SC_L1 is kept as a reported variant.
- P2 (constraint to metric; accepted per docs/decisions.md): the 1.5x outflow case should be a reported coverage figure, not an LP row. Evidence: 1.5 x weighted outflows 140.824 exceeds HQLA 118.656 (F09), so every mix is infeasible.
- P3 (wording correction, coordinator-directed; applied in section 4a): spec section 5 and the 10b note state the floor as "LCR >= 85% of the full requirement". The correct statement is HQLA >= 0.85 x TNCO, i.e. published LCR >= 100%. The disclosure applies 85% to TNCO, with a minimum published LCR of 100% (F09 line 33-35; F10 "minimum of 100 percent"). The design doc and docs/decisions.md entry should be reworded. The result is numerically the same (HQLA >= 0.85·TNCO).
- P4 (new reported metric, optional constraint; accepted per docs/decisions.md): income on market yields, plus reporting of realized loss on AFS sold (book minus fair value) and book-basis income. Evidence: AFS Treasury and agencies cost 30,098 vs fair value 28,770 at a 2.61% book yield (F13); USBNA AFS UST cost 23,942,934 vs FV 23,375,035 $k (F19); AOCI opt-out elected (F22), so realization hits CET1/Tier 1. A cap on realized loss would be a new constraint and needs the user.
- P5 (decision variables; accepted per docs/decisions.md): split "longer Treasuries" into 2-3 tenor buckets (e.g. 2y/5y/10y), or at least sweep M_T. Evidence: the snapshot curve is flat or inverted out to about 3y relative to IORB (F27). With one 4y bucket, g_T - g_R is small and of uncertain sign, so the frontier is either degenerate (all reserves) or a straight line. Buckets give a real, concave frontier.
- P6 (clarification of 10a.4; accepted per docs/decisions.md): the cap applies to the movable pool only. Fixed MBS/HTM DeltaPV is a constant with an unknown duration (F16), and would only shift the cap axis.
- P7 (pool definition; accepted, evidence-backed, Verifier 2026-12-06): hold agencies fixed and remove them from the movable pool: P_base = 67.976 - 4.732 = 63.244 (F33; provisional, entity mismatch per A-06), with 67.976 kept as the upper-bound sensitivity. Evidence: agencies 4,732,211 $k FV (F19) are not all Level 1; 12 CFR 249.20(a)(4) and 249.20(b)(1) (A-12). The filings do not split the amount.
- P8 (buffer): replace the proxy buffer (197.123) with HQLA_w 118.656 (F09), applied in this file. Coordinator-directed. The bank_profile "Proxy buffer" and "Movable share" rows need a Lead update after the Verifier passes usb_lcr_quarterly.csv.
- P9 (snapshot sensitivity; accepted per docs/decisions.md): USBNA Fed balances swing by quarter: 52,160,406 (3Q25), 34,348,670 (4Q25), 35,842,380 (1Q26), 51,646,492 (2Q26) $k (F21, F26). x0 at 31 Dec is near a low point. Add the RC-K quarterly-average x0 as a variant (A-06 iii).
- P10 (which constraint binds): USB's published LCR stayed between 106.5% and 109.4% over 1Q24-3Q26 (F11). At theta = 1, stressed coverage (budget H) may bind before mid-range Tier 1 caps. The coverage threshold could deserve equal billing with kappa as a frontier axis. Not a change to the constraint set; a reporting choice for the Lead.

## 12. Switches R2-R5 (user-approved 2026-12-07; gap review docs/review/review_2026-12-07.md)

The base model (sections 1-9) and its frozen outputs are unchanged. Switches are options in `inputs` (default off = base). Outputs go to new files only. Numbers below are computed by the code, never stated here.

- **R2 reinvest-only** (`inputs["reinvest_only"] = True`): the existing AFS Treasuries cannot be sold. Lower bound on each Treasury bucket = that bucket's reported holding in x0 (base A-05/A-01 split, as in `reported_mix.csv` row 1). Bills (maturing within 12 months, A-05) and reserves stay free. Low caps may be infeasible, because the held bonds already carry a Basel loss; the LP reports this.
  - Cross-reference: the R3 row and the R4 objective switch extend the §6 LP (extra A_ub row; c = -tr_static); §6 itself describes the base.
  - Metric, all variants: payback_years = realized_loss_ub / (income - income_x0), set to n/a when the denominator is <= 0. It is the number of years of extra accrual needed to recover the realized loss (custom ratio, definition).
- **R3 NII-down limit** (`inputs["nii_down_limit"] = True`): one extra A_ub row, DeltaNII_parallel_down_200(x) >= DeltaNII_parallel_down_200(x0). This is the section 2 DeltaNII (linear in x). The limit level is our anchor: no more earnings exposure to falling rates than the reported mix. It is not a USB limit and not a regulatory figure (anti-goal: no assumed numbers presented as USB's). Low caps may be infeasible (the all-reserves end has the largest NII-down loss).
- **R4 total return** (two metrics, all variants; plus an objective switch `inputs["objective"] in {"accrual", "tr_static"}`, default "accrual"):
  - tr_fwd_i: 12-month holding-period return if the 31 Dec 2025 forward curve is realized, with any cash received before t = 1 (the 6-month coupon) reinvested to t = 1 at the realized forward, factor D(t_c)/D(1). Under that convention it equals 1/D(1) - 1 for bills and Treasuries (no-arbitrage identity, Hull App B forward factors); without reinvestment the identity does not hold exactly (Verifier 2026-12-07). For reserves it is g_R. A test checks the identity numerically by valuing one semiannual bullet at t = 1 (remaining flows at D(t)/D(1), the 0.5y coupon times D(0.5)/D(1)).
  - tr_static_i: 12-month holding-period return if the 31 Dec 2025 par curve is unchanged. Treasuries (bullet, coupon y(M)) = y(M) + (clean_price(y(M), M - 1, y(M - 1)) - 100)/100 + the 6-month coupon's reinvestment to t = 1 at the unchanged 6-month yield (simple, y(0.5)·0.5 on y(M)/2), using `validate.clean_price` (formula_provenance row 25). Bills: 3M bills rolled at the unchanged y(m_B), compounded n = 1/m_B times. Reserves: IORB_0 (flat, A-03b).
  - Holding-period return = (end value + cash received - start value)/start value (definition; formula_provenance row added).
- **R5 break-even outflow multiplier** (metric, all variants; no change to the allocation): m*(x) = min over s of [1 + (HQLA_w^s(x)/alpha - TNCO)/O_w]. This is section 4b solved for SC = 1. It is the outflow multiple at which stressed coverage reaches 100%. Also report the unshocked m*_0 = 1 + (HQLA_w/alpha - TNCO)/O_w, which does not depend on x (section 4a invariance): this is the finding that liquidity ranks allocations only through price risk. m* < 1 is reported as is but lies outside the A-08 inflow-cap assumption (valid for m >= 1); flag such rows.
- **Variant table** (user-approved: build switches, run a small grid, not all combinations): V0 base; V1 R2; V2 R3; V3 R4 objective tr_static; V4 recommended = R2 + R3 (accrual objective; tr and m* reported); V5 = R2 + R3 + R4 objective. R5 changes no allocation, so it is a column in every variant rather than its own variant. Each variant is solved on caps 0-15 step 0.5, without and with coverage theta = 1.
- **Freeze**: variant allocations are computed on the 31 Dec 2025 snapshot, written to `frontier_switches.csv`, and its SHA-256 is recorded in global_plan.md before the replays run on it. Replays: the 2026 oil window and the 2023 curve-only replay (section 9). The 2023 actual-balance-sheet replay is not rerun for variants (its x0 and pool differ; a 2022 R2/R3 anchor would be a new design).

## 13. Extension: AFS agency MBS in the movable pool (user-approved 2026-12-07; plan docs/plans/2026-12-07-mbs-pool-extension.md)

The base model (sections 1-9), the switches (section 12) and all their frozen outputs are unchanged. The extension is an option, `assets.build_inputs(include_mbs=True)`, default off. Outputs go to new files only. Numbers below come from the cited rows or from code, never from this text.

- **Pool:** P_mbs = P + AFS residential agency FV + AFS commercial agency FV (bank_profile MBS-1, MBS-2). Non-agency AFS MBS (MBS-3, 7m) are excluded. HTM MBS (MBS-4) stay outside the pool; they enter only through the HQLA split below.
- **Sleeves:** `mbs_l1`, `mbs_l2a`, `mbs_nonhqla`, kind "mbs", HQLA factors 1.0 / 0.85 / 0.0 (reg_checklist MBS-1, MBS-2, MBS-4). Sell-only: bounds (0, x0_i). Optional `mbs_new` (L2A, bounds (0, P_mbs)) in the buy sensitivity only.
- **LCR rows (new; present only when HQLA factors are in the inputs):**
  - HQLA_w(x) = HQLA_w,reported + sum_i f_i (x_i - x0_i) >= alpha·TNCO (section 4a, now not invariant because f_i < 1 for some assets).
  - Level 2 cap: 0.85·L2A_unw(x) <= (0.40/0.60)·L1(x) (12 CFR 249.21(d)(1), reg_checklist MBS-5). The rule deducts excess Level 2 from HQLA (249.21(a)(4)); a hard row is a stricter modelling choice and is disclosed as such (reg_checklist MBS-6). Level 2B is nil (bank_profile MBS-6), so the 2B cap drops out. Unwind adjustments (249.21(h)) are ignored. Level 1 in the cap is net of the Regulation D reserve balance requirement (249.21(b)(1), reg_checklist MBS-5); the model takes that requirement as zero (reserve requirement ratios were set to 0% in March 2020; not yet a sourced row, GAP).
  - Stressed coverage (section 4b) uses the same HQLA_w(x); with every f_i = 1 and sum x = P it reduces exactly to the section 4b row.
- **Shock response:** dPV_i(s) = -D·dy_s + 0.5·C·dy_s^2, dy_s = the Basel shock read at the AFS MBS weighted-average maturity (bank_profile MBS-5). D, C from A-17.
- **Income and realized loss:** income rate g_mbs from A-18. Realized loss on sale = (cost - FV)/FV per agency line (D7; same upper-bound convention as Treasuries, F13). NII: MBS do not reprice within 12 months; prepayment reinvestment ignored (dnii unchanged).
- **Freeze:** MBS frontier files are hashed and the hashes recorded in global_plan.md and `validate.FROZEN_MBS*` before any MBS replay code exists. Replay (D10) prices MBS with MBB ETF closes; the actual-4Q22 replays stay Treasury-only.
- **Look-ahead disclosure:** A-16..A-19 were chosen in December 2026; each uses data dated on or before 31 Dec 2025 (Note 4, FRED weekly value on or before the snapshot, Fuster et al. averages over a 2020-2023 sample). Qualification: the Fuster et al. version used is dated 27 May 2026 (WP 25-31 first issued 2025), so the choice of that source is not strictly pre-freeze. The paper says so.

| ID | Assumption | Base | Range / sensitivity | Source | Date | Status |
|---|---|---|---|---|---|---|
| A-16 | HQLA split of AFS agency MBS | pro rata: MBS-sourced L1 = Level 1 - P-part of L1 - agencies held fixed; MBS-sourced L2A = reported L2A unweighted (bank_profile MBS-6); each spread over all agency MBS (AFS + HTM, MBS-1, -2, -4) by fair value; AFS remainder = non-HQLA (encumbered; Note 4 pledged 17.2bn, bank_profile MBS-7, has no split by type) | AFS L2A = 0; AFS L2A = all reported L2A | inference: Ginnie = L1 (249.20(a)(4)), Fannie/Freddie = L2A (249.20(b)(1)) mapping is not disclosed by USB (reg_checklist MBS-1, MBS-2, MBS-6) | 2026-12-07 | Verified |
| A-17 | MBS effective duration and convexity | RMBS pool D 4.68, C -1.03; CMBS D 6.03, C -0.20, weighted by AFS FV; C in years^2 = 100 x quoted C | C = 0; D +/- 1.0y | Fuster, Paligorova, Vickery (2025 WP), Table A.4 panel B, PDF p.59 (lit_matrix row 55); values are 2020:Q1-2023:Q4 cost-weighted averages of large banks, not USB at 31 Dec 2025; the paper is silent on convexity units, so the x100 convention is the industry quote convention (duration per 100bp), assumed | 2026-12-07 | Verified |
| A-18 | MBS market yield | g_mbs = FRED MORTGAGE30US (last weekly value on or before the snapshot) - 0.65pp (servicing + guarantee-fee wedge) | wedge 0.40pp, 0.90pp | wedge not sourced (ours); a primary-mortgage rate is not a current-coupon MBS yield, disclosed | 2026-12-07 | Verified |
| A-19 | New-purchase MBS (buy sensitivity only) | L2A, yield g_mbs, D 4.68, C = 2 x RMBS pool C | none | ours: a current-coupon MBS has more negative convexity than a seasoned discount pool (Fuster pp.10-11 mechanism, lit_matrix row 55); factor 2 not sourced | 2026-12-07 | Verified |

## F. Facts used (source, verified_on, status)

| id | item | value | source | verified_on | status |
|---|---|---|---|---|---|
| F01 | USD IRRBB shock sizes | parallel 200bp, short 300bp, long 225bp | reg_checklist.md row "USD shock sizes in force"; SRP31.90 Table 2 | 2026-12-06 | Verified |
| F02 | Basel EVE scenarios | six: parallel up/down, steepener, flattener, short up/down | reg_checklist.md; SRP31.90 | 2026-12-06 | Verified |
| F03 | Shock shapes | s(t) = exp(-t/4); steepener -0.65·short + 0.90·long; flattener +0.80·short - 0.60·long; no post-shock floor | workspace/scripts/curves.py docstring (SRP31.91-31.92); tests reproduce SRP31.92 examples (task-4-report.md); reg_checklist shape row not yet updated | 2026-12-06 | Verified |
| F04 | Outlier test | max DeltaEVE over six scenarios vs 15% of Tier 1; whole-bank | reg_checklist.md; SRP31.82-31.84 | 2026-12-06 | Verified |
| F05 | LCR haircuts | Level 1 0%, Level 2A 15% | reg_checklist.md; LCR30.40-30.43 | 2026-12-06 | Verified |
| F06 | LCR definition | HQLA / net outflows over 30 days, >= 100% absent stress | reg_checklist.md; LCR20.1, LCR20.4-20.8 | 2026-12-06 | Verified |
| F07 | Inflow cap | 75% of outflows | reg_checklist.md; LCR40.1; also LCR disclosure 4Q25 PDF p.5 (printed p.3) | 2026-12-06 | Verified |
| F08 | USB regime | Category III, reduced LCR at 85% of full | bank_profile.md; usb-20251231.htm p.7 | 2026-12-06 | Verified |
| F09 | USB LCR, Q4 2025 averages ($m) | HQLA unweighted 120,443 / weighted 118,656; Level 1 108,529; Level 2A 11,913 / 10,126; Level 2B 0; total cash outflow weighted 140,824; inflow 12,809; TNCO excl. add-on 128,438; add-on 2,685; TNCO 131,123; outflow adjustment 85%; adjusted TNCO 111,455; LCR 106.5% | inputs/bank_filings/US-Bank-Public-LCR-Disclosure-4Q25.pdf, PDF p.4 (printed p.2), lines 1-35; pending Verifier on workspace/outputs/usb_lcr_quarterly.csv | 2026-12-06 | Verified |
| F10 | LCR disclosure text | "required to maintain a minimum of 100 percent of the fully phased-in U.S. LCR" (PDF p.3); HQLA excludes excess eligible HQLA at the U.S. Bank Subsidiary (fn 3, PDF p.5); LCR moves with fair value of the investment portfolio (PDF p.3) | US-Bank-Public-LCR-Disclosure-4Q25.pdf | 2026-12-06 | Verified |
| F11 | Published LCR series | 1Q24 109.4%, 2Q24 107.5%, 3Q24 106.9%, 4Q24 106.6%, 1Q25 108.3%, 2Q25 108.3%, 3Q25 107.3%, 4Q25 106.5%, 1Q26 107.9%, 2Q26 107.6%, 3Q26 109.1%; outflow adjustment 85% in every quarter | US-Bank-Public-LCR-Disclosure-<Q>.pdf, line 35 and line 33 of the quantitative table, each quarter (Verifier 2026-12-06: read PDFs 1Q24 109.4%, 4Q25 106.5%, 3Q26 109.1%, each with 85% on line 33; prior-quarter text in 4Q25 and 3Q26 confirms 3Q25 107.3% and 2Q26 107.6%; other quarters rest on the CSV check) | 2026-12-06 | Verified |
| F12 | Tier 1, consolidated, 31 Dec 2025 | $58,917m | https://www.sec.gov/Archives/edgar/data/36104/000003610426000005/a4q25earningsrelease.htm (8-K EX-99.1 filed 2026-01-20), p.12 Capital Position table (Preliminary Data) | 2026-12-06 | Verified |
| F13 | AFS Treasury and agencies, 31 Dec 2025 | cost 30,098 / FV 28,770 ($m); wtd-avg maturity 4.0y; yield 2.61%; AFS total excl. $185m basis adjustments | bank_profile.md; EX-13 Table 8 p.29; https://www.sec.gov/Archives/edgar/data/36104/000003610426000011/usb-20251231_d2.htm, Table 8 p.29 | 2026-12-06 | Verified |
| F14 | Cash at Fed and other central banks, 31 Dec 2025 | $39,206m | bank_profile.md; EX-13 p.48; https://www.sec.gov/Archives/edgar/data/36104/000003610426000011/usb-20251231_d2.htm, total available liquidity table p.48 | 2026-12-06 | Verified |
| F15 | Movable pool before agency exclusion (provisional; now the upper-bound sensitivity) | $67.976bn | bank_profile.md Movable pool section; movable_pool.py; sum of F14 (p.48) and F13 fair value (Table 8 p.29) in https://www.sec.gov/Archives/edgar/data/36104/000003610426000011/usb-20251231_d2.htm | 2026-12-06 | Verified |
| F16 | Durations | GAP; filing gives prepayment-adjusted wtd-avg maturity, not duration | bank_profile.md; EX-13 Table 8 fn (a) | 2026-12-06 | Verified |
| F17 | HTM, 31 Dec 2025 | cost 76,170 / FV 67,079 ($m); 7.9y; almost all MBS | bank_profile.md; EX-13 Table 8 p.29 | 2026-12-06 | Verified |
| F18 | USB NII sensitivity 31 Dec 2025 | -50 (0.02)%, +50 (0.07)%, -200 (1.83)%, +200 +0.80% | bank_profile.md; EX-13 Table 20 p.45 | 2026-12-06 | Verified |
| F19 | USBNA RC-B, 31 Dec 2025 ($k) | item 1 U.S. Treasury: HTM cost 647,911 / FV 643,729; AFS cost 23,942,934 / FV 23,375,035. Item 2 agencies (ex-MBS): AFS cost 5,443,889 / FV 4,732,211. Item 4.a.(1) GNMA pass-through: HTM 19,537,017 / 18,509,634; AFS 24,387,772 / 24,596,333 | USBNA-Call-Report-4Q25.pdf (FFIEC 031), p.19-20 of 88, Schedule RC-B (RC-4, RC-5); extracted with pypdf | 2026-12-06 | Verified |
| F20 | USBNA RC-B Memoranda, 31 Dec 2025 ($k) | M.2.a (Treasury, agency, munis, other non-mortgage debt; fixed by maturity, floating by repricing): <=3m 5,155,467; 3-12m 3,515,046; 1-3y 11,039,114; 3-5y 13,855,619; 5-15y 17,082,725; >15y 3,153,757. M.2.d remaining maturity <= 1y (all debt securities maturing within a year, not Treasury-only) 3,390,727 | USBNA-Call-Report-4Q25.pdf p.22 of 88, Schedule RC-B Memoranda (RC-7), items M.2.a.(1)-(6), M.2.d | 2026-12-06 | Verified |
| F21 | USBNA balances due from Federal Reserve Banks, 31 Dec 2025 | 34,348,670 $k | USBNA-Call-Report-4Q25.pdf p.19 of 88, Schedule RC-A item 4 | 2026-12-06 | Verified |
| F22 | USBNA AOCI opt-out | RC-R Part I item 3.a P838 = 1 (Yes) in 3Q25, 4Q25, 1Q26, 2Q26; item 3 AOCI (6,789,264) $k at 4Q25 | USBNA-Call-Report-4Q25.pdf p.61 of 88, Schedule RC-R Part I items 3, 3.a (same item in 3Q25, 1Q26, 2Q26 reports) (Verifier 2026-12-06: page 61 of 88 read in all four reports; P838 = 1 each, B530 4Q25 (6,789,264)) | 2026-12-06 | Verified |
| F23 | USBNA Tier 1, 31 Dec 2025 | 61,819,590 $k (bank-level; not the consolidated F12) | USBNA-Call-Report-4Q25.pdf p.63 of 88, Schedule RC-R Part I item 26 | 2026-12-06 | Verified |
| F24 | USBNA quarterly averages Q4 2025 ($k) | interest-bearing balances due from depository institutions 42,407,131; U.S. Treasury and agency (ex-MBS) 30,109,030 | USBNA-Call-Report-4Q25.pdf p.39 of 88, Schedule RC-K items 1-2 (RC-24) | 2026-12-06 | Verified |
| F25 | USBNA interest income FY2025 YTD ($k) | balances due from depository institutions 1,862,375; U.S. Treasury and agency (ex-MBS) securities 962,599 | USBNA-Call-Report-4Q25.pdf p.5 of 88, Schedule RI items 1.c, 1.d.(1) | 2026-12-06 | Verified |
| F26 | USBNA Fed balances, other quarters ($k) | 30 Sep 2025 52,160,406; 31 Mar 2026 35,842,380; 30 Jun 2026 51,646,492 | USBNA-Call-Report-3Q25/1Q26/2Q26.pdf, Schedule RC-A item 4 (Verifier 2026-12-06: page 19 of 88, item 4 RCFD0090 matches in all three reports) | 2026-12-06 | Verified |
| F27 | Market data | Par yields 2025-12-31 (%): 1M 3.74, 3M 3.67, 6M 3.59, 1Y 3.48, 2Y 3.47, 3Y 3.55, 5Y 3.73, 7Y 3.94, 10Y 4.18, 30Y 4.84. 2026-02-27: 3M 3.67, 2Y 3.38, 10Y 3.97. 2026-06-30: 3M 3.87, 2Y 4.14, 10Y 4.44. IORB 3.65% on 2025-12-31, 2026-02-27, 2026-06-30; 4.40% on 2022-12-30 | inputs/market_data/treasury_par_yield_2025.csv, treasury_par_yield_2026.csv, fred_IORB.csv (downloaded in Task 4 Step 2, not Verifier-checked) | 2026-12-06 | Verified |
| F28 | Halaj (2013) | bpv revaluation S1 = pi0 + pi0·(YTM1 - YTM0)·uBPV (eq 2, p.11); uBPV (eq 4, p.12); HTM uBPV = 0 (p.11); liquidity constraints not binding (p.25); one-period ALM (p.2, p.8) | lit_matrix.md row 1; inputs/papers/halaj2013_ecbwp1533.pdf | 2026-12-06 | Verified |
| F29 | Ihrig et al. (FEDS 2017-092r1, rev. 31 Jan 2018; year corrected from 2019 by Verifier 2026-12-07) | HQLA composition (reserves, Treasuries, MBS) as a risk-return choice under the LCR; equations not extracted | lit_matrix.md row 2 | 2026-12-06 | Verified |
| F30 | Feldberg (2023) | Level 1 mix does not change the LCR; buffer duration is the unpriced risk (SVB) | lit_matrix.md row 4 (Verifier 2026-12-06: Yale page confirms LCR 75%, LCR does not distinguish maturity, rate risk remains after a swap; but page says an MBS-to-Treasury swap would improve the ratio, and does not state that Level 1 mix does not change the LCR; that part is the agent's inference, so left Unverified) | 2026-12-06 | Unverified |
| F31 | Basel conventions | DeltaEVE run-off, own equity excluded (DIS70.4, Verified); DeltaNII constant balance sheet, 12 months (DIS70.5, Unverified) | reg_checklist.md DIS70 rows (Verifier 2026-12-06: bis.org DIS70.4 run-off balance sheet; DIS70.5 constant balance sheet, rolling 12-month difference in interest income; fetched via summarizing tool, not read as raw text) | 2026-12-06 | Verified |
| F32 | Basel NII scenarios | two scenarios, names not confirmed | reg_checklist.md "NII scenarios are parallel only" row (Verifier 2026-12-06: bis.org DIS70 Template IRRBB1 lists DeltaNII for all six prescribed scenarios, not two; two fetches agree but via a summarizing tool; SRP31.89-93 not read; Lead 2026-12-06: this conflicts with reg_checklist row 9, where SRP31.90 says two NII scenarios, so status reset to Unverified until raw SRP31.90 and DIS70 text is read) | 2026-12-06 | Unverified |
| F33 | Movable pool base after excluding agencies (provisional) | P_base = 67.976 - 4.732 = $63.244bn; 63.244/118.656 about 53%. Mixes entities: 4.732 is USBNA Call Report (F19), 67.976 is consolidated (F15) | derived from F15 and F19; LCR classification per 12 CFR 249.20(a)(4), (b)(1) (Verifier 2026-12-06) | 2026-12-06 | Unverified |
