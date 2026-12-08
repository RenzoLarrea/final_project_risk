"""Tests for the draft-3 additions (Q1-Q9 of the 2026-12-07 request): read_acm.py and review_metrics.py draft-3 outputs.
Written before the code. Inputs are read from files; expectations are hand-derived from the same files."""
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "workspace" / "scripts"))
import assets
import curves
import optimize
import read_acm
import review_metrics as rm
import switches

OUT = ROOT / "workspace" / "outputs"
GAP = pd.read_csv(OUT / "usb_gap_items_2026-12-07.csv")


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    d = tmp_path_factory.mktemp("d3")
    rm.main_draft3(out=d, src=OUT)
    return {p.stem: pd.read_csv(p) for p in d.glob("*.csv")}


@pytest.fixture(scope="module")
def items():
    return rm.gap_items(OUT)


# ---------------------------------------------------------------- Q1
def test_acm_kw_values_match_lit_matrix_row():
    t = read_acm.table(read_acm.read_acm(), read_acm.read_kw()).set_index("date")
    r = t.loc["2025-12-31"]
    assert (r.acm_2y, r.acm_5y, r.acm_10y) == pytest.approx((0.074619, 0.301879, 0.746232), abs=1e-6)
    assert (r.kw_2y, r.kw_5y, r.kw_10y) == pytest.approx((0.1369, 0.2276, 0.5710), abs=1e-4)
    assert r.acm_minus_kw_10y == pytest.approx(0.746232 - 0.5710, abs=1e-6)
    r = t.loc["2026-06-30"]
    assert (r.acm_10y, r.kw_10y) == pytest.approx((0.505179, 0.6967), abs=1e-6)


# ---------------------------------------------------------------- inputs
def test_gap_items_values(items):
    assert items["rwa_2025"] == pytest.approx(480.382)
    assert items["cet1_2025"] == pytest.approx(51.665)
    assert items["uninsured_2025"] == pytest.approx(275.368753)
    assert items["deposits_2026"] == pytest.approx(532.853394)


def test_x13_buckets_parse(items):
    b = rm.x13_buckets(items).set_index("bucket")
    assert list(b.index) == ["<=1y", "1-5y", "5-10y"]               # >10y is nil and dropped
    assert b.loc["1-5y"].tolist() == pytest.approx([20.649, 20.175, 3.3, 0.0279])
    assert b.loc["5-10y", "cost_usd_bn"] == pytest.approx(7.724)
    assert b.cost_usd_bn.sum() == pytest.approx(assets.AFS_UST_AGENCY_COST, abs=1e-9)
    assert b.fv_usd_bn.sum() == pytest.approx(assets.AFS_UST_AGENCY_FV, abs=1e-9)


def test_hedged_carrying_constant_is_in_bank_profile():
    path = ROOT / "memories" / "bank_profile.md"
    if not path.exists():   # blind copies (docs/independent_review) omit memories/ by design
        pytest.skip("memories/bank_profile.md absent (blind copy)")
    txt = path.read_text(encoding="utf-8")
    assert "carrying amount of hedged AFS 25,062" in txt and rm.HEDGED_AFS_CARRYING_USD_BN == 25.062
    assert "CET1 10.8%" in txt and rm.DISCLOSED_CET1_RATIO_PCT == 10.8


# ---------------------------------------------------------------- annuity and forward return
def test_annuity_years_flat_curve_limit_and_stub():
    c = pd.Series(0.0, index=[0.25, 1.0, 5.0, 10.0, 30.0])
    assert rm.annuity_years(c, 5.0) == pytest.approx(5.0)          # zero rates: annuity = maturity
    assert rm.annuity_years(c, 3.3) == pytest.approx(3.3)          # stub weights sum to M
    assert rm.annuity_years(c, 0.8) == pytest.approx(0.8)
    c2 = pd.Series(0.04, index=[0.25, 1.0, 5.0, 10.0, 30.0])
    assert 4.2 < rm.annuity_years(c2, 5.0) < 4.6                   # discounted below maturity (about (1-1.02^-10)/0.04)


def test_bond_forward_return_is_one_over_d1_minus_one_for_any_coupon():
    c = curves.load_curve("2025-12-31")
    grid, df = assets.bootstrap_discount(c)
    r = 1 / assets.interp_df(grid, df, 1.0) - 1
    for cpn, M in ((0.0261, 5.0), (float(assets._y_at(c, 5.0)), 5.0), (0.0, 2.0), (0.0279, 3.3), (0.03, 10.0)):
        assert rm.bond_forward_return(c, cpn, M) == pytest.approx(r, abs=1e-9)
    base = assets.build_inputs()
    assert switches.tr_fwd(base)[2] == pytest.approx(r, abs=1e-12)


# ---------------------------------------------------------------- Q2
def test_reset_rows(built):
    d = built["reset_forward_return"]
    a = d[d.section == "A_model"]
    assert set(a.placement) == {"base_5y", "split_2y_5y", "all_10y"} and len(a) == 15
    full = a[(a.placement == "base_5y") & (a.fraction == 1.0)].iloc[0]
    assert full.sold_usd_bn == pytest.approx(20.647273, abs=1e-5)
    assert full.realized_loss_ub_usd_bn == pytest.approx(0.953061, abs=1e-5)
    # economic 12-month forward total return of keep and reset is the same (value-neutral, pre-tax)
    assert full.tr_fwd_keep_usd_bn == pytest.approx(full.tr_fwd_reset_usd_bn, abs=1e-9)
    base = assets.build_inputs()
    assert full.tr_fwd_keep_usd_bn == pytest.approx(full.sold_usd_bn * switches.tr_fwd(base)[2], abs=1e-9)
    # book year-1 effect: pickup minus loss
    assert full.book_pnl_diff_year1_usd_bn == pytest.approx(full.book_pickup_usd_bn - full.realized_loss_ub_usd_bn)
    # headline pickup = proceeds basis: FV x market yield - cost x book yield (cost = FV x (1 + loss rate))
    cost = 20.647273 * (1 + base["book_loss_rate"])
    assert full.book_pickup_usd_bn == pytest.approx(20.647273 * 0.0373 - cost * assets.BOOK_YIELD, abs=1e-5)
    assert full.book_pickup_cost_basis_usd_bn == pytest.approx(cost * (0.0373 - assets.BOOK_YIELD), abs=1e-5)
    assert full.book_pickup_draft2_usd_bn == pytest.approx(0.231249, abs=1e-5)
    assert full.earnback_model_years == pytest.approx(full.realized_loss_ub_usd_bn / full.book_pickup_usd_bn)
    assert full.earnback_cost_basis_years == pytest.approx(full.realized_loss_ub_usd_bn / full.book_pickup_cost_basis_usd_bn)
    # annuity inference on the model's own numbers
    y5 = float(assets._y_at(curves.load_curve("2025-12-31"), 5.0))
    A5 = rm.annuity_years(curves.load_curve("2025-12-31"), 5.0)
    assert full.pv_coupon_shortfall_usd_bn == pytest.approx(full.book_pickup_usd_bn * A5, rel=1e-6)
    assert full.pv_coupon_shortfall_cost_basis_usd_bn == pytest.approx(cost * (y5 - assets.BOOK_YIELD) * A5, rel=1e-6)
    assert full.loss_over_pv_shortfall == pytest.approx(full.realized_loss_ub_usd_bn / full.pv_coupon_shortfall_usd_bn)
    assert full.earnback_annuity_years == pytest.approx(A5, rel=1e-9)
    assert full.book_income_keep_usd_bn == pytest.approx(cost * assets.BOOK_YIELD)
    # tranche scaling: linear in the fraction
    t = a[(a.placement == "base_5y") & (a.fraction == 0.2)].iloc[0]
    assert t.realized_loss_ub_usd_bn == pytest.approx(0.2 * full.realized_loss_ub_usd_bn)
    assert t.earnback_model_years == pytest.approx(full.earnback_model_years)


def test_reset_bucket_rows_identity_and_loss_vs_pv(built):
    d = built["reset_forward_return"]
    b = d[d.section == "B_x13_bucket"].set_index("placement")
    assert set(b.index) == {"<=1y", "1-5y", "5-10y"}
    for _, r in b.iterrows():
        assert r.tr_fwd_keep_usd_bn == pytest.approx(r.tr_fwd_reset_usd_bn, abs=1e-9)
    assert b.loc["1-5y", "realized_loss_ub_usd_bn"] == pytest.approx(20.649 - 20.175)       # cost - FV as disclosed
    assert b.loc["1-5y", "loss_over_pv_shortfall"] == pytest.approx(
        b.loc["1-5y", "realized_loss_ub_usd_bn"] / b.loc["1-5y", "pv_coupon_shortfall_usd_bn"])
    y33 = float(assets._y_at(curves.load_curve("2025-12-31"), 3.3))
    assert b.loc["1-5y", "book_pickup_usd_bn"] == pytest.approx(20.175 * y33 - 20.649 * 0.0279)      # proceeds basis headline
    assert b.loc["1-5y", "book_pickup_cost_basis_usd_bn"] == pytest.approx(20.649 * (y33 - 0.0279))


# ---------------------------------------------------------------- Q3
def test_bucket_earnback_hand_check(items):
    c = curves.load_curve("2025-12-31")
    b = rm.x13_buckets(items)
    e = rm.bucket_earnback(b, c)
    r = e[(e.section == "bucket") & (e.bucket == "1-5y")].iloc[0]
    y33 = float(assets._y_at(c, 3.3))
    assert r.market_yield_at_wam == pytest.approx(y33)
    assert r.realized_loss_usd_bn == pytest.approx(0.474)
    assert r.pickup_usd_bn == pytest.approx(20.175 * y33 - 20.649 * 0.0279)          # headline: proceeds reinvested
    assert r.earnback_years == pytest.approx(0.474 / (20.175 * y33 - 20.649 * 0.0279))
    assert r.pickup_cost_basis_usd_bn == pytest.approx(20.649 * (y33 - 0.0279))       # sensitivity
    assert r.earnback_cost_basis_years == pytest.approx(0.474 / (20.649 * (y33 - 0.0279)))
    assert r.earnback_years > r.earnback_cost_basis_years                             # proceeds basis is the slower one
    tot = e[(e.section == "bucket") & (e.bucket == "total")].iloc[0]
    assert tot.realized_loss_usd_bn == pytest.approx(30.098 - 28.770)
    assert tot.pickup_usd_bn == pytest.approx(e[(e.section == "bucket") & (e.bucket != "total")].pickup_usd_bn.sum())


def test_tranche_schedule_cumulative_lowest_book_yield_first(items):
    e = rm.bucket_earnback(rm.x13_buckets(items), curves.load_curve("2025-12-31"))
    s = e[e.section == "tranche_lowest_book_yield_first"].reset_index(drop=True)
    assert list(s.bucket) == ["<=1y", "5-10y", "1-5y"]               # book yields 1.88%, 2.30%, 2.79%
    assert s.cum_cost_usd_bn.tolist() == pytest.approx([1.725, 1.725 + 7.724, 30.098], abs=1e-9)
    assert s.cum_loss_usd_bn.iloc[-1] == pytest.approx(1.328)
    assert s.cum_loss_usd_bn.is_monotonic_increasing and s.cum_pickup_usd_bn.is_monotonic_increasing
    assert s.cum_earnback_years.iloc[1] == pytest.approx(s.cum_loss_usd_bn.iloc[1] / s.cum_pickup_usd_bn.iloc[1])
    assert s.cum_share_of_line_cost.iloc[-1] == pytest.approx(1.0)
    o = e[e.section == "tranche_lowest_loss_rate_first"]
    assert o.cum_loss_usd_bn.iloc[-1] == pytest.approx(1.328)


def test_gate_flags_and_note(items):
    e = rm.bucket_earnback(rm.x13_buckets(items), curves.load_curve("2025-12-31"))
    b = e[(e.section == "bucket") & (e.bucket != "total")].set_index("bucket")
    assert (b.passes_3y_gate_proceeds == (b.earnback_years <= 3.0)).all()
    assert (b.passes_3y_gate_cost_basis == (b.earnback_cost_basis_years <= 3.0)).all()
    assert "line-level" in e.note.iloc[0] and "4.732" in e.note.iloc[0] and "GAP" in e.note.iloc[0]


def test_tranche_lowest_earnback_first(items):
    c = curves.load_curve("2025-12-31")
    e = rm.bucket_earnback(rm.x13_buckets(items), c, cet1=51.665, rwa=480.382)
    b = e[(e.section == "bucket") & (e.bucket != "total")]
    s = e[e.section == "tranche_lowest_earnback_first"].reset_index(drop=True)
    assert list(s.bucket) == list(b.sort_values("earnback_years").bucket)
    assert s.earnback_years.is_monotonic_increasing
    # equivalent ordering: highest pickup per unit loss first
    assert list(s.bucket) == list(b.assign(r=b.pickup_usd_bn / b.realized_loss_usd_bn).sort_values("r", ascending=False).bucket)
    assert s.cum_loss_usd_bn.iloc[-1] == pytest.approx(1.328)
    assert s.cum_pickup_usd_bn.iloc[-1] == pytest.approx(b.pickup_usd_bn.sum())
    assert s.cum_earnback_years.iloc[0] == pytest.approx(s.earnback_years.iloc[0])
    assert s.cum_cet1_ratio_pct_t0.iloc[-1] == pytest.approx(100 * (51.665 - 1.328) / 480.382)
    assert s.cum_cet1_ratio_pct_t21.iloc[-1] == pytest.approx(100 * (51.665 - 0.79 * 1.328) / 480.382)
    y = e[e.section == "tranche_lowest_book_yield_first"]
    assert y.cum_cet1_ratio_pct_t0.iloc[-1] == pytest.approx(s.cum_cet1_ratio_pct_t0.iloc[-1])   # same full sale
    assert "cum_earnback_cost_basis_years" in s.columns


def test_pool_link_reconciles_by_code(built):
    p = built["pool_to_x13_link"].set_index("item")
    base = assets.build_inputs()
    ust = float(np.asarray(base["reported_mix_usd_bn"])[2:].sum())
    assert p.loc["model AFS Treasury pool (non-bill buckets, x0)", "usd_bn"] == pytest.approx(ust)
    assert p.loc["X13 line fair value", "usd_bn"] == pytest.approx(28.770)
    assert p.loc["X13 line amortized cost", "usd_bn"] == pytest.approx(30.098)
    chain = (p.loc["X13 line fair value", "usd_bn"] - p.loc["less agencies held fixed (F33)", "usd_bn"]
             - p.loc["less bills upper bound (RC-B M.2.d, A-05)", "usd_bn"])
    assert chain == pytest.approx(ust)
    assert p.loc["difference to chain (should be 0)", "usd_bn"] == pytest.approx(0.0, abs=1e-9)
    assert p.loc["memo: ratio model Treasury pool / X13 line fair value (headline, like for like)", "usd_bn"] == pytest.approx(ust / 28.770)
    assert p.loc["memo: ratio model Treasury pool (FV) / X13 line cost (not like for like)", "usd_bn"] == pytest.approx(ust / 30.098)


# ---------------------------------------------------------------- Q4
def test_pro_forma_cet1(built):
    d = built["pro_forma_cet1"].set_index("scenario")
    u = d.loc["unadjusted"]
    assert u.ratio_pct_t0 == pytest.approx(100 * 51.665 / 480.382) and u.ratio_pct_t21 == pytest.approx(u.ratio_pct_t0)
    assert round(u.ratio_pct_t0, 1) == u.disclosed_ratio_pct == 10.8
    assert u.ratio_pct_t0_2dp == 10.75 and u.ratio_pct_t21_2dp == 10.75
    f = d.loc["full_sale_model_pool"]
    assert f.realized_loss_usd_bn == pytest.approx(0.953061, abs=1e-5)
    assert f.ratio_pct_t0 == pytest.approx(100 * (51.665 - f.realized_loss_usd_bn) / 480.382)
    assert f.ratio_pct_t21 == pytest.approx(100 * (51.665 - 0.79 * f.realized_loss_usd_bn) / 480.382)
    assert f.change_bp_t0 == pytest.approx(100 * (f.ratio_pct_t0 - u.ratio_pct_t0))
    t = d.loc["tranche_20pct_model_pool"]
    assert t.realized_loss_usd_bn == pytest.approx(0.2 * f.realized_loss_usd_bn)
    w = d.loc["full_sale_x13_line"]
    assert w.realized_loss_usd_bn == pytest.approx(1.328)
    for k in ("bucket_5-10y", "bucket_1-5y", "bucket_<=1y"):
        assert d.loc[k].realized_loss_usd_bn > 0
    # last cumulative tranche = whole line
    last = d[d.index.str.startswith("cum_lowest_book_yield_first")].iloc[-1]
    assert last.realized_loss_usd_bn == pytest.approx(1.328)
    assert (d.ratio_pct_t21 >= d.ratio_pct_t0 - 1e-12).all()
    lastE = d[d.index.str.startswith("cum_lowest_earnback_first")]
    assert len(lastE) == 3 and lastE.iloc[-1].realized_loss_usd_bn == pytest.approx(1.328)
    assert "line-level" in d.note.iloc[0] and "4.732" in d.note.iloc[0]


# ---------------------------------------------------------------- Q5
def test_uninsured_share(built):
    d = built["uninsured_share"].set_index("date")
    assert d.loc["2025-12-31", "uninsured_share"] == pytest.approx(275.368753 / 527.512112)
    assert d.loc["2026-06-30", "uninsured_share"] == pytest.approx(282.876164 / 532.853394)
    assert d.loc["2026-06-30", "change_pp_vs_2025"] == pytest.approx(100 * (282.876164 / 532.853394 - 275.368753 / 527.512112))
    assert "USBNA" in d.iloc[0].scope and "bank-only" in d.iloc[0].scope


# ---------------------------------------------------------------- Q6
def test_hedged_band(built):
    d = built["hedged_share_band"]
    assert set(d.placement) == {"base_5y", "split_2y_5y", "all_10y"} and set(d.floating_proxy) == {"bills", "reserves"}
    b = d[(d.placement == "base_5y") & (d.floating_proxy == "bills")].set_index("hedged_share")
    assert b.loc[0.0, "hedged_attributed_usd_bn"] == 0 and not b.loc[0.0, "capped"]
    assert b.loc[0.25, "hedged_attributed_usd_bn"] == pytest.approx(0.25 * 25.062)
    assert b.loc[1.0, "hedged_attributed_usd_bn"] == pytest.approx(20.647273, abs=1e-5) and b.loc[1.0, "capped"]
    base = assets.build_inputs()
    w0 = optimize.losses(base, np.asarray(base["reported_mix_usd_bn"])).max()
    assert b.loc[0.0, "worst_loss_usd_bn"] == pytest.approx(w0)
    assert b.loc[0.0, "income_usd_bn"] == pytest.approx(float(np.asarray(base["income_rate"]) @ base["reported_mix_usd_bn"]))
    assert b.worst_loss_usd_bn.is_monotonic_decreasing and b.worst_loss_pct_tier1.iloc[-1] < b.worst_loss_pct_tier1.iloc[0]
    # hand check of 50%: 12.531 moved pro rata out of the Treasury bucket into bills
    x = np.asarray(base["reported_mix_usd_bn"], float).copy()
    h = 0.5 * 25.062
    x[2:] = x[2:] * (1 - h / x[2:].sum()); x[1] += h
    assert b.loc[0.5, "worst_loss_usd_bn"] == pytest.approx(optimize.losses(base, x).max())
    assert b.loc[0.5, "income_usd_bn"] == pytest.approx(float(np.asarray(base["income_rate"]) @ x))
    assert b.loc[0.5, "tr_fwd_usd_bn"] == pytest.approx(float(switches.tr_fwd(base) @ x))
    assert b.loc[0.5, "m_star"] == pytest.approx(switches.m_star(base, x))
    assert b.loc[0.5, "tr_static_usd_bn"] == pytest.approx(float(switches.tr_static(base) @ x))


# ---------------------------------------------------------------- Q7
def test_x0_mstar(built):
    d = built["x0_m_star"].set_index("placement")
    assert list(d.index) == ["base_5y", "split_2y_5y", "all_10y"]
    for name, kw in rm.PLACEMENTS:
        inp = assets.build_inputs(**kw)
        x0 = np.asarray(inp["reported_mix_usd_bn"], float)
        assert d.loc[name, "m_star"] == pytest.approx(switches.m_star(inp, x0))
        assert d.loc[name, "m_star_0"] == pytest.approx(switches.m_star_0(inp))
        assert d.loc[name, "m_star_below_1"] == (d.loc[name, "m_star"] < 1.0)
    assert (d.m_star <= d.m_star_0 + 1e-12).all()                 # a shock can only reduce coverage headroom (loss >= 0 in the worst scenario)


# ---------------------------------------------------------------- Q8
def test_drift_rows(built):
    d = built["drift_x0_metrics"]
    base = assets.build_inputs()
    x0 = np.asarray(base["reported_mix_usd_bn"], float)
    r0 = d[(d.placement == "base_5y") & (d.roll_date == "2025-12-31") & (d.curve_date == "2025-12-31")].iloc[0]
    assert r0.worst_loss_usd_bn == pytest.approx(optimize.losses(base, x0).max())
    assert r0.worst_loss_pct_tier1 == pytest.approx(100 * optimize.losses(base, x0).max() / assets.T1_CONSOL)
    assert r0.pool_duration_years == pytest.approx(float(x0 @ base["durations"] / x0.sum()))
    assert r0.change_worst_loss_pp == 0 and r0.change_duration_years == 0
    # roll-down only shortens duration; all roll dates and curve dates present
    ro = d[(d.placement == "base_5y") & (d.roll_date == "2026-06-30") & (d.curve_date == "2025-12-31")].iloc[0]
    assert ro.pool_duration_years < r0.pool_duration_years
    assert set(d.curve_date) == {"2025-12-31", "2026-03-31", "2026-06-30"} and len(d) == 15
    # hand check: 2Q26 curve, bonds aged 181/365 years; same x0 amounts
    tau = (pd.Timestamp("2026-06-30") - pd.Timestamp("2025-12-31")).days / 365.0
    inp = assets.build_inputs(snapshot_date="2026-06-30", buckets=(2.0 - tau, 5.0 - tau, 10.0 - tau))
    r = d[(d.placement == "base_5y") & (d.roll_date == "2026-06-30") & (d.curve_date == "2026-06-30")].iloc[0]
    assert r.worst_loss_usd_bn == pytest.approx(optimize.losses(inp, x0).max())
    assert r.change_worst_loss_pp == pytest.approx(r.worst_loss_pct_tier1 - r0.worst_loss_pct_tier1)
    assert r.change_duration_years == pytest.approx(r.pool_duration_years - r0.pool_duration_years)


# ---------------------------------------------------------------- Q9
def test_tr_static_vs_fwd(built):
    d = built["tr_static_vs_fwd"]
    fr = pd.read_csv(OUT / "frontier_returns.csv")
    x = d[d.variant == "V0"].set_index("cap_pct_tier1")
    assert list(x.index) == [3.0, 5.0, 10.0, 15.0]
    s = fr[(fr.variant == "V0") & fr.theta.isna() & (fr.cap_pct_tier1 == 5.0)].iloc[0]
    assert (x.loc[5.0, "tr_fwd"], x.loc[5.0, "tr_static"], x.loc[5.0, "income"]) == (s.tr_fwd, s.tr_static, s.income)
    assert x.loc[5.0, "static_minus_fwd"] == pytest.approx(s.tr_static - s.tr_fwd)
    assert list(d[d.variant == "V1"].cap_pct_tier1) == [3.5, 5.0, 10.0]
    r = d[d.variant == "x0"].iloc[0]
    base = assets.build_inputs()
    x0 = np.asarray(base["reported_mix_usd_bn"], float)
    assert r.tr_fwd == pytest.approx(float(switches.tr_fwd(base) @ x0)) and r.tr_static == pytest.approx(float(switches.tr_static(base) @ x0))


# ---------------------------------------------------------------- hygiene
def test_draft3_files_and_no_overwrite(built, tmp_path):
    assert set(built) == {"reset_forward_return", "bucket_earnback", "pool_to_x13_link", "pro_forma_cet1", "uninsured_share",
                          "hedged_share_band", "x0_m_star", "drift_x0_metrics", "tr_static_vs_fwd"}
    before = {p.name: p.stat().st_mtime_ns for p in OUT.glob("*.csv")}
    rm.main_draft3(out=tmp_path, src=OUT)
    assert before == {p.name: p.stat().st_mtime_ns for p in OUT.glob("*.csv")}


# ---------------------------------------------------------------- bills cap (user decision 2026-12-08, option a)
def test_bills_cap_csv(tmp_path):
    d = rm.x0_bills_cap(OUT)
    assert list(d.bill_case.unique()) == ["base_a05", "x13_le1y_fv", "no_bills"]
    assert list(d.placement.unique()) == [p for p, _ in rm.PLACEMENTS] and len(d) == 9
    fv = rm.x13_buckets(rm.gap_items(OUT)).set_index("bucket").loc["<=1y", "fv_usd_bn"]
    assert fv == pytest.approx(1.701)
    assert d.set_index("bill_case").bill_split_usd_bn.to_dict() == pytest.approx(
        {"base_a05": assets.MD_1Y, "x13_le1y_fv": fv, "no_bills": 0.0})
    for _, r in d.iterrows():
        kw = dict(dict(rm.PLACEMENTS)[r.placement], bill_split=r.bill_split_usd_bn)
        inp = assets.build_inputs(**kw)
        x0 = np.asarray(inp["reported_mix_usd_bn"], float)
        assert x0[1] == pytest.approx(r.bills_usd_bn) and x0.sum() == pytest.approx(r.pool_usd_bn)
        L = optimize.losses(inp, x0)
        assert r.worst_loss_pct_tier1 == pytest.approx(100 * L.max() / assets.T1_CONSOL)
        assert r.income_usd_bn == pytest.approx(float(inp["income_rate"] @ x0))
        assert r.book_income_usd_bn == pytest.approx(optimize.report_metrics(inp, x0)["book_income_usd_bn"])
        assert r.sc_min_m1 == pytest.approx(optimize.sc_by_scenario(inp, x0, 1.0).min())
        assert r.m_star == pytest.approx(switches.m_star(inp, x0))
        assert r.pool_duration_years == pytest.approx(float(x0 @ inp["durations"] / x0.sum()))
        assert r.gap_usd_bn == pytest.approx(r.frontier_income_usd_bn - r.income_usd_bn)
    # base case equals the frozen reported_mix.csv / x0_m_star.csv rows (no change to the base)
    rmx = pd.read_csv(OUT / "reported_mix.csv").iloc[0]
    b = d[(d.bill_case == "base_a05") & (d.placement == "base_5y")].iloc[0]
    assert b.income_usd_bn == pytest.approx(rmx.income) and b.worst_loss_pct_tier1 == pytest.approx(rmx.worst_loss_pct_tier1)
    assert b.gap_usd_bn == pytest.approx(rmx.gap_to_frontier_nocov)
    ms = pd.read_csv(OUT / "x0_m_star.csv").set_index("placement")
    assert b.m_star == pytest.approx(ms.loc["base_5y", "m_star"])
    # fewer bills means more Treasury duration: worst loss does not fall, market income does not fall
    for p, g in d.groupby("placement"):
        g = g.set_index("bill_case")
        assert g.loc["no_bills", "worst_loss_pct_tier1"] >= g.loc["x13_le1y_fv", "worst_loss_pct_tier1"] >= g.loc["base_a05", "worst_loss_pct_tier1"]


def test_bills_cap_default_build_unchanged():
    a, b = assets.build_inputs(), assets.build_inputs(bill_split=assets.MD_1Y)
    assert np.array_equal(a["reported_mix_usd_bn"], b["reported_mix_usd_bn"])
