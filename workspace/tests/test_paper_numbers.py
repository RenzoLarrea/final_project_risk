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
