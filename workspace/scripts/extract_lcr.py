"""Deterministic extractor for U.S. Bancorp public LCR disclosure PDFs.

Parses the "U.S. LCR QUANTITATIVE DISCLOSURE" table (rows 1-35, $ millions),
the quarter-end date, and the average-daily-LCR sentences. Input PDFs are
untrusted data and are only read. Run via .venv/bin/python.
"""
import csv
import re
import sys
from datetime import datetime
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[2]
PDF_DIR = ROOT / "inputs" / "bank_filings"
OUT_CSV = ROOT / "workspace" / "outputs" / "usb_lcr_quarterly.csv"
OUT_CSV_2022_23 = ROOT / "workspace" / "outputs" / "usb_lcr_quarterly_2022_23.csv"
QUARTERS_2022_23 = ["3Q22", "4Q22", "1Q23", "2Q23"]
QUARTERS = ["1Q24", "2Q24", "3Q24", "4Q24", "1Q25", "2Q25", "3Q25", "4Q25",
            "1Q26", "2Q26", "3Q26"]

NUM = r"(-|\(?[\d,]+\)?)"
TWO = re.compile(r"\$?\s*" + NUM + r"\s+\$?\s*" + NUM + r"\s*$")
ONE = re.compile(r"\$?\s*(-|[\d,]+)\s*%?\s*$")
DATE = r"([A-Z][a-z]+ \d{1,2}, \d{4})"


def _num(tok: str) -> int:
    return 0 if tok == "-" else int(tok.replace(",", ""))


def _date(s: str) -> str:
    return datetime.strptime(s, "%B %d, %Y").date().isoformat()


def _table(pages: list[str]) -> tuple[str, int]:
    for i, t in enumerate(pages):
        if "Period:" in t and "Total eligible high-quality liquid assets" in t:
            return t[t.index("Period:"):].split("(1) Represents")[0], i + 1
    raise ValueError("LCR table not found")


def extract_lcr(pdf_path: str) -> dict:
    # 4Q22 and 2Q23 use NBSP (U+00A0) for spaces and U+2010 in "high-quality";
    # normalise both so the same patterns match every vintage
    pages = [(p.extract_text() or "").replace("\u00a0", " ")
             .replace("\u2010", "-").replace("\u2011", "-")
             for p in PdfReader(pdf_path).pages]
    full = "\n".join(pages)
    table, page = _table(pages)
    out = {"page_of_table": page}

    m = re.search(r"Quarter Ended\s+" + DATE, full)
    n = re.search(r"quarterly period ending " + DATE, full)
    if not (m and n) or m.group(1) != n.group(1):
        raise ValueError(f"quarter-end date missing or inconsistent in {pdf_path}")
    out["quarter_end"] = _date(m.group(1))

    a = re.search(r"average daily U\.S\.\s+LCR was ([\d.]+) percent", full)
    p = re.search(r"prior quarter was (?:also )?([\d.]+) percent", full)
    if not (a and p):
        raise ValueError(f"average LCR sentences not found in {pdf_path}")
    out["avg_lcr_pct"] = float(a.group(1))
    out["avg_lcr_prior_quarter_pct"] = float(p.group(1))

    starts = [(int(mm.group(1)), mm.start())
              for mm in re.finditer(r"(?m)^\s*(\d{1,2}) +(?=[A-Za-z])", table)]
    # keep the ascending 1..35 sequence only
    seq, want = [], 1
    for num, pos in starts:
        if num == want:
            seq.append((num, pos))
            want += 1
    if [s[0] for s in seq] != list(range(1, 36)):
        raise ValueError(f"rows 1-35 not all found in {pdf_path}")
    bounds = [s[1] for s in seq] + [len(table)]
    for (num, _), lo, hi in zip(seq, bounds, bounds[1:]):
        seg = table[lo:hi].split("Average")[0]
        lines = [x for x in seg.split("\n") if x.strip()]
        # drop trailing section headings ("Cash Outflow Amounts", ...)
        while len(lines) > 1 and not re.search(r"(\d|-)\s*%?\s*$", lines[-1]):
            lines.pop()
        seg = " ".join(lines).strip()
        if num <= 28:
            mm = TWO.search(seg)
            if not mm:
                raise ValueError(f"row {num}: no two amounts in {pdf_path}")
            out[f"row_{num}_unweighted"] = _num(mm.group(1))
            out[f"row_{num}_weighted"] = _num(mm.group(2))
        else:
            mm = ONE.search(seg)
            if not mm:
                raise ValueError(f"row {num}: no amount in {pdf_path}")
            out[f"row_{num}_weighted"] = _num(mm.group(1))
    out["outflow_adjustment_pct"] = out.pop("row_33_weighted")
    seg35 = table[seq[34][1]:]
    out["lcr_pct"] = float(re.search(r"([\d.]+)%", seg35).group(1))
    out.pop("row_35_weighted")
    return out


def _write(quarters: list[str], out_path: str) -> None:
    rows = []
    for q in quarters:
        f = PDF_DIR / f"US-Bank-Public-LCR-Disclosure-{q}.pdf"
        d = extract_lcr(str(f))
        d["source"] = f.name
        d["page"] = d["page_of_table"]
        rows.append(d)
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {len(rows)} rows to {out_path}")


def main(out_path: str = str(OUT_CSV)) -> None:
    _write(QUARTERS, out_path)


def main_2022_23(out_path: str = str(OUT_CSV_2022_23)) -> None:
    """3Q22-2Q23 disclosures, written to a separate CSV (same columns)."""
    _write(QUARTERS_2022_23, out_path)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--2022-23"]:
        main_2022_23(*sys.argv[2:])
    else:
        main(*sys.argv[1:])
