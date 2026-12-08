"""Task 3 tests: LCR row, Level 2 cap row and HQLA-factor coverage rows in optimize.solve (model_spec 13, D9)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import assets  # noqa: E402
import optimize  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "outputs"
L2_RATIO = 0.6667   # 12 CFR 249.21(d)(1), as printed


def _old():
    fb, ft = pd.read_csv(OUT / "frontier_base.csv"), pd.read_csv(OUT / "frontier_theta.csv")
    i = assets.build_inputs()
    cols = [f"w_{a}" for a in i["assets"]]
    d = {}
    for cap in (0.0, 5.0, 15.0):
        for th in (None, 1.0):
            df = fb if th is None else ft
            m = df["theta"].isna() if th is None else (df["theta"] == th)
            r = df[m & (df["cap_pct_tier1"] == cap)].iloc[0]
            d[cap, th] = dict(status=r["status"], weights=r[cols].to_numpy(float))
    return d


def test_old_inputs_identical_solution():
    OLD, i = _old(), assets.build_inputs()
    for (cap, th), o in OLD.items():
        r = optimize.solve(i, cap, th)
        assert r["status"] == o["status"]
        np.testing.assert_allclose(r["weights"], o["weights"], atol=1e-9)
        assert not any(l in ("lcr", "l2cap") for l in r["shadow_price"])


def _levels(i, x):
    lv = np.array(i["hqla_level"])
    l1 = i["fixed_level1_usd_bn"] + x[lv == "L1"].sum()
    l2 = i["fixed_level2a_unw_usd_bn"] + x[lv == "L2A"].sum()
    return l1, l2


def test_lcr_row_holds_at_solution():
    i = assets.build_inputs(include_mbs=True, allow_mbs_buy=True)
    for cap in (3.0, 15.0):
        r = optimize.solve(i, cap, None)
        hq = i["hqla_weighted_usd_bn"] + i["hqla_factor"] @ (r["weights"] - i["reported_mix_usd_bn"])
        assert hq >= i["outflow_adjustment"] * i["tnco_usd_bn"] - 1e-9
        assert "lcr" in r["shadow_price"] and "l2cap" in r["shadow_price"]


def test_level2_cap_holds_when_buying():
    i = assets.build_inputs(include_mbs=True, allow_mbs_buy=True)
    for cap in (5.0, 15.0):
        r = optimize.solve(i, cap, None)
        l1, l2 = _levels(i, r["weights"])
        assert 0.85 * l2 <= L2_RATIO * l1 + 1e-9


def test_level2_cap_binds_when_level1_scarce():
    i = assets.build_inputs(include_mbs=True, allow_mbs_buy=True)
    # synthetic: no fixed HQLA and reserves/bills/Treasuries not counted as Level 1, so buying Level 2A hits the cap
    k = len(i["assets"]) - 4
    j = dict(i, fixed_level1_usd_bn=0.0, fixed_level2a_unw_usd_bn=0.0,
             hqla_level=("none",) * k + i["hqla_level"][k:], hqla_factor=np.r_[np.zeros(k), i["hqla_factor"][k:]])
    r = optimize.solve(j, 15.0, None)
    assert r["status"] != "infeasible" and "l2cap" in r["binding"]
    l1, l2 = _levels(j, r["weights"])
    assert 0.85 * l2 <= L2_RATIO * l1 + 1e-9


def test_sell_only_never_exceeds_x0():
    i = assets.build_inputs(include_mbs=True); r = optimize.solve(i, 15.0, None)
    for n in ("mbs_l1", "mbs_l2a", "mbs_nonhqla"):
        k = i["assets"].index(n); assert r["weights"][k] <= i["reported_mix_usd_bn"][k] + 1e-9


def test_zero_sleeve_solves():
    i = assets.build_inputs(include_mbs=True, mbs_l2a=0.0)
    r = optimize.solve(i, 5.0, None)
    assert r["status"] != "infeasible" and r["weights"][i["assets"].index("mbs_l2a")] == 0.0


def test_zero_cap_returns_min_risk_allocation():
    i = assets.build_inputs(include_mbs=True)
    r = optimize.solve(i, 0.0, None)
    assert r["status"] != "infeasible" and np.max(r["losses"]) <= 1e-9


def test_infeasible_returns_row_not_exception():
    i = assets.build_inputs(include_mbs=True, allow_mbs_buy=True)
    r = optimize.solve(i, 0.0, 1.0)
    assert r["status"] in ("optimal", "infeasible", "not_binding")
    # force an infeasible Level 2 cap: fixed Level 2A far above the cap
    j = dict(i, fixed_level2a_unw_usd_bn=1000.0)
    rj = optimize.solve(j, 5.0, None)
    assert rj["status"] == "infeasible" and np.isnan(rj["weights"]).all()


def test_coverage_reduces_to_old_when_all_level1():
    i = assets.build_inputs(); i2 = dict(i, hqla_factor=np.ones(len(i["assets"])))
    for cap, th in ((5.0, 1.0), (15.0, 1.0), (3.0, None)):
        a, b = optimize.solve(i, cap, th), optimize.solve(i2, cap, th)
        assert a["status"] == b["status"]
        np.testing.assert_allclose(a["weights"], b["weights"], atol=1e-9)


def test_sc_by_scenario_generalised_equals_old_with_unit_factors():
    i = assets.build_inputs(); i2 = dict(i, hqla_factor=np.ones(len(i["assets"])))
    x = optimize.solve(i, 5.0, None)["weights"]
    for m in (1.0, 1.5):
        np.testing.assert_allclose(optimize.sc_by_scenario(i, x, m), optimize.sc_by_scenario(i2, x, m), atol=1e-12)


def test_coverage_row_holds_with_mbs():
    i = assets.build_inputs(include_mbs=True, allow_mbs_buy=True)
    r = optimize.solve(i, 10.0, 1.0)
    assert r["status"] != "infeasible"
    assert optimize.sc_by_scenario(i, r["weights"], 1.0).min() >= 1.0 - 1e-9


def test_report_metrics_mbs_loss_and_book_income():
    i = assets.build_inputs(include_mbs=True)
    x = i["reported_mix_usd_bn"].copy(); k = i["assets"].index("mbs_nonhqla")
    x[k] = 0.0; x[0] += i["reported_mix_usd_bn"][k]
    m = optimize.report_metrics(i, x)
    rate = (39.066 + 8.703 - 38.010 - 7.742) / (38.010 + 7.742)
    assert m["realized_loss_mbs_ub_usd_bn"] == pytest.approx(i["reported_mix_usd_bn"][k] * rate)
    assert m["realized_loss_ub_usd_bn"] == pytest.approx(m["realized_loss_mbs_ub_usd_bn"])
    assert m["book_income_usd_bn"] > 0
    old = optimize.report_metrics(assets.build_inputs(), assets.build_inputs()["reported_mix_usd_bn"])
    assert "realized_loss_mbs_ub_usd_bn" not in old
