import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import assets  # noqa: E402
import curves  # noqa: E402
import frontier  # noqa: E402
import optimize  # noqa: E402
import switches  # noqa: E402
import validate  # noqa: E402
from test_optimize import toy  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "outputs"


def toy2(g=(0.04, 0.03, 0.02), hqla=120.0):
    d = toy(g, hqla)
    d.update(asset_kinds=("reserves", "tbill", "treasury"), reported_mix_usd_bn=np.array([20.0, 10.0, 70.0]),
             book_loss_rate=0.05, book_yield=0.03,
             snapshot_date="2025-12-31", maturity_years=np.array([0.0, 0.25, 5.0]), iorb0=0.0365)
    return d


# ---- defaults reproduce the frozen base
def test_defaults_reproduce_frozen_frontiers():
    base = assets.build_inputs()
    fb = pd.concat([frontier.sweep(base, frontier.CAPS, None), frontier.sweep(base, frontier.CAPS, 1.0)],
                   ignore_index=True)
    old = pd.read_csv(OUT / "frontier_base.csv")
    cols = ["income", "status"] + [c for c in old.columns if c.startswith("w_")]
    pd.testing.assert_frame_equal(fb[cols], old[cols], check_exact=False, rtol=1e-12, atol=1e-12)
    th = pd.concat([frontier.sweep(base, frontier.CAPS, t) for t in (0.95, 1.0, 1.05, 1.10)], ignore_index=True)
    old = pd.read_csv(OUT / "frontier_theta.csv")
    pd.testing.assert_frame_equal(th[cols], old[cols], check_exact=False, rtol=1e-12, atol=1e-12)


# ---- R2
def test_reinvest_only_lower_bounds_treasuries():
    inp = toy2()
    free = optimize.solve(inp, 15.0, None)
    assert free["weights"][2] == pytest.approx(0.0, abs=1e-9)   # treasuries earn least, so base sells them
    inp["reinvest_only"] = True
    r = optimize.solve(inp, 15.0, None)
    assert r["weights"][2] >= 70.0 - 1e-9


def test_reinvest_only_can_be_infeasible_at_zero_cap():
    inp = toy2(); inp["reinvest_only"] = True
    assert optimize.solve(inp, 0.0, None)["status"] == "infeasible"
    assert optimize.solve(toy2(), 0.0, None)["status"] != "infeasible"


# ---- R3
def test_nii_down_limit_row():
    inp = toy2((0.05, 0.03, 0.02))
    free = optimize.solve(inp, 15.0, None)
    assert free["weights"][0] == pytest.approx(100.0)
    inp["nii_down_limit"] = True
    r = optimize.solve(inp, 15.0, None)
    assert r["weights"][0] + r["weights"][1] <= 30.0 + 1e-9    # reserves+bills at x0 level
    m = optimize.report_metrics(inp, r["weights"])["dnii_m200_usd_bn"]
    m0 = optimize.report_metrics(inp, inp["reported_mix_usd_bn"])["dnii_m200_usd_bn"]
    assert m >= m0 - 1e-9
    assert "nii_down" in r["binding"]


def test_defaults_identical_on_toy():
    a = optimize.solve(toy2(), 5.0, 1.0)
    inp = toy2(); inp.update(reinvest_only=False, nii_down_limit=False, objective="accrual")
    b = optimize.solve(inp, 5.0, 1.0)
    assert np.array_equal(a["weights"], b["weights"]) and a["income"] == b["income"]


# ---- R4
def test_tr_fwd_identity_one_bullet():
    inp = assets.build_inputs()
    curve = curves.load_curve(inp["snapshot_date"])
    grid, df = assets.bootstrap_discount(curve)
    M = 5.0
    c = float(np.interp(M, curve.index, curve.values))
    times = np.arange(0.5, M + 1e-9, 0.5)
    cf = np.full(len(times), 100 * c / 2); cf[-1] += 100
    price0 = sum(cf * [assets.interp_df(grid, df, t) for t in times])
    assert price0 == pytest.approx(100.0, abs=1e-8)
    D1 = assets.interp_df(grid, df, 1.0)
    # value at t=1 on the forward curve: price after the t=1 coupon plus coupons received by t=1 (reinvested at forwards)
    value1 = sum(cf[i] * assets.interp_df(grid, df, t) / D1 for i, t in enumerate(times))
    assert (value1 - price0) / price0 == pytest.approx(1 / D1 - 1, abs=1e-9)
    tr = switches.tr_fwd(inp)
    assert tr[2:] == pytest.approx(1 / D1 - 1, abs=1e-12) and tr[1] == pytest.approx(1 / D1 - 1, abs=1e-12)
    assert tr[0] == inp["income_rate"][0]


def test_tr_static_uses_clean_price_and_bills_compound():
    inp = assets.build_inputs()
    curve = curves.load_curve(inp["snapshot_date"])
    ts = switches.tr_static(inp)
    y = lambda t: float(np.interp(t, curve.index, curve.values))
    for i, M in enumerate(inp["maturity_years"]):
        if inp["asset_kinds"][i] == "treasury":
            assert ts[i] == pytest.approx(y(M) + (validate.clean_price(y(M), M - 1, y(M - 1)) - 100) / 100
                                          + (y(M) / 2) * y(0.5) * 0.5)
    mB = inp["maturity_years"][1]
    assert ts[1] == pytest.approx((1 + y(mB) * mB) ** (1 / mB) - 1)
    assert ts[0] == inp["iorb0"]


def test_objective_tr_static_replaces_g():
    inp = toy2((0.04, 0.03, 0.02))
    inp["tr_static"] = np.array([0.01, 0.01, 0.09])
    inp["objective"] = "tr_static"
    r = optimize.solve(inp, 15.0, None)
    assert r["weights"][2] == pytest.approx(75.0)         # loss cap 15% of T1 = 7.5 at 0.10 per USD
    assert r["income"] == pytest.approx(float(np.array([0.04, 0.03, 0.02]) @ r["weights"]))   # income stays accrual


# ---- R5
def test_m_star_hand_case():
    inp = toy2()
    x = np.array([0.0, 0.0, 100.0])      # worst loss 10 (parallel_up: 0.10 * 100)
    m0 = 1 + (120.0 / 0.85 - 100.0) / 110.0
    assert switches.m_star_0(inp) == pytest.approx(m0)
    assert switches.m_star(inp, x) == pytest.approx(1 + ((120.0 - 10.0) / 0.85 - 100.0) / 110.0)
    # equals the m at which stressed coverage is 1
    m = switches.m_star(inp, x)
    assert optimize.sc_by_scenario(inp, x, m).min() == pytest.approx(1.0)
    assert switches.m_star(inp, np.array([100.0, 0, 0])) == pytest.approx(m0)


# ---- payback
def test_payback():
    assert switches.payback_years(2.0, 0.5) == pytest.approx(4.0)
    assert np.isnan(switches.payback_years(2.0, 0.0))
    assert np.isnan(switches.payback_years(2.0, -1.0))


# ---- frontier table
def test_switch_frontier_small():
    df = switches.switch_frontier(toy2(), [0.0, 15.0], variants=switches.VARIANTS[:2], thetas=(None,))
    assert set(df["variant"]) == {"V0", "V1"}
    v1 = df[(df.variant == "V1") & (df.cap_pct_tier1 == 0.0)].iloc[0]
    assert v1["status"] == "infeasible" and np.isnan(v1["income"])
    for c in ("tr_fwd", "tr_static", "m_star", "m_star_0", "payback_years", "dnii_m200", "sc_min_m1",
              "m_star_below_1", "realized_loss_ub", "sold_usd_bn", "worst_loss_usd_bn", "reinvest_only", "nii_down_limit", "objective"):
        assert c in df.columns


def test_m_star_flag_and_r2_bound_from_x0():
    inp = toy2((0.02, 0.03, 0.04), hqla=90.0)   # m*_0 > 1, but a 7.5 loss pushes m* below 1
    df = switches.switch_frontier(inp, [15.0], variants=switches.VARIANTS[:1], thetas=(None,))
    assert bool(df["m_star_below_1"].iloc[0]) is True
    inp = assets.build_inputs(); inp["reinvest_only"] = True
    r = optimize.solve(inp, 15.0, None)
    k = [i for i, a in enumerate(inp["asset_kinds"]) if a == "treasury"]
    assert all(r["weights"][i] >= inp["reported_mix_usd_bn"][i] - 1e-9 for i in k)


# ---- phase B: freeze, oil replay, 2023 build
def test_frozen_switches_hash_enforced(tmp_path):
    validate.check_freeze(validate.FROZEN_SWITCHES)
    assert list(validate.FROZEN_SWITCHES.values()) == ["b4b799ed794c3f66603b5117d840d8540e9eb116b00fc50e6d44f37bf0738aed"]
    f = tmp_path / "x.csv"
    f.write_text("a")
    with pytest.raises(RuntimeError):
        validate.check_freeze({f: "0" * 64})


def test_oil_summary_rank_and_net():
    rows = []
    for lab, th, tot in (("V0", np.nan, 1.0), ("V1", np.nan, 3.0), ("benchmark", np.nan, 2.0)):
        rows.append(dict(variant=lab, label="reported_mix" if lab == "benchmark" else lab, theta=th, cap_pct_tier1=3.0,
                         window="oil_feb27_jun30", accrued_income_usd_bn=0.5, mtm_change_usd_bn=tot - 0.5,
                         total_return_usd_bn=tot))
    s = switches.oil_summary(pd.DataFrame(rows), caps=(3.0,))
    r = s.set_index("variant")
    assert r.loc["V1", "rank_vs_x0"] == 1 and r.loc["V0", "rank_vs_x0"] == 3
    assert r.loc["V1", "net_minus_x0"] == pytest.approx(1.0)


def test_replay_switches_matches_validate_replay():
    inp = assets.build_inputs()
    fr = pd.read_csv(OUT / "frontier_switches.csv")
    res = pd.read_csv(OUT / "replay_switches.csv")
    assert set(res.loc[res.variant != "benchmark", "window"]) == set(validate.WINDOWS)
    feas = fr[fr.status != "infeasible"]
    assert len(res[(res.variant != "benchmark") & (res.window == "oil_feb27_jun30")]) == len(feas)
    row = feas[(feas.variant == "V4") & feas.theta.isna()].iloc[0]
    w = row[[f"w_{a}" for a in inp["assets"]]].to_numpy(float)
    r = validate.replay(w, *validate.WINDOWS["oil_feb27_jun30"], inp)
    m = res[(res.variant == "V4") & res.theta.isna() & (res.cap_pct_tier1 == row.cap_pct_tier1)
            & (res.window == "oil_feb27_jun30")].iloc[0]
    assert m.mtm_change_usd_bn == pytest.approx(r["mtm_change"], abs=1e-12)
    assert (res.variant == "benchmark").any()


def test_switches_2023_build_consistent_with_frozen_base_2023():
    sw = pd.read_csv(OUT / "frontier_switches_2023.csv")
    assert set(sw.variant) == {f"V{i}" for i in range(6)} and sw.theta.isna().all()
    base = pd.read_csv(OUT / "frontier_2023.csv")
    v0 = sw[sw.variant == "V0"].reset_index(drop=True)
    cols = [c for c in base.columns if c.startswith("w_")]
    pd.testing.assert_frame_equal(v0[cols], base[cols], check_exact=False, rtol=1e-12, atol=1e-12)


def test_switches_095_build():
    sw = pd.read_csv(OUT / "frontier_switches_095.csv")
    assert set(sw.variant) == {f"V{i}" for i in range(6)} and (sw.theta == 0.95).all()
    assert len(sw) == 6 * len(frontier.CAPS)
    th = pd.read_csv(OUT / "frontier_theta.csv")
    th = th[th.theta == 0.95].reset_index(drop=True)
    v0 = sw[sw.variant == "V0"].reset_index(drop=True)
    cols = [c for c in th.columns if c.startswith("w_")]
    pd.testing.assert_frame_equal(v0[cols], th[cols], check_exact=False, rtol=1e-12, atol=1e-12)
    summ = pd.read_csv(OUT / "switch_summary.csv")
    assert set(summ.theta.astype(str)) == {"none", "0.95", "1"}


def test_switches_2023_frozen_and_replayed():
    validate.check_freeze(validate.FROZEN_SWITCHES_2023)
    assert list(validate.FROZEN_SWITCHES_2023.values()) == ["5664726c15495041c317d389289dd9364c9ab0a4f132d1db270f061294e18680"]
    res = pd.read_csv(OUT / "replay_switches_2023.csv")
    assert set(res.window) == set(validate.WINDOWS_2023)
    assert (res.variant == "benchmark").any()
    base = pd.read_csv(OUT / "replay_2023_results.csv")
    b = base[(base.set == "frozen_loss_cap_curve_only") & (base.window == "stress_feb28_mar31")].set_index("cap_pct_tier1")
    v0 = res[(res.variant == "V0") & (res.window == "stress_feb28_mar31")].set_index("cap_pct_tier1")
    common = b.index.intersection(v0.index)
    assert len(common) > 20
    np.testing.assert_allclose(v0.loc[common, "total_return_usd_bn"], b.loc[common, "total_return_usd_bn"], atol=1e-12)
    fr = pd.read_csv(OUT / "frontier_switches_2023.csv")
    assert len(res[(res.variant != "benchmark") & (res.window == "stress_feb28_mar31")]) == (fr.status != "infeasible").sum()


def test_run_2023_default_unchanged_signature():
    import inspect
    assert inspect.signature(validate.run_2023).parameters["out"].default == validate.OUT


def test_oil_summary_rank_vs_benchmarks():
    rows = []
    for lab, tot, v in (("V0", 1.0, "V0"), ("V1", 3.0, "V1"), ("reported_mix (curve-only)", 2.0, "benchmark"),
                        ("all_bills (curve-only)", 5.0, "benchmark")):
        rows.append(dict(variant=v, label=lab, theta=np.nan, cap_pct_tier1=3.0, window="w", accrued_income_usd_bn=0.5,
                         mtm_change_usd_bn=tot - 0.5, total_return_usd_bn=tot))
    s = switches.oil_summary(pd.DataFrame(rows), caps=(3.0,), window="w").set_index("variant")
    assert s.loc["V1", "rank_vs_x0"] == 1 and s.loc["V1", "rank_vs_benchmarks"] == 2
    assert s.loc["V0", "n_ranked_benchmarks"] == 4
