"""Tests for review_metrics.py (reporting additions after the 2026-12-07 paper gap review).
Written before the script. Everything is a readout of existing outputs; no model change."""
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "workspace" / "scripts"))
import assets
import optimize
import review_metrics as rm

OUT = ROOT / "workspace" / "outputs"


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    d = tmp_path_factory.mktemp("rev")
    rm.main(out=d, src=OUT)
    return {p.stem: pd.read_csv(p) for p in d.glob("*.csv")}


def test_seven_files(built):
    assert set(built) == {"repositioning", "replay_windows", "frontier_returns", "limit_utilization",
                          "pool_duration", "funding_profile", "category2_shortfall"}


def test_main_does_not_touch_existing_outputs(tmp_path):
    before = {p.name: p.stat().st_mtime_ns for p in OUT.glob("*.csv")}
    rm.main(out=tmp_path, src=OUT)
    assert before == {p.name: p.stat().st_mtime_ns for p in OUT.glob("*.csv")}


# ---- 1 repositioning
def test_earnback_formula_and_na():
    assert rm.earnback(0.5, 0.1) == pytest.approx(5.0)
    assert math.isnan(rm.earnback(0.5, 0.0)) and math.isnan(rm.earnback(0.5, -0.1))


def test_repositioning_x0_row_is_zero(built):
    r = built["repositioning"]
    x = r[r.variant == "x0"].iloc[0]
    assert x.sold_usd_bn == 0 and x.realized_loss_ub_usd_bn == 0 and x.book_gain_usd_bn == 0
    assert math.isnan(x.earnback_book_years)


def test_repositioning_matches_existing_columns(built):
    r = built["repositioning"]
    fb = pd.read_csv(OUT / "frontier_base.csv")
    fb = fb[fb.theta.isna() & (fb.status != "infeasible")]
    v0 = r[(r.variant == "V0") & r.theta.isna() & (r.status != "infeasible")].set_index("cap_pct_tier1")
    for _, f in fb.iterrows():
        row = v0.loc[f.cap_pct_tier1]
        assert row.realized_loss_ub_usd_bn == pytest.approx(f.realized_loss_ub_usd_bn)
        assert row.income_book_usd_bn == pytest.approx(f.book_income_usd_bn)     # P4 convention, existing column
        assert row.sold_usd_bn == pytest.approx(f.sold_usd_bn)


def test_repositioning_market_payback_is_existing(built):
    fs = pd.read_csv(OUT / "frontier_switches.csv")
    r = built["repositioning"]
    row = r[(r.variant == "V0") & r.theta.isna() & (r.cap_pct_tier1 == 5.0)].iloc[0]
    f = fs[(fs.variant == "V0") & fs.theta.isna() & (fs.cap_pct_tier1 == 5.0)].iloc[0]
    assert row.payback_market_years == pytest.approx(f.payback_years)
    assert row.market_gain_usd_bn == pytest.approx(f.income - f.income_x0)


def test_book_gain_above_market_gain_and_earnback_shorter(built):
    # x0's retained AFS earns the 2.61% book yield, below market, so the book-basis gain from repositioning is larger
    r = built["repositioning"]
    ok = r[(r.variant == "V0") & r.theta.isna() & (r.market_gain_usd_bn > 0) & (r.book_gain_usd_bn > 0)]
    assert len(ok) > 5
    assert (ok.book_gain_usd_bn >= ok.market_gain_usd_bn - 1e-12).all()
    assert (ok.earnback_book_years <= ok.payback_market_years + 1e-9).all()


def test_loss_pct_capital_and_labels(built):
    r = built["repositioning"]
    row = r[(r.variant == "V0") & r.theta.isna() & (r.cap_pct_tier1 == 10.0)].iloc[0]
    assert row.loss_pct_cet1 == pytest.approx(100 * row.realized_loss_ub_usd_bn / 51.665)
    assert row.loss_pct_tier1 == pytest.approx(100 * row.realized_loss_ub_usd_bn / 58.917)
    assert r.assumption_note.str.contains("pre-tax", case=False).all() and r.assumption_note.str.contains("not sourced").all()


def test_repositioning_infeasible_rows_kept_with_status(built):
    r = built["repositioning"]
    inf = r[r.status == "infeasible"]
    assert len(inf) > 0 and inf.earnback_book_years.isna().all()
    assert set(r.variant) <= {"x0", "V0", "V2", "V3"}
    sold = r[(r.variant.isin(["V2", "V3"])) & (r.status != "infeasible")]
    assert (sold.sold_usd_bn > 0).all()
    assert set(r[r.variant == "V0"].cap_pct_tier1) == set(np.arange(0, 15.01, 0.5))


# ---- 2 replay windows
def test_replay_windows_equal_sources_and_rank(built):
    w = built["replay_windows"]
    rs = pd.read_csv(OUT / "replay_switches.csv")
    rr = pd.read_csv(OUT / "replay_results.csv")
    assert set(w.window) == {"drift_dec31_feb27", "oil_feb27_jun30", "full_dec31_jun30"}
    for win, g in w.groupby("window"):
        assert g["rank"].min() == 1 and (g.n_ranked == len(g)).all()
        top = g.sort_values("net_return_usd_bn", ascending=False).iloc[0]
        assert top["rank"] == 1
    n = w[w.window == "full_dec31_jun30"].shape[0]
    assert n == 4 + 3 + 3 + 3 + 4
    for _, r in w.iterrows():            # V0 equals the frozen_loss_cap replay too
        if r.variant == "V0":
            m = rr[(rr.set == "frozen_loss_cap") & (rr.cap_pct_tier1 == r.cap_pct_tier1) & (rr.window == r.window)]
            assert len(m) == 1 and m.total_return_usd_bn.iloc[0] == r.net_return_usd_bn
    v1 = w[(w.variant == "V1") & (w.cap_pct_tier1 == 5.0) & (w.window == "oil_feb27_jun30")].iloc[0]
    s = rs[(rs.variant == "V1") & (rs.cap_pct_tier1 == 5.0) & (rs.window == "oil_feb27_jun30") & rs.theta.isna()]
    assert v1.net_return_usd_bn == s.total_return_usd_bn.iloc[0]


def test_replay_windows_ranks_strict(built):
    w = built["replay_windows"]
    for _, g in w.groupby("window"):
        for _, r in g.iterrows():
            assert r["rank"] == 1 + (g.net_return_usd_bn > r.net_return_usd_bn).sum()


# ---- 3 frontier returns
def test_frontier_returns_copy(built):
    f = built["frontier_returns"]
    fs = pd.read_csv(OUT / "frontier_switches.csv")
    assert set(f.variant) == {"V0", "V1"}
    row = f[(f.variant == "V1") & f.theta.isna() & (f.cap_pct_tier1 == 5.0)].iloc[0]
    s = fs[(fs.variant == "V1") & fs.theta.isna() & (fs.cap_pct_tier1 == 5.0)].iloc[0]
    assert (row.income, row.tr_fwd, row.tr_static) == (s.income, s.tr_fwd, s.tr_static)
    assert len(f) == len(fs[fs.variant.isin(["V0", "V1"])])


# ---- 4 limit utilization
def test_limit_utilization(built):
    u = built["limit_utilization"]
    rs = pd.read_csv(OUT / "replay_switches.csv")
    r = u[(u.variant == "V0") & u.theta.isna() & (u.cap_pct_tier1 == 5.0)].iloc[0]
    s = rs[(rs.variant == "V0") & rs.theta.isna() & (rs.cap_pct_tier1 == 5.0)]
    oil = s[s.window == "oil_feb27_jun30"].mtm_rate_effect_usd_bn.iloc[0]
    assert r.oil_rate_effect_usd_bn == oil
    assert r.oil_rate_effect_pct_tier1 == pytest.approx(100 * oil / 58.917)
    assert r.oil_loss_over_cap == pytest.approx(-r.oil_rate_effect_pct_tier1 / 5.0)
    assert set(u.variant) == {"V0", "V1"}
    z = u[(u.variant == "V0") & u.theta.isna() & (u.cap_pct_tier1 == 0.0)].iloc[0]
    assert math.isnan(z.oil_loss_over_cap)       # 0% cap: ratio undefined, shown n/a


# ---- 5 pool duration
def test_pool_duration(built):
    p = built["pool_duration"]
    risk = pd.read_csv(OUT / "asset_risk.csv").set_index("asset").duration
    base = assets.build_inputs()
    x0 = np.asarray(base["reported_mix_usd_bn"])
    d0 = p[p.variant == "x0"].iloc[0].pool_mod_duration_years
    assert d0 == pytest.approx(float(x0 @ risk[list(base["assets"])].to_numpy()) / x0.sum())
    z = p[(p.variant == "V0") & p.theta.isna() & (p.cap_pct_tier1 == 0.0)].iloc[0]
    assert z.pool_mod_duration_years == 0.0
    assert {"all_reserves", "all_bills", "equal_weight"} <= set(p.variant)
    ok = p[(p.variant == "V0") & p.theta.isna()].sort_values("cap_pct_tier1")
    assert ok.pool_mod_duration_years.is_monotonic_increasing


# ---- 6 funding profile
def test_funding_profile(built):
    f = built["funding_profile"]
    q = pd.read_csv(OUT / "usb_lcr_quarterly.csv")
    assert len(f) == len(q) == 11 and f.quarter_label.iloc[0] == "1Q24" and f.quarter_label.iloc[-1] == "3Q26"
    assert (f.outflow_sum_gap_usd_bn.abs() <= 0.0025).all()   # lines 5+9+13+14+17+18 = line 19 up to published rounding (USD 1-2m)
    r = f[f.quarter_label == "4Q25"].iloc[0]
    assert r.retail_usd_bn == pytest.approx(25.159) and r.unsecured_wholesale_usd_bn == pytest.approx(69.197)
    assert r.operational_usd_bn == pytest.approx(36.219) and r.non_operational_usd_bn == pytest.approx(32.978)
    assert r.secured_usd_bn == pytest.approx(9.139) and r.additional_requirements_usd_bn == pytest.approx(35.083)
    assert r.other_usd_bn == pytest.approx(1.041 + 1.205) and r.total_outflows_usd_bn == pytest.approx(140.824)
    assert r.inflows_usd_bn == pytest.approx(12.809) and r.tnco_usd_bn == pytest.approx(131.123)
    assert r.unsecured_wholesale_share == pytest.approx(69.197 / 140.824)
    shares = r[["retail_share", "unsecured_wholesale_share", "secured_share", "additional_requirements_share", "other_share"]]
    assert shares.sum() == pytest.approx(1.0)


# ---- 7 category II
def test_category2_shortfall(built):
    c = built["category2_shortfall"]
    r = c[c.quarter_label == "4Q25"].iloc[0]
    assert r.hqla_w_usd_bn == pytest.approx(118.656) and r.tnco_usd_bn == pytest.approx(131.123)
    assert r.hqla_minus_1p00_tnco_usd_bn == pytest.approx(118.656 - 131.123)
    assert r.hqla_minus_0p85_tnco_usd_bn == pytest.approx(118.656 - 0.85 * 131.123)
    assert r.shortfall_alpha100_usd_bn == pytest.approx(12.467)
    assert r.shortfall_alpha085_usd_bn == 0.0
    assert r.lcr_alpha085_pct == pytest.approx(106.5, abs=0.06)   # published LCR, rounded
    q = pd.read_csv(OUT / "usb_lcr_quarterly.csv")
    assert np.allclose(c.lcr_alpha085_pct.round(1), q.avg_lcr_pct, atol=0.11)
