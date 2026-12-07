"""March 2023 replay on USB N.A.'s actual 4Q22 balance sheet (base) and USB N.A. + MUFG Union Bank N.A. (variant).

All facts are USD thousands as printed in the Call Reports (memories/bank_profile.md 'Pre-shock 2022-23 ...',
status Unverified); tests recompute the pool arithmetic from those cells, not from the code constants.
"""
import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import assets  # noqa: E402
import validate  # noqa: E402

K = 1e-6   # USD thousands -> USD bn


@pytest.fixture(scope="module")
def base():
    return assets.build_inputs_2022("base")


@pytest.fixture(scope="module")
def union():
    return assets.build_inputs_2022("with_union")


def test_base_pool_is_fed_balances_plus_afs_treasury_fair_value(base):
    # USBNA 4Q22: RC-A item 4 = 32,152,255 (p.20); RC-B item 1 AFS fair value = 12,017,322 (p.20)
    assert base["pool_usd_bn"] == pytest.approx((32_152_255 + 12_017_322) * K, abs=1e-12)
    assert base["pool_usd_bn"] == pytest.approx(44.169577)
    x0 = base["reported_mix_usd_bn"]
    assert x0[0] == pytest.approx(32.152255)
    assert x0.sum() == pytest.approx(base["pool_usd_bn"])


def test_variant_adds_union_bank_reserves_and_treasuries_to_pool(base, union):
    # MUB 4Q22: RC-A item 4 = 6,529,537; RC-B item 1 AFS fair value = 1,092,885
    assert union["pool_usd_bn"] - base["pool_usd_bn"] == pytest.approx((6_529_537 + 1_092_885) * K, abs=1e-12)
    assert union["pool_usd_bn"] == pytest.approx(51.791999)
    assert union["reported_mix_usd_bn"][0] == pytest.approx((32_152_255 + 6_529_537) * K)
    assert union["reported_mix_usd_bn"].sum() == pytest.approx(union["pool_usd_bn"])


def test_tier1_is_rc_r_item_26_and_sum_for_variant(base, union):
    assert base["tier1_usd_bn"] == pytest.approx(47.126871)
    assert union["tier1_usd_bn"] == pytest.approx((47_126_871 + 10_888_123) * K)


def test_bills_split_uses_m2d_upper_bound(base, union):
    names = list(base["assets"])
    # RC-B M.2.d remaining maturity <= 1 yr: USBNA 35,580; MUB 249,998 (bank-level, all debt securities)
    assert base["reported_mix_usd_bn"][names.index("tbills")] == pytest.approx(35_580 * K)
    assert union["reported_mix_usd_bn"][names.index("tbills")] == pytest.approx((35_580 + 249_998) * K)
    # remaining Treasuries sit in the 5y bucket (A-01 placement kept; Call Report has no Treasury-only maturity)
    j = names.index("treasuries_5y")
    assert base["reported_mix_usd_bn"][j] == pytest.approx((12_017_322 - 35_580) * K)
    assert (np.delete(base["reported_mix_usd_bn"], [0, 1, j]) == 0).all()


def test_bills_never_exceed_the_treasury_pool():
    inp = assets.build_inputs_2022("base")
    assert inp["reported_mix_usd_bn"][1] <= 12.017322


def test_lcr_inputs_are_the_4q22_consolidated_row(base, union):
    for inp in (base, union):
        assert inp["hqla_weighted_usd_bn"] == pytest.approx(126.134)      # row 29 weighted
        assert inp["level1_usd_bn"] == pytest.approx(78.238)              # row 2
        assert inp["level2a_unweighted_usd_bn"] == pytest.approx(66.565)  # row 3 unweighted
        assert inp["outflows_weighted_usd_bn"] == pytest.approx(130.983)  # row 19
        assert inp["outflow_adjustment"] == pytest.approx(0.85)
        assert inp["tnco_usd_bn"] == pytest.approx(121.588)               # row 32
    # fixed Level 1 = LCR Level 1 minus the pool (pool is Level 1); differs by the pool difference
    assert base["fixed_level1_dpv_usd_bn"].shape == (6,)
    assert (union["fixed_level1_dpv_usd_bn"] != base["fixed_level1_dpv_usd_bn"]).any()


def test_snapshot_curve_iorb_and_labels(base, union):
    assert base["snapshot_date"] == union["snapshot_date"] == "2022-12-30"
    assert base["iorb0"] == pytest.approx(0.044)
    assert base["label"] == "USB N.A. 4Q22"
    assert union["label"] == "USB N.A. + Union Bank 4Q22"
    # curve-dependent parts are identical across variants
    assert np.array_equal(base["income_rate"], union["income_rate"])
    assert np.array_equal(base["dpv_per_usd"], union["dpv_per_usd"])


def test_book_loss_rate_from_afs_treasury_cost_and_fair_value(base, union):
    assert base["book_loss_rate"] == pytest.approx((13_379_194 - 12_017_322) / 12_017_322)
    assert union["book_loss_rate"] == pytest.approx((13_379_194 + 1_098_440 - 12_017_322 - 1_092_885) / (12_017_322 + 1_092_885))


def test_unknown_variant_raises():
    with pytest.raises(ValueError):
        assets.build_inputs_2022("bogus")


def test_2025_build_inputs_unchanged():
    inp = assets.build_inputs()
    assert inp["pool_usd_bn"] == pytest.approx(63.244)
    assert inp["tier1_usd_bn"] == pytest.approx(58.917)
    assert inp["hqla_weighted_usd_bn"] == pytest.approx(118.656)
    assert "label" not in inp
    # a facts-free call at the 2022 snapshot is still the curve-only construction
    assert assets.build_inputs(snapshot_date="2022-12-30")["pool_usd_bn"] == pytest.approx(63.244)


def test_2025_outputs_hash_unchanged():
    for p, h in validate.FROZEN.items():
        assert hashlib.sha256(p.read_bytes()).hexdigest() == h


# ---- frontiers and the freeze ----

def test_actual_frontier_files_exist_and_are_frozen():
    assert set(validate.FROZEN_2023_ACTUAL) == {validate.OUT / "frontier_2023_actual_base.csv",
                                                validate.OUT / "frontier_2023_actual_with_union.csv"}
    validate.check_freeze(validate.FROZEN_2023_ACTUAL)


@pytest.mark.parametrize("variant", ["base", "with_union"])
def test_build_frontier_actual_is_deterministic_and_matches_freeze(tmp_path, variant):
    p = validate.build_frontier_2023_actual(variant, tmp_path)
    assert p.name == f"frontier_2023_actual_{variant}.csv"
    assert hashlib.sha256(p.read_bytes()).hexdigest() == validate.FROZEN_2023_ACTUAL[validate.OUT / p.name]
    df = pd.read_csv(p)
    assert list(df["cap_pct_tier1"]) == [0.5 * i for i in range(31)]
    assert (df["status"].isin(["optimal", "not_binding"])).all()


@pytest.mark.parametrize("variant", ["base", "with_union"])
def test_frontier_actual_budget_and_zero_cap(variant):
    df = pd.read_csv(validate.OUT / f"frontier_2023_actual_{variant}.csv")
    inp = assets.build_inputs_2022(variant)
    w = df[[f"w_{a}" for a in inp["assets"]]].to_numpy()
    assert np.allclose(w.sum(axis=1), inp["pool_usd_bn"])
    # 0% cap = minimum-risk allocation; all losses finite (pricing finite under down-shocks)
    assert np.isfinite(df["worst_loss_usd_bn"]).all()
    assert df.loc[0, "worst_loss_usd_bn"] <= 1e-6 + df["worst_loss_usd_bn"].min()


def test_run_2023_actual_refuses_if_frozen_file_changed(tmp_path, monkeypatch):
    f = tmp_path / "frontier_2023_actual_base.csv"; f.write_text("x\n")
    monkeypatch.setattr(validate, "FROZEN_2023_ACTUAL", {f: "0" * 64})
    with pytest.raises(RuntimeError, match="freeze"):
        validate.run_2023_actual("base", tmp_path)


@pytest.mark.parametrize("variant,label", [("base", "USB N.A. 4Q22"), ("with_union", "USB N.A. + Union Bank 4Q22")])
def test_run_2023_actual_windows_labels_identities(tmp_path, variant, label):
    r = validate.run_2023_actual(variant, tmp_path)
    assert set(r["window"]) == {"drift_dec30_feb28", "stress_feb28_mar31", "full_dec30_mar31"}
    assert r["label"].str.contains(label, regex=False).all()
    assert {"frozen_loss_cap_actual_" + variant, "benchmark"} == set(r["set"])
    assert (r["total_return_usd_bn"] - (r["accrued_income_usd_bn"] + r["mtm_change_usd_bn"])).abs().max() < 1e-12
    assert np.isfinite(r["total_return_usd_bn"]).all()
    old = pd.read_csv(validate.OUT / "replay_2023_results.csv")
    assert list(r.columns) == list(old.columns)
    assert (tmp_path / f"replay_2023_actual_{variant}_results.csv").exists()
    assert (tmp_path / f"fig_replay_2023_actual_{variant}.png").exists()
    inp = assets.build_inputs_2022(variant)
    s = r[(r["label"].str.startswith("all_reserves")) & (r["window"] == "stress_feb28_mar31")].iloc[0]
    assert s["mtm_change_usd_bn"] == 0.0
    assert s["accrued_income_usd_bn"] == pytest.approx(inp["pool_usd_bn"] * 0.0465 * 31 / 365, rel=0.03)
    # reported mix benchmark is the 4Q22 x0, not a 2025 mix
    m = r[(r["label"].str.startswith("reported_mix")) & (r["window"] == "stress_feb28_mar31")].iloc[0]
    assert m["w_reserves"] == pytest.approx(inp["reported_mix_usd_bn"][0])
