import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import frontier  # noqa: E402
import optimize  # noqa: E402

SCEN = ("parallel_up", "parallel_down", "steepener", "flattener", "short_up", "short_down")


def toy(g=(0.0300, 0.0300, 0.0400), hqla=120.0):
    """3 assets: reserves, bills, 5y-ish Treasury. P = 100, T1 = 50."""
    dpv = np.zeros((6, 3))
    dpv[:, 1] = [-0.002, 0.002, -0.001, 0.001, -0.003, 0.003]
    dpv[:, 2] = [-0.10, 0.10, -0.06, 0.05, -0.04, 0.04]
    return {
        "assets": ("reserves", "tbills", "treasuries"), "scenarios": SCEN,
        "pool_usd_bn": 100.0, "income_rate": np.array(g), "dpv_per_usd": dpv,
        "tier1_usd_bn": 50.0, "hqla_weighted_usd_bn": hqla, "tnco_usd_bn": 100.0,
        "outflows_weighted_usd_bn": 110.0, "outflow_adjustment": 0.85, "outflow_multiplier": 1.0,
        "fixed_hqla_dpv_usd_bn": np.zeros(6), "level1_usd_bn": 100.0, "fixed_level1_dpv_usd_bn": np.zeros(6),
        "bounds_usd_bn": [(0.0, 100.0)] * 3,
    }


def test_solve_zero_cap_returns_min_risk_allocation():
    r = optimize.solve(toy(), 0.0, None)
    assert r["weights"] == pytest.approx([100.0, 0.0, 0.0], abs=1e-6)
    assert r["status"] == "optimal"
    assert r["income"] == pytest.approx(3.0)


def test_solve_interior_corner_matches_closed_form():
    # worst loss of T is parallel_up 10%; cap 5% of 50 = 2.5 -> x_T = 25
    r = optimize.solve(toy(), 5.0, None)
    assert r["weights"][2] == pytest.approx(25.0, abs=1e-6)
    assert r["weights"][0] == pytest.approx(75.0, abs=1e-6)
    assert r["income"] == pytest.approx(75 * 0.03 + 25 * 0.04)
    assert r["worst_scenario"] == "parallel_up"
    assert "cap:parallel_up" in r["binding"]
    # income per extra USD bn of allowed loss = (g_T - g_R)/0.10
    assert r["shadow_price"]["cap:parallel_up"] == pytest.approx(0.01 / 0.10)


def test_solve_not_binding_when_cap_slack():
    r = optimize.solve(toy(), 15.0, None)   # cap 7.5; x_T = 100 loses 10 > 7.5, so binding
    assert r["status"] == "optimal"
    t = toy()
    t["tier1_usd_bn"] = 500.0               # cap 75 > 10
    r2 = optimize.solve(t, 15.0, None)
    assert r2["status"] == "not_binding" and r2["weights"][2] == pytest.approx(100.0)
    assert r2["binding"] == []


def test_solve_reports_infeasible_when_buffer_below_outflows():
    r = optimize.solve(toy(hqla=80.0), 5.0, None)   # 80 < 0.85*100
    assert r["status"] == "infeasible"
    assert "LCR" in r["reason"]


def test_solve_all_level1_lcr_is_not_binding():
    # regulatory LCR does not depend on mix: same optimum for any HQLA above the floor
    a = optimize.solve(toy(hqla=90.0), 5.0, None)
    b = optimize.solve(toy(hqla=500.0), 5.0, None)
    assert a["weights"] == pytest.approx(b["weights"])


def test_coverage_rows_bind_and_reduce_income():
    t = toy(hqla=87.0)                     # H(parallel_up) = 87 - 85 = 2 < cap 7.5
    base = optimize.solve(t, 15.0, None)
    cov = optimize.solve(t, 15.0, 1.0)
    assert cov["income"] < base["income"]
    assert cov["weights"][2] == pytest.approx(20.0, abs=1e-6)
    assert "cov:parallel_up" in cov["binding"]
    assert cov["implied_cap_pct_tier1"] == pytest.approx(100 * 2.0 / 50.0)


def test_coverage_infeasible_reported():
    t = toy(hqla=87.0)
    t["fixed_hqla_dpv_usd_bn"] = np.array([-5.0, 0, 0, 0, 0, 0])   # H(parallel_up) = -3, reserves-only has L=0 > -3
    r = optimize.solve(t, 15.0, 1.0)
    assert r["status"] == "infeasible"


def test_reserves_dominant_gives_not_binding_all_reserves():
    r = optimize.solve(toy(g=(0.05, 0.03, 0.04)), 5.0, None)
    assert r["weights"][0] == pytest.approx(100.0)
    assert r["status"] == "not_binding"


def test_solver_is_asset_list_agnostic():
    t = toy()
    # add a second Treasury bucket: half the risk of the first, 3.5% income
    t["assets"] = t["assets"] + ("treasuries_b",)
    t["income_rate"] = np.append(t["income_rate"], 0.035)
    t["dpv_per_usd"] = np.hstack([t["dpv_per_usd"], 0.5 * t["dpv_per_usd"][:, [2]]])
    t["bounds_usd_bn"] = t["bounds_usd_bn"] + [(0.0, 100.0)]
    r = optimize.solve(t, 5.0, None)
    assert len(r["weights"]) == 4
    assert r["weights"].sum() == pytest.approx(100.0)
    # new bucket: 0.5% per 0.05 loss = 0.1 per unit loss; old: 0.01/0.1 = 0.1 -> tie, income same as before
    assert r["income"] >= optimize.solve(toy(), 5.0, None)["income"] - 1e-9


def test_reserves_floor_respected():
    t = toy()
    t["bounds_usd_bn"] = [(30.0, 100.0), (0.0, 100.0), (0.0, 100.0)]
    r = optimize.solve(t, 15.0, None)
    assert r["weights"][0] >= 30.0 - 1e-9


def test_bad_cap_rejected():
    with pytest.raises(ValueError):
        optimize.solve(toy(), 16.0, None)


def test_frontier_income_nondecreasing_in_cap():
    df = frontier.sweep(toy(), [0.0, 1.0, 2.5, 5.0, 10.0, 15.0])
    inc = df["income"].to_numpy()
    assert np.all(np.diff(inc) >= -1e-9)
    # concave: slope non-increasing
    slopes = np.diff(inc) / np.diff(df["cap_pct_tier1"].to_numpy())
    assert np.all(np.diff(slopes) <= 1e-9)
    assert list(df["cap_pct_tier1"]) == [0.0, 1.0, 2.5, 5.0, 10.0, 15.0]


def test_metrics_realized_loss_and_book_income():
    t = toy()
    t["reported_mix_usd_bn"] = np.array([40.0, 0.0, 60.0])
    t["book_loss_rate"] = 0.05
    t["book_yield"] = 0.0261
    m = optimize.report_metrics(t, np.array([70.0, 0.0, 30.0]))
    assert m["realized_loss_ub_usd_bn"] == pytest.approx(30 * 0.05)
    assert m["book_income_usd_bn"] == pytest.approx(70 * 0.03 + 30 * 0.0261)


def test_snapshot_base_run_is_interior_and_coverage_binds():
    import assets
    inp = assets.build_inputs()
    r = optimize.solve(inp, 5.0, None)
    assert r["status"] == "optimal" and r["weights"].sum() == pytest.approx(inp["pool_usd_bn"])
    c = optimize.solve(inp, 15.0, 1.0)
    assert "cov:parallel_up" in c["binding"]
    assert c["implied_cap_pct_tier1"] == pytest.approx(100 * 1.660345 / 58.917, rel=1e-4)
    assert optimize.solve(inp, 5.0, 1.0)["income"] <= r["income"] + 1e-12


def test_cov_dual_sign_and_value():
    r = optimize.solve(toy(hqla=87.0), 15.0, 1.0)
    assert r["shadow_price"]["cov:parallel_up"] == pytest.approx(0.01 / 0.10)
    assert r["shadow_price"]["cov:parallel_up"] > 0 and r["shadow_price"]["cap:parallel_up"] == pytest.approx(0.0)


def test_coverage_with_m_not_one_raises():
    t = toy(hqla=87.0)
    t["outflow_multiplier"] = 1.5
    with pytest.raises(ValueError):
        optimize.solve(t, 5.0, 1.0)


def test_cap_zero_with_coverage_is_all_reserves():
    r = optimize.solve(toy(hqla=87.0), 0.0, 1.0)
    assert r["status"] == "optimal" and r["weights"] == pytest.approx([100.0, 0.0, 0.0], abs=1e-6)


def test_implied_cap_uses_smallest_budget_scenario():
    t = toy(hqla=87.0)
    t["fixed_hqla_dpv_usd_bn"] = np.array([0, -1.5, 0, 0, 0, 0.0])   # H(parallel_down) = 0.5 is smallest
    r = optimize.solve(t, 15.0, 1.0)
    assert r["worst_scenario"] == "parallel_up"
    assert r["implied_cap_pct_tier1"] == pytest.approx(100 * 0.5 / 50.0)


def test_sc_by_scenario_level1_branch():
    t = toy()
    x = np.array([0.0, 0.0, 100.0])        # parallel_up loss = 10
    sc = optimize.sc_by_scenario(t, x, 1.0)
    sc1 = optimize.sc_by_scenario(t, x, 1.0, level1_only=True)
    assert sc[0] == pytest.approx((120.0 - 10.0) / 85.0)
    assert sc1[0] == pytest.approx((100.0 - 10.0) / 85.0)
    assert sc1[1] == pytest.approx((100.0 + 10.0) / 85.0)


def test_dnii_parallel_outputs():
    import assets
    inp = assets.build_inputs()
    x = np.array([40.0, 23.244, 0.0, 0.0, 0.0])
    m = optimize.report_metrics(inp, x)
    assert m["dnii_p200_usd_bn"] == pytest.approx(63.244 * 0.02)
    assert m["dnii_m50_usd_bn"] == pytest.approx(-63.244 * 0.005)
    x2 = np.array([0.0, 0.0, 0.0, 63.244, 0.0])
    assert optimize.report_metrics(inp, x2)["dnii_p200_usd_bn"] == pytest.approx(0.0)


def test_realized_loss_excludes_bills():
    t = toy()
    t["reported_mix_usd_bn"] = np.array([40.0, 10.0, 50.0])
    t["book_loss_rate"], t["book_yield"] = 0.05, 0.0261
    m = optimize.report_metrics(t, np.array([100.0, 0.0, 0.0]))
    assert m["realized_loss_ub_usd_bn"] == pytest.approx(50 * 0.05)   # bills (10) not charged


def test_sweep_degenerate_dual_is_nan_at_cap_zero():
    df = frontier.sweep(toy(), [0.0, 5.0])
    assert np.isnan(df["shadow_cap"].iloc[0]) and df["shadow_cap"].iloc[1] == pytest.approx(0.1)
