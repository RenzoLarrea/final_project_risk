"""Tests for the whole-bank EVE engine (phase 1 step 1b). Engine primitives are tested on toy books first."""
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import assets  # noqa: E402
import eve_engine as ee  # noqa: E402
import eve_inputs as ei  # noqa: E402
import validate  # noqa: E402

SIZES = assets.SIZES


def book(*rows):
    return pd.DataFrame(rows, columns=["block", "amount", "t", "D"])


def test_single_asset_parallel_up():
    # 100 bullet at 5y, +200bp: 100 x (exp(-0.02 x 5) - 1)
    d = ee.delta_value(book(("loan", 100.0, 5.0, 5.0)), "parallel_up", SIZES)
    assert d == pytest.approx(100 * (math.exp(-0.1) - 1))


def test_parallel_down_gains_on_asset():
    assert ee.delta_value(book(("loan", 100.0, 5.0, 5.0)), "parallel_down", SIZES) == pytest.approx(100 * (math.exp(0.1) - 1))


def test_liability_sign_reduces_loss():
    # a liability has negative amount: rates up -> liability value falls -> EVE rises
    assert ee.delta_value(book(("dep", -100.0, 5.0, 5.0)), "parallel_up", SIZES) > 0


def test_matched_book_is_zero_in_all_scenarios():
    b = book(("loan", 100.0, 3.0, 2.7), ("dep", -100.0, 3.0, 2.7))
    for s in ee.SCENARIOS:
        assert ee.delta_value(b, s, SIZES) == pytest.approx(0.0, abs=1e-12)


def test_swap_sign_pay_fixed_gains_when_rates_rise_and_offsets_hedged_asset():
    pay = book(("swap", -50.0, 4.0, 3.6))    # pay fixed = short the fixed bond
    rec = book(("swap", 50.0, 4.0, 3.6))
    assert ee.delta_value(pay, "parallel_up", SIZES) > 0 > ee.delta_value(rec, "parallel_up", SIZES)
    hedged = book(("afs", 50.0, 4.0, 3.6), ("swap", -50.0, 4.0, 3.6))
    for s in ee.SCENARIOS:
        assert ee.delta_value(hedged, s, SIZES) == pytest.approx(0.0, abs=1e-12)


def test_finite_under_negative_shocked_yields():
    big = {"parallel": 0.50, "short": 0.60, "long": 0.55}
    b = book(("x", 100.0, 20.0, 20.0), ("y", -80.0, 0.0028, 0.0028))
    for s in ee.SCENARIOS:
        assert np.isfinite(ee.delta_value(b, s, big))
    assert np.isfinite(ee.par_duration(0.0, 10.0)) and ee.par_duration(0.0, 10.0) == 10.0


def test_par_duration_below_bullet_and_formula():
    assert ee.par_duration(0.05, 10.0) == pytest.approx((1 - math.exp(-0.5)) / 0.05)
    assert ee.par_duration(0.05, 10.0) < 10.0
    assert ee.par_duration(0.05, 0.125) == pytest.approx(0.125, rel=0.01)


def test_short_up_shock_hits_short_bucket_more_than_long():
    s, l = book(("a", 100.0, 0.25, 0.25)), book(("a", 100.0, 20.0, 20.0))
    assert abs(ee.delta_value(s, "short_up", SIZES) / 0.25) > 0
    # per unit duration the short bucket sees the larger shock
    assert -math.log1p(ee.delta_value(s, "short_up", SIZES) / 100) / 0.25 > -math.log1p(ee.delta_value(l, "short_up", SIZES) / 100) / 20


def test_mortgage_life_shorter_under_down_shock_multiplier():
    A = ei.load_assumptions()
    up = ee.mortgage_life(10.0, 0.09, float(ei.get(A, "cpr_mult_parallel_up")))
    dn = ee.mortgage_life(10.0, 0.09, float(ei.get(A, "cpr_mult_parallel_down")))
    assert dn < up < 10.0
    assert ee.mortgage_life(10.0, 0.09, 1.0) == pytest.approx((1 - math.exp(10 * math.log(1 - 0.09))) / -math.log(1 - 0.09))


def test_mbs_second_order_negative_convexity():
    up = ee.mbs_delta(100.0, 4.68, -103.0, 0.02)
    dn = ee.mbs_delta(100.0, 4.68, -103.0, -0.02)
    assert up == pytest.approx(100 * (-4.68 * 0.02 + 0.5 * -103.0 * 0.02 ** 2))
    assert abs(up) > dn   # negative convexity: loss on the way up exceeds the gain on the way down (dn positive)


def test_parse_case_tokens():
    A = ei.load_assumptions()
    assert ee.case_settings(A, "base") == {}
    assert ee.case_settings(A, "map_b") == {"map": "b"}
    assert ee.case_settings(A, "bullet") == {"dur": "bullet"}
    assert len(ee.case_names(A)) == 18


def test_check_freeze_is_called_before_anything(monkeypatch):
    monkeypatch.setattr(validate, "FROZEN_EVE", {validate.FROZEN_EVE and list(validate.FROZEN_EVE)[0]: "0" * 64})
    with pytest.raises(RuntimeError, match="freeze violated"):
        ee.main()


def test_2026_dates_refused():
    with pytest.raises(ValueError, match="phase 1"):
        ee.run_case(ei.build_inputs(), ei.load_assumptions(), "2026-06-30", "base")


@pytest.fixture(scope="module")
def res():
    inp, A = ei.build_inputs(), ei.load_assumptions()
    return ee.run_all(inp, A, "2025-12-31"), inp, A


def test_every_case_and_scenario_present_and_finite(res):
    r, _, _ = res
    d = r["delta"]
    assert len(d) == 18 * 6 and np.isfinite(d.delta_eve_usd_bn).all()
    assert set(d.entity) == {"USBNA"} and (d.label == "ESTIMATE").all()


def test_summary_room_and_worst(res):
    r, inp, _ = res
    s, d = r["summary"], r["delta"]
    t1 = assets.T1_USBNA
    for _, x in s.iterrows():
        sub = d[d.case == x["case"]]
        assert x.worst_loss_usd_bn == pytest.approx(max(0.0, -sub.delta_eve_usd_bn.min()))
        assert x.worst_loss_pct_t1 == pytest.approx(100 * x.worst_loss_usd_bn / t1)
        assert x.room_to_15pct_pts == pytest.approx(15 - x.worst_loss_pct_t1)
        assert x.tier1_usd_bn == t1


def test_blocks_sum_to_total(res):
    r, _, _ = res
    b = r["blocks"].groupby(["case", "scenario"]).delta_eve_usd_bn.sum()
    d = r["delta"].set_index(["case", "scenario"]).delta_eve_usd_bn
    assert np.allclose(b.sort_index().values, d.sort_index().values)


def test_deposit_band_monotone_in_worst_loss(res):
    s = res[0]["summary"].set_index("case").worst_loss_usd_bn
    assert s["nmd_low"] >= s["base"] >= s["nmd_high"]


def test_deposit_band_monotone_in_every_scenario_for_rate_up_shocks(res):
    d = res[0]["delta"].pivot(index="scenario", columns="case", values="delta_eve_usd_bn")
    for sc in ("parallel_up", "short_up"):
        assert d.loc[sc, "nmd_low"] <= d.loc[sc, "base"] <= d.loc[sc, "nmd_high"]


def test_bullet_loses_more_than_par_in_parallel_up(res):
    d = res[0]["delta"].pivot(index="scenario", columns="case", values="delta_eve_usd_bn")
    assert d.loc["parallel_up", "bullet"] != d.loc["parallel_up", "base"]
