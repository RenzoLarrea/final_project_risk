import csv
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from extract_lcr import extract_lcr, main  # noqa: E402

DIR = Path(__file__).resolve().parents[2] / "inputs" / "bank_filings"
QUARTERS = [f"{q}Q{y}" for y in (24, 25, 26) for q in (1, 2, 3, 4)][:11]
PATHS = [DIR / f"US-Bank-Public-LCR-Disclosure-{q}.pdf" for q in QUARTERS]


def test_4q25_known_values():
    d = extract_lcr(str(DIR / "US-Bank-Public-LCR-Disclosure-4Q25.pdf"))
    assert d["quarter_end"] == "2025-12-31"
    assert d["row_1_unweighted"] == 120443
    assert d["row_1_weighted"] == 118656
    assert d["row_2_unweighted"] == 108529
    assert d["row_32_weighted"] == 131123
    assert d["outflow_adjustment_pct"] == 85
    assert d["row_34_weighted"] == 111455
    assert d["lcr_pct"] == 106.5
    assert d["row_19_weighted"] == 140824
    assert d["avg_lcr_prior_quarter_pct"] == 107.3
    assert d["page_of_table"] == 4


@pytest.mark.parametrize("path", PATHS, ids=QUARTERS)
def test_lcr_consistency(path):
    d = extract_lcr(str(path))
    assert abs(d["row_29_weighted"] / d["row_34_weighted"] * 100 - d["lcr_pct"]) <= 0.1
    assert abs(d["row_32_weighted"] * d["outflow_adjustment_pct"] / 100 - d["row_34_weighted"]) <= 1
    assert d["row_1_weighted"] == d["row_29_weighted"]
    assert d["avg_lcr_pct"] == d["lcr_pct"]


def test_all_eleven_files_parse():
    assert len(PATHS) == 11 and all(p.exists() for p in PATHS)
    ends = [extract_lcr(str(p))["quarter_end"] for p in PATHS]
    assert len(set(ends)) == 11 and ends == sorted(ends)


def test_main_writes_csv(tmp_path, monkeypatch):
    out = tmp_path / "o.csv"
    main(str(out))
    rows = list(csv.DictReader(out.open()))
    assert len(rows) == 11
    assert rows[0]["source"].endswith("1Q24.pdf") and rows[0]["page"]


# ---- 2022-23 disclosures (new file; values read from pdftotext of each PDF) ----
from extract_lcr import QUARTERS_2022_23, main_2022_23  # noqa: E402

# quarter: (quarter_end, row29 HQLA, row32 TNCO, row34 adj. TNCO, lcr_pct)
PRINTED_2022_23 = {
    "3Q22": ("2022-09-30", 120097, 116913, 99376, 120.9),
    "4Q22": ("2022-12-31", 126134, 121588, 103350, 122.1),
    "1Q23": ("2023-03-31", 125147, 124339, 105689, 118.4),
    "2Q23": ("2023-06-30", 117804, 118544, 100762, 117.0),
}


def test_quarters_2022_23_list_and_existing_untouched():
    from extract_lcr import QUARTERS
    assert QUARTERS_2022_23 == list(PRINTED_2022_23)
    assert len(QUARTERS) == 11 and QUARTERS[0] == "1Q24"


@pytest.mark.parametrize("q", list(PRINTED_2022_23))
def test_2022_23_printed_values(q):
    end, hqla, tnco, adj, lcr = PRINTED_2022_23[q]
    d = extract_lcr(str(DIR / f"US-Bank-Public-LCR-Disclosure-{q}.pdf"))
    assert d["quarter_end"] == end
    assert d["row_29_weighted"] == hqla
    assert d["row_32_weighted"] == tnco
    assert d["row_34_weighted"] == adj
    assert d["lcr_pct"] == lcr
    assert d["outflow_adjustment_pct"] == 85
    # rows 1-28 (two amounts each) and 29-34 all parsed
    for n in range(1, 29):
        assert f"row_{n}_unweighted" in d and f"row_{n}_weighted" in d
    for n in range(29, 33):
        assert f"row_{n}_weighted" in d
    # internal consistency, within rounding of the printed one-decimal ratio
    assert abs(d["row_29_weighted"] / d["row_34_weighted"] * 100 - d["lcr_pct"]) <= 0.1
    assert abs(d["row_32_weighted"] * 0.85 - d["row_34_weighted"]) <= 1
    assert d["avg_lcr_pct"] == d["lcr_pct"]
    # pre-2024 layout: row 29 is the post-cap HQLA, so it can sit below row 1
    assert d["row_29_weighted"] <= d["row_1_weighted"]


def test_2022_23_main_writes_separate_csv(tmp_path):
    out = tmp_path / "n.csv"
    main_2022_23(str(out))
    rows = list(csv.DictReader(out.open()))
    assert [r["quarter_end"] for r in rows] == [v[0] for v in PRINTED_2022_23.values()]
    assert rows[0]["source"].endswith("3Q22.pdf") and rows[0]["page"]
