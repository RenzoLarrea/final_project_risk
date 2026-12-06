"""Liquidity functions: regulatory LCR, stressed coverage, outflow stress, loss budget.

Sources (model_spec.md section 4, formula_provenance.md rows "LCR" and "Stressed coverage"):
- LCR = HQLA / net cash outflows over 30 days (Basel LCR20.1, LCR20.4-20.8; U.S. rule 12 CFR 249.20).
  USB's published form divides by alpha * TNCO (alpha = 0.85, disclosure 4Q25 line 33-35).
- Stressed coverage and the linear loss budget H are custom (formula_provenance: custom;
  motivation Feldberg 2023).
"""
import numpy as np


def lcr(hqla: float, outflows: float) -> float:
    """Ratio HQLA / net outflows. Pass the adjusted outflows (alpha * TNCO) for the published form."""
    return hqla / outflows


def stressed_coverage(weights, budget: float, prices_shocked, outflows: float) -> float:
    """Coverage after a price shock (custom, model_spec 4b).

    `budget` is eligible HQLA at base prices, weighted, including the pool at its
    base value. `weights` are the pool holdings (USD bn, base prices) and
    `prices_shocked` the shocked price per USD of each holding (1 + dPV_i(s)).
    SC = (budget + sum_i w_i * (p_i - 1)) / outflows, with `outflows` = alpha * TNCO(m).
    Spec-signature helper (plan interface); the pipeline uses the equivalent matrix form in
    optimize.sc_by_scenario, so this is exercised by tests only.
    """
    w = np.asarray(weights, dtype=float)
    p = np.asarray(prices_shocked, dtype=float)
    return float((budget + np.sum(w * (p - 1.0))) / outflows)


def tnco_at(tnco: float, outflows_weighted: float, m: float) -> float:
    """TNCO(m) = TNCO + (m - 1) * O_w (model_spec 4b; custom). Reproduces disclosed TNCO at m = 1."""
    return tnco + (m - 1.0) * outflows_weighted


def loss_budget(hqla_w: float, fixed_dpv_s: float, alpha: float, tnco_m: float, theta: float) -> float:
    """H(s) = HQLA_w + fixed_dpv(s) - theta * alpha * TNCO(m), USD bn (model_spec 4b).

    Stressed coverage >= theta iff the pool loss L(x, s) <= H(s).
    """
    return hqla_w + fixed_dpv_s - theta * alpha * tnco_m
