"""Task 5 tests: MBS branch of validate.replay (plan D10, model_spec 13)."""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import assets  # noqa: E402
import curves  # noqa: E402
import mbs_data  # noqa: E402
import validate  # noqa: E402

S, E = "2026-02-27", "2026-06-30"


@pytest.fixture(scope="module")
def inp():
    return assets.build_inputs(include_mbs=True)


def w10(inp, name="mbs_l1"):
    w = np.zeros(len(inp["assets"])); w[inp["assets"].index(name)] = 10.0
    return w, inp["assets"].index(name)


def test_mbs_mtm_equals_mbb_return(inp):
    w, _ = w10(inp)
    r = validate.replay(w, S, E, inp)
    assert r["mtm_mbs"] == pytest.approx(10.0 * (mbs_data.mbb_close(E) / mbs_data.mbb_close(S) - 1))
    assert r["mtm_change"] == pytest.approx(r["mtm_mbs"]) and r["mtm_rate_effect"] == pytest.approx(r["mtm_mbs"])
    assert r["mtm_aging_effect"] == 0.0


def test_mbs_uses_unadjusted_close_not_adj(inp):
    # the unadjusted ratio differs from an adjusted one: mtm must match the loader (Close), checked via loader test too
    w, _ = w10(inp)
    r = validate.replay(w, "2025-12-31", "2026-06-30", inp)
    assert r["mtm_mbs"] == pytest.approx(10.0 * (mbs_data.mbb_close("2026-06-30") / mbs_data.mbb_close("2025-12-31") - 1))


def test_mbs_income_accrual(inp):
    w, k = w10(inp, "mbs_nonhqla")
    r = validate.replay(w, S, E, inp)
    tau = (np.datetime64(E) - np.datetime64(S)).astype(int) / 365.0
    assert r["income_mbs"] == pytest.approx(10.0 * inp["income_rate"][k] * tau)
    assert r["accrued_income"] == pytest.approx(r["income_mbs"])


def test_mbs_prediction_from_realized_58y_treasury_change(inp):
    w, k = w10(inp)
    r = validate.replay(w, S, E, inp)
    c_s, c_e = curves.load_curve(S), curves.load_curve(E)
    dy = float(assets._y_at(c_e, assets.MBS_WAM) - assets._y_at(c_s, assets.MBS_WAM))
    exp = 10.0 * (-inp["durations"][k] * dy + 0.5 * inp["convexities"][k] * dy ** 2)
    assert r["predicted_dy_tenor_mbs"] == assets.MBS_WAM
    assert r["predicted_delta_pv_mbs"] == pytest.approx(exp) and r["predicted_delta_pv"] == pytest.approx(exp)


def test_treasury_only_replay_has_zero_mbs_terms():
    i = assets.build_inputs()
    w = np.zeros(len(i["assets"])); w[0] = 5.0
    r = validate.replay(w, S, E, i)
    assert r["income_mbs"] == 0.0 and r["mtm_mbs"] == 0.0 and r["predicted_delta_pv_mbs"] == 0.0
