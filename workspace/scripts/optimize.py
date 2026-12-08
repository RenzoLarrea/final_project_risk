"""One-period linear program for the movable pool (model_spec sections 5-7).

max sum_i g_i x_i  s.t.  sum_i x_i = P;  L(x,s) <= kappa*T1/100 for all six s;
optional stressed-coverage rows L(x,s) <= H(s); bounds. L(x,s) = -sum_i dPV_i(s) x_i.
Regulatory LCR carries no row (coefficients are identically zero: all pool assets are Level 1
at a 0% haircut, so HQLA_w does not depend on x); it is a precondition.
Source: custom LP (formula_provenance "One-period LP"), adapting Halaj (2013) pp.11-25;
loss cap custom, motivated by Basel SRP31.82; solved with scipy.optimize.linprog (HiGHS).
Arrays follow inputs["assets"], so assets can be added without code changes.
"""
import numpy as np
from scipy.optimize import linprog

import liquidity

# Level 2 cap, 12 CFR 249.21(d)(1) (reg_checklist MBS-5): Level 2 amount <= 0.40/0.60 x Level 1 amount (printed 0.6667;
# 0.40/0.60 is the exact ratio and slightly stricter). Modelled as a hard row (model_spec 13; stricter than the rule's deduction).
L2_CAP_RATIO = 0.40 / 0.60
L2A_HAIRCUT_FACTOR = 0.85       # 249.21(b)(2), reg_checklist MBS-4

BIND_RTOL = 1e-9    # slack tolerance = 1e-9 * P (model_spec 6); numerical floor below
BIND_ATOL = 1e-8


def _tol(P):
    return max(BIND_RTOL * P, BIND_ATOL)


def coverage_budgets(inputs: dict, theta: float, m: float = None) -> np.ndarray:
    """H(s) for each scenario (USD bn), model_spec 4b."""
    m = inputs["outflow_multiplier"] if m is None else m
    tn = liquidity.tnco_at(inputs["tnco_usd_bn"], inputs["outflows_weighted_usd_bn"], m)
    return np.array([liquidity.loss_budget(inputs["hqla_weighted_usd_bn"], f, inputs["outflow_adjustment"], tn, theta)
                     for f in np.asarray(inputs["fixed_hqla_dpv_usd_bn"], float)])


def losses(inputs: dict, x: np.ndarray) -> np.ndarray:
    """Pool loss L(x,s), USD bn per scenario (a gain is negative)."""
    return -np.asarray(inputs["dpv_per_usd"], float) @ np.asarray(x, float)


def _levels_mask(inputs: dict, level: str) -> np.ndarray:
    """Boolean mask of assets at an LCR level; without `hqla_level`, factor 1 -> L1, 0.85 -> L2A, 0 -> none."""
    if "hqla_level" in inputs:
        return np.array([l == level for l in inputs["hqla_level"]])
    f = np.asarray(inputs["hqla_factor"], float)
    return {"L1": np.isclose(f, 1.0), "L2A": np.isclose(f, L2A_HAIRCUT_FACTOR), "none": np.isclose(f, 0.0)}[level]


def _hqla_after_shock(inputs: dict, x: np.ndarray) -> np.ndarray:
    """HQLA_w^s(x) per scenario with per-asset factors f: reported - f.x0 + fixed_dpv_s + (f(1+dpv_s)).x (model_spec 13)."""
    f = np.asarray(inputs["hqla_factor"], float)
    x0 = np.asarray(inputs["reported_mix_usd_bn"], float)
    dpv = np.asarray(inputs["dpv_per_usd"], float)
    return (inputs["hqla_weighted_usd_bn"] - f @ x0 + np.asarray(inputs["fixed_hqla_dpv_usd_bn"], float)
            + (dpv + 1.0) @ (f * np.asarray(x, float)))


def sc_by_scenario(inputs: dict, x: np.ndarray, m: float, level1_only: bool = False) -> np.ndarray:
    """Stressed coverage per scenario at outflow multiplier m (reported metric; m = 1.5 is not a constraint)."""
    tn = liquidity.tnco_at(inputs["tnco_usd_bn"], inputs["outflows_weighted_usd_bn"], m)
    den = inputs["outflow_adjustment"] * tn
    if "hqla_factor" in inputs:           # MBS extension: per-asset HQLA factors
        if level1_only:
            k = _levels_mask(inputs, "L1")
            x0 = np.asarray(inputs["reported_mix_usd_bn"], float)
            dpv = np.asarray(inputs["dpv_per_usd"], float)
            l1 = (inputs["level1_usd_bn"] - x0[k].sum() + np.asarray(inputs["fixed_level1_dpv_usd_bn"], float)
                  + (dpv[:, k] + 1.0) @ np.asarray(x, float)[k])
            return l1 / den
        return _hqla_after_shock(inputs, x) / den
    L = losses(inputs, x)
    if level1_only and "level1_usd_bn" in inputs and "fixed_level1_dpv_usd_bn" in inputs:
        return (inputs["level1_usd_bn"] + np.asarray(inputs["fixed_level1_dpv_usd_bn"]) - L) / den
    return (inputs["hqla_weighted_usd_bn"] + np.asarray(inputs["fixed_hqla_dpv_usd_bn"]) - L) / den


def _infeasible(inputs, reason, n):
    return dict(status="infeasible", reason=reason, weights=np.full(n, np.nan), income=float("nan"),
                binding=[], restrictive=[], shadow_price={}, worst_scenario=None, losses=np.full(6, np.nan),
                lcr_pub=float("nan"), sc_min=float("nan"), implied_cap_pct_tier1=None, at_bound=[])


def solve(inputs: dict, cap_pct_tier1: float, coverage_min) -> dict:
    """Solve the allocation LP. cap_pct_tier1 in percent of Tier 1 (5.0 = 5%), in [0, 15].

    Returns dict: status (optimal | infeasible | not_binding), weights, income (USD bn/yr), binding
    (row labels with slack <= tol), restrictive (binding rows with nonzero dual), shadow_price (label ->
    income per extra USD bn of allowed loss = negated HiGHS marginal), worst_scenario, losses, lcr_pub,
    sc_min, implied_cap_pct_tier1 (100*min_s H(s)/T1, the scenario with the smallest budget, when coverage rows
    are present; it need not coincide with the worst-loss scenario).
    """
    if not 0.0 <= cap_pct_tier1 <= 15.0:
        raise ValueError(f"cap_pct_tier1 must be in [0, 15] percent, got {cap_pct_tier1}")
    scen = tuple(inputs["scenarios"])
    g = np.asarray(inputs["income_rate"], float)
    n = len(g)
    P, T1 = float(inputs["pool_usd_bn"]), float(inputs["tier1_usd_bn"])
    alpha = inputs["outflow_adjustment"]
    lcr_pub = liquidity.lcr(inputs["hqla_weighted_usd_bn"], alpha * inputs["tnco_usd_bn"])
    if lcr_pub < 1.0:
        r = _infeasible(inputs, f"LCR precondition fails: HQLA_w < alpha*TNCO (published LCR {lcr_pub:.4f} < 1)", n)
        r["lcr_pub"] = lcr_pub
        return r
    A_loss = -np.asarray(inputs["dpv_per_usd"], float)
    bounds = [tuple(b) for b in inputs["bounds_usd_bn"]]
    c_obj = g
    if inputs.get("objective", "accrual") == "tr_static":      # R4 switch (model_spec 12)
        import switches
        c_obj = np.asarray(inputs["tr_static"], float) if "tr_static" in inputs else switches.tr_static(inputs)
    elif inputs.get("objective", "accrual") != "accrual":
        raise ValueError(f"unknown objective {inputs['objective']!r}")
    if inputs.get("reinvest_only", False):                     # R2: existing Treasuries cannot be sold
        x0_ = np.asarray(inputs["reported_mix_usd_bn"], float)
        bounds = [(max(lo, x0_[i]), hi) if inputs["asset_kinds"][i] == "treasury" else (lo, hi)
                  for i, (lo, hi) in enumerate(bounds)]
    rows, rhs, labels = [A_loss], [np.full(6, cap_pct_tier1 / 100.0 * T1)], [f"cap:{s}" for s in scen]
    H = None
    if coverage_min is not None:
        if abs(inputs["outflow_multiplier"] - 1.0) > 1e-12:
            raise ValueError("coverage rows are imposed only at m = 1 (model_spec P2); m = 1.5 is report-only")
        H = coverage_budgets(inputs, coverage_min)
        rows.append(A_loss); rhs.append(H); labels += [f"cov:{s}" for s in scen]
    if inputs.get("nii_down_limit", False):    # R3: DeltaNII_down200(x) >= DeltaNII_down200(x0), existing report_metrics path
        a = np.array([report_metrics(inputs, e)["dnii_m200_usd_bn"] for e in np.eye(n)])
        rows.append(-a[None, :]); rhs.append(np.array([-float(a @ np.asarray(inputs["reported_mix_usd_bn"], float))]))
        labels.append("nii_down")
    gen = "hqla_factor" in inputs          # MBS extension: HQLA factors, LCR row, Level 2 cap row (model_spec 13, D9)
    if gen:
        f = np.asarray(inputs["hqla_factor"], float)
        x0f = np.asarray(inputs["reported_mix_usd_bn"], float)
        if H is not None:      # generalised coverage rows replace the H(s) rows; equal to them when every f = 1
            rows[1] = -(1.0 + np.asarray(inputs["dpv_per_usd"], float)) * f[None, :]
            rhs[1] = H - f @ x0f
        rows.append(-f[None, :])        # LCR: HQLA_w(x) >= alpha*TNCO
        rhs.append(np.array([inputs["hqla_weighted_usd_bn"] - f @ x0f - inputs["outflow_adjustment"] * inputs["tnco_usd_bn"]]))
        labels.append("lcr")
        if "fixed_level1_usd_bn" in inputs:     # 0.85 L2A_unw(x) <= ratio x L1(x)
            m1, m2 = _levels_mask(inputs, "L1"), _levels_mask(inputs, "L2A")
            rows.append((L2A_HAIRCUT_FACTOR * m2 - L2_CAP_RATIO * m1)[None, :].astype(float))
            rhs.append(np.array([L2_CAP_RATIO * inputs["fixed_level1_usd_bn"]
                                 - L2A_HAIRCUT_FACTOR * inputs["fixed_level2a_unw_usd_bn"]]))
            labels.append("l2cap")
    A_ub, b_ub = np.vstack(rows), np.concatenate(rhs)
    res = linprog(-c_obj, A_ub=A_ub, b_ub=b_ub, A_eq=np.ones((1, n)), b_eq=[P],
                  bounds=bounds, method="highs")
    if res.status == 2:
        r = _infeasible(inputs, "linprog reports infeasible (loss/coverage rows cannot all hold)", n)
        r["lcr_pub"] = lcr_pub
        return r
    if res.status != 0:
        raise RuntimeError(f"linprog status {res.status}: {res.message}")
    x = np.where(np.abs(res.x) < 1e-9, 0.0, res.x)
    slack = b_ub - A_ub @ x
    tol = _tol(P)
    binding = [l for l, s in zip(labels, slack) if s <= tol]
    duals = -res.ineqlin.marginals
    shadow = {l: float(d) for l, d in zip(labels, duals)}
    restrictive = [l for l in binding if shadow[l] > 1e-10]
    L = losses(inputs, x)
    w_idx = int(np.argmax(L))
    sc = sc_by_scenario(inputs, x, inputs["outflow_multiplier"])
    status = "not_binding" if all(s > tol for s in slack) else "optimal"
    at_bound = [inputs["assets"][i] for i in range(n)
                if abs(x[i] - bounds[i][0]) < tol and bounds[i][0] > 0]
    return dict(status=status, reason="", weights=x, income=float(g @ x), binding=binding, restrictive=restrictive,
                shadow_price=shadow, worst_scenario=scen[w_idx], losses=L, lcr_pub=lcr_pub,
                sc_min=float(sc.min()),
                implied_cap_pct_tier1=None if (H is None or gen) else float(100.0 * H.min() / T1), at_bound=at_bound)


def report_metrics(inputs: dict, x: np.ndarray) -> dict:
    """Reported (not optimised) metrics for allocation x (model_spec 2, 3, 11 P4).

    realized loss on AFS sold (UPPER BOUND): sum over Treasury assets only (bills and reserves excluded)
    of max(x0_i - x_i, 0) * book_loss_rate, where book_loss_rate = (cost - FV)/FV on the AFS Treasury
    and agencies line (F13); it applies the line-average rate to every Treasury sold.
    MBS extension (model_spec 13, D7): sold MBS sleeves add (cost - FV)/FV of the AFS agency MBS lines
    (book_loss_rate_by_asset); retained assets earn book_yield_by_asset when present.
    book-basis income: reserves at g_R; securities retained (min(x_i, x0_i)) at the 2.61% book yield,
    additions at the market yield g_i.
    """
    x, x0 = np.asarray(x, float), np.asarray(inputs["reported_mix_usd_bn"], float)
    g = np.asarray(inputs["income_rate"], float)
    res = np.array([a.startswith("reserves") for a in inputs["assets"]])
    kinds = inputs.get("asset_kinds")
    ust = np.array([k == "treasury" for k in kinds]) if kinds is not None \
        else np.array([a.startswith("treasur") for a in inputs["assets"]])
    sold = np.where(res, 0.0, np.maximum(x0 - x, 0.0))
    sold_ust = np.where(ust, sold, 0.0)
    retained = np.where(res, 0.0, np.minimum(x, x0))
    added = np.where(res, x, np.maximum(x - x0, 0.0))
    dpv = np.asarray(inputs["dpv_per_usd"], float)
    by = np.asarray(inputs["book_yield_by_asset"], float) if "book_yield_by_asset" in inputs else None
    mbs_loss = 0.0
    if "book_loss_rate_by_asset" in inputs:       # MBS extension (D7): per-asset book loss rate on sold MBS
        is_mbs = np.array([k == "mbs" for k in kinds])
        mbs_loss = float((np.where(is_mbs, sold, 0.0) * np.asarray(inputs["book_loss_rate_by_asset"], float)).sum())
    out = dict(
        realized_loss_ub_usd_bn=float(sold_ust.sum() * inputs["book_loss_rate"] + mbs_loss),
        book_income_usd_bn=float((retained.sum() * inputs["book_yield"] if by is None else (retained * by).sum())
                                 + (added * g).sum()),
        market_income_usd_bn=float(g @ x),
        sold_usd_bn=float(sold.sum()), sold_treasuries_usd_bn=float(sold_ust.sum()),
        incr_deve_worst_usd_bn=float(np.min(dpv @ (x - x0))),
        incr_deve_by_scenario=dpv @ (x - x0),
    )
    if "durations" in inputs and "dy" in inputs:
        dy, D, C = np.asarray(inputs["dy"]), np.asarray(inputs["durations"]), np.asarray(inputs["convexities"])
        dur_only = (-D * dy) @ x
        conv_term = (0.5 * C * dy ** 2) @ x
        full = dur_only + conv_term
        k = int(np.argmin(full))
        out.update(loss_dur_only_worst=float(-dur_only.min()), loss_second_order_worst=float(-full.min()),
                   dur_only_gap_worst=float(-dur_only.min() + full.min()),
                   convexity_share_worst=float(conv_term[k] / abs(full[k])) if full[k] != 0 else 0.0)
    if "book_loss_rate_by_asset" in inputs:
        out["realized_loss_mbs_ub_usd_bn"] = mbs_loss
        out["sold_mbs_usd_bn"] = float(sum(sold[i] for i, k in enumerate(kinds) if k == "mbs"))
    kinds = inputs.get("asset_kinds")
    if kinds is not None:
        # DeltaNII, constant balance sheet (DIS70.5 convention; spec 2): reserves + rolled bills reprice,
        # full pass-through (A-03d). Exact for PARALLEL shocks only (the shock is the same at every tenor);
        # a non-parallel scenario would need the shock at the shortest tenor and at 1y separately.
        kx = lambda kind: sum(x[i] for i, k in enumerate(kinds) if k == kind)
        for name, size in (("p200", 0.02), ("m200", -0.02), ("p50", 0.005), ("m50", -0.005)):
            out[f"dnii_{name}_usd_bn"] = float((kx("reserves") + kx("tbill")) * size)
    return out
