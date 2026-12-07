"""Print ACM (NY Fed) and Kim-Wright (Fed Board FEDS 2005-33) 2y/5y/10y term premia and ACM minus KW.

Dates are those of the memories/lit_matrix.md TERM PREMIUM row (commit a23b10f): 31 Dec 2025 (freeze), 27 Feb 2026,
30 Jun 2026. Units: percentage points as published. Print only; no output file. Custom (a lookup and a difference).
Run: .venv/bin/python -I workspace/scripts/read_acm.py
"""
from datetime import datetime
from pathlib import Path

import pandas as pd
import xlrd

ROOT = Path(__file__).resolve().parents[2]
ACM_FILE = ROOT / "inputs/papers/acm2013_termpremium_NYFed_ACMTermPremium_retrieved2026-12-07.xls"
KW_FILE = ROOT / "inputs/papers/kimwright2005_feds200533_FedBoard_retrieved2026-12-07.csv"
DATES = ("2025-12-31", "2026-02-27", "2026-06-30")
TENORS = (2, 5, 10)


def read_acm(path: Path = ACM_FILE, sheet: str = "ACM Daily") -> pd.DataFrame:
    s = xlrd.open_workbook(str(path)).sheet_by_name(sheet)
    head = s.row_values(0)
    cols = {f"ACMTP{t:02d}": head.index(f"ACMTP{t:02d}") for t in TENORS}
    rows = []
    for r in range(1, s.nrows):
        rows.append([datetime.strptime(s.cell_value(r, 0), "%d-%b-%Y")] + [s.cell_value(r, c) for c in cols.values()])
    d = pd.DataFrame(rows, columns=["date"] + [f"acm_{t}y" for t in TENORS])
    return d.set_index("date")


def read_kw(path: Path = KW_FILE) -> pd.DataFrame:
    d = pd.read_csv(path, skiprows=9, parse_dates=["Date"]).set_index("Date")   # header on file line 10 after blank lines
    return pd.DataFrame({f"kw_{t}y": d[f"THREEFYTP{t:02d}00.B"] for t in TENORS})


def table(acm: pd.DataFrame, kw: pd.DataFrame, dates=DATES) -> pd.DataFrame:
    rows = []
    for dt in dates:
        ts = pd.Timestamp(dt)
        r = {"date": dt}
        for t in TENORS:
            a, k = float(acm.loc[ts, f"acm_{t}y"]), float(kw.loc[ts, f"kw_{t}y"])
            r.update({f"acm_{t}y": a, f"kw_{t}y": k, f"acm_minus_kw_{t}y": a - k})
        rows.append(r)
    return pd.DataFrame(rows)


if __name__ == "__main__":
    pd.set_option("display.width", 250)
    print(table(read_acm(), read_kw()).round(4).to_string(index=False))
