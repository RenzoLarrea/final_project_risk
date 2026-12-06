import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import assets  # noqa: E402
import validate  # noqa: E402

TENORS = [1 / 12, 0.25, 0.5, 1, 2, 3, 5, 7, 10, 20, 30]


def flat(level, bump=0.0):
    """curve_fn stub: flat curve at `level`; dates on or after 2026-06-30 (window end) shifted by `bump`."""
    def fn(date):
        lv = level + (bump if pd.Timestamp(date) >= pd.Timestamp("2026-06-30") else 0.0)
        return pd.Series(lv, index=TENORS)
    return fn


def const_iorb(date):
    return 0.0365


@pytest.fixture(scope="module")
def inputs():
    return assets.build_inputs()


def w_of(inputs, **kw):
    w = np.zeros(len(inputs["assets"]))
    for k, v in kw.items():
        w[list(inputs["assets"]).index(k)] = v
    return w


def mixed(inputs):
    return w_of(inputs, reserves=20.0, tbills=10.0, treasuries_2y=10.0, treasuries_5y=10.0, treasuries_10y=13.244)


def test_replay_zero_curve_move_gives_zero_mtm(inputs):
    r = validate.replay(mixed(inputs), "2026-02-27", "2026-06-30", inputs, curve_fn=flat(0.04), iorb_fn=const_iorb)
    # not exactly 0: street-convention clean price (linear accrual) vs semiannual compounding, about 0.003% of the pool
    assert r["mtm_change"] == pytest.approx(0.0, abs=3e-3)
    assert r["predicted_delta_pv"] == pytest.approx(0.0, abs=1e-12)


def test_replay_uses_frozen_weights(inputs):
    w = mixed(inputs); w0 = w.copy()
    a = validate.replay(w, "2026-02-27", "2026-06-30", inputs, curve_fn=flat(0.04, 0.0), iorb_fn=const_iorb)
    b = validate.replay(w, "2026-02-27", "2026-06-30", inputs, curve_fn=flat(0.04, 0.01), iorb_fn=const_iorb)
    assert np.array_equal(w, w0)
    # contractual coupons and quantities come from the December snapshot, not the end-date curve
    assert a["income_bonds"] == pytest.approx(b["income_bonds"])
    assert b["mtm_change"] < a["mtm_change"]


def test_replay_parallel_rise_loss_close_to_duration_prediction(inputs):
    w = w_of(inputs, treasuries_10y=63.244)
    r = validate.replay(w, "2026-02-27", "2026-06-30", inputs, curve_fn=flat(0.04, 0.01), iorb_fn=const_iorb)
    assert r["mtm_change"] < 0
    assert r["mtm_rate_effect"] == pytest.approx(r["predicted_delta_pv"], rel=0.10)
    assert r["mtm_change"] == pytest.approx(r["mtm_rate_effect"] + r["mtm_aging_effect"])


def test_replay_reserves_earn_iorb_and_have_no_mtm(inputs):
    r = validate.replay(w_of(inputs, reserves=63.244), "2026-02-27", "2026-06-30", inputs,
                        curve_fn=flat(0.04, 0.02), iorb_fn=const_iorb)
    days = (pd.Timestamp("2026-06-30") - pd.Timestamp("2026-02-27")).days
    assert r["mtm_change"] == 0.0
    assert r["accrued_income"] == pytest.approx(63.244 * 0.0365 * days / 365)


def test_benchmarks_have_four_rows(inputs):
    b = validate.benchmarks(inputs)
    assert list(b["benchmark"]) == ["reported_mix", "all_reserves", "all_bills", "equal_weight"]
    wcols = [f"w_{a}" for a in inputs["assets"]]
    assert np.allclose(b[wcols].sum(axis=1), inputs["pool_usd_bn"])
    eq = b.set_index("benchmark").loc["equal_weight", wcols].to_numpy(float)
    assert eq[0] == pytest.approx(inputs["pool_usd_bn"] / 3) and eq[1] == pytest.approx(inputs["pool_usd_bn"] / 3)


def test_frozen_files_match_recorded_hashes():
    validate.check_freeze()   # raises if frontier files changed after the freeze


def test_check_freeze_detects_change(tmp_path):
    f = tmp_path / "x.csv"; f.write_text("a\n1\n")
    with pytest.raises(RuntimeError, match="freeze"):
        validate.check_freeze({f: "0" * 64})


def test_clean_price_par_on_coupon_dates_and_near_par_between():
    assert validate.clean_price(0.04, 5.0, 0.04) == pytest.approx(100.0, abs=1e-9)
    assert validate.clean_price(0.04, 4.63, 0.04) == pytest.approx(100.0, abs=0.01)
    assert validate.clean_price(0.04, 4.63, 0.05) < validate.clean_price(0.04, 4.63, 0.04)


def test_run_all_writes_results_and_comparison(tmp_path):
    validate.run_all(tmp_path)
    r = pd.read_csv(tmp_path / "replay_results.csv")
    assert set(r["window"]) == {"drift_dec31_feb27", "oil_feb27_jun30", "full_dec31_jun30"}
    assert {"frozen_loss_cap", "frozen_theta", "benchmark"} <= set(r["set"])
    assert (r["total_return_usd_bn"] - (r["accrued_income_usd_bn"] + r["mtm_change_usd_bn"])).abs().max() < 1e-12
    c = pd.read_csv(tmp_path / "usb_comparison.csv")
    assert {"lcr", "nii"} <= set(c["topic"])
    assert (tmp_path / "fig_replay.png").exists()
