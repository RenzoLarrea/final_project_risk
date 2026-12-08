"""Task 2 tests: AFS agency MBS sleeves in assets.build_inputs (model_spec 13, A-16..A-19)."""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import assets  # noqa: E402
import mbs_data  # noqa: E402


def test_default_unchanged():
    a, b = assets.build_inputs(), assets.build_inputs(include_mbs=False)
    assert a["assets"] == b["assets"] and "hqla_factor" not in a
    np.testing.assert_array_equal(a["dpv_per_usd"], b["dpv_per_usd"])


def test_pool_adds_afs_agency_mbs():
    i = assets.build_inputs(include_mbs=True)
    assert i["pool_usd_bn"] == pytest.approx(63.244 + 38.010 + 7.742)
    assert sum(i["reported_mix_usd_bn"][-3:]) == pytest.approx(38.010 + 7.742)
    assert i["assets"][-3:] == ("mbs_l1", "mbs_l2a", "mbs_nonhqla")
    assert i["asset_kinds"][-3:] == ("mbs",) * 3
    assert sum(i["reported_mix_usd_bn"]) == pytest.approx(i["pool_usd_bn"])


def test_fixed_hqla_nonnegative_and_reproduces_reported():
    i = assets.build_inputs(include_mbs=True); x0 = i["reported_mix_usd_bn"]
    lv = np.array(i["hqla_level"])
    assert i["fixed_level1_usd_bn"] >= 0 and i["fixed_level2a_unw_usd_bn"] >= 0
    assert i["fixed_level1_usd_bn"] + x0[lv == "L1"].sum() == pytest.approx(i["level1_usd_bn"])
    assert i["fixed_level2a_unw_usd_bn"] + x0[lv == "L2A"].sum() == pytest.approx(i["level2a_unweighted_usd_bn"])


def test_pro_rata_split_by_fair_value():
    i = assets.build_inputs(include_mbs=True)
    afs = 38.010 + 7.742
    share = afs / (38.010 + 7.742 + 64.479 + 1.667)
    x0 = i["reported_mix_usd_bn"]
    assert x0[-2] == pytest.approx(11.913 * share)
    assert x0[-3] == pytest.approx((108.529 - 63.244 - 4.732) * share)


def test_hqla_factors_levels():
    i = assets.build_inputs(include_mbs=True, allow_mbs_buy=True)
    assert i["assets"][-1] == "mbs_new"
    np.testing.assert_array_equal(i["hqla_factor"][-4:], [1.0, 0.85, 0.0, 0.85])
    assert i["hqla_level"][-4:] == ("L1", "L2A", "none", "L2A")
    assert set(i["hqla_factor"][:-4]) == {1.0}


def test_inconsistent_split_raises():
    with pytest.raises(ValueError, match="mbs_l2a_usd_bn"):
        assets.build_inputs(include_mbs=True, mbs_l2a=12.5)   # > reported level2a_unw 11.913


def test_split_exceeding_afs_pool_raises():
    with pytest.raises(ValueError, match="mbs_l2a_usd_bn"):
        assets.build_inputs(include_mbs=True, mbs_l2a=-1.0)


def test_mbs_negative_convexity_asymmetry():
    i = assets.build_inputs(include_mbs=True); k = i["assets"].index("mbs_l1")
    up = i["dpv_per_usd"][i["scenarios"].index("parallel_up"), k]
    dn = i["dpv_per_usd"][i["scenarios"].index("parallel_down"), k]
    assert abs(up) > abs(dn)


def test_conv_scale_zero_is_symmetric_duration():
    i = assets.build_inputs(include_mbs=True, mbs_conv_scale=0.0); k = i["assets"].index("mbs_l1")
    assert i["convexities"][k] == 0.0
    up = i["dpv_per_usd"][i["scenarios"].index("parallel_up"), k]
    dn = i["dpv_per_usd"][i["scenarios"].index("parallel_down"), k]
    assert abs(up) == pytest.approx(abs(dn))


def test_duration_and_convexity_from_fuster_weights():
    i = assets.build_inputs(include_mbs=True); k = i["assets"].index("mbs_l1")
    w_r, w_c = 38.010 / 45.752, 7.742 / 45.752
    assert i["durations"][k] == pytest.approx(w_r * 4.68 + w_c * 6.03)
    assert i["convexities"][k] == pytest.approx(100 * (w_r * -1.03 + w_c * -0.20))
    j = assets.build_inputs(include_mbs=True, mbs_dur_shift=1.0)
    assert j["durations"][k] == pytest.approx(i["durations"][k] + 1.0)


def test_mbs_yield_from_fred():
    i = assets.build_inputs(include_mbs=True); k = i["assets"].index("mbs_l1")
    assert i["income_rate"][k] == pytest.approx(mbs_data.mortgage_rate("2025-12-31") - 0.0065)
    j = assets.build_inputs(include_mbs=True, mbs_wedge=0.0040)
    assert j["income_rate"][k] == pytest.approx(mbs_data.mortgage_rate("2025-12-31") - 0.0040)


def test_sell_only_bounds():
    i = assets.build_inputs(include_mbs=True)
    for n in ("mbs_l1", "mbs_l2a", "mbs_nonhqla"):
        k = i["assets"].index(n); assert i["bounds_usd_bn"][k] == (0.0, i["reported_mix_usd_bn"][k])


def test_buy_asset_bounds_and_params():
    i = assets.build_inputs(include_mbs=True, allow_mbs_buy=True); k = i["assets"].index("mbs_new")
    assert i["bounds_usd_bn"][k] == (0.0, i["pool_usd_bn"]) and i["reported_mix_usd_bn"][k] == 0.0
    assert i["durations"][k] == pytest.approx(4.68)
    assert i["convexities"][k] == pytest.approx(100 * 2 * -1.03)


def test_zero_l2a_sleeve_bounds_zero():
    i = assets.build_inputs(include_mbs=True, mbs_l2a=0.0); k = i["assets"].index("mbs_l2a")
    assert i["bounds_usd_bn"][k] == (0.0, 0.0)
    assert i["fixed_level2a_unw_usd_bn"] == pytest.approx(11.913)


def test_l2a_max_moves_all_reported_l2a_into_afs():
    i = assets.build_inputs(include_mbs=True, mbs_l2a="max"); k = i["assets"].index("mbs_l2a")
    assert i["reported_mix_usd_bn"][k] == pytest.approx(11.913)
    assert i["fixed_level2a_unw_usd_bn"] == pytest.approx(0.0, abs=1e-12)


def test_per_asset_book_yield_and_loss_rate():
    i = assets.build_inputs(include_mbs=True); n = len(i["assets"])
    assert len(i["book_yield_by_asset"]) == n and len(i["book_loss_rate_by_asset"]) == n
    assert i["book_yield_by_asset"][-1] == 0.0391 and i["book_yield_by_asset"][2] == 0.0261
    assert i["book_loss_rate_by_asset"][-1] == pytest.approx((39.066 + 8.703 - 38.010 - 7.742) / (38.010 + 7.742))


def test_provenance_strings_carry_a_ids_unverified():
    p = assets.build_inputs(include_mbs=True, allow_mbs_buy=True)["provenance"]
    for key, aid in (("mbs_split", "A-16"), ("mbs_dur_conv", "A-17"), ("mbs_yield", "A-18"), ("mbs_new", "A-19")):
        assert aid in p[key] and p[key].endswith("| Unverified")


def test_unsupported_combinations_raise():
    with pytest.raises(ValueError):
        assets.build_inputs(include_mbs=True, pool="upper")
    with pytest.raises(ValueError):
        assets.build_inputs(include_mbs=True, agencies_l2a=True)
    with pytest.raises(ValueError):
        assets.build_inputs(allow_mbs_buy=True)


def test_dy_read_at_wam():
    i = assets.build_inputs(include_mbs=True); k = i["assets"].index("mbs_l1")
    j = assets.build_inputs(include_mbs=True); assert i["maturity_years"][k] == pytest.approx(5.8)
    assert j["dy"].shape == (6, len(j["assets"]))
