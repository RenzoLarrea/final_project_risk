"""Whole-bank EVE, phase 1 step 1a: assumptions loader and balance-sheet input table (USBNA Call Report basis).

No EVE result is computed here. The input table is built by script from the cited cells of the provenance CSV
(workspace/outputs/usb_eve_inputs_2026-12-11.csv, hand-transcribed with source and page per row; kept as provenance).
Each cell is looked up by its exact item text; a missing or duplicated cell raises. `verify_call_report_cells`
re-checks every Call Report amount against the cited PDF page text.

Entity (Lead decision 2026-12-11): USBNA (bank-only) Call Report at every date; consolidated 10-K rows are used only where the
Call Report lacks the item and carry basis 'consolidated proxy'. Missing cells are explicit 'GAP' rows, never silent.
Formulas: band placement and discounting follow reg_checklist EVE-3/EVE-7 (SRP31.96, SRP31.100); everything else is 'custom'.
"""
import re
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "workspace" / "outputs"
PROV = OUT / "usb_eve_inputs_2026-12-11.csv"
ASSUMP = ROOT / "workspace" / "inputs_model" / "eve_assumptions.csv"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import curves  # noqa: E402

SCENARIOS = curves.SCENARIOS
NMD_PRODUCTS = ("nib", "intchk", "mm", "sav")
DATE_LABEL = {"2025-12-31": "31 Dec 2025", "2026-06-30": "30 Jun 2026", "2026-09-30": "30 Sep 2026"}
BANDS6 = [("le3m", "<=3 months"), ("3_12m", ">3-12 months"), ("1_3y", ">1-3 years"),
          ("3_5y", ">3-5 years"), ("5_15y", ">5-15 years"), ("gt15y", ">15 years")]
BANDS_TD = [("le3m", "<=3 months"), ("3_12m", ">3-12 months"), ("1_3y", ">1-3 years"), ("gt3y", ">3 years")]
BANDS_BORROW = [("le1y", "<=1 year"), ("1_3y", ">1-3 years"), ("3_5y", ">3-5 years"), ("gt5y", ">5 years")]
SEG = [("seg_wcci", "Wealth/Corporate/Commercial/Institutional Banking"), ("seg_cbb", "Consumer and Business Banking"),
       ("seg_ps", "Payment Services"), ("seg_tcs", "Treasury and Corporate Support")]
SWAPS = [("sw_fv_recfix", "FV hedges receive-fixed/pay-floating notional"), ("sw_fv_payfix", "FV hedges pay-fixed/receive-floating notional"),
         ("sw_cf_recfix", "Cash flow hedges receive-fixed/pay-floating notional"), ("sw_cf_payfix", "Cash flow hedges pay-fixed/receive-floating notional"),
         ("sw_oth_recfix", "Other economic hedges receive-fixed swaps notional"), ("sw_oth_payfix", "Other economic hedges pay-fixed swaps notional")]
LTD = [("ltd_2026", "2026 consolidated"), ("ltd_2027", "2027"), ("ltd_2028", "2028"), ("ltd_2029", "2029"), ("ltd_2030", "2030"), ("ltd_thereafter", "thereafter")]


# ---------- assumptions ----------
def load_assumptions() -> pd.DataFrame:
    return pd.read_csv(ASSUMP, dtype=str, keep_default_na=False)


def is_num(x) -> bool:
    try:
        float(x)
        return x != ""
    except (TypeError, ValueError):
        return False


def get(A: pd.DataFrame, key: str, col: str = "base") -> str:
    r = A[A.line_key == key]
    if len(r) != 1:
        raise KeyError(f"assumption {key!r}: {len(r)} rows")
    return r.iloc[0][col]


def num(A, key, col="base") -> float:
    return float(get(A, key, col))


def nmd_caps(A) -> dict:
    return {c: (num(A, f"cap_core_{c}"), num(A, f"cap_life_{c}")) for c in ("retail_trans", "retail_nontrans", "wholesale")}


def nmd_category(A, product: str, seg: str) -> str:
    return "wholesale" if seg == "wholesale" else get(A, f"cat_{product}")


def occ_p25(A, product: str) -> float:
    return num(A, f"occ25_{product}")


def nmd_params(A, product: str, seg: str, case: str, uninsured: float):
    """(core share, core average life in years) of one product x segment slice.

    HIGH = SRP31 Table 4 caps. LOW = uninsured share non-core (overnight); insured core at the cap share with life
    min(cap, OCC Fall 2025 p25 of the product). BASE = midpoint of LOW and HIGH (core share and life). 'beyond' =
    BASE core share with the Drechsler 10-year life (separate, not in the band). Lead decision 2026-12-11 (custom)."""
    cap_core, cap_life = nmd_caps(A)[nmd_category(A, product, seg)]
    high = (cap_core, cap_life)
    low = (cap_core * (1.0 - uninsured), min(cap_life, occ_p25(A, product)))
    if case == "high":
        return high
    if case == "low":
        return low
    base = ((low[0] + high[0]) / 2.0, (low[1] + high[1]) / 2.0)
    if case == "base":
        return base
    if case == "beyond":
        return (base[0], num(A, "beyond_caps_life"))
    raise ValueError(f"unknown NMD case {case!r}")


# ---------- provenance ----------
def load_provenance() -> pd.DataFrame:
    return pd.read_csv(PROV)


def lookup(prov: pd.DataFrame, item: str) -> pd.Series:
    r = prov[prov["item"] == item]
    if len(r) != 1:
        raise KeyError(f"provenance cell {item!r}: {len(r)} matches")
    return r.iloc[0].rename(r.index[0])


def _row(prov, entity, date, line_key, item, product="", band="", role="position", basis=None, note="", side=""):
    r = lookup(prov, item)
    b = basis or ("consolidated proxy" if entity == "USB consolidated" else "cited")
    return dict(entity=entity, date=date, line_key=line_key, product=product, band=band, side=side, role=role,
                amount_usd_bn=float(r.amount_usd_bn), basis=b, source=r.source, page=r.page, prov_row=int(r.name), note=note)


def _gap(entity, date, line_key, why, side="", product=""):
    return dict(entity=entity, date=date, line_key=line_key, product=product, band="all", side=side, role="position", amount_usd_bn=np.nan,
                basis="GAP", source="not in provenance CSV", page="n/a", prov_row=-1, note=why)


def build_inputs() -> pd.DataFrame:
    prov = load_provenance()
    rows = []
    U, C = "USBNA", "USB consolidated"
    for d, L in DATE_LABEL.items():
        add = lambda *a, **k: rows.append(_row(prov, *a, **k))  # noqa: E731
        for code, b in BANDS6:
            add(U, d, "loan_res_first", f"USBNA RC-C Memo 2.a closed-end 1-4 family first liens, remaining maturity or next repricing {b}, {L}", "res_first", code, side="asset")
            add(U, d, "loan_other", f"USBNA RC-C Memo 2.b all other loans and leases, remaining maturity or next repricing {b}, {L}", "other_loans", code, side="asset")
        add(U, d, "loan_total_rcc", f"USBNA RC-C item 12 total loans and leases (RCFD 2122), {L}", band="total", role="check")
        if d == "2026-06-30":
            for k in ("sec_nonmbs", "sec_mbs_pt", "sec_mbs_other"):
                rows.append(_gap(U, d, k, "RC-B Memo 2 cells for 2Q26 are in bank_profile D2 and D4 but not in the provenance CSV", "asset"))
        else:
            for code, b in BANDS6:
                add(U, d, "sec_nonmbs", f"USBNA RC-B Memo 2.a Treasury/agency/muni/other non-mortgage and non-1-4 pass-throughs, remaining maturity or next repricing {b}, {L}", "nonmbs", code, side="asset")
                add(U, d, "sec_mbs_pt", f"USBNA RC-B Memo 2.b 1-4 family first-lien pass-throughs, remaining maturity or next repricing {b}, {L}", "mbs", code, side="asset",
                    note="contractual maturity bucket; the position is valued with the A-17 effective duration, not the bucket")
            for code, b in (("le3y", "<=3 years"), ("gt3y", ">3 years")):
                add(U, d, "sec_mbs_other", f"USBNA RC-B Memo 2.c other MBS expected average life {b}, {L}", "mbs", code, side="asset")
        add(U, d, "dep_total", f"USBNA RC item 13.a deposits in domestic offices, total, {L}", band="total", role="check")
        add(U, d, "dep_nib_rc", f"USBNA RC item 13.a(1) noninterest-bearing, {L}", band="total", role="check")
        add(U, d, "dep_ib_rc", f"USBNA RC item 13.a(2) interest-bearing, {L}", band="total", role="check")
        add(U, d, "dep_mmda_rce", f"USBNA RC-E Memo 2.a(1) money market deposit accounts, {L}", band="total", role="check")
        add(U, d, "dep_sav_rce", f"USBNA RC-E Memo 2.a(2) other savings deposits, {L}", band="total", role="check")
        for code, t in (("lt100k", "2.b time deposits < $100k"), ("100_250k", "2.c time deposits $100k-$250k"), ("gt250k", "2.d time deposits > $250k")):
            add(U, d, "td_size_total", f"USBNA RC-E Memo {t}, {L}", band=code, role="check")
        for code, b in BANDS_TD:
            add(U, d, "td_le250", f"USBNA RC-E Memo 3.a time deposits <= $250k, remaining maturity (fixed) or next repricing (floating) {b}, {L}", "td_le250", code, side="liability")
            add(U, d, "td_gt250", f"USBNA RC-E Memo 4.a time deposits > $250k, remaining maturity (fixed) or next repricing (floating) {b}, {L}", "td_gt250", code, side="liability")
        add(U, d, "unins_5597", f"USBNA RC-O Memo 2 estimated uninsured deposits (RCON 5597), {L}", band="total", role="check")
        add(U, d, "m7_mm_personal", f"USBNA RC-E Memo 7.a(1) MMDAs in products intended primarily for individuals (personal, household, family use), {L}", band="total", role="check")
        add(U, d, "m7_sav_personal", f"USBNA RC-E Memo 7.b(1) other savings products intended primarily for individuals (personal, household, family use), {L}", band="total", role="check")
        for code, b in BANDS_BORROW:
            add(U, d, "borrow_fhlb", f"USBNA RC-M Memo 5.a(1) FHLB advances, remaining maturity {b}, {L}", "fhlb", code, side="liability")
            add(U, d, "borrow_other", f"USBNA RC-M Memo 5.b(1) other borrowings, original maturity of more than 1 year, remaining maturity {b}, {L}", "other_borrow", code, side="liability")
        add(U, d, "borrow_item16", f"USBNA RC item 16 other borrowed money (RCFD 3190), {L}", band="total", role="check")
        add(U, d, "borrow_sub", f"USBNA RC item 19 subordinated notes and debentures (3200), {L}", "sub_notes", "total", side="liability")
        add(U, d, "tier1", f"USBNA RC-R item 26 Tier 1 capital (8274), {L}", band="total", role="capital")
        # consolidated proxy rows
        seg_prefix = "FY2025" if d == "2025-12-31" else "3Q26"
        for k, name in SEG:
            add(C, d, k, f"{seg_prefix} average deposits, {name}", band="total", role="proxy",
                note="3Q26 segment averages used as nearest available" if d == "2026-06-30" else "")
        if d == "2026-06-30":
            for k, _ in SWAPS:
                rows.append(_gap(C, d, k, "30 Jun 2026 swap notionals are in bank_profile H2 but not in the provenance CSV", "hedge"))
        else:
            for k, name in SWAPS:
                add(C, d, k, f"Derivatives, {L}, {name}", band="total", role="hedge", side="hedge")
        for k, name in LTD:
            add(C, d, k, f"Long-term debt maturities, 31 Dec 2025, {name}", band="total", role="proxy",
                note="31 Dec 2025 maturity profile used at every date (2026 schedule not disclosed)")
        add(C, d, "cons_intchk", "Consolidated deposits, 31 Dec 2025, Interest checking", band="total", role="proxy", note="31 Dec 2025 ratio used at every date")
        add(C, d, "cons_mm", "Consolidated deposits, 31 Dec 2025, Money market savings", band="total", role="proxy", note="31 Dec 2025 ratio used at every date")
    df = pd.DataFrame(rows)
    df = pd.concat([df, _derive_nmd(df)], ignore_index=True)
    cols = ["entity", "date", "line_key", "product", "band", "side", "role", "amount_usd_bn", "basis", "source", "page", "prov_row", "note"]
    return df[cols].sort_values(["date", "entity", "line_key", "band"], kind="stable").reset_index(drop=True)


def _amt(df, d, key, band=None) -> float:
    x = df[(df.date == d) & (df.line_key == key)]
    if band is not None:
        x = x[x.band == band]
    return float(x.amount_usd_bn.sum())


def _derive_nmd(df: pd.DataFrame) -> pd.DataFrame:
    """Non-maturity deposit products per date: NIB = RC 13.a(1); savings = RC-E Memo 2.a(2); the rest of interest-bearing
    deposits after time deposits is split interest checking : money market in the consolidated 31 Dec 2025 ratio."""
    out = []
    for d in DATE_LABEL:
        td = _amt(df, d, "td_size_total")
        rest = _amt(df, d, "dep_ib_rc") - td - _amt(df, d, "dep_sav_rce")
        ic, mm = _amt(df, d, "cons_intchk"), _amt(df, d, "cons_mm")
        vals = {"nmd_nib": _amt(df, d, "dep_nib_rc"), "nmd_intchk": rest * ic / (ic + mm), "nmd_mm": rest * mm / (ic + mm),
                "nmd_sav": _amt(df, d, "dep_sav_rce")}
        for k, v in vals.items():
            out.append(dict(entity="USBNA", date=d, line_key=k, product=k[4:], band="total", side="liability", role="position", amount_usd_bn=v,
                            basis="derived", source="USBNA Call Report RC 13.a, RC-E Memo 2; consolidated 10-K Table 9 ratio (proxy) for checking vs money market",
                            page="see rows dep_*_rc, td_size_total, dep_sav_rce, cons_*", prov_row=-1,
                            note="formula: see eve_assumptions nmd_split_rule"))
    return pd.DataFrame(out)


# ---------- deposit mapping, uninsured share, NMD band ----------
def uninsured_share(inputs: pd.DataFrame) -> pd.Series:
    """Uninsured share of non-maturity deposits: (RCON 5597 - time deposits > $250k) / (domestic deposits - time deposits). Custom proxy."""
    s = {}
    for d in DATE_LABEL:
        td, td250 = _amt(inputs, d, "td_size_total"), _amt(inputs, d, "td_size_total", "gt250k")
        s[d] = (_amt(inputs, d, "unins_5597") - td250) / (_amt(inputs, d, "dep_total") - td)
    return pd.Series(s, name="uninsured_nmd_share")


def deposit_mapping(inputs: pd.DataFrame, A: pd.DataFrame) -> pd.DataFrame:
    u = uninsured_share(inputs)
    rows = []
    for d in DATE_LABEL:
        seg = {k: _amt(inputs, d, k) for k, _ in SEG}
        a = seg["seg_wcci"] / sum(seg.values())
        b_mm = 1 - _amt(inputs, d, "m7_mm_personal") / _amt(inputs, d, "dep_mmda_rce")
        b_sav = 1 - _amt(inputs, d, "m7_sav_personal") / _amt(inputs, d, "dep_sav_rce")
        shares = {"a": dict(nib=a, intchk=a, mm=a, sav=a), "b": dict(nib=a, intchk=a, mm=b_mm, sav=b_sav), "c": {p: u[d] for p in NMD_PRODUCTS}}
        for case, sh in shares.items():
            for p in NMD_PRODUCTS:
                rows.append(dict(entity="USBNA (segment shares: USB consolidated proxy)" if case == "a" else "USBNA", date=d, case=case,
                                 product=p, wholesale_share=sh[p]))
    return pd.DataFrame(rows)


def nmd_band_table(inputs: pd.DataFrame, A: pd.DataFrame) -> pd.DataFrame:
    """Per date, band case and Basel category: core share, amount-weighted core life and effective life (= core share x core life),
    under mapping (a). Descriptive only; no EVE."""
    u, m = uninsured_share(inputs), deposit_mapping(inputs, A)
    rows = []
    for d in DATE_LABEL:
        for case in ("low", "base", "high", "beyond"):
            acc = {}
            for p in NMD_PRODUCTS:
                amt = _amt(inputs, d, f"nmd_{p}")
                w = float(m[(m.date == d) & (m.case == "a") & (m["product"] == p)].wholesale_share.iloc[0])
                for seg, share in (("retail", 1 - w), ("wholesale", w)):
                    core, life = nmd_params(A, p, seg, case, u[d])
                    cat = nmd_category(A, p, seg)
                    t = acc.setdefault(cat, [0.0, 0.0, 0.0])
                    t[0] += amt * share
                    t[1] += amt * share * core
                    t[2] += amt * share * core * life
            for cat, (tot, c, cl) in acc.items():
                rows.append(dict(entity="USBNA", date=d, case=case, category=cat, amount_usd_bn=tot, core_share=c / tot,
                                 core_life=cl / c if c > 0 else 0.0, effective_life=cl / tot, uninsured_share=u[d]))
    return pd.DataFrame(rows)


# ---------- independent check of Call Report cells against the PDF pages ----------
@lru_cache(maxsize=None)
def _reader(path: str):
    from pypdf import PdfReader
    return PdfReader(path)


@lru_cache(maxsize=None)
def _page_text(path: str, page: int) -> str:
    return _reader(path).pages[page - 1].extract_text() or ""


def _pages(txt: str) -> list:
    m = re.search(r"PDF pp?\.\s*([\d,\-]+)", txt)
    if not m:
        return []
    out = []
    for part in m.group(1).split(","):
        if "-" in part:
            a, b = part.split("-")
            out += list(range(int(a), int(b) + 1))
        elif part:
            out.append(int(part))
    return out


def verify_call_report_cells(inputs: pd.DataFrame = None) -> list:
    """Every USBNA Call Report amount used must appear (comma-formatted USD thousands) on one of the cited PDF pages."""
    inputs = build_inputs() if inputs is None else inputs
    bad = []
    for _, r in inputs[(inputs.prov_row >= 0) & inputs.source.str.contains("Call-Report")].iterrows():
        m = re.search(r"(inputs/bank_filings/\S+\.pdf)", r.source)
        pages = _pages(r.page)
        if not m or not pages:
            bad.append((r.line_key, r.date, "cannot parse source/page", r.source, r.page))
            continue
        if r.amount_usd_bn == 0:
            continue
        s = f"{round(r.amount_usd_bn * 1e6):,}"
        if not any(s in _page_text(str(ROOT / m.group(1)), p) for p in pages):
            bad.append((r.line_key, r.date, s, m.group(1), pages))
    return bad


def main() -> list:
    A = load_assumptions()
    inputs = build_inputs()
    bad = verify_call_report_cells(inputs)
    if bad:
        raise RuntimeError(f"Call Report cells not found on cited pages: {bad[:5]}")
    files = {"eve_inputs.csv": inputs, "eve_deposit_mapping.csv": deposit_mapping(inputs, A), "eve_nmd_band.csv": nmd_band_table(inputs, A)}
    for f, df in files.items():
        df.to_csv(OUT / f, index=False)
    return list(files)


if __name__ == "__main__":
    print(main())
