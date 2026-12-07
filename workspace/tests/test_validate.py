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


# ---------------------------------------------------------------------------------------------------------
# Independent hand-calculation tests (non-flat curves that differ between 31 Dec, 27 Feb, 1 Apr and 30 Jun).
# Expected values use only the helpers below (explicit loops / day counts), never validate.* functions.
# Window 2026-02-27 -> 2026-06-30 = 123 days; snapshot 2025-12-31; act/365.
# ---------------------------------------------------------------------------------------------------------
LIN = {"dec": (0.0350, 0.0010), "feb": (0.0360, 0.0012), "apr": (0.0380, 0.0006), "jun": (0.0400, 0.0008)}


def lin_y(name, t):
    """Par yield of the linear stub curve `name` at maturity t (clamped below 1/12y like np.interp on the grid)."""
    a, b = LIN[name]
    return a + b * max(t, 1 / 12)


def stub_fn(dec="dec", feb="feb", apr="apr", jun="jun"):
    """curve_fn: 31 Dec..26 Feb -> dec; 27 Feb..31 Mar -> feb; 1 Apr..29 Jun -> apr; >= 30 Jun -> jun."""
    def fn(date):
        d = pd.Timestamp(date)
        name = (dec if d < pd.Timestamp("2026-02-27") else feb if d < pd.Timestamp("2026-04-01")
                else apr if d < pd.Timestamp("2026-06-30") else jun)
        a, b = LIN[name]
        return pd.Series([a + b * max(t, 1 / 12) for t in TENORS], index=TENORS)
    return fn


def hand_clean(cpn, rem, y):
    """Clean price per 100: explicit cash-flow loop, coupon dates counted back from maturity every 0.5y,
    semiannual discounting at y, accrued = half-coupon x (1 - time_to_next_coupon / 0.5)."""
    dirty, k = 0.0, 0
    while rem - 0.5 * k > 1e-12:
        t = rem - 0.5 * k
        cf = 100 * cpn / 2 + (100.0 if k == 0 else 0.0)
        dirty += cf / (1 + y / 2) ** (2 * t)
        last = t
        k += 1
    return dirty - 100 * cpn / 2 * (1 - last / 0.5)


def hand_inputs(**over):
    d = dict(snapshot_date="2025-12-31", asset_kinds=("reserves", "tbill", "treasury"),
             maturity_years=[0.0, 0.25, 5.0], durations=[0.0, 0.25, 4.5], convexities=[0.0, 0.1, 25.0],
             income_rate=[0.0, 0.0, 0.0])
    d.update(over)
    return d


def bond_hand(x, cpn_curve, val_s, val_aged, val_e):
    """5y bond bought 31 Dec at par: returns (aging, rate) in USD bn by the explicit definitions."""
    rem_s, rem_e = 5 - 58 / 365, 5 - 181 / 365      # 31 Dec -> 27 Feb = 58 d; 31 Dec -> 30 Jun = 181 d
    cpn = lin_y(cpn_curve, 5.0)
    v_s = x * hand_clean(cpn, rem_s, lin_y(val_s, rem_s)) / 100
    v_a = x * hand_clean(cpn, rem_e, lin_y(val_aged, rem_e)) / 100
    v_e = x * hand_clean(cpn, rem_e, lin_y(val_e, rem_e)) / 100
    return v_a - v_s, v_e - v_a


def test_hand_calendar_facts():
    # guards the day counts used in the hand calculations below
    assert (pd.Timestamp("2026-06-30") - pd.Timestamp("2026-02-27")).days == 123
    assert (pd.Timestamp("2026-02-27") - pd.Timestamp("2025-12-31")).days == 58
    assert (pd.Timestamp("2026-06-30") - pd.Timestamp("2025-12-31")).days == 181
    assert pd.Timestamp("2025-12-31") + pd.Timedelta(days=91) == pd.Timestamp("2026-04-01")


def test_bond_value_matches_hand_cashflows_with_three_different_curves():
    x = 10.0
    r = validate.replay(np.array([0.0, 0.0, x]), "2026-02-27", "2026-06-30", hand_inputs(), curve_fn=stub_fn(), iorb_fn=const_iorb)
    aging, rate = bond_hand(x, "dec", "feb", "feb", "jun")
    assert r["mtm_aging_effect"] == pytest.approx(aging, rel=1e-9, abs=1e-12)
    assert r["mtm_rate_effect"] == pytest.approx(rate, rel=1e-9, abs=1e-12)
    assert r["mtm_change"] == pytest.approx(aging + rate, rel=1e-9)   # independent total, not the code's own identity
    assert rate < 0                                                  # 5y yield rose 20bp: loss


def test_bond_coupon_comes_from_snapshot_curve_not_start_curve():
    # kills: coupon from the 27 Feb curve. dec 5y par yield 4.00%, feb 4.20%.
    x = 10.0
    r = validate.replay(np.array([0.0, 0.0, x]), "2026-02-27", "2026-06-30", hand_inputs(), curve_fn=stub_fn(), iorb_fn=const_iorb)
    assert r["income_bonds"] == pytest.approx(x * 0.0400 * 123 / 365, rel=1e-12)
    wrong = bond_hand(x, "feb", "feb", "feb", "jun")
    right = bond_hand(x, "dec", "feb", "feb", "jun")
    assert abs(right[0] - wrong[0]) > 1e-4                           # the two coupon choices are distinguishable
    assert r["mtm_aging_effect"] == pytest.approx(right[0], rel=1e-9)


def test_bond_aging_effect_on_static_upward_sloping_curve():
    # kills: aging zeroed. Same sloped curve on all dates, so the rate effect is nil and all MTM is roll-down/pull-to-par.
    x = 10.0
    fn = stub_fn(dec="dec", feb="dec", apr="dec", jun="dec")
    r = validate.replay(np.array([0.0, 0.0, x]), "2026-02-27", "2026-06-30", hand_inputs(), curve_fn=fn, iorb_fn=const_iorb)
    aging, rate = bond_hand(x, "dec", "dec", "dec", "dec")
    assert abs(rate) < 1e-12
    assert aging > 1e-3                                              # roll-down on an upward slope is a material gain
    assert r["mtm_aging_effect"] == pytest.approx(aging, rel=1e-9)
    assert r["mtm_rate_effect"] == pytest.approx(0.0, abs=1e-12)
    assert r["mtm_change"] == pytest.approx(aging, rel=1e-9)


def test_bill_ladder_income_and_mtm_hand_calculation():
    # kills: bill MTM dropped. 91-day bills: bought 31 Dec at dec y(0.25), rolled 1 Apr at apr y(0.25), held to 1 Jul.
    x = 10.0
    r = validate.replay(np.array([0.0, x, 0.0]), "2026-02-27", "2026-06-30", hand_inputs(), curve_fn=stub_fn(), iorb_fn=const_iorb)
    y1 = lin_y("dec", 0.25); y2 = lin_y("apr", 0.25)
    face1 = x * (1 + y1 * 91 / 365)
    face2 = face1 * (1 + y2 * 91 / 365)
    acc_s = x * (1 + y1 * 58 / 365)                                   # 58 days into bill 1
    acc_e = face2 / (1 + y2 * 91 / 365) * (1 + y2 * 90 / 365)         # 90 days into bill 2
    mkt_s = face1 / (1 + lin_y("feb", 33 / 365) * 33 / 365)           # 27 Feb -> 1 Apr = 33 days left
    mkt_e = face2 / (1 + lin_y("jun", 1 / 365) * 1 / 365)             # 30 Jun -> 1 Jul = 1 day left
    income, mtm = acc_e - acc_s, (mkt_e - mkt_s) - (acc_e - acc_s)
    assert abs(mtm) > 1e-4                                            # the stub makes bill MTM material
    assert r["income_bills"] == pytest.approx(income, rel=1e-9)
    assert r["mtm_rate_effect"] == pytest.approx(mtm, rel=1e-9)
    assert r["mtm_aging_effect"] == 0.0
    assert r["mtm_change"] == pytest.approx(mtm, rel=1e-9)
    assert r["accrued_income"] == pytest.approx(income, rel=1e-9)


def test_reserves_income_uses_each_days_iorb_act365_window_start_inclusive_end_exclusive():
    def iorb(date):
        d = pd.Timestamp(date)
        if d < pd.Timestamp("2026-02-27") or d >= pd.Timestamp("2026-06-30"):
            return 0.50                                               # outside the window: must not be used
        return 0.0300 if d < pd.Timestamp("2026-04-01") else 0.0400
    x = 63.244
    r = validate.replay(np.array([x, 0.0, 0.0]), "2026-02-27", "2026-06-30", hand_inputs(), curve_fn=stub_fn(), iorb_fn=iorb)
    # 27 Feb..31 Mar = 33 days at 3.00%, 1 Apr..29 Jun = 90 days at 4.00%; total 123
    assert r["income_reserves"] == pytest.approx(x * (33 * 0.0300 + 90 * 0.0400) / 365, rel=1e-12)
    assert r["mtm_change"] == 0.0


def test_predicted_delta_pv_second_order_with_dy_from_window_start_curve():
    # kills: convexity dropped; dy measured from the snapshot curve. 5y: dy = jun(5) - feb(5) = 4.40% - 4.20% = 20bp
    # (snapshot-based dy would be 40bp); 10y-like convexity makes the 2nd-order term 5e-4 bn.
    w = np.array([0.0, 10.0, 10.0])
    inp = hand_inputs()
    r = validate.replay(w, "2026-02-27", "2026-06-30", inp, curve_fn=stub_fn(), iorb_fn=const_iorb)
    dy5 = (0.0400 + 0.0008 * 5) - (0.0360 + 0.0012 * 5)
    dy_b = lin_y("jun", 0.25) - lin_y("feb", 0.25)
    expected = 10.0 * (-0.25 * dy_b + 0.5 * 0.1 * dy_b ** 2) + 10.0 * (-4.5 * dy5 + 0.5 * 25.0 * dy5 ** 2)
    assert dy5 == pytest.approx(0.002, abs=1e-15)
    assert r["predicted_delta_pv"] == pytest.approx(expected, rel=1e-12)
    first_order_only = 10.0 * (-0.25 * dy_b) + 10.0 * (-4.5 * dy5)
    assert abs(expected - first_order_only) > 4e-4                    # convexity term is distinguishable


def test_portfolio_totals_are_sum_of_sleeves():
    w = np.array([20.0, 10.0, 10.0])
    r = validate.replay(w, "2026-02-27", "2026-06-30", hand_inputs(), curve_fn=stub_fn(), iorb_fn=const_iorb)
    assert r["income_reserves"] == pytest.approx(20.0 * 0.0365 * 123 / 365, rel=1e-12)
    assert r["income_bonds"] == pytest.approx(10.0 * 0.04 * 123 / 365, rel=1e-12)
    assert r["accrued_income"] == pytest.approx(r["income_reserves"] + r["income_bills"] + r["income_bonds"], rel=1e-12)
    bills = validate.replay(np.array([0.0, 10.0, 0.0]), "2026-02-27", "2026-06-30", hand_inputs(), curve_fn=stub_fn(), iorb_fn=const_iorb)
    bond = validate.replay(np.array([0.0, 0.0, 10.0]), "2026-02-27", "2026-06-30", hand_inputs(), curve_fn=stub_fn(), iorb_fn=const_iorb)
    assert r["mtm_change"] == pytest.approx(bills["mtm_change"] + bond["mtm_change"], rel=1e-12)


# ---------------------------------------------------------------------------------------------------------
# March 2023 replay: CURVE-ONLY (2022-12-30 curve and IORB applied to the 4Q25 pool structure, LCR inputs, Tier 1).
# ---------------------------------------------------------------------------------------------------------
import curves  # noqa: E402


def test_build_inputs_2022_snapshot_uses_2022_curve_and_iorb():
    inp = assets.build_inputs(snapshot_date="2022-12-30")
    c = curves.load_curve("2022-12-30")
    assert inp["snapshot_date"] == "2022-12-30"
    assert inp["iorb0"] == pytest.approx(0.044)
    names = list(inp["assets"])
    assert inp["income_rate"][names.index("treasuries_10y")] == pytest.approx(float(c.loc[10.0]))   # 3.88%
    assert inp["income_rate"][names.index("treasuries_10y")] == pytest.approx(0.0388)
    assert inp["pool_usd_bn"] == pytest.approx(63.244)                                              # 4Q25 structure kept


def test_frontier_2023_file_is_frozen_before_replay(tmp_path):
    assert validate.FROZEN_2023, "FROZEN_2023 must hold the SHA-256 recorded in global_plan.md"
    validate.check_freeze(validate.FROZEN_2023)
    df = pd.read_csv(validate.OUT / "frontier_2023.csv")
    assert list(df["cap_pct_tier1"]) == [0.5 * i for i in range(31)]
    assert (df["status"].isin(["optimal", "not_binding"])).all()


def test_build_frontier_2023_is_deterministic_and_matches_freeze(tmp_path):
    p = validate.build_frontier_2023(tmp_path)
    import hashlib
    assert hashlib.sha256(p.read_bytes()).hexdigest() == list(validate.FROZEN_2023.values())[0]


def test_run_2023_refuses_if_frozen_file_changed(tmp_path, monkeypatch):
    f = tmp_path / "frontier_2023.csv"; f.write_text("x\n")
    monkeypatch.setattr(validate, "FROZEN_2023", {f: "0" * 64})
    with pytest.raises(RuntimeError, match="freeze"):
        validate.run_2023(tmp_path)


def test_run_2023_windows_labels_and_identities(tmp_path):
    r = validate.run_2023(tmp_path)
    assert set(r["window"]) == {"drift_dec30_feb28", "stress_feb28_mar31", "full_dec30_mar31"}
    assert {"frozen_loss_cap_curve_only", "benchmark"} == set(r["set"])
    assert r["label"].str.contains("curve-only").all()
    assert (r["total_return_usd_bn"] - (r["accrued_income_usd_bn"] + r["mtm_change_usd_bn"])).abs().max() < 1e-12
    old = pd.read_csv(validate.OUT / "replay_results.csv")
    assert list(r.columns) == list(old.columns)
    assert np.isfinite(r["total_return_usd_bn"]).all()
    assert (tmp_path / "replay_2023_results.csv").exists() and (tmp_path / "fig_replay_2023.png").exists()
    # all-reserves, stress window: IORB 4.65% on 28 Feb rising to 4.90% from 23 Mar; 31 days
    s = r[(r["label"].str.startswith("all_reserves")) & (r["window"] == "stress_feb28_mar31")].iloc[0]
    assert s["mtm_change_usd_bn"] == 0.0 and s["accrued_income_usd_bn"] == pytest.approx(63.244 * 0.0465 * 31 / 365, rel=0.03)


# ---------------------------------------------------------------------------------------------------------
# Gap-closing tests: bond maturing in window, usb_comparison numbers, benchmark vs reported_mix.csv
# ---------------------------------------------------------------------------------------------------------
def test_replay_bond_maturing_inside_window_raises(inputs):
    short = dict(inputs)
    mats = np.asarray(inputs["maturity_years"], float).copy()
    k = list(inputs["asset_kinds"]).index("bond") if "bond" in list(inputs["asset_kinds"]) else 2
    mats[k] = 0.3   # matures before the 30 Jun 2026 end (0.5y after the 31 Dec snapshot)
    short["maturity_years"] = mats
    w = np.zeros(len(inputs["assets"])); w[k] = 10.0
    with pytest.raises(ValueError, match="matures inside the window"):
        validate.replay(w, "2026-02-27", "2026-06-30", short, curve_fn=flat(0.04), iorb_fn=const_iorb)


@pytest.fixture(scope="module")
def run_out(tmp_path_factory):
    d = tmp_path_factory.mktemp("val")
    res = validate.run_all(d)
    return d, res


def test_usb_comparison_nii_rows_numeric(run_out):
    d, _ = run_out
    c = pd.read_csv(d / "usb_comparison.csv")
    nii = c[c["topic"] == "nii"]
    assert len(nii) == 8
    expect = {"31 Dec 2025": {"p200": 0.80, "m200": -1.83, "p50": -0.07, "m50": -0.02},
              "30 Jun 2026": {"p200": 0.29, "m200": 0.79, "p50": 0.0, "m50": 0.49}}
    for date, d_ in expect.items():
        for k, pct in d_.items():
            row = nii[nii["item"] == f"NII sensitivity {k}, {date}"]
            assert len(row) == 1, (k, date)
            assert row["usb_value"].iloc[0] == pytest.approx(pct * 16.765 / 100)
    for k in ("p200", "m200", "p50", "m50"):   # model value is the 4Q25-snapshot figure in both rows
        v = nii[nii["item"].str.startswith(f"NII sensitivity {k},")]["model_value"]
        assert v.nunique() == 1 and np.isfinite(v.iloc[0])
    assert nii[nii["item"].str.contains("30 Jun 2026")]["note"].str.contains("FY2025 NII").all()


def test_benchmark_reported_mix_equals_reported_mix_csv(run_out):
    _, res = run_out
    inp = assets.build_inputs()
    wcols = [f"w_{a}" for a in inp["assets"]]
    ref = pd.read_csv(validate.OUT / "reported_mix.csv").iloc[0]   # base A-05 row
    b = res[(res["set"] == "benchmark") & (res["label"] == "reported_mix")]
    assert len(b) == 3
    for _, r in b.iterrows():
        assert np.allclose(r[wcols].to_numpy(float), ref[wcols].to_numpy(float), atol=1e-9)
