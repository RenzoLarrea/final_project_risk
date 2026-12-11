"""Tests for the whole-bank EVE assumptions file and the balance-sheet input builder (phase 1, step 1a).

No EVE result is computed or tested here. The builder reads the provenance CSV
(usb_eve_inputs_2026-12-11.csv) by exact item text, checks reconciliations, and
re-checks every Call Report cell against the cited PDF page.
"""
import math
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import assets  # noqa: E402
import eve_inputs as ei  # noqa: E402

DATES = ("2025-12-31", "2026-06-30", "2026-09-30")


@pytest.fixture(scope="module")
def A():
    return ei.load_assumptions()


@pytest.fixture(scope="module")
def inputs():
    return ei.build_inputs()


# ---------- assumptions file ----------
def test_assumptions_columns_and_labels(A):
    assert {"line_key", "category", "low", "base", "high", "basis", "source", "page", "note"} <= set(A.columns)
    assert set(A.basis) <= {"cited", "ASSUMPTION"}
    assert A.line_key.is_unique
    assert (A.source.str.len() > 0).all()
    cited = A[A.basis == "cited"]
    assert (cited.page.str.len() > 0).all(), "a cited row needs a page"


def test_assumption_ranges_present_for_assumptions(A):
    """Numeric ASSUMPTION rows that carry a band must have low <= base <= high; rows without a band say so."""
    for _, r in A[(A.basis == "ASSUMPTION") & A.base.map(ei.is_num)].iterrows():
        if ei.is_num(r.low) and ei.is_num(r.high):
            assert float(r.low) <= float(r.base) <= float(r.high), r.line_key


def test_mbs_constants_match_model_spec_A17(A):
    assert float(ei.get(A, "mbs_rmbs_dur")) == assets.FUSTER_RMBS[0]
    assert float(ei.get(A, "mbs_rmbs_conv")) == assets.FUSTER_RMBS[1]
    assert float(ei.get(A, "mbs_conv_units")) == assets.MBS_CONV_UNITS


def test_shock_sizes_match_model(A):
    got = {k: float(ei.get(A, f"shock_{k}")) for k in ("parallel", "short", "long")}
    assert got == assets.SIZES


def test_basel_multipliers(A):
    g = {s: float(ei.get(A, f"cpr_mult_{s}")) for s in ei.SCENARIOS}
    assert g == {"parallel_up": 0.8, "parallel_down": 1.2, "steepener": 0.8, "flattener": 1.2, "short_up": 0.8, "short_down": 1.2}
    u = {s: float(ei.get(A, f"td_mult_{s}")) for s in ei.SCENARIOS}
    assert u == {"parallel_up": 1.2, "parallel_down": 0.8, "steepener": 0.8, "flattener": 1.2, "short_up": 1.2, "short_down": 0.8}


def _eff(A, product, seg, case, u):
    core, life = ei.nmd_params(A, product, seg, case, u)
    return core * life


@pytest.mark.parametrize("u", [0.0, 0.2, 0.55, 1.0])
def test_every_in_band_nmd_case_within_basel_caps(A, u):
    """Lead rule 2026-12-11: every low/base/high deposit case stays within SRP31 Table 4; LOW <= BASE <= HIGH in effective life."""
    caps = ei.nmd_caps(A)
    assert caps == {"retail_trans": (0.90, 5.0), "retail_nontrans": (0.70, 4.5), "wholesale": (0.50, 4.0)}
    for product in ei.NMD_PRODUCTS:
        for seg in ("retail", "wholesale"):
            core_cap, life_cap = caps[ei.nmd_category(A, product, seg)]
            for case in ("low", "base", "high"):
                core, life = ei.nmd_params(A, product, seg, case, u)
                assert 0 <= core <= core_cap + 1e-12
                assert 0 < life <= life_cap + 1e-12
            assert _eff(A, product, seg, "low", u) <= _eff(A, product, seg, "base", u) + 1e-12
            assert _eff(A, product, seg, "base", u) <= _eff(A, product, seg, "high", u) + 1e-12


def test_high_is_the_caps_and_base_is_the_midpoint(A):
    caps = ei.nmd_caps(A)
    for product in ei.NMD_PRODUCTS:
        for seg in ("retail", "wholesale"):
            cap_core, cap_life = caps[ei.nmd_category(A, product, seg)]
            assert ei.nmd_params(A, product, seg, "high", 0.4) == (cap_core, cap_life)
            lo, hi = ei.nmd_params(A, product, seg, "low", 0.4), ei.nmd_params(A, product, seg, "high", 0.4)
            ba = ei.nmd_params(A, product, seg, "base", 0.4)
            assert ba == pytest.approx(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2))
    assert "midpoint rule" in A[A.line_key == "nmd_rule"].iloc[0].base


def test_low_case_uninsured_is_noncore_and_life_is_occ_p25_clipped(A):
    u = 0.5
    assert ei.nmd_params(A, "mm", "retail", "low", u) == pytest.approx((0.70 * 0.5, 4.40))     # OCC MMDA p25 4.40 < cap 4.5
    assert ei.nmd_params(A, "intchk", "retail", "low", u) == pytest.approx((0.90 * 0.5, 4.80))
    assert ei.nmd_params(A, "sav", "retail", "low", u) == pytest.approx((0.70 * 0.5, 4.5))     # p25 4.63 > cap -> cap
    assert ei.nmd_params(A, "nib", "retail", "low", u) == pytest.approx((0.90 * 0.5, 5.0))     # p25 5.26 > cap -> cap
    assert ei.nmd_params(A, "mm", "wholesale", "low", u) == pytest.approx((0.50 * 0.5, 4.0))   # p25 above wholesale cap
    assert ei.nmd_params(A, "mm", "retail", "low", 1.0)[0] == 0.0   # all uninsured: nothing core


def test_beyond_caps_is_separate_and_labeled(A):
    row = A[A.line_key == "beyond_caps_life"].iloc[0]
    assert float(row.base) == 10.0
    assert "beyond" in row.note.lower() and "separate" in row.note.lower()
    assert float(row.base) > max(l for _, l in ei.nmd_caps(A).values())
    core, life = ei.nmd_params(A, "mm", "retail", "beyond", 0.4)
    assert life == 10.0 and core == ei.nmd_params(A, "mm", "retail", "base", 0.4)[0]


def test_swap_band_uses_31_dec_2025_information_only(A):
    r = A[A.line_key == "sw_fv_payfixed_mat"].iloc[0]
    assert (float(r.low), float(r.base), float(r.high)) == (4.0, 5.5, 5.8)
    assert "6.3" not in r.source and "Jun 2026" not in r.source


def test_base_placement_is_par_bond_and_bullet_is_sensitivity(A):
    assert "par-bond" in get_note(A, "placement_rule") and "SENSITIVITY case bullet" in get_note(A, "placement_rule")
    assert "dur_par" not in set(A.line_key) | {k.split(".")[-1] for k in A.line_key}


def get_note(A, key):
    return A[A.line_key == key].iloc[0].note


def test_exclusions_listed(A):
    keys = set(A.line_key)
    for k in ("excl_equity", "excl_nonrate_assets", "excl_options", "excl_customer_derivs", "excl_futures_forwards"):
        assert k in keys


def test_cases_cover_all_bands(A):
    cases = {k[len("case."):] for k in A.line_key if k.startswith("case.")}
    assert {"base", "map_b", "map_c", "nmd_low", "nmd_high", "beyond_caps_10y", "mbs_conv0", "mbs_dur_low", "mbs_dur_high", "cpr_low", "cpr_high",
            "td_low", "td_high", "swap_low", "swap_high", "bullet", "gt15_low", "gt15_high"} <= cases


def test_no_result_columns_in_assumptions(A):
    assert not any("eve" in c.lower() and "loss" in c.lower() for c in A.columns)


# ---------- input table ----------
def test_entity_column_and_proxy_labels(inputs):
    assert "entity" in inputs.columns
    assert set(inputs.entity) <= {"USBNA", "USB consolidated"}
    cons = inputs[inputs.entity == "USB consolidated"]
    assert cons.basis.isin(["consolidated proxy", "GAP"]).all()
    assert (inputs[inputs.entity == "USBNA"].basis != "consolidated proxy").all()
    assert (inputs[(inputs.entity == "USB consolidated") & (inputs.basis == "consolidated proxy")].role.isin(["proxy", "hedge"])).all()


def test_tier1_usbna(inputs):
    t = inputs[inputs.line_key == "tier1"].set_index("date").amount_usd_bn
    assert t["2025-12-31"] == assets.T1_USBNA
    assert t["2026-06-30"] == pytest.approx(63.189592) and t["2026-09-30"] == pytest.approx(63.998634)


@pytest.mark.parametrize("d", DATES)
def test_loan_buckets_reconcile_to_rc_c_total(inputs, d):
    x = inputs[inputs.date == d]
    s = x[x.line_key.isin(["loan_res_first", "loan_other"])].amount_usd_bn.sum()
    tot = x[x.line_key == "loan_total_rcc"].amount_usd_bn.iloc[0]
    assert abs(s - tot) / tot < 0.005   # nonaccrual excluded from the repricing memoranda (form note)


@pytest.mark.parametrize("d", DATES)
def test_time_deposit_buckets_equal_size_totals(inputs, d):
    x = inputs[inputs.date == d]
    assert x[x.line_key == "td_le250"].amount_usd_bn.sum() + x[x.line_key == "td_gt250"].amount_usd_bn.sum() == pytest.approx(
        x[x.line_key == "td_size_total"].amount_usd_bn.sum(), abs=0.002)


@pytest.mark.parametrize("d", DATES)
def test_borrowing_buckets_equal_item_16(inputs, d):
    x = inputs[inputs.date == d]
    assert x[x.line_key.isin(["borrow_fhlb", "borrow_other"])].amount_usd_bn.sum() == pytest.approx(
        x[x.line_key == "borrow_item16"].amount_usd_bn.iloc[0], abs=0.002)


@pytest.mark.parametrize("d", DATES)
def test_deposit_products_sum_to_domestic_total(inputs, d):
    x = inputs[inputs.date == d]
    nmd = x[x.line_key.str.startswith("nmd_")].amount_usd_bn.sum()
    td = x[x.line_key == "td_size_total"].amount_usd_bn.sum()
    tot = x[x.line_key == "dep_total"].amount_usd_bn.iloc[0]
    assert nmd + td == pytest.approx(tot, abs=1e-9)
    assert (x[x.line_key.str.startswith("nmd_")].amount_usd_bn > 0).all()


def test_gaps_are_explicit_not_silent(inputs):
    g = inputs[inputs.basis == "GAP"]
    assert g.amount_usd_bn.isna().all()
    assert set(g.date) == {"2026-06-30"}      # only the 30 Jun 2026 securities buckets and swaps are not in the provenance CSV
    nong = inputs[inputs.basis != "GAP"]
    assert nong.amount_usd_bn.notna().all()


def test_every_row_has_source_and_page(inputs):
    assert (inputs.source.str.len() > 0).all() and (inputs.page.str.len() > 0).all()


def test_provenance_rows_exist(inputs):
    prov = ei.load_provenance()
    p = inputs[inputs.prov_row >= 0].prov_row.astype(int)
    assert p.isin(prov.index).all()


def test_missing_cell_raises():
    with pytest.raises(KeyError):
        ei.lookup(ei.load_provenance(), "no such item")


def test_deposit_mapping_shares(inputs):
    m = ei.deposit_mapping(inputs, ei.load_assumptions())
    assert set(m.case) == {"a", "b", "c"}
    assert ((m.wholesale_share >= 0) & (m.wholesale_share <= 1)).all()
    a = m[(m.case == "a") & (m.date == "2025-12-31")].wholesale_share.unique()
    assert len(a) == 1 and a[0] == pytest.approx(272.873 / (272.873 + 220.684 + 2.619 + 12.942))
    b = m[(m.case == "b") & (m.date == "2025-12-31")].set_index("product").wholesale_share
    assert b["sav"] == pytest.approx(1 - 64.196655 / 65.7328) and b["nib"] == pytest.approx(a[0])


def test_uninsured_share_and_nmd_band_table(inputs):
    u = ei.uninsured_share(inputs)
    assert ((u > 0) & (u < 1)).all() and set(u.index) == set(DATES)
    t = ei.nmd_band_table(inputs, ei.load_assumptions())
    assert {"date", "case", "category", "core_share", "core_life", "effective_life"} <= set(t.columns)
    for d in DATES:
        for cat in ("retail_trans", "retail_nontrans", "wholesale"):
            e = t[(t.date == d) & (t.category == cat)].set_index("case").effective_life
            assert e["low"] <= e["base"] <= e["high"]
            assert e["beyond"] > e["base"]


def test_call_report_cells_match_pdf_pages():
    """Independent check: every Call Report amount used appears on the cited PDF page."""
    bad = ei.verify_call_report_cells()
    assert bad == [], bad[:5]
