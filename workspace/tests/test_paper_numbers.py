"""Tests for paper_numbers.py: registry values equal CSV cells; formatting; selectors; derived values."""
import math
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "workspace" / "scripts"))
import paper_numbers as pn

OUT = ROOT / "workspace" / "outputs"


@pytest.fixture(scope="module")
def reg():
    return {e.key: e for e in pn.build_registry(OUT)}


# ---- formatting
def test_format_decimals_and_percent():
    assert pn.fmt_value(2.33300200, "d3") == "2.333"
    assert pn.fmt_value(0.0491401, "d4") == "0.0491"
    assert pn.fmt_value(0.0373, "pct2") == "3.73"
    assert pn.fmt_value(0.0373, "usd3") == "0.037"


def test_format_negate_and_nan():
    assert pn.fmt_value(-0.7284, "-d3") == "0.728"
    assert pn.fmt_value(-0.14651, "-pct2") == "14.65"
    assert pn.fmt_value(float("nan"), "d3") == "n/a"


def test_format_matches_python_fstring_rounding():
    for v in (2.0005, 0.0625, 2.2698320545, 1.0005):
        assert pn.fmt_value(v, "d3") == f"{v:.3f}"      # same rule as s4_tables.py


def test_format_unknown_raises():
    with pytest.raises(ValueError):
        pn.fmt_value(1.0, "x3")


# ---- selectors
def test_select_cell_exact_one_row():
    df = pd.DataFrame({"a": ["x", "y"], "b": [1.0, 2.0], "c": [10, 20]})
    assert pn.select_cell(df, "a=y", "c") == 20
    assert pn.select_cell(df, "b=1", "c") == 10


def test_select_cell_blank_means_nan_and_startswith():
    df = pd.DataFrame({"theta": [float("nan"), 1.0], "lab": ["all_x (u)", "mix (u)"], "v": [1, 2]})
    assert pn.select_cell(df, "theta=", "v") == 1
    assert pn.select_cell(df, "lab^=mix", "v") == 2


def test_select_cell_string_theta_none():
    df = pd.DataFrame({"theta": ["none", "1"], "v": [5, 6]})
    assert pn.select_cell(df, "theta=none", "v") == 5
    assert pn.select_cell(df, "theta=1", "v") == 6


def test_select_cell_zero_or_many_rows_fails():
    df = pd.DataFrame({"a": ["x", "x"], "v": [1, 2]})
    with pytest.raises(ValueError):
        pn.select_cell(df, "a=x", "v")
    with pytest.raises(ValueError):
        pn.select_cell(df, "a=z", "v")


def test_select_cell_value_may_contain_equals():
    df = pd.DataFrame({"variant": ["single bucket M_T=2y", "b"], "v": [1, 2]})
    assert pn.select_cell(df, "variant=single bucket M_T=2y", "v") == 1


# ---- registry equals CSV cells
def test_registry_values_equal_csv_cells(reg):
    fb = pd.read_csv(OUT / "frontier_base.csv")
    r = fb[(fb.cap_pct_tier1 == 5.0) & fb.theta.isna()].iloc[0]
    assert reg["frontier.base.income.cap5"].value == r.income
    assert reg["frontier.base.w_reserves.cap5"].value == r.w_reserves
    assert reg["frontier.base.shadow_cap.cap5"].value == r.shadow_cap
    fs = pd.read_csv(OUT / "frontier_switches.csv")
    r = fs[(fs.variant == "V1") & (fs.cap_pct_tier1 == 5.0) & fs.theta.isna()].iloc[0]
    assert reg["switch.V1.income.cap5"].value == r.income
    assert reg["switch.V1.w_treasuries_10y.cap5"].value == r.w_treasuries_10y
    rm = pd.read_csv(OUT / "reported_mix.csv")
    assert reg["reported_mix.gap_pct.base"].value == rm.iloc[0].gap_pct_nocov
    lq = pd.read_csv(OUT / "usb_lcr_quarterly.csv")
    assert reg["lcr.published_4q25"].value == lq[lq.quarter_end == "2025-12-31"].iloc[0].avg_lcr_pct
    rp = pd.read_csv(OUT / "replay_results.csv")
    r = rp[(rp.set == "frozen_loss_cap") & (rp.cap_pct_tier1 == 5.0) & (rp.window == "oil_feb27_jun30")].iloc[0]
    assert reg["replay.oil.net.cap5"].value == r.total_return_usd_bn
    r = rp[rp.label.str.startswith("all_bills") & (rp.window == "oil_feb27_jun30")].iloc[0]
    assert reg["replay.oil.net.all_bills"].value == r.total_return_usd_bn


def test_every_csv_entry_reproduces_from_its_source(reg):
    """Each entry that cites a CSV reselects the same cell (scaled) from its own source_file/selector/column."""
    n = 0
    for e in reg.values():
        if "/" in e.source_file or not e.source_file.endswith(".csv"):
            continue
        df = pd.read_csv(OUT / e.source_file)
        v = pn.select_cell(df, e.selector, e.column) * e.scale
        assert (math.isnan(v) and math.isnan(e.value)) or v == e.value, e.key
        n += 1
    assert n > 150


def test_5pct_cap_is_not_the_3p5_row(reg):
    fb = pd.read_csv(OUT / "frontier_base.csv")
    assert reg["frontier.base.income.cap5"].value != fb[(fb.cap_pct_tier1 == 3.5) & fb.theta.isna()].iloc[0].income


def test_keys_unique_and_nonempty():
    es = pn.build_registry(OUT)
    keys = [e.key for e in es]
    assert len(keys) == len(set(keys)) > 250
    assert all(e.source_file and e.selector is not None for e in es)


# ---- derived values are computed
def test_derived_slopes(reg):
    d = reg["frontier.base.income_per_cap_point"].value
    assert d == pytest.approx((reg["frontier.base.income.cap15"].value - reg["frontier.base.income.cap0"].value) / 15)
    assert 0.028 < d < 0.030
    m = reg["frontier.base.reserves_moved_per_cap_point"].value
    assert m == pytest.approx((reg["frontier.base.w_reserves.cap0"].value - reg["frontier.base.w_reserves.cap15"].value) / 15)
    assert 3.9 < m < 4.1
    assert reg["frontier.base.income_per_cap_point"].source_file == "derived"


def test_derived_difference_and_error(reg):
    assert reg["switch.V0_minus_V1.income.cap5"].value == pytest.approx(
        reg["switch.V0.income.cap5"].value - reg["switch.V1.income.cap5"].value)
    e = reg["replay.oil.pred_err_pct.cap5"].value
    assert 1.9 < e < 2.1


def test_lcr_range_and_filing_constants(reg):
    assert reg["lcr.min_avg"].value == 106.5 and reg["lcr.max_avg"].value == 109.4
    assert reg["filing.tier1_consol"].value == 58.917
    assert reg["lcr.4q25.hqla_w"].value == pytest.approx(118.656)
    assert reg["curve.2025-12-31.10y"].value == pytest.approx(0.0418)
    assert reg["usb.nii_sens_4q25.m200"].value == -1.83


# ---- CSV output
def test_write_csv_columns_and_roundtrip(tmp_path, reg):
    p = tmp_path / "paper_numbers.csv"
    pn.write_csv(list(reg.values()), p)
    df = pd.read_csv(p, keep_default_na=False)
    assert list(df.columns) == ["key", "value", "formatted", "source_file", "selector", "column"]
    assert len(df) == len(reg)
    row = df[df.key == "frontier.base.income.cap5"].iloc[0]
    assert float(row.value) == reg["frontier.base.income.cap5"].value
    assert row.formatted == "2.333"


def test_nan_entry_formats_na(reg):
    assert reg["switch.V1.income.cap3"].formatted == "n/a"


def test_reinvest_best_coverage_is_9964(reg):
    assert reg["switch.reinvest.max_sc_min_m1_pct"].formatted == "99.64"
    assert reg["reported_mix.sc_min_m1_pct.base"].formatted == "99.89"


# ---- review_metrics keys (2026-12-07 reporting additions)
def test_review_keys_equal_csv_cells(reg):
    rp = pd.read_csv(OUT / "repositioning.csv")
    r = rp[(rp.variant == "V0") & rp.theta.isna() & (rp.cap_pct_tier1 == 5.0)].iloc[0]
    assert reg["review.repos.V0.earnback_book.cap5"].value == r.earnback_book_years
    assert reg["review.repos.V0.loss_pct_cet1.cap5"].value == r.loss_pct_cet1
    assert reg["review.repos.V0.earnback_book.cap5"].source_file == "repositioning.csv"
    w = pd.read_csv(OUT / "replay_windows.csv")
    g = w[(w.variant == "V1") & (w.cap_pct_tier1 == 5.0) & (w.window == "full_dec31_jun30")].iloc[0]
    assert reg["review.rank.full.V1.cap5"].value == g["rank"]
    assert reg["review.rank.full.x0"].value == w[(w.subject == "reported_mix") & (w.window == "full_dec31_jun30")].iloc[0]["rank"]
    c = pd.read_csv(OUT / "category2_shortfall.csv")
    assert reg["review.cat2.4q25.gap_alpha100_usd_bn"].value == c[c.quarter_label == "4Q25"].iloc[0].hqla_minus_1p00_tnco_usd_bn
    assert reg["review.cat2.3q26.gap_alpha100_usd_bn"].value < 0
    assert reg["review.funding.4q25.unsecured_wholesale_share"].value == pytest.approx(69.197 / 140.824)
    assert reg["review.dur.x0"].value == pytest.approx(
        pd.read_csv(OUT / "pool_duration.csv").query("variant == 'x0'").pool_mod_duration_years.iloc[0])


def test_review_derived_ratio_not_typed(reg):
    assert reg["review.cet1_usd_bn"].value == 51.665
    assert reg["review.cet1_usd_bn"].source_file == "workspace/scripts/review_metrics.py"


# ---- draft-3 keys (bucket earn-back, pro forma CET1, uninsured share, hedged band, m*, drift, reset, tr_static, X13 link)
def _cell(name, **kw):
    d = pd.read_csv(OUT / name)
    for k, v in kw.items():
        d = d[d[k] == v]
    assert len(d) == 1
    return d.iloc[0]


def test_draft3_bucket_and_tranche_keys(reg):
    r = _cell("bucket_earnback.csv", section="bucket", bucket="1-5y")
    assert reg["review.bucket.1_5y.earnback"].value == r.earnback_years
    assert reg["review.bucket.1_5y.earnback_cost_basis"].value == r.earnback_cost_basis_years
    assert reg["review.bucket.1_5y.loss_pct_cost"].formatted == "2.30"
    assert reg["review.bucket.total.loss"].formatted == "1.328"
    t = _cell("bucket_earnback.csv", section="tranche_lowest_earnback_first", bucket="1-5y")
    assert reg["review.tranche.lowest_earnback_first.step2_1_5y.cum_earnback"].value == t.cum_earnback_years
    assert reg["review.tranche.lowest_earnback_first.step2_1_5y.cet1_t0"].formatted == "10.65"
    assert reg["review.tranche.lowest_book_yield_first.step2_5_10y.cum_loss"].formatted == "0.854"


def test_draft3_pro_forma_keys(reg):
    assert reg["review.cet1.unadjusted.t0"].formatted == "10.75"
    assert reg["review.cet1.full_sale_model_pool.chg_bp_t0"].value == _cell(
        "pro_forma_cet1.csv", scenario="full_sale_model_pool").change_bp_t0
    assert reg["review.cet1.full_sale_x13_line.chg_bp_t21"].formatted == "-21.8"
    assert reg["review.cet1.bucket_1_5y.chg_bp_t0"].formatted == "-9.9"
    assert reg["review.cet1.cum_lowest_earnback_first.step2.t21"].formatted == "10.67"


def test_draft3_uninsured_keys(reg):
    assert reg["review.uninsured.share_2q26"].value == _cell("uninsured_share.csv", date="2026-06-30").uninsured_share * 1
    assert reg["review.uninsured.change_pp"].formatted == "0.89"
    assert reg["review.uninsured.usd_bn_4q25"].formatted == "275.369"


def test_draft3_hedged_band_keys(reg):
    r = _cell("hedged_share_band.csv", placement="base_5y", floating_proxy="bills", hedged_share=1.0)
    assert reg["review.hedge.base_5y.bills.h100.worst_loss_pct_tier1"].value == r.worst_loss_pct_tier1
    assert reg["review.hedge.base_5y.bills.h100.capped"].value == 1.0
    assert reg["review.hedge.base_5y.bills.h100.attributed_usd_bn"].formatted == "20.647"
    assert reg["review.hedge.base_5y.bills.h0.tr_fwd"].formatted == "2.193"
    assert reg["review.hedge.base_5y.bills.h50.worst_loss_pct_tier1"].formatted == "1.31"


def test_draft3_mstar_drift_reset_static_link_keys(reg):
    assert reg["review.mstar.base_5y.m_star"].formatted == "0.9989"
    assert reg["review.mstar.m_star_0"].formatted == "1.0602"
    assert reg["review.mstar.all_10y.below_1"].value == 1.0
    assert reg["review.drift.base_5y.2026-06-30.repriced.worst_loss_pct_tier1"].formatted == "2.74"
    assert reg["review.drift.base_5y.2026-06-30.repriced.chg_duration"].formatted == "-0.15"
    assert reg["review.drift.base_5y.2025-12-31.duration"].formatted == "1.49"
    assert reg["review.reset.base_5y.full.tr_fwd_reset"].value == pytest.approx(0.718525, abs=1e-6)
    assert reg["review.reset.base_5y.full.book_pnl_year1"].formatted == "-0.747"
    assert reg["review.reset.all_10y.loss_over_pv_shortfall"].formatted == "0.39"
    assert reg["review.static.V0.cap5.tr_static"].value == _cell(
        "tr_static_vs_fwd.csv", variant="V0", cap_pct_tier1=5.0).tr_static
    assert reg["review.static.x0.accrual"].formatted == "2.245"
    assert reg["review.link.fv_memo_ratio"].formatted == "0.718"


# ---- MBS extension keys (model_spec 13)
def test_mbs_keys_equal_csv_cells(reg):
    s = pd.read_csv(OUT / "mbs_summary.csv")
    r = s[(s.variant == "M0") & s.theta.isna() & (s.cap_pct_tier1 == 5)].iloc[0]
    assert reg["mbs.M0.cap5.gain"].value == pytest.approx(r["income_gain"])
    assert reg["mbs.M0.cap5.lcr_pct"].formatted == f"{100 * r['lcr']:.2f}"
    assert reg["mbs.x0.mbs_worst_loss_pct_tier1"].value == pytest.approx(r["x0_mbs_worst_loss_pct_tier1"])
    rs = pd.read_csv(OUT / "mbs_replay_summary.csv")
    q = rs[(rs.panel == "2026") & (rs.window == "oil_feb27_jun30") & (rs.variant == "M0") & rs.theta.isna() & (rs.cap_pct_tier1 == 5)].iloc[0]
    assert reg["mbs.r26.oil.M0.cap5.net_minus_x0"].value == pytest.approx(q["net_minus_x0_usd_bn"])
    assert reg["mbs.r26.oil.M0.cap5.pred_over_realized"].value == pytest.approx(q["predicted_dpv_mbs_usd_bn"] / q["mtm_mbs_usd_bn"])
    t = pd.read_csv(OUT / "mbs_replay_tr_basis.csv")
    u = t[(t.panel == "2023_curve_only") & (t.window == "stress_feb28_mar31") & (t.variant == "M_BUY") & (t.cap_pct_tier1 == 10)].iloc[0]
    assert reg["mbs.tr.r23.stress.M_BUY.cap10.net_minus_x0"].value == pytest.approx(u["net_minus_x0_tr_usd_bn"])


def test_mbs_frontier_aggregates_and_dividend_gap(reg):
    fr = pd.read_csv(OUT / "frontier_mbs.csv")
    assert reg["mbs.frontier.n_infeasible"].value == (fr.status == "infeasible").sum()
    assert reg["mbs.frontier.min_lcr_pct"].value == pytest.approx(fr.loc[fr.status != "infeasible", "lcr"].min())
    d = pd.read_csv(OUT / "mbs_dividend_check.csv")
    f = d[(d.panel == "2026") & (d.window == "full_dec31_jun30")].iloc[0]
    assert reg["mbs.div.full.gap_usd_bn"].value == pytest.approx(f["accrual_usd_bn_on_x0_mbs"] - f["dividends_usd_bn_on_x0_mbs"])
    assert reg["mbs.div.full.annualized_yield_pct"].value == pytest.approx(f["dividend_yield_window"] / f["tau"])
    assert reg["mbs.pool.afs_mbs_fv_usd_bn"].value == pytest.approx(45.752)


def test_mbs_keys_unique_and_not_nan_except_declared(reg):
    ks = [k for k in reg if k.startswith("mbs.")]
    assert len(ks) > 150
    nan = [k for k in ks if math.isnan(reg[k].value)]
    assert nan == [] or nan == ["mbs.M0.min_cap_keeps_all_mbs"]


def test_bills_keys(reg):
    d = pd.read_csv(OUT / "x0_bills_cap.csv")
    r = d[(d.bill_case == "x13_le1y_fv") & (d.placement == "base_5y")].iloc[0]
    assert reg["bills.base_5y.x13_le1y_fv.worst_loss_pct_tier1"].value == pytest.approx(r.worst_loss_pct_tier1)
    assert reg["bills.base_5y.x13_le1y_fv.m_star"].value == pytest.approx(r.m_star)
    assert reg["bills.base_5y.no_bills.gap_usd_bn"].value == pytest.approx(
        d[(d.bill_case == "no_bills") & (d.placement == "base_5y")].gap_usd_bn.iloc[0])
    assert len([k for k in reg if k.startswith("bills.")]) >= 3 * 3 * 8


def test_mbshedge_nii_gate_keys(reg):
    b = pd.read_csv(OUT / "mbs_hedged_band.csv")
    r = b[(b.placement == "base_5y") & (b.attribution == "mbs") & (b.floating_proxy == "bills") & (b.hedged_share == 0.5)].iloc[0]
    assert reg["mbshedge.base_5y.mbs.bills.h50.worst_loss_pct_tier1"].value == pytest.approx(r.worst_loss_pct_tier1)
    assert reg["mbshedge.base_5y.mbs.bills.h50.ratio"].value == pytest.approx(r.ratio_to_treasury_pool_unhedged)
    assert reg["mbshedge.base_5y.mbs.bills.h0.worst_loss_pct_tier1"].value == pytest.approx(12.037074171446223)
    assert reg["mbshedge.ref.treasury_pool_pct"].value == pytest.approx(3.032211058932007)
    s = pd.read_csv(OUT / "mbs_hedged_band_summary.csv")
    x = s[(s.variant == "M_Dp1") & (s.hedged_share == 1.0)].iloc[0]
    assert reg["mbshedge.a17.M_Dp1.h100.mbs_only_pct"].value == pytest.approx(x.mbs_only_worst_loss_pct_tier1)
    g = pd.read_csv(OUT / "income_gap_share.csv").set_index("case")
    assert reg["nii.gap.base_frontier_x0_5y.pct"].value == pytest.approx(g.loc["base_frontier_x0_5y", "gap_pct_of_nii"])
    assert reg["nii.gap.bills_capped_x13_le1y_5y.usd_bn"].value == pytest.approx(g.loc["bills_capped_x13_le1y_5y", "gap_usd_bn"])
    assert reg["nii.gap.mbs_aware_M0_cap5.pct"].value < 0
    e = pd.read_csv(OUT / "gate_2q26.csv")
    j = e[(e.section == "bucket") & (e.as_of == "2026-06-30") & (e.bucket == "1-5y")].iloc[0]
    assert reg["gate26.jun.1_5y.earnback"].value == pytest.approx(j.earnback_years)
    assert reg["gate26.jun.1_5y.pass_3_0"].value == 0 and reg["gate26.jun.1_5y.pass_3_5"].value == 1
    assert reg["gate26.ctx.sales_1h26"].value == pytest.approx(8.146)
    assert len([k for k in reg if k.startswith("mbshedge.")]) > 100
