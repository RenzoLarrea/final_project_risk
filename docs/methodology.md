# Methodology guide: what each source says, and how our model uses it

Purpose: a student who must explain the model should be able to open each source, find the equation, and see where our model follows it and where it does not. Nothing here is a new result. Numbers come from `memories/model_spec.md` (cited as "spec §n") and the code in `workspace/scripts/`.

Citation conventions.
- Hull = Hull, *Risk Management and Financial Institutions*, 6th ed., file `context/Risk Management and Financial I - Hull, John C.;.pdf`. Page numbers are PDF pages of that file (read directly for this guide). Equation numbers are Hull's printed numbers.
- Hałaj = Hałaj (2013), ECB Working Paper 1533, `inputs/papers/halaj2013_ecbwp1533.txt` (and `.pdf`). Page numbers are the paper's printed pages.
- Basel / U.S. rule rows come from `memories/reg_checklist.md` (cited "checklist row ...", with the paragraph number it gives). The Basel and CFR texts themselves were not re-read for this guide, so the paragraph numbers are only as good as the checklist (its statuses are noted).
- "Row n" for the checklist and provenance files means the table row on file line n.
- "not located" means the item was not found in the allowed local sources.
- Tags used in the final section: [Hull n], [Basel ...], [Halaj eq n], [custom], consistent with `memories/formula_provenance.md`.

The model in one sentence: choose how much of a fixed pool of Level 1 liquid assets (about USD 63bn at 31 Dec 2025) sits in reserves, T-bills and longer Treasuries, to maximise 12-month carry income, while the value lost under each of the six Basel rate shocks stays below a share of Tier 1, and a stressed liquidity coverage stays above a threshold.

---

## (a) Hull, Risk Management and Financial Institutions, 6th ed.

### What the method is, in plain words

Chapter 14 measures how a bond's value reacts to its yield. Duration is the percentage price change per unit yield change (Hull defines it as the PV-weighted average time of the cash flows). Convexity is the curvature that duration misses, which matters for large moves (Hull's own example is a 2% yield move, p.486). Both are defined for a parallel shift of the whole zero curve. For non-parallel moves Hull offers partial durations and bucket deltas (s.14.8), which shift one point or one bucket of the zero curve at a time.

Section 26.2.5 describes the Basel III Liquidity Coverage Ratio in words only: HQLA over net cash outflows in a 30-day stress, required to be above 100%. Appendix A gives compounding conversions, Appendix B gives zero and forward rates, bond pricing off a zero curve, and the bootstrap.

### Key equations (Hull's numbers)

Duration (printed pp.478-479 PDF; eq 14.4-14.7):
$$D=-\frac{1}{B}\frac{\Delta B}{\Delta y}\ \ (14.4),\qquad \Delta B=-DB\,\Delta y\ \ (14.5),\qquad D=\sum_{i=1}^{n} t_i\frac{v_i}{B}\ \ (14.7)$$
$B$ bond price, $y$ yield, $c_i$ cash flow at time $t_i$, $v_i$ its present value. (14.6) is the calculus form $D=-\frac1B\frac{dB}{dy}$.

Modified duration (s.14.5.1, PDF pp.481-482, text, no equation number): with yield compounded $m$ times a year, divide Macaulay duration by $1+y/m$ (Example 14.3).

Convexity and the second-order change (s.14.6, PDF pp.484-485):
$$C=\frac1B\frac{d^2B}{dy^2}=\frac{\sum_i c_i t_i^2 e^{-y t_i}}{B}\ \text{(unnumbered, continuous yield)},\qquad \frac{\Delta B}{B}=-D\,\Delta y+\tfrac12 C(\Delta y)^2\ \ (14.8)$$

Portfolio (s.14.7, PDF pp.487-489):
$$\frac{\Delta P}{P}=-D\,\Delta y\ \ (14.10),\qquad \frac{\Delta P}{P}=-D\,\Delta y+\tfrac12 C(\Delta y)^2\ \ (14.11)$$
Portfolio duration and convexity are value-weighted averages of the asset values (unnumbered, p.489): $D=\sum_i \frac{X_i}{P}D_i$. $X_i$ is the value of asset $i$, $P$ the portfolio value, $\Delta y$ a small parallel shift of the zero curve (eq 14.9 defines portfolio duration this way, p.487).

Limits for non-parallel shifts (s.14.8, PDF pp.490-494): equation (14.10) "only quantifies exposure to parallel yield curve shifts" and (14.11) "is still a parallel shift" (p.490). Partial duration (s.14.8.1, p.491, unnumbered): $D_i=-\frac1P\frac{\Delta P_i}{\Delta y_i}$, where only the $i$-th zero-curve point moves; the partial durations sum to the usual duration. Hull's rotation example (p.493) multiplies each partial duration by that point's shift. Bucket deltas (s.14.8.2, p.494) move a segment of the curve by one basis point.

Compounding and forwards (Appendix A, B):
$$A\left(1+\tfrac Rm\right)^{mn}\ (A.1),\qquad R_c=m\ln\left(1+\tfrac{R_m}{m}\right)\ (A.3),\qquad R_m=m\left(e^{R_c/m}-1\right)\ (A.4)$$
$$F=\frac{R_2T_2-R_1T_1}{T_2-T_1}\ \ (B.1)$$
(A.1) PDF p.1001; (A.3)-(A.4) p.1003; (B.1) p.1006. $F$ is the forward rate between $T_1$ and $T_2$, $R_1,R_2$ the zero rates. Hull says (B.1) "is exactly true when rates are measured with continuous compounding and approximately true for other compounding frequencies" (p.1006). Bootstrap (App. B.4, PDF p.1009, text only): work from short to long maturities, solve each new zero rate so a coupon bond reprices to its market price; the zero curve is taken linear between the points.

LCR (s.26.2.5, PDF pp.876-877, displayed ratio with no equation number):
$$\text{LCR}=\frac{\text{High-Quality Liquid Assets}}{\text{Net Cash Outflows in a 30-Day Period}}\ \ge 100\%$$
The stress includes a three-notch downgrade, partial deposit loss, loss of wholesale funding, higher secured-funding haircuts and credit-line drawdowns (p.877). Hull gives no haircuts, asset levels, caps or the 85% adjustment.

### How our model uses it
- Value change of the pool: spec §3, `dPV_i(s) = -D_i Δy_i(s) + 0.5 C_i Δy_i(s)^2`, per USD of fair value. This is (14.8) per asset, aggregated across the pool as in (14.11). Code: `assets.build_inputs` (the line `dpv = -dur*dy + 0.5*conv*dy**2`); helper `assets.delta_pv`.
- Duration and convexity inputs: spec §3 and A-04. Code: `assets.bill_dur_conv(m, y)` (zero-coupon bill) and `assets.par_dur_conv(maturity, y)` (par bullet).
- Forward accrual and bill roll-over: spec §2, `1 + f_k m_B = D(k m_B)/D((k+1) m_B)`; rolled bills telescope to `g_B = 1/D(1) - 1`. Code: `assets.build_inputs` (`g_B = 1/interp_df(grid, df, 1.0) - 1`).
- Bootstrapped discount curve: spec §2 and A-09. Code: `assets.bootstrap_discount`, `interp_df`.
- LCR as HQLA over net outflows, floor 100%: spec §4a. Code: `liquidity.lcr`.
- Nonparallel check: spec §3 last bullet and the Task 5 gap measurement. Code: `assets.cashflow_repricing` and `assets.shock_check_table`.

### Where we differ
- Maturity-point shock instead of zero-curve repricing (custom). Hull's (14.8)-(14.11) assume a parallel shift of the zero curve. Our six Basel shapes are not parallel. We read the shock on the par-yield curve at the bond's own maturity ($\Delta y_i=y^s(M_i)-y(M_i)$, `assets.asset_shock`) and apply one duration to that single number. Hull (p.490) says duration alone does not do this and offers partial durations. The proper treatment shifts each zero rate at each cash-flow time (`assets.cashflow_repricing`). The spec requires the gap to be measured and reported before results are relied on (spec §3). The gap numbers are in the Task 5 output `shock_check.csv`, not reproduced here.
- Semiannual par-bond formulas are derived, not printed. Hull's convexity formula (p.484) uses a continuously compounded yield. Our par bullet uses a semiannual yield, so the closed forms are our derivations from the price $\sum CF_k(1+y/2)^{-2t_k}$:
  - $D_T=\dfrac{1-(1+y/2)^{-2M}}{y}$ (a par bond's modified duration; this closed form is not in Hull),
  - $C_T=\sum_k \dfrac{CF_k\,t_k(t_k+\tfrac12)}{P(1+y/2)^{2t_k+2}}$ (second derivative of the price in $y$, divided by price).
  - Bill: price $1/(1+ym)$ gives $D_B=\dfrac{m}{1+ym}$, $C_B=\dfrac{2m^2}{(1+ym)^2}$.
  - The general idea (Hull 14.5.1: divide by $1+y/m$) is Hull's. The closed forms are derived; formula_provenance rows 9-10 call them "derived (not printed)".
- Forward factors use simple compounding. Hull's (B.1) is the continuously compounded forward rate. Our factor $1+f\,m_B=D(t)/D(t+m_B)$ is the discount-factor form with simple rates up to 1 year. Hull states that (B.1) is only approximate for other compounding conventions (p.1006), so ours is a convention choice, not a Hull equation.
- Bootstrap. Hull's bootstrap (App. B.4, p.1009) solves zero rates and interpolates the zero rate linearly. Ours bootstraps discount factors from a par curve (simple $D=1/(1+yt)$ to 1 year, semiannual par bootstrap beyond) and interpolates the discount factor log-linearly (`assets.bootstrap_discount`, `interp_df`). The par curve itself is interpolated linearly in $y(t)$ (spec A-09). Note: formula_provenance row 26 cites "Hull s.4.5" for the bootstrap, "page not checked". The page found here is App. B.4, PDF p.1009.
- LCR: Hull has the ratio and the 100% floor only. The levels, 0%/15% haircuts, caps and the 85% outflow adjustment come from Basel/U.S. sources (section d), and the stressed version is ours (section f).

---

## (b) Hałaj (2013), "Optimal asset structure of a bank - bank reactions to stressful market conditions", ECB WP 1533

### What the method is, in plain words

A one-period (t0 to t1 = one year), non-stochastic model of a bank that chooses how to reinvest its balance sheet (loans, securities by maturity bucket, interbank placements). It maximises net income per unit of equity minus a risk-aversion penalty on the variance of that ratio, subject to a balance-sheet identity, a capital-adequacy constraint and a short-term liquidity constraint (p.8-9, p.17-19). Securities are revalued after a parallel yield shift with a "basis point value" per unit of bond (eq 2-4, p.11-12). Securities held to maturity are given zero BPV (p.11). The paper reports that the liquidity constraints "proved not to be binding" (p.25).

### Key equations (Hałaj's numbers)

Value of a securities class after a parallel yield shift (eq 2, p.11):
$$S^n_1=\pi^n_0+\pi^n_0\,\big(YTM^{m_n}_1-YTM^{m_n}_0\big)\,uBPV^{m_n}_0$$
$\pi^n_0$ is the amount invested in class $n$ at $t_0$, $YTM$ the yield to maturity for maturity bucket $m_n$, $uBPV$ the sensitivity of one unit of bond value (typically negative; set to 0 for HTM, p.11).

Unit basis-point value (eq 4, p.12):
$$uBPV^{m_n}_0=\tfrac12\Big(\big(p^{S,n}_0(1)-p^{S,n}_0(0)\big)+\big(p^{S,n}_0(0)-p^{S,n}_0(-1)\big)\Big)/100$$
$p_0^{S,n}(x)$ is the price per 100 of the bond (bought at par) if its yield moves by $x$ basis points. The symmetric average is Hałaj's way of capturing convexity (footnote 14, p.12). Eq (3), p.12, gives the price at $t_1$ as the discounted coupons plus nominal on the shifted yield. The coupon formula behind it is unnumbered (p.11). The summation limits are garbled in the text file, so they are not reproduced here.

Net income and objective (eq 7-8, p.17):
$$NI_1=Inc^L_1+Inc^S_1+Inc^I_1-\big(Cost^D_1+Cost^F_1+Cost^{DB}_1+Cost^E_1\big),\qquad J=\frac{NI_1}{E_0}-\kappa\,D^2\!\Big(\frac{NI_1}{E_0}\Big)$$
$E_0$ equity, $D^2$ variance, $\kappa$ risk aversion (range 1 to 5, baseline 2, footnote 21, p.18).

Budget identity (eq 9, p.18) and liquidity constraint (eq 10, p.19):
$$w_L(L_1+\pi^L_0)+w_S\sum_n\pi^{S,n}_0+w_I\sum_n\pi^{I,n}_0\ \ge\ w_D\sum_k D_{k0}+w_F\sum_k F_{k0}+w_{DB}\sum_k DB_{k0}$$
$w_\cdot$ are liquidity weights (Table 3, p.25). Transaction cost term $K_\tau$ is subtracted from $J$ in eq 14 (p.21). Solvency: $E_1>8\%\cdot RWA$ (unnumbered, p.19).

### How our model uses it
- One-period single-decision form: spec §0 and §6, `optimize.solve`. Hałaj p.2 and p.8 justify one-period ALM.
- Revaluation mechanism, value change = amount x yield change x sensitivity: spec §3 (cites Hałaj eq 2 and 4, p.11-12). Code: `assets.build_inputs` (matrix `dpv_per_usd`, then `optimize.losses`). Fixed HTM, as in Hałaj's HTM $uBPV=0$.
- Budget equality $\sum_i x_i=P$: analogue of eq 9. Code: `A_eq = ones`, `b_eq = [P]` in `optimize.solve`.
- A liquidity-weighted constraint as a template for the coverage row: lit_matrix row 18. Code: `liquidity.loss_budget`, `optimize.coverage_budgets`.

### Where we differ
- Objective. Hałaj maximises risk-adjusted net income over equity (with cost of equity, variance penalty $\kappa$). We maximise 12-month carry income with a hard loss cap (spec §2, §5; lit_matrix row 18 "REPLACE"). The paper must not say we replicate him (lit_matrix flag b).
- Shocks. Hałaj uses a parallel shift only (p.11) with a first-order BPV (the symmetric difference averages convexity in). We use all six Basel shapes and an explicit second-order term, $-D\Delta y+\frac12C\Delta y^2$.
- Liquidity constraint. His weights are a pre-LCR proxy on a broad balance sheet and were slack (p.25). Ours uses real LCR haircuts and a stressed-value coverage row (section f).
- Solvency, loans, funding side, cost of equity, transaction costs (eq 14) are dropped or made optional. Liabilities are fixed.
- Stale note: `memories/lit_matrix.md` row 1 says `inputs/papers/` holds no copy of the paper. A copy is now there (`halaj2013_ecbwp1533.txt/.pdf`). The page and equation numbers above were checked against that text.

---

## (c) Basel IRRBB: SRP31 (standard) and DIS70 (disclosure)

Source for this section: `memories/reg_checklist.md` rows 9-22 (paragraph numbers as given there). Status notes are in brackets.

### What the method is, in plain words

Banks measure interest-rate risk in the banking book by repricing the whole balance sheet under six prescribed shocks to the risk-free curve: parallel up, parallel down, steepener, flattener, short-rate up, short-rate down (SRP31.90, checklist row 9). Each shock has a currency-specific size; for USD 200 bp parallel, 300 bp short, 225 bp long (SRP31.90 Table 2, row 11, in force from 1 Jan 2026, Verified). The size is derived with a 100 bp floor, caps of 500/400/300 bp for short/parallel/long, and rounding to 25 bp (SRP98.61-98.63, row 12). The outlier test compares the largest $\Delta EVE$ across the six scenarios with 15% of Tier 1 capital (SRP31.82-31.84, SRP31.88, row 15). An outlier is potentially subject to supervisory review, not an automatic capital charge.

Conventions. $\Delta EVE$ uses a run-off balance sheet (existing positions amortise, not replaced), excludes the bank's own equity, and discounts at the risk-free rate (DIS70.4, row 20, Verified). $\Delta NII$ uses a constant balance sheet, rolling 12 months, including commercial margins (DIS70.5, row 21, Unverified). The standard says economic value is the change in present value over the remaining life (SRP31.28, row 17, Unverified). No post-shock floor above zero is allowed (SRP31.93, row 14).

### Key equations
With tenor $t$ in years and shaping scalar $x=4$ (SRP31.91; row 13 says the formulas are images in the source and "not transcribed"; the forms below are as implemented in `curves.py`, whose docstring cites SRP31.91-31.92 and which reproduces the SRP31.92 worked example, spec F03):
$$s(t)=e^{-t/4},\quad \Delta y^{\text{par}}=\pm R_{\text{par}},\quad \Delta y^{\text{short}}=\pm R_{\text{short}}\,s(t),\quad \Delta y^{\text{long}}=R_{\text{long}}\,(1-s(t))$$
$$\Delta y^{\text{steep}}=-0.65\,R_{\text{short}}s(t)+0.90\,R_{\text{long}}(1-s(t)),\qquad \Delta y^{\text{flat}}=+0.80\,R_{\text{short}}s(t)-0.60\,R_{\text{long}}(1-s(t))$$
$R_{\text{par}},R_{\text{short}},R_{\text{long}}$ = 0.0200, 0.0300, 0.0225 for USD. Outlier test:
$$\max_{s\in S_6}\Delta EVE_s\ \le\ 0.15\,T_1$$

### How our model uses it
- Six scenarios and sizes: spec §3, F01-F03. Code: `curves.SCENARIOS`, `curves.apply_shock(curve, scenario, sizes)`, `assets.SIZES`.
- Loss cap with 6 rows per $\kappa$: spec §5. Code: `optimize.solve` (matrix `A_loss`, right-hand side `cap_pct_tier1/100 * T1`). "Max of six $\le$ c" is imposed as six separate rows.
- Run-off convention: for a fixed pool of bullet bonds our repricing is run-off by construction (spec §3).
- $\Delta NII$ reported, not optimised: spec §2 (constant balance sheet, full pass-through, parallel $\pm$200 and $\pm$50 bp). Code: `optimize.report_metrics` keys `dnii_*`.

### Where we differ
- Whole bank versus pool. Basel's test is whole-bank $\Delta EVE$ against 15% of Tier 1. Ours caps only the movable pool's value loss, swept 0-15% of Tier 1. It is not a regulatory test (checklist departures, "Portfolio-only EVE"; spec §5, §10).
- Where the shock is read. Basel shocks a risk-free zero curve; the spec says at 19 bucket midpoints ("19" and "midpoints" are not located in the checklist rows). We shock the Treasury par curve at its published tenors (`curves.py` docstring says so) and read the shock at each bond's maturity, not per cash flow. See section (a) for the repricing check.
- Shock sizes: the old design numbers 400/500/300 bp were the derivation caps, not USD sizes (checklist Contradiction 1; fixed in the spec).
- NII scenarios: the checklist says SRP31.90 has two NII scenarios but does not name them (row 10, Unverified). The spec's own note (F32) says the DIS70 template lists six. This is open, so our $\pm200/\pm50$ choice is labelled ours.
- We do not run the SRP31.94-31.129 standardised framework (NMD and prepayment parameters; row 18 is a gap).

---

## (d) Basel and U.S. LCR: LCR30, LCR40, 12 CFR 249

Source: `memories/reg_checklist.md` rows 23-37; USB figures from spec F08-F11.

### What the method is, in plain words

The LCR is the stock of high-quality liquid assets (HQLA) divided by total net cash outflows over 30 days, and must be at least 100% absent stress (LCR20.1, LCR20.4-20.8, row 23). Assets are sorted into levels with haircuts: Level 1 (reserves, Treasuries) 0%, no cap (LCR30.40-30.41, row 24); Level 2A 15% (LCR30.42-30.43, row 25); Level 2B 25% for qualifying RMBS and 50% for corporate debt and equity (LCR30.44-30.45, row 26). Caps: Level 2 at most 40% of the stock, Level 2B at most 15%, adjusted Level 2 at most two-thirds of adjusted Level 1 (LCR30.31-30.36, row 27). Inflows are capped at 75% of outflows (LCR40.1, row 28). The U.S. rule requires an LCR of at least 1.0 each business day (12 CFR 249.10(a)-(b), row 34); modified ("reduced") requirements apply to some Category III firms.

### Key equations

$$\text{LCR}=\frac{\text{HQLA}_w}{\text{TNCO}},\qquad \text{HQLA}_w=L_1+0.85\,L_{2A}+\text{Level 2B terms (subject to caps)},\qquad \text{TNCO}=O_w-\min(I,\,0.75\,O_w)\,[+\text{add-on}]$$
$L_1,L_{2A}$ unweighted Level 1 and Level 2A holdings, $O_w$ weighted outflows, $I$ weighted inflows. USB's published ratio (disclosure, spec F09-F10) divides by the adjusted outflow:
$$\text{LCR}_{pub}=\frac{\text{HQLA}_w}{\alpha\cdot\text{TNCO}},\qquad \alpha=0.85\ (\text{outflow adjustment percentage}),\quad \text{LCR}_{pub}\ge 1$$
At 4Q25: $\text{HQLA}_w=118.656$, TNCO $=131.123$, $\alpha=0.85$, LCR 106.5% (USD bn, spec F09). The TNCO formula is the textbook shape of the rule (checklist rows 28, 33); the min with the 75% cap is not binding at USB (spec A-08).

### How our model uses it
- Regulatory LCR as a precondition, not an LP row: spec §4a. Because reserves, bills and Treasuries are all Level 1 at 0%, $\partial \text{HQLA}_w/\partial x_i=1$ for every asset, and with $\sum x_i=P$ fixed the ratio does not depend on the mix. Code: `liquidity.lcr`; the check `lcr_pub < 1.0` in `optimize.solve`.
- Inputs: HQLA, Level 1, Level 2A, outflows, TNCO, $\alpha$ from the USB 4Q25 disclosure via `usb_lcr_quarterly.csv` (spec F09), loaded by `assets._lcr_4q25`.
- Agencies removed from the pool and held fixed because GSE debt is Level 2A (12 CFR 249.20(a)(4), (b)(1), spec A-12 and P7; these CFR paragraphs come from the spec, not from a checklist row).

### Where we differ
- Our regulatory LCR is the published form with $\alpha$ on the denominator (spec P3 corrected the earlier "LCR $\ge$ 85%" wording).
- USB's regime is not fully settled in the checklist: rows 35-36 and Contradiction 3 mark the category (III or a move to II) and the percentages Unverified, while spec F08-F11 treat the 85% as Verified from USB's own public disclosures. The 85% is therefore documented by USB's filings, not by a CFR paragraph in the checklist.
- The stressed-coverage constraint (section f) is not in the Basel or U.S. rule: the rule counts Level 1 at par and does not reprice HQLA after a rate shock (checklist departures, "Stressed-coverage").

---

## (e) Ihrig et al. (2019) and Feinstein-Halaj-Sojmark (2024): descriptions only

Source: `memories/lit_matrix.md` rows 2-3 (Ihrig, Feinstein-Halaj-Sojmark). No equations were extracted and none are used. Their status is "not read in full". *Update 2026-12-07 (consolidation): both papers are now held in full text (`inputs/papers/ihrig2018_hqlacomposition.pdf`, `feinstein2024_hiddentomaturity.pdf`) with FULL TEXT rows in `memories/lit_matrix.md`; the "abstract only" descriptions below are superseded by those rows.*

- Ihrig, Kim, Vojtech, Weinbach, "How Have Banks Been Managing the Composition of High-Quality Liquid Assets?" (Fed St. Louis Review Q3 2019; FEDS 2017-092r1). What it says (article page text, no equations): banks choose among reserves, Treasuries and certain MBS in a risk-return framework built on relative returns, their covariance and risk aversion, subject to the LCR. More risk-averse banks hold more reserves. About half of large banks appear to manage HQLA mainly on risk-return grounds. How we use it: motivation that HQLA composition is a risk-return choice and that USB's revealed mix is one point on a frontier (spec F29). Where we differ: ours has an explicit Basel-shock loss cap and a linear program; the paper's model section was not read.
- Feinstein, Halaj, Sojmark, "The not-so-hidden risks of hidden-to-maturity accounting" (ECB WP 2970; arXiv 2407.03285). What it says (abstract page only): a depositor-run model linking run risk to balance-sheet composition, with an optimisation of how much can be designated HTM without remarking. How we use it: justification for treating HTM as fixed (no HTM sales) and the model-risk caveat on movable-pool size. Where we differ: no run model, no HTM designation choice. Status Unverified.
- Feldberg (Yale SOM 2023) is the motivation cited for the stressed-coverage idea (spec F30, Unverified). It is outside the sources listed for this guide, so it is mentioned only because the spec cites it.

---

## (f) Our own pieces (custom)

None of these has a printed source equation. Each builds on a source noted in the "builds on" line (formula_provenance rows in brackets).

### f1. Incremental ΔEVE  [row 18]
Builds on: Basel EVE definition (SRP31.28, DIS70.4). Equation, spec §3:
$$\Delta EVE^{incr}(x,s)=\sum_i (x_i-x^0_i)\,dPV_i(s)$$
$x^0$ is the reported mix at 31 Dec 2025. The rest of the bank is held fixed, because no whole-bank cash flows or USB-disclosed EVE are available. Code: `optimize.report_metrics`, keys `incr_deve_by_scenario`, `incr_deve_worst_usd_bn`. Difference from Basel: a change in value from our decision, not the bank's total $\Delta EVE$.

### f2. Stressed coverage  [row 20]
Builds on: the LCR ratio shape (Hull 26.2.5; LCR20.1) and Feldberg's motivation. Spec §4b:
$$SC(x,s,m,\alpha)=\frac{\text{HQLA}_w+\Delta L_{1,fix}(s)+0.85\,\Delta L_{2A}(s)-L(x,s)}{\alpha\,\text{TNCO}(m)},\quad \text{TNCO}(m)=\text{TNCO}+(m-1)O_w$$
$L(x,s)=-\sum_i x_i\,dPV_i(s)$ is the pool loss. $\Delta L_{1,fix}$ and $\Delta L_{2A}$ are value changes of fixed Level 1 and Level 2A holdings with assumed durations of 5 years (A-10). $m=1$ is the base; $m=1.5$ is reported only (P2). Requiring $SC\ge\theta$ is the same as the linear row $L(x,s)\le H(s)$:
$$H(s)=\text{HQLA}_w+\Delta L_{1,fix}(s)+0.85\,\Delta L_{2A}(s)-\theta\,\alpha\,\text{TNCO}(m)$$
Code: `liquidity.tnco_at`, `liquidity.loss_budget` (this is $H$), `optimize.coverage_budgets`, `optimize.sc_by_scenario`; helper `liquidity.stressed_coverage` is test-only. Difference from the rule: the rule does not reprice HQLA after a rate move; this is our stress, not a regulatory test.

### f3. Reserve income rule  [row 21]
Spec §2, A-03. Reserves earn the IORB. In the base case the IORB spread over the bill rate is held at its $t_0$ value so reserves and bills see the same policy-rate path:
$$g_R=g_B+(\text{IORB}_0-y(m_B)),\qquad g_B=\frac1{D(1)}-1,\qquad g_T=y(M_T)$$
Sensitivity: $g_R=\text{IORB}_0$ (flat). It is an additive annual-return approximation, not a compounded path. $g_T$ is 12-month coupon accrual at the market par yield, with no roll-down, pull-to-par or MTM. Code: `assets.build_inputs` (`reserve_path` "a" or "b"). The bill piece uses Hull's discount-factor forwards (section a).

### f4. Loss cap on the movable pool  [row 22]
Builds on: the Basel outlier test (SRP31.82). Spec §5: $L(x,s)\le(\kappa/100)\,T_1$ for all six $s$, $\kappa\in[0,15]$ in steps of 0.5, $T_1=58.917$ (consolidated, spec F12). Code: `optimize.solve`.

### f5. The linear program and its shadow prices  [rows 23, 28]
Spec §6. Solved with `scipy.optimize.linprog` (HiGHS). Status `infeasible`, `not_binding` or `optimal`. The shadow price is the negated `linprog` marginal: income gained per extra USD bn of allowed loss. It adapts Hałaj's constrained-optimisation form (section b) but is a linear program, not his mean-variance problem. Code: `optimize.solve`.

### f6. Maturity-point shock and the cash-flow check  [rows 12, 25]
See sections (a) and (c). Code: `assets.asset_shock` (used in the model) and `assets.cashflow_repricing` (the check).

### f7. Replay  [row 24]
Spec §9. Freeze the optimal mixes at 31 Dec 2025, then replay the 27 Feb to 30 Jun 2026 window: realized mark-to-market against the predicted $\Delta PV$ from the realized shock $\Delta y_i=y_{30Jun}(M_i)-y_{27Feb}(M_i)$, accrued income, and benchmarks (reported mix, all reserves, all bills, equal weight). Code: `workspace/scripts/validate.py` (built in S4; this guide predates it). Outputs: `replay_results.csv`, `replay_2023*_results.csv`; summary in `docs/s4_tables.md`.

---

## The full model on one page

Tags: [Hull n] a Hull equation or section; [Basel ...] a Basel paragraph; [Halaj eq n] a Hałaj equation; [custom] ours (alone or built on the named source). These match `memories/formula_provenance.md`.

**Inputs.** Pool $P=63.244$ USD bn (reserves 39.206 plus AFS Treasury 28.770 minus agencies 4.732), spec §1 and A-06, [custom]. Assets $i\in\{R,B,T\}$ (extendable to Treasury tenor buckets, P5). Decision $x_i\ge0$ = USD held at 31 Dec 2025.

**Per-USD value change** (spec §3):
$$dPV_i(s)=-D_i\,\Delta y_i(s)+\tfrac12 C_i\,\Delta y_i(s)^2\qquad [\text{Hull 14.8}]$$
- $\Delta y_i(s)=y^s(M_i)-y(M_i)$, with $s\in\{$parallel up/down, steepener, flattener, short up/down$\}$ and sizes 200/300/225 bp, shapes $e^{-t/4}$ [Basel SRP31.90 Table 2, SRP31.91-31.92], read at the maturity point [custom].
- $dPV_R=0$; $D_B=\frac{m_B}{1+y_Bm_B},\ C_B=\frac{2m_B^2}{(1+y_Bm_B)^2}$; par bullet $D_T,C_T$ as in section (a) [Hull 14.5.1, 14.6, closed forms derived, custom].
- Pool loss $L(x,s)=-\sum_i x_i\,dPV_i(s)$; the amount-times-sensitivity mechanism is [Halaj eq 2] (the pool-level aggregation is [Hull 14.11]).

**Objective** (spec §2):
$$\max_x\ \ \text{Inc}(x)=g_R x_R+g_B x_B+g_T x_T\qquad [\text{custom}]$$
with $g_B=1/D(1)-1$ [Hull B.1, discount-factor form, App. B.4 bootstrap for $D$], $g_R=g_B+(\text{IORB}_0-y(m_B))$ [custom], $g_T=y(M_T)$ [custom].

**Budget** (spec §1, §6):
$$\sum_i x_i=P,\qquad x_i\ge0\quad(\text{optional reserves floor})\qquad [\text{custom; analogue of Halaj eq 9}]$$

**Loss-cap rows** (6 rows, spec §5):
$$L(x,s)\le \frac{\kappa}{100}\,T_1\quad\forall s\in S_6,\qquad \kappa\in[0,15],\ T_1=58.917\qquad [\text{custom, motivated by Basel SRP31.82-31.84}]$$

**Stressed-coverage rows** (6 rows, base $m=1$, spec §4b):
$$L(x,s)\le H(s)=\text{HQLA}_w+\Delta L_{1,fix}(s)+0.85\,\Delta L_{2A}(s)-\theta\,\alpha\,\text{TNCO}(m)\qquad [\text{custom}]$$
The LCR ratio shape is [Hull 26.2.5]; the 15% Level 2A haircut is [Basel LCR30.42-30.43]; $\alpha=0.85$ and the inputs come from USB's disclosure (spec F09), not from Hull or Basel.

**Precondition (no LP row)** (spec §4a):
$$\text{HQLA}_w\ge\alpha\,\text{TNCO}\ \Leftrightarrow\ \text{LCR}_{pub}\ge 100\%\qquad [\text{Basel LCR20.1, LCR20.4-20.8; 12 CFR 249.10; USB disclosure}]$$
It does not depend on $x$, so it only tests that the buffer is large enough.

**Reported, not optimised:**
- Incremental $\Delta EVE=\sum_i(x_i-x^0_i)\,dPV_i(s)$ [custom, builds on Basel SRP31.28, DIS70.4].
- $\Delta NII$ (constant balance sheet, full pass-through) [custom, convention Basel DIS70.5].
- Realized loss on AFS sold and book-basis income [custom].
- Convexity share and the duration-only gap [custom report, terms from Hull 14.8].
- Replay of the 2026 window [custom].

**Solution.** `scipy.optimize.linprog` minimises $-g^\top x$ over the rows above; the output is the allocation $x^*(\kappa,\theta)$, income, binding rows and shadow prices, repeated over the $\kappa$ grid to trace the frontier [custom; adapts Halaj's constrained-optimisation form]. Code: `optimize.solve`, `frontier.sweep`.

---

## Where the spec and a source disagree or leave a gap (summary)

1. Hull (B.1) is the continuous-compounding forward formula; spec §2 describes its forward factors as the discount-factor form with simple rates. Hull says (B.1) is only approximate for other conventions (p.1006), so this is a convention choice.
2. formula_provenance row 26 cites "Hull s.4.5" for the bootstrap with "page not checked". The page located here is App. B.4, PDF p.1009, and Hull interpolates zero rates linearly where we use log-linear discount factors.
3. Spec §3 says Basel shocks 19 bucket midpoints. This is not in the checklist rows. Row 13 of the checklist says the shock formulas are not transcribed, while spec F03 marks the shapes Verified from `curves.py` and its tests alone.
4. USB's LCR category and percentages are Unverified in the checklist (rows 35-36, Contradiction 3), while spec F08-F11 call the 85% Verified from USB's own disclosures. The Basel NII scenarios are also open (checklist row 10 says two, spec F32 says the template lists six).
5. `memories/lit_matrix.md` row 1 says no Halaj copy is in `inputs/papers/`. One is there now.
6. Ihrig et al. and Feinstein-Halaj-Sojmark were read at abstract or article-page level only, so no equation from them is used.
