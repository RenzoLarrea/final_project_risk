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
