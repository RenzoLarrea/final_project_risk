"""Tests for extract_rcb (Task 1 of the modeling build): RC-B holdings by type, quarterly."""
import re
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import extract_rcb as rcb  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
PDF = ROOT / "inputs" / "bank_filings"
QUARTERS = {"4Q25": "2025-12-31", "1Q26": "2026-03-31", "2Q26": "2026-06-30", "3Q26": "2026-09-30"}


@pytest.fixture(scope="module")
def df4q25():
    return rcb.extract_rcb(str(PDF / "USBNA-Call-Report-4Q25.pdf"))


def test_units_bn(df4q25):
    # Independent hand transcription of RC-B Memo 2.d (A248), USBNA 4Q25, PDF p.22
    # (usb_eve_inputs_2026-12-11.csv row 160): 3.390727 USD bn
    r = df4q25[df4q25["item"] == "M.2.d"]
    assert len(r) == 1
    assert abs(r["amount_usd_bn"].iloc[0] - 3.390727) < 1e-6
    # RC item 1.b interest-bearing balances 40,914,975 thousand
    res = df4q25[df4q25["category"] == "reserves"]
    assert abs(res["amount_usd_bn"].iloc[0] - 40.914975) < 1e-6


@pytest.mark.parametrize("q", list(QUARTERS))
def test_types_sum_to_total(q):
    d = rcb.extract_rcb(str(PDF / f"USBNA-Call-Report-{q}.pdf"))
    sec = d[d["portfolio"].isin(["HTM", "AFS"])]
    for (port, basis), g in sec.groupby(["portfolio", "basis"]):
        tot = g[g["category"] == "total"]["amount_usd_bn"].sum()
        parts = g[g["category"] != "total"]["amount_usd_bn"].sum()
        assert abs(parts - tot) < 0.001, (q, port, basis, parts, tot)
    assert set(d["portfolio"]) == {"HTM", "AFS", "n/a"}


def _rcb_pages():
    return rcb.rcb_pages(str(PDF / "USBNA-Call-Report-4Q25.pdf"))


def test_missing_item_raises():
    pages = _rcb_pages()
    # drop item 4.a.(2) (FNMA/FHLMC): mnemonics G304-G307
    cut = {p: re.sub(r"\bG30[4-7]\b", "", t) for p, t in pages.items()}
    with pytest.raises(ValueError, match="G304"):
        rcb.parse_rcb_pages(cut, "2025-12-31", "x.pdf")


def test_four_quarters():
    d = pd.read_csv(ROOT / "workspace" / "outputs" / "rcb_holdings.csv")
    assert sorted(d["quarter_end"].unique()) == sorted(QUARTERS.values())
    assert {"ust", "agency_debt", "mbs_gnma", "mbs_fnma_fhlmc", "mbs_other_pass", "cmo_agency",
            "cmbs_agency", "other", "total", "reserves"} <= set(d["category"])
    assert list(d.columns) == ["quarter_end", "item", "mnemonic", "category", "portfolio", "basis",
                               "amount_usd_bn", "source", "page"]


def test_negative_amount_parenthesised():
    assert rcb._to_thousands("(341,354)") == -341354
    assert rcb._to_thousands("19,537,017") == 19537017


def test_shift_trace_columns_and_no_h3():
    t = pd.read_csv(ROOT / "workspace" / "outputs" / "shift_trace.csv")
    assert len(t) == 3
    for c in ["d_mbs_gnma", "d_mbs_fnma_fhlmc", "d_ust", "d_reserves", "d_lcr_level1",
              "d_lcr_level2a_unweighted", "purchase_share", "entity_note"]:
        assert c in t.columns
    assert "h3_flag" not in t.columns  # the flag is a window-level result, in h3_summary.csv


# ---- H3 decision rule (team-confirmed 2026-12-11) ----
@pytest.mark.parametrize("main,upper,den,flag", [
    (0.3, 0.4, 10.0, "not_purchases"),
    (0.6, 0.9, 10.0, "purchases"),
    (0.5, 0.9, 10.0, "purchases"),            # >= 0.5 boundary
    (0.3, 0.5, 10.0, "inconclusive"),         # upper bound at 0.5 is not < 0.5
    (0.3, 1.7, 10.0, "inconclusive"),
    (-0.1, 0.2, 10.0, "not_purchases"),       # negative main share is < 0.5
    (0.0, 0.0, 0.0, "no_l2a_growth"),
    (0.0, 0.0, -2.0, "no_l2a_growth"),
])
def test_h3_flag_branches(main, upper, den, flag):
    assert rcb.h3_flag(main, upper, den) == flag


def test_10q_gross_purchases():
    p = rcb.gross_purchases_10q(str(PDF / "USB-10-Q-3Q26.htm"))
    assert p["htm_usd_bn"] == pytest.approx(1.523)
    assert p["afs_usd_bn"] == pytest.approx(16.036)
    assert p["total_usd_bn"] == pytest.approx(17.559)
    assert p["page"] == 34


def test_h3_summary_file():
    s = pd.read_csv(ROOT / "workspace" / "outputs" / "h3_summary.csv")
    assert len(s) == 1
    r = s.iloc[0]
    assert r["h3_flag"] == rcb.h3_flag(r["main_share"], r["upper_bound_share"], r["d_lcr_level2a_unweighted"])
    assert r["main_share"] == pytest.approx(r["d_mbs_fnma_fhlmc_amortized"] / r["d_lcr_level2a_unweighted"], abs=1e-5)
    assert r["upper_bound_share"] == pytest.approx(r["gross_purchases_usd_bn"] / r["d_lcr_level2a_unweighted"], abs=1e-5)
    for c in ["main_share_fv", "caveats", "purchases_source", "purchases_page"]:
        assert c in s.columns
    t = pd.read_csv(ROOT / "workspace" / "outputs" / "shift_trace.csv")
    assert "purchase_share_fv" in t.columns and "h3_flag" not in t.columns
