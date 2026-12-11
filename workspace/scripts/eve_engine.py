"""Whole-bank EVE, phase 1 step 1b: bucketed duration-gap change in economic value of equity under the six Basel shocks.

OUR ESTIMATE from public data on the USBNA Call Report basis; never USB's figure, never an outlier-test result. Measured against the
Basel outlier line (15% of Tier 1, SRP31.82-31.84) only. Method: team decision D3 (docs/team_decisions.md), docs/eve_method.md.

Formulas (source in brackets):
  value change of a banded position  = amount x (exp(-shock(t) x D) - 1)         [custom; continuous compounding as SRP31.129 step 2 / EVE-7]
  shock(t)                           = Basel shock at maturity t                  [curves.apply_shock; SRP31.90-31.92]
  D (base)                           = (1 - exp(-y t)) / y  par-bond duration     [custom; Hull-style par bond, continuous]
  D (sensitivity 'bullet')           = t
  mortgage life                      = (1 - exp(-lambda t)) / lambda, lambda = -ln(1 - CPR x multiplier)   [custom; multipliers SRP31 Table 5]
  MBS value change                   = amount x (-D dy + 0.5 C dy^2)              [model_spec A-17 / s.3; Hull ch.4 duration-convexity]
  EVE change = assets - liabilities + hedges; equity excluded [EVE-9]; worst loss / Tier 1 against 15%; room = 15 - worst loss (pct pts).
validate.check_freeze(validate.FROZEN_EVE) runs before anything is computed. Phase 1 refuses any 2026 date.
"""
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import assets  # noqa: E402
import curves  # noqa: E402
import eve_inputs as ei  # noqa: E402
import validate  # noqa: E402

SCENARIOS = curves.SCENARIOS
OUT = ei.OUT
PHASE1_DATE = "2025-12-31"
LABEL = "ESTIMATE"
OUTLIER_PCT = 15.0


# ---------- primitives ----------
def shock_at(t, scenario: str, sizes: dict) -> np.ndarray:
    t = np.atleast_1d(np.asarray(t, dtype=float))
    return curves.apply_shock(pd.Series(np.zeros(len(t)), index=t), scenario, sizes).to_numpy()


def par_duration(y: float, t: float) -> float:
    """Par-bond duration with continuous coupon equal to the yield: (1 - exp(-y t))/y; t when y = 0."""
    return t if y == 0 else (1.0 - math.exp(-y * t)) / y


def mortgage_life(t: float, cpr: float, mult: float) -> float:
    lam = -math.log(1.0 - cpr * mult)
    return (1.0 - math.exp(-lam * t)) / lam


def mbs_delta(amount: float, D: float, C: float, dy: float) -> float:
    return amount * (-D * dy + 0.5 * C * dy * dy)


def delta_by_block(book: pd.DataFrame, scenario: str, sizes: dict) -> pd.Series:
    """book columns: block, amount (signed: liability and pay-fixed negative), t, D."""
    if book.empty:
        return pd.Series(dtype=float)
    dv = book.amount.to_numpy() * (np.exp(-shock_at(book.t.to_numpy(), scenario, sizes) * book.D.to_numpy()) - 1.0)
    return pd.Series(dv, index=book.index).groupby(book.block).sum()


def delta_value(book: pd.DataFrame, scenario: str, sizes: dict) -> float:
    return float(delta_by_block(book, scenario, sizes).sum())


# ---------- cases ----------
def case_names(A) -> list:
    return [k[len("case."):] for k in A.line_key if k.startswith("case.")]


def case_settings(A, name: str) -> dict:
    v = ei.get(A, f"case.{name}")
    if v in ("", "none"):
        return {}
    k, s = v.split(":")
    return {k: s}


def _col(setting: str | None) -> str:
    return {"low": "low", "high": "high"}.get(setting, "base")


# ---------- positions ----------
def _amt(inp, date, key, band=None) -> float:
    return ei._amt(inp, date, key, band)


def _mid(A, code: str, kind: str, gt15: str | None) -> float:
    if code == "gt15y":
        return float(ei.get(A, "mid_gt15y", _col(gt15)))
    if kind == "borrow":
        return float(ei.get(A, f"mid_b_{code}"))
    if kind == "td" and code == "gt3y":
        return float(ei.get(A, "mid_td_gt3y"))
    return float(ei.get(A, f"mid_{code}"))


def _D(par: bool, y: float, t: float) -> float:
    return par_duration(y, t) if par else t


def build_book(inp: pd.DataFrame, A: pd.DataFrame, date: str, case: str, scenario: str):
    """Return (book, mbs_amount) for one case and scenario. Signs: assets +, liabilities -, receive-fixed +, pay-fixed -."""
    S = case_settings(A, case)
    par = S.get("dur") != "bullet"
    gt15 = S.get("gt15")
    rows = []
    y = {k: float(ei.get(A, k)) for k in ("yld_nonmbs_sec", "yld_loans", "yld_resid", "yld_td", "yld_debt", "yld_afs")}

    def add(block, amount, t, yld):
        rows.append((block, amount, t, _D(par, yld, t)))

    # loans: residential first liens with mortgage prepayment life; other loans by band
    for code, _ in ei.BANDS6:
        t = _mid(A, code, "loan", gt15)
        a = _amt(inp, date, "loan_res_first", code)
        add("loans_res", a, mortgage_life(t, float(ei.get(A, "cpr_base", _col(S.get("cpr")))), float(ei.get(A, f"cpr_mult_{scenario}"))), y["yld_resid"])
        add("loans_other", _amt(inp, date, "loan_other", code), t, y["yld_loans"])
        add("sec_nonmbs", _amt(inp, date, "sec_nonmbs", code), t, y["yld_nonmbs_sec"])
    mbs_amt = _amt(inp, date, "sec_mbs_pt") + _amt(inp, date, "sec_mbs_other")
    # non-maturity deposits
    mapping = ei.deposit_mapping(inp, A)
    u = ei.uninsured_share(inp)[date]
    mcase = S.get("map", "a")
    nmd_case = S.get("nmd", "base")
    on = float(ei.get(A, "mid_overnight"))
    for p in ei.NMD_PRODUCTS:
        amt = _amt(inp, date, f"nmd_{p}")
        w = float(mapping[(mapping.date == date) & (mapping.case == mcase) & (mapping["product"] == p)].wholesale_share.iloc[0])
        for seg, share in (("retail", 1 - w), ("wholesale", w)):
            core, life = ei.nmd_params(A, p, seg, nmd_case, u)
            rows.append(("nmd", -amt * share * core, life, life))
            rows.append(("nmd", -amt * share * (1 - core), on, on))
    # time deposits (<= $250k: Basel early-redemption share goes overnight; > $250k plain fixed)
    r = float(ei.get(A, "td_redemption_base", _col(S.get("td")))) * float(ei.get(A, f"td_mult_{scenario}"))
    for code, _ in ei.BANDS_TD:
        t = _mid(A, code, "td", gt15)
        a = _amt(inp, date, "td_le250", code)
        add("time_deposits", -a * (1 - r), t, y["yld_td"])
        rows.append(("time_deposits", -a * r, on, on))
        add("time_deposits", -_amt(inp, date, "td_gt250", code), t, y["yld_td"])
    # borrowings
    for code, _ in ei.BANDS_BORROW:
        t = _mid(A, code, "borrow", gt15)
        add("borrowings", -(_amt(inp, date, "borrow_fhlb", code) + _amt(inp, date, "borrow_other", code)), t, y["yld_debt"])
    sw = S.get("swap")
    add("borrowings", -_amt(inp, date, "borrow_sub"), float(ei.get(A, "sub_notes_mat", _col(sw))), y["yld_debt"])
    # hedges (consolidated proxy notionals)
    t_pay = float(ei.get(A, "sw_fv_payfixed_mat", _col(sw)))
    t_cf = float(ei.get(A, "sw_cf_mat", _col(sw)))
    shift = float(ei.get(A, "sw_ltd_shift", _col(sw)))
    floor = float(ei.get(A, "sw_min_mat"))
    ltd = {k: _amt(inp, date, k) for k, _ in ei.LTD}
    ltot = sum(ltd.values())
    def ltd_t(k):
        mid = float(ei.get(A, "ltd_mid_thereafter", _col(sw))) if k == "ltd_thereafter" else float(ei.get(A, f"ltd_mid_{k[4:]}"))
        return max(floor, mid + shift)
    add("hedges", -(_amt(inp, date, "sw_fv_payfix") + _amt(inp, date, "sw_oth_payfix")), t_pay, y["yld_afs"])
    for k in ltd:
        add("hedges", (_amt(inp, date, "sw_fv_recfix") + _amt(inp, date, "sw_oth_recfix")) * ltd[k] / ltot, ltd_t(k), y["yld_debt"])
    add("hedges", _amt(inp, date, "sw_cf_recfix") - _amt(inp, date, "sw_cf_payfix"), t_cf, y["yld_loans"])
    return pd.DataFrame(rows, columns=["block", "amount", "t", "D"]), mbs_amt, S


def mbs_wam(A) -> float:
    a, h = float(ei.get(A, "mbs_fv_afs")), float(ei.get(A, "mbs_fv_htm"))
    return (a * float(ei.get(A, "mbs_wam_afs")) + h * float(ei.get(A, "mbs_wam_htm"))) / (a + h)


def run_case(inp: pd.DataFrame, A: pd.DataFrame, date: str, case: str) -> pd.DataFrame:
    """Rows: block x scenario EVE change (USD bn) for one case."""
    if date != PHASE1_DATE:
        raise ValueError(f"phase 1 computes {PHASE1_DATE} only (no 2026 dates), got {date}")
    sizes = {k: float(ei.get(A, f"shock_{k}")) for k in ("parallel", "short", "long")}
    out = []
    for sc in SCENARIOS:
        book, mbs_amt, S = build_book(inp, A, date, case, sc)
        d = delta_by_block(book, sc, sizes)
        D = float(ei.get(A, "mbs_rmbs_dur", _col(S.get("mbs_dur"))))
        C = float(ei.get(A, "mbs_conv_alt" if S.get("mbs_conv") == "zero" else "mbs_rmbs_conv")) * float(ei.get(A, "mbs_conv_units"))
        dy = float(shock_at([mbs_wam(A)], sc, sizes)[0])
        d["sec_mbs"] = mbs_delta(mbs_amt, D, C, dy)
        for block, v in d.items():
            out.append(dict(case=case, scenario=sc, block=block, delta_eve_usd_bn=float(v)))
    return pd.DataFrame(out)


def run_all(inp: pd.DataFrame, A: pd.DataFrame, date: str) -> dict:
    t1 = float(inp[(inp.line_key == "tier1") & (inp.date == date)].amount_usd_bn.iloc[0])
    blocks = pd.concat([run_case(inp, A, date, c) for c in case_names(A)], ignore_index=True)
    delta = blocks.groupby(["case", "scenario"], sort=False).delta_eve_usd_bn.sum().reset_index()
    delta["loss_pct_t1"] = 100 * (-delta.delta_eve_usd_bn).clip(lower=0) / t1
    summ = []
    for c, g in delta.groupby("case", sort=False):
        w = g.loc[g.delta_eve_usd_bn.idxmin()]
        loss = max(0.0, -float(w.delta_eve_usd_bn))
        summ.append(dict(case=c, worst_scenario=w.scenario, worst_delta_eve_usd_bn=float(w.delta_eve_usd_bn), worst_loss_usd_bn=loss,
                         worst_loss_pct_t1=100 * loss / t1, room_to_15pct_pts=OUTLIER_PCT - 100 * loss / t1, tier1_usd_bn=t1))
    summ = pd.DataFrame(summ)
    for df in (blocks, delta, summ):
        df.insert(0, "date", date)
        df.insert(0, "label", LABEL)
        df.insert(0, "entity", "USBNA")
    return {"blocks": blocks, "delta": delta, "summary": summ}


def main() -> list:
    validate.check_freeze(validate.FROZEN_EVE)   # first: nothing is computed if the assumptions file differs from the recorded hash
    A, inp = ei.load_assumptions(), ei.build_inputs()
    res = run_all(inp, A, PHASE1_DATE)
    files = {"eve_blocks_2025-12-31.csv": res["blocks"], "eve_delta_2025-12-31.csv": res["delta"], "eve_summary_2025-12-31.csv": res["summary"]}
    for f, df in files.items():
        df.to_csv(OUT / f, index=False)
    return list(files)


if __name__ == "__main__":
    print(main())
