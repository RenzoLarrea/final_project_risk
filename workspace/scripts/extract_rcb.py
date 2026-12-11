"""RC-B holdings by type from USBNA FFIEC 031 Call Reports, plus the quarterly shift trace.

Items are located by their MDRM item code (the 4-character code printed beside each
amount; RCFD prefix on the FFIEC 031), never by line position, and a missing item
raises ValueError naming the code. Call Reports are in USD thousands; outputs are in
USD bn. Input PDFs are untrusted data and are only read (pdftotext, as in extract_lcr).
Run via .venv/bin/python.

shift_trace computes the quarter-on-quarter changes; h3_summary applies the H3
decision rule confirmed by the team on 2026-12-11 (see h3_flag).
"""
import html
import re
import subprocess
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
PDF_DIR = ROOT / "inputs" / "bank_filings"
OUT_DIR = ROOT / "workspace" / "outputs"
OUT_HOLDINGS = OUT_DIR / "rcb_holdings.csv"
OUT_TRACE = OUT_DIR / "shift_trace.csv"
OUT_H3 = OUT_DIR / "h3_summary.csv"
Q10 = PDF_DIR / "USB-10-Q-3Q26.htm"
LCR_CSV = OUT_DIR / "usb_lcr_quarterly.csv"
QUARTERS = {"4Q25": "2025-12-31", "1Q26": "2026-03-31", "2Q26": "2026-06-30", "3Q26": "2026-09-30"}

# (item label, category, (HTM amortized cost, HTM fair value, AFS amortized cost, AFS fair value))
ITEMS = [
    ("1", "ust", ("0211", "0213", "1286", "1287")),
    ("2", "agency_debt", ("HT50", "HT51", "HT52", "HT53")),
    ("3", "other", ("8496", "8497", "8498", "8499")),
    ("4.a.(1)", "mbs_gnma", ("G300", "G301", "G302", "G303")),
    ("4.a.(2)", "mbs_fnma_fhlmc", ("G304", "G305", "G306", "G307")),
    ("4.a.(3)", "mbs_other_pass", ("G308", "G309", "G310", "G311")),
    ("4.b.(1)", "cmo_agency", ("G312", "G313", "G314", "G315")),
    ("4.b.(2)", "other", ("G316", "G317", "G318", "G319")),
    ("4.b.(3)", "other", ("G320", "G321", "G322", "G323")),
    ("4.c.(1)(a)", "cmbs_agency", ("K142", "K143", "K144", "K145")),
    ("4.c.(1)(b)", "other", ("K146", "K147", "K148", "K149")),
    ("4.c.(2)(a)", "cmbs_agency", ("K150", "K151", "K152", "K153")),
    ("4.c.(2)(b)", "other", ("K154", "K155", "K156", "K157")),
    ("5.a", "other", ("C026", "C988", "C989", "C027")),
    ("5.b", "other", ("HT58", "HT59", "HT60", "HT61")),
    ("6.a", "other", ("1737", "1738", "1739", "1741")),
    ("6.b", "other", ("1742", "1743", "1744", "1746")),
    ("8", "total", ("1754", "1771", "1772", "1773")),
]
COLS = [("HTM", "amortized_cost"), ("HTM", "fair_value"), ("AFS", "amortized_cost"), ("AFS", "fair_value")]
ITEM7 = ("7", "other", "MG95")      # unallocated hedge basis adjustment: single amount, column C (AFS amortized cost)
MEMO_2D = ("M.2.d", "A248")         # debt securities with remaining maturity <= 1 year (memo; not part of the sum)
RC_1B = ("RC.1.b", "0071")          # Schedule RC item 1.b interest-bearing balances (reserves)

# amount: digits with thousands commas, optionally in parentheses (negative); standalone token only
_NUM = re.compile(r"(?<!\S)(\(\d{1,3}(?:,\d{3})*\)|\d{1,3}(?:,\d{3})*)(?!\S)")
_HEAD = re.compile(r"(?m)^Schedule RC-B—(?:Securities|Continued)\s*$")


def _to_thousands(tok: str) -> int:
    neg = tok.startswith("(")
    v = int(tok.strip("()").replace(",", ""))
    return -v if neg else v


def _pdftotext_pages(pdf_path: str) -> list[str]:
    out = subprocess.run(["pdftotext", "-layout", pdf_path, "-"], check=True,
                         capture_output=True, text=True).stdout
    return out.split("\f")


def rcb_pages(pdf_path: str) -> dict[int, str]:
    """PDF page number -> text, for the Schedule RC-B pages (located by heading)."""
    pages = {i + 1: t for i, t in enumerate(_pdftotext_pages(pdf_path)) if _HEAD.search(t)}
    if not pages:
        raise ValueError(f"Schedule RC-B pages not found in {pdf_path}")
    return pages


def _first_amount(pages: dict[int, str], code: str) -> tuple[int, int]:
    """Value (USD thousands) of the first amount after item code `code`, and its PDF page."""
    for p, t in pages.items():
        m = re.search(rf"(?<![A-Za-z0-9]){code}(?![A-Za-z0-9])", t)
        if m:
            n = _NUM.search(t, m.end())
            if not n:
                raise ValueError(f"item code {code}: no amount after it on page {p}")
            return _to_thousands(n.group(1)), p
    raise ValueError(f"item code {code} not found in Schedule RC-B pages")


def parse_rcb_pages(pages: dict[int, str], quarter_end: str, source: str) -> list[dict]:
    rows = []

    def add(item, code, cat, port, basis, pages_):
        v, p = _first_amount(pages_, code)
        rows.append(dict(quarter_end=quarter_end, item=item, mnemonic=code, category=cat, portfolio=port,
                         basis=basis, amount_usd_bn=v / 1e6, source=source, page=p))

    for item, cat, codes in ITEMS:
        for code, (port, basis) in zip(codes, COLS):
            add(item, code, cat, port, basis, pages)
    add(ITEM7[0], ITEM7[2], ITEM7[1], "AFS", "amortized_cost", pages)
    add(MEMO_2D[0], MEMO_2D[1], "memo_maturity_le_1y", "n/a", "fair_value", pages)
    return rows


def extract_rcb(pdf_path: str) -> pd.DataFrame:
    name = Path(pdf_path).name
    all_pages = _pdftotext_pages(pdf_path)
    m = re.search(r"USBNA-Call-Report-(\dQ\d\d)", name)
    if not m or m.group(1) not in QUARTERS:
        raise ValueError(f"cannot map {name} to a quarter in {sorted(QUARTERS)}")
    q = QUARTERS[m.group(1)]
    # the report date printed on the cover must agree with the file name
    cover = re.search(r"Report at the close of business\s+.*?(\d{8})", "\n".join(all_pages[:2]))
    if not cover or cover.group(1) != q.replace("-", ""):
        raise ValueError(f"cover report date {cover and cover.group(1)} does not match {q} in {name}")
    rows = parse_rcb_pages(rcb_pages(pdf_path), q, name)
    # Schedule RC item 1.b (reserves): its own page set (Schedule RC—Balance Sheet)
    rc = {i + 1: t for i, t in enumerate(all_pages) if re.search(r"(?m)^Schedule RC—Balance Sheet\s*$", t)}
    if not rc:
        raise ValueError(f"Schedule RC page not found in {pdf_path}")
    v, p = _first_amount(rc, RC_1B[1])
    rows.append(dict(quarter_end=q, item=RC_1B[0], mnemonic=RC_1B[1], category="reserves", portfolio="n/a",
                     basis="carrying_value", amount_usd_bn=v / 1e6, source=name, page=p))
    return pd.DataFrame(rows)


def _fv(h: pd.DataFrame, cat: str) -> pd.Series:
    g = h[(h["category"] == cat) & (h["basis"].isin(["fair_value", "carrying_value"]))]
    return g.groupby("quarter_end")["amount_usd_bn"].sum()


def _ac(h: pd.DataFrame, cat: str) -> pd.Series:
    g = h[(h["category"] == cat) & (h["basis"] == "amortized_cost")]
    return g.groupby("quarter_end")["amount_usd_bn"].sum()


def shift_trace(rcb_df: pd.DataFrame, lcr: pd.DataFrame) -> pd.DataFrame:
    """Quarter-on-quarter steps. Securities and reserves: USBNA Call Report (fair value, AFS+HTM).
    LCR changes: consolidated U.S. Bancorp public disclosure (unweighted, USD millions -> bn)."""
    # item 4.a.(1)/(2) and Treasuries are single rows per portfolio/basis, so a category sum is exact
    ser = {"d_mbs_gnma": _fv(rcb_df, "mbs_gnma"), "d_mbs_fnma_fhlmc": _fv(rcb_df, "mbs_fnma_fhlmc"),
           "d_ust": _fv(rcb_df, "ust"), "d_reserves": _fv(rcb_df, "reserves")}
    l = lcr.set_index("quarter_end")
    ser["d_mbs_fnma_fhlmc_amortized"] = _ac(rcb_df, "mbs_fnma_fhlmc")
    ser["d_lcr_level1"] = l["row_2_unweighted"] / 1000.0
    ser["d_lcr_level2a_unweighted"] = l["row_3_unweighted"] / 1000.0
    qs = sorted(rcb_df["quarter_end"].unique())
    out = []
    for a, b in zip(qs, qs[1:]):
        r = {"from_quarter": a, "to_quarter": b}
        for k, s in ser.items():
            r[k] = float(s[b] - s[a])
        den = r["d_lcr_level2a_unweighted"]
        # main basis (team rule): amortized cost; fair-value share is a sensitivity only
        r["purchase_share"] = r["d_mbs_fnma_fhlmc_amortized"] / den if den > 0 else float("nan")
        r["purchase_share_fv"] = r["d_mbs_fnma_fhlmc"] / den if den > 0 else float("nan")
        r["entity_note"] = ("d_mbs_*, d_ust, d_reserves: USBNA bank-only Call Report; "
                            "d_lcr_*: consolidated U.S. Bancorp LCR disclosure; not the same entity")
        out.append(r)
    return pd.DataFrame(out)


def h3_flag(main_share: float, upper_bound_share: float, denominator: float) -> str:
    """Team-confirmed H3 rule (2026-12-11).
    'no_l2a_growth' if denominator <= 0; else 'purchases' if main_share >= 0.5;
    'not_purchases' if main_share < 0.5 AND upper_bound_share < 0.5; otherwise 'inconclusive'."""
    if denominator <= 0:
        return "no_l2a_growth"
    if main_share >= 0.5:
        return "purchases"
    if upper_bound_share < 0.5:
        return "not_purchases"
    return "inconclusive"


def gross_purchases_10q(htm_path: str) -> dict:
    """9M26 gross purchases of HTM and AFS investment securities (USD m -> bn), consolidated, from the
    3Q26 10-Q Consolidated Statement of Cash Flows (nine-month 2026 column is the first)."""
    t = open(htm_path, encoding="utf-8", errors="replace").read()
    t = re.sub(r"\s+", " ", html.unescape(re.sub(r"(?s)<[^>]+>", " ", t)).replace("\xa0", " "))
    i = t.find("Consolidated Statement of Cash Flows (Dollars in Millions)")
    if i < 0 or "Nine Months Ended September 30 2026 2025" not in t[i:i + 200]:
        raise ValueError("3Q26 10-Q cash-flow statement (nine months 2026 2025) not found")
    seg = t[i:i + 6000]
    out = {}
    for key, label in (("htm", "Purchases of held-to-maturity investment securities"),
                       ("afs", "Purchases of available-for-sale investment securities")):
        m = re.search(re.escape(label) + r" \( ([\d,]+) \) \( ([\d,]+) \)", seg)
        if not m:
            raise ValueError(f"line '{label}' not found in 10-Q cash-flow statement")
        out[f"{key}_usd_bn"] = int(m.group(1).replace(",", "")) / 1000.0
    out["total_usd_bn"] = out["htm_usd_bn"] + out["afs_usd_bn"]
    # printed page: the statement's footer is "See Notes to Consolidated Financial Statements. 34"
    pm = re.search(r"See Notes to Consolidated Financial Statements\. (\d+) U\.S\. Bancorp Notes", seg)
    out["page"] = int(pm.group(1)) if pm else None
    if out["page"] is None:
        raise ValueError("printed page of the cash-flow statement not found")
    return out


CAVEATS = ("(1) LCR is consolidated U.S. Bancorp quarterly-average; Call Report is USBNA quarter-end. "
           "(2) Pledged securities count in RC-B but not in Level 2A. "
           "(3) The upper bound covers all security types and both portfolios.")


def h3_summary(h: pd.DataFrame, lcr: pd.DataFrame, purchases: dict) -> pd.DataFrame:
    a, b = "2025-12-31", "2026-09-30"
    l = lcr.set_index("quarter_end")
    den = float(l.loc[b, "row_3_unweighted"] - l.loc[a, "row_3_unweighted"]) / 1000.0
    ac, fv = _ac(h, "mbs_fnma_fhlmc"), _fv(h, "mbs_fnma_fhlmc")
    d_ac, d_fv = float(ac[b] - ac[a]), float(fv[b] - fv[a])
    main = d_ac / den if den > 0 else float("nan")
    ub = purchases["total_usd_bn"] / den if den > 0 else float("nan")
    return pd.DataFrame([dict(
        window=f"{a} to {b}", d_mbs_fnma_fhlmc_amortized=d_ac, d_mbs_fnma_fhlmc_fv=d_fv,
        d_lcr_level2a_unweighted=den, main_share=main, main_share_fv=(d_fv / den if den > 0 else float("nan")),
        gross_purchases_htm_usd_bn=purchases["htm_usd_bn"], gross_purchases_afs_usd_bn=purchases["afs_usd_bn"],
        gross_purchases_usd_bn=purchases["total_usd_bn"], upper_bound_share=ub,
        h3_flag=h3_flag(main, ub, den), caveats=CAVEATS,
        purchases_source=("USB-10-Q-3Q26.htm, Consolidated Statement of Cash Flows, nine months ended "
                          "30 Sep 2026, lines 'Purchases of held-to-maturity investment securities' and "
                          "'Purchases of available-for-sale investment securities' (consolidated)"),
        purchases_page=purchases["page"])])


def main() -> None:
    h = pd.concat([extract_rcb(str(PDF_DIR / f"USBNA-Call-Report-{q}.pdf")) for q in QUARTERS],
                  ignore_index=True)
    h.to_csv(OUT_HOLDINGS, index=False, float_format="%.6f")
    t = shift_trace(h, pd.read_csv(LCR_CSV))
    t.to_csv(OUT_TRACE, index=False, float_format="%.6f")
    s = h3_summary(h, pd.read_csv(LCR_CSV), gross_purchases_10q(str(Q10)))
    s.to_csv(OUT_H3, index=False, float_format="%.6f")
    print(f"wrote {len(h)} rows to {OUT_HOLDINGS}, {len(t)} to {OUT_TRACE}, {len(s)} to {OUT_H3}")
    r = s.iloc[0]
    print(f"H3 flag: {r['h3_flag']}  main_share={r['main_share']:.4f}  upper_bound_share={r['upper_bound_share']:.4f}")
    print("Caveats:", CAVEATS)


if __name__ == "__main__":
    main()
