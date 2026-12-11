"""Validation: replay of frozen allocations through realized curves, and naive benchmarks (model_spec section 9).

Contractual replay (handoff audit item): Treasury bullets are bought at par on the snapshot date with
coupon = snapshot par yield at the bucket maturity, face = USD allocated; bills are 3M, bought at the
snapshot yield and rolled at maturity at the realized 3M yield; reserves earn the daily IORB.
Value of a bullet at date d: clean_price(coupon, M - age, par yield of curve(d) at M - age) (clean).
Predicted dPV: model_spec section 3 second-order formula with the snapshot durations/convexities and
the realized change of the par yield at each asset's maturity point (custom; formula_provenance "Replay design").
Frozen allocations: the files hashed in memories/global_plan.md ("Allocation freeze"); check_freeze() enforces it.
"""
import hashlib
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

import assets
import curves
import mbs_data

OUT = Path(__file__).resolve().parents[1] / "outputs"
FROZEN = {   # SHA-256 recorded in memories/global_plan.md before this module existed
    OUT / "frontier_base.csv": "b37ae06e99009bf6c8a38ff7ed6d675fa6b7085d96d5589426f02472c13e03b6",
    OUT / "frontier_theta.csv": "abb8419afc1a2761b6bc2b646fa7e8b9098477d6512972de187d73c2103d9e4a",
    OUT / "reported_mix.csv": "ddc56489524a56bd778533d5720854e79dba4d152a15e631693358979b147d97",
}


FROZEN_2023 = {OUT / "frontier_2023.csv": "fa54ae511eb5fcf2b3198ab02ca8129fd3ebc98a2aac19651c1099431918ea28"}   # CURVE-ONLY March 2023 frontier: SHA-256 recorded in memories/global_plan.md before run_2023 existed


FROZEN_SWITCHES = {OUT / "frontier_switches.csv": "b4b799ed794c3f66603b5117d840d8540e9eb116b00fc50e6d44f37bf0738aed"}   # model_spec 12 variants V0-V5: SHA-256 recorded in memories/global_plan.md before any replay on it


FROZEN_SWITCHES_2023 = {OUT / "frontier_switches_2023.csv": "5664726c15495041c317d389289dd9364c9ab0a4f132d1db270f061294e18680"}   # V0-V5 on the 2022-12-30 curve (curve-only): SHA-256 recorded in memories/global_plan.md before its replay


FROZEN_MBS = {OUT / "frontier_mbs.csv": "6a5f00cd296620e3f0924072e30e8051304bc055e48b1afee1d96b2f4c350f70"}   # model_spec 13 MBS extension (9 variants x theta x caps): SHA-256 recorded in memories/global_plan.md before any MBS replay code existed


FROZEN_MBS_2023 = {OUT / "frontier_mbs_2023.csv": "20ad94138ed79b679b04b1fb0addf8d4b5e1057289ec263ce10c8e1c7cb9f230"}   # M0 and M_BUY on the 2022-12-30 curve (curve-only): SHA-256 recorded in memories/global_plan.md before any MBS replay code existed
FROZEN_EVE = {OUT.parent / "inputs_model" / "eve_assumptions.csv": "d4c344435cd23ffb6eb9b761adb0ef5ece8ecc0d4ca8742f3883dd9ae1e3e43e"}   # whole-bank EVE assumptions (eve_method.md s5): SHA-256 recorded in memories/global_plan.md 2026-12-11 before any EVE number was computed


def build_frontier_2023(out: Path = OUT) -> Path:
    """CURVE-ONLY March 2023 frontier: optimal x*(cap), caps 0-15 step 0.5, no coverage row, on
    assets.build_inputs(snapshot_date="2022-12-30"). That applies the 2022-12-30 par curve and IORB (4.40%)
    to the 4Q25 pool structure, LCR inputs and Tier 1 (no 2022 bank data). Says nothing about USB in 2023."""
    import frontier
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    df = frontier.sweep(assets.build_inputs(snapshot_date="2022-12-30"), frontier.CAPS, None)
    p = out / "frontier_2023.csv"
    df.to_csv(p, index=False)
    return p


FROZEN_2023_ACTUAL = {
    OUT / "frontier_2023_actual_base.csv": "79b05f4169f7ff28e665c9a7798b51e90351915bf1074f610fcf26d6b23baf7a",
    OUT / "frontier_2023_actual_with_union.csv": "bdf898e10ca7065f4dc8df8011f651ec5bda50c22cf2a68c023904b93ea38311",
}   # filled from memories/global_plan.md (Allocation freeze addendum) before any replay code was written


def build_frontier_2023_actual(variant: str, out: Path = OUT) -> Path:
    """March 2023 frontier on USB's actual 4Q22 balance sheet: optimal x*(cap), caps 0-15 step 0.5, no coverage
    row, on assets.build_inputs_2022(variant) (pool, Tier 1 and x0 from the 4Q22 Call Reports; consolidated 4Q22 LCR
    row; 2022-12-30 curve and IORB). Labelled 'USB N.A. 4Q22' / 'USB N.A. + Union Bank 4Q22'; no claim about USB's behaviour."""
    import frontier
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    df = frontier.sweep(assets.build_inputs_2022(variant), frontier.CAPS, None)
    p = out / f"frontier_2023_actual_{variant}.csv"
    df.to_csv(p, index=False)
    return p


def check_freeze(frozen: dict = None) -> None:
    for path, h in (FROZEN if frozen is None else frozen).items():
        if hashlib.sha256(Path(path).read_bytes()).hexdigest() != h:
            raise RuntimeError(f"freeze violated: {path} differs from the hash recorded in global_plan.md")


@lru_cache(maxsize=1)
def _iorb_series() -> dict:
    df = pd.read_csv(assets.IORB_FILE)
    return {r.observation_date: float(r.IORB) / 100.0 for r in df.itertuples()}


def _iorb(date: str) -> float:
    return _iorb_series()[date]


def _curve_on_or_before(fn, date) -> pd.Series:
    d = pd.Timestamp(date)
    for k in range(8):
        try:
            return fn(str(d - pd.Timedelta(days=k))[:10])
        except ValueError:
            continue
    raise ValueError(f"no curve within 7 days before {date}")


def _bill_ladder(x, start_d, end_d, m_b, curve_fn):
    """Rolled-bill ladder from the snapshot: list of (buy_date, maturity_date, buy_yield, face). Stops once a bill covers `end_d`."""
    ladder, d0, cost = [], start_d, x
    while True:
        mat = d0 + pd.Timedelta(days=round(m_b * 365))
        m_act = (mat - d0).days / 365.0
        y0 = float(assets._y_at(_curve_on_or_before(curve_fn, d0), m_b))
        face = cost * (1 + y0 * m_act)
        ladder.append((d0, mat, y0, face))
        if mat > end_d:
            return ladder
        d0, cost = mat, face


def _held(ladder, d):
    for b in ladder:
        if b[0] <= d < b[1]:
            return b
    return ladder[-1]


def _bill_mkt(ladder, d, curve):
    d0, mat, y0, face = _held(ladder, d)
    rem = (mat - d).days / 365.0
    return face / (1 + float(assets._y_at(curve, rem)) * rem)


def _bill_accreted(ladder, d):
    d0, mat, y0, face = _held(ladder, d)
    m_act = (mat - d0).days / 365.0
    return face / (1 + y0 * m_act) * (1 + y0 * (d - d0).days / 365.0)


def clean_price(coupon: float, rem: float, y: float) -> float:
    """Clean price per 100 of a semiannual bullet `rem` years from maturity (coupon dates counted back from
    maturity, so aged bonds are off the 0.5y grid), discounted at semiannual yield y; accrued interest
    removed linearly (Treasury street convention). Custom; assets.par_bond_price assumes a coupon date."""
    t = rem - 0.5 * np.arange(int(np.ceil(rem / 0.5 - 1e-12)))
    t = t[t > 1e-12]
    cf = np.full(len(t), 100 * coupon / 2.0)
    cf[0] += 100.0   # t is descending: first element is maturity
    dirty = float(np.sum(cf / (1 + y / 2.0) ** (2 * t)))
    accrued = 100 * coupon / 2.0 * (1 - t[-1] / 0.5)
    return dirty - accrued


def replay(weights: np.ndarray, start: str, end: str, inputs: dict, curve_fn=curves.load_curve, iorb_fn=None) -> dict:
    """Replay frozen `weights` (USD bn per asset, bought at inputs['snapshot_date']) over [start, end].

    Returns USD bn: mtm_change (clean value change of bonds + bills net of bill accretion), accrued_income,
    predicted_delta_pv (section 3 on the realized yield change), plus mtm_rate_effect / mtm_aging_effect
    (bills' and MBS mtm are counted in the rate effect) and income by sleeve. Kind 'mbs' (model_spec 13, plan D10):
    income_mbs / mtm_mbs / predicted_delta_pv_mbs and predicted_dy_tenor_mbs = assets.MBS_WAM.
    """
    iorb_fn = iorb_fn or _iorb
    w = np.asarray(weights, float)
    s, e, snap = pd.Timestamp(start), pd.Timestamp(end), pd.Timestamp(inputs["snapshot_date"])
    if not (snap <= s < e):
        raise ValueError("need snapshot_date <= start < end")
    tau = (e - s).days / 365.0
    c_snap, c_s, c_e = (_curve_on_or_before(curve_fn, d) for d in (snap, s, e))
    kinds, mats = inputs["asset_kinds"], np.asarray(inputs["maturity_years"], float)
    inc_res = inc_bills = inc_bonds = mtm_bills = mtm_rate = mtm_age = 0.0
    inc_mbs = mtm_mbs = 0.0
    dy = np.zeros(len(w))
    for i, (k, M) in enumerate(zip(kinds, mats)):
        x = w[i]
        if k == "reserves":
            days = pd.date_range(s, e - pd.Timedelta(days=1))
            inc_res += x * sum(iorb_fn(str(d)[:10]) for d in days) / 365.0
            continue
        dy[i] = float(assets._y_at(c_e, M) - assets._y_at(c_s, M))   # MBS: realized Treasury change at the 5.8y WAM
        if k == "mbs":
            # model_spec 13 / plan D10: MTM = x (MBB_close(end)/MBB_close(start) - 1), unadjusted closes (price return,
            # distributions excluded); accrual = x g_mbs tau (income_rate = FRED 30y mortgage rate - wedge, A-18).
            inc_mbs += x * float(inputs["income_rate"][i]) * tau
            mtm_mbs += x * (mbs_data.mbb_close(end) / mbs_data.mbb_close(start) - 1.0)
        elif k == "tbill":
            lad = _bill_ladder(x, snap, e, M, curve_fn)
            inc_bills += _bill_accreted(lad, e) - _bill_accreted(lad, s)
            mtm_bills += (_bill_mkt(lad, e, c_e) - _bill_mkt(lad, s, c_s)) - (_bill_accreted(lad, e) - _bill_accreted(lad, s))
        else:
            cpn = float(assets._y_at(c_snap, M))
            rem_s, rem_e = M - (s - snap).days / 365.0, M - (e - snap).days / 365.0
            if rem_e <= 0:
                raise ValueError("bond matures inside the window; not supported")
            v_s = x * clean_price(cpn, rem_s, float(assets._y_at(c_s, rem_s))) / 100.0
            v_aged = x * clean_price(cpn, rem_e, float(assets._y_at(c_s, rem_e))) / 100.0
            v_e = x * clean_price(cpn, rem_e, float(assets._y_at(c_e, rem_e))) / 100.0
            inc_bonds += x * cpn * tau
            mtm_age += v_aged - v_s
            mtm_rate += v_e - v_aged
    mtm_rate += mtm_bills + mtm_mbs
    pi = w * (-np.asarray(inputs["durations"]) * dy + 0.5 * np.asarray(inputs["convexities"]) * dy ** 2)
    pred = float(np.sum(pi))
    ism = np.array([k == "mbs" for k in kinds])
    return dict(mtm_change=mtm_rate + mtm_age, accrued_income=inc_res + inc_bills + inc_bonds + inc_mbs,
                income_mbs=inc_mbs, mtm_mbs=mtm_mbs, predicted_delta_pv_mbs=float(pi[ism].sum()),
                predicted_dy_tenor_mbs=assets.MBS_WAM,
                predicted_delta_pv=pred, mtm_rate_effect=mtm_rate, mtm_aging_effect=mtm_age,
                income_reserves=inc_res, income_bills=inc_bills, income_bonds=inc_bonds,
                model_prorated_income=float(w @ np.asarray(inputs["income_rate"]) * tau))


def benchmarks(inputs: dict) -> pd.DataFrame:
    """Naive allocations (model_spec section 9): reported mix x0, all reserves, all bills, equal weight over
    reserves / bills / Treasuries (the Treasury third sits where x0 places its Treasuries)."""
    P, names, x0 = inputs["pool_usd_bn"], list(inputs["assets"]), np.asarray(inputs["reported_mix_usd_bn"], float)
    n = len(names)
    res, bil = np.zeros(n), np.zeros(n)
    res[0], bil[1] = P, P
    eq = np.zeros(n)
    eq[0] = eq[1] = P / 3
    ust = x0.copy(); ust[:2] = 0.0
    eq += ust / ust.sum() * (P / 3)
    rows = [("reported_mix", x0), ("all_reserves", res), ("all_bills", bil), ("equal_weight", eq)]
    return pd.DataFrame([dict(benchmark=b, **{f"w_{a}": float(v) for a, v in zip(names, w)}) for b, w in rows])


WINDOWS = {"drift_dec31_feb27": ("2025-12-31", "2026-02-27"), "oil_feb27_jun30": ("2026-02-27", "2026-06-30"),
           "full_dec31_jun30": ("2025-12-31", "2026-06-30")}
USB_NII_FY2025 = 16.765   # USD bn, taxable-equivalent; bank_profile.md row "NII level, FY2025" (Verified 2026-12-08; EX-13 non-GAAP reconciliation; GAAP NII 16.649)
USB_NII_SENS_4Q25 = {"p200": 0.80, "m200": -1.83, "p50": -0.07, "m50": -0.02}   # % of NII, bank_profile.md (Verified)
USB_NII_SENS_2Q26 = {"p200": 0.29, "m200": 0.79, "p50": 0.0, "m50": 0.49}   # % of NII, 10-Q 2Q26 Table 9 p.20 (Verifier-confirmed)


def _frozen_allocations(inputs: dict) -> pd.DataFrame:
    """Optimal rows of the frozen frontier files, with set label, cap, theta and weights."""
    w = [f"w_{a}" for a in inputs["assets"]]
    fb, ft = pd.read_csv(OUT / "frontier_base.csv"), pd.read_csv(OUT / "frontier_theta.csv")
    fb["set"] = np.where(fb["theta"].isna(), "frozen_loss_cap", "frozen_theta")
    ft["set"] = "frozen_theta"
    df = pd.concat([fb, ft], ignore_index=True)
    df = df[df["status"] == "optimal"].drop_duplicates(["set", "cap_pct_tier1", "theta"])
    return df[["set", "cap_pct_tier1", "theta"] + w].reset_index(drop=True)


def _result_row(a, wname: str, wcols: list, r: dict) -> dict:
    return dict(set=a["set"], label=a["label"], cap_pct_tier1=a.get("cap_pct_tier1"), theta=a.get("theta"),
                window=wname, **{c: a[c] for c in wcols},
                accrued_income_usd_bn=r["accrued_income"], mtm_change_usd_bn=r["mtm_change"],
                total_return_usd_bn=r["accrued_income"] + r["mtm_change"],
                mtm_rate_effect_usd_bn=r["mtm_rate_effect"], mtm_aging_effect_usd_bn=r["mtm_aging_effect"],
                predicted_delta_pv_usd_bn=r["predicted_delta_pv"],
                prediction_error_usd_bn=r["mtm_rate_effect"] - r["predicted_delta_pv"],
                model_prorated_income_usd_bn=r["model_prorated_income"],
                income_reserves_usd_bn=r["income_reserves"], income_bills_usd_bn=r["income_bills"],
                income_bonds_usd_bn=r["income_bonds"])


def run_all(out: Path = OUT):
    import optimize
    check_freeze()
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    inp = assets.build_inputs()
    wcols = [f"w_{a}" for a in inp["assets"]]
    alloc = _frozen_allocations(inp)
    bm = benchmarks(inp)
    bm.insert(0, "set", "benchmark")
    bm = bm.rename(columns={"benchmark": "label"})
    alloc["label"] = [f"{s} cap={c:g} theta={'' if pd.isna(t) else t}" for s, c, t in
                      zip(alloc["set"], alloc["cap_pct_tier1"], alloc["theta"])]
    allx = pd.concat([alloc, bm], ignore_index=True)
    rows = []
    for _, a in allx.iterrows():
        w = a[wcols].to_numpy(float)
        for wname, (s, e) in WINDOWS.items():
            r = replay(w, s, e, inp)
            rows.append(_result_row(a, wname, wcols, r))
    res = pd.DataFrame(rows)
    res.to_csv(out / "replay_results.csv", index=False)

    # context comparison with USB's reported figures (not like-for-like; see model_spec 9 and 10)
    lcr = pd.read_csv(assets.LCR_FILE).set_index("quarter_end")
    adj = float(lcr.loc["2025-12-31", "row_34_weighted"]) / 1000.0
    x0 = np.asarray(inp["reported_mix_usd_bn"], float)
    cmp_rows = []
    for q in ("2025-12-31", "2026-03-31", "2026-06-30"):
        cmp_rows.append(dict(topic="lcr", item=f"USB reported average LCR, {q}", usb_value=float(lcr.loc[q, "lcr_pct"]),
                             model_value=np.nan, unit="percent", note="reported (F11)"))
    full_x0 = res[(res["label"] == "reported_mix") & (res["window"] == "full_dec31_jun30")].iloc[0]
    d_lcr = 100 * full_x0["mtm_change_usd_bn"] / adj
    cmp_rows.append(dict(topic="lcr", item="change 4Q25 to 2Q26, pool MTM only, reported mix",
                         usb_value=float(lcr.loc["2026-06-30", "lcr_pct"] - lcr.loc["2025-12-31", "lcr_pct"]),
                         model_value=float(d_lcr), unit="percentage points",
                         note="model: pool clean MTM / adjusted TNCO 4Q25; ignores fixed HQLA, flows, daily averaging"))
    m0 = optimize.report_metrics(inp, x0)
    for k, pct in USB_NII_SENS_4Q25.items():
        cmp_rows.append(dict(topic="nii", item=f"NII sensitivity {k}, 31 Dec 2025", usb_value=pct * USB_NII_FY2025 / 100,
                             model_value=m0[f"dnii_{k}_usd_bn"], unit="USD bn",
                             note="usb: reported % x FY2025 NII; model: reported-mix pool only, full pass-through, constant balance sheet"))
    for k, pct in USB_NII_SENS_2Q26.items():
        cmp_rows.append(dict(topic="nii", item=f"NII sensitivity {k}, 30 Jun 2026", usb_value=pct * USB_NII_FY2025 / 100,
                             model_value=m0[f"dnii_{k}_usd_bn"], unit="USD bn",
                             note="usb: 2Q26 reported % applied to FY2025 NII (not 2Q26 NII); model: same 4Q25-snapshot "
                                  "reported-mix pool figure as 31 Dec 2025 (pool and mix are the 4Q25 snapshot), full pass-through, constant balance sheet"))
    pd.DataFrame(cmp_rows).to_csv(out / "usb_comparison.csv", index=False)
    _figure(out, res)
    return res


def _figure(out: Path, res: pd.DataFrame, window="oil_feb27_jun30", set_name="frozen_loss_cap", fname="fig_replay.png",
            xlabel="loss cap, % of Tier 1 (allocation chosen on 31 Dec 2025)",
            ylabel="return over 27 Feb-30 Jun 2026, USD bn"):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    o = res[res["window"] == window]
    f = o[o["set"] == set_name].sort_values("cap_pct_tier1")
    fig, ax = plt.subplots(figsize=(7.5, 4.6))
    ax.plot(f["cap_pct_tier1"], f["total_return_usd_bn"], color="#0072B2", lw=2, label="frozen optimum (income + MTM)")
    ax.plot(f["cap_pct_tier1"], f["accrued_income_usd_bn"], color="#0072B2", lw=1, ls="--", label="frozen optimum, income only")
    for (_, b), c in zip(o[o["set"] == "benchmark"].iterrows(), ("#D55E00", "#009E73", "#CC79A7", "#E69F00")):
        ax.axhline(b["total_return_usd_bn"], color=c, lw=1.2, label=f"{b['label']} (income + MTM)")
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.legend(fontsize=7)
    fig.tight_layout(); fig.savefig(out / fname, dpi=150); plt.close(fig)


WINDOWS_2023 = {"drift_dec30_feb28": ("2022-12-30", "2023-02-28"), "stress_feb28_mar31": ("2023-02-28", "2023-03-31"),
                "full_dec30_mar31": ("2022-12-30", "2023-03-31")}
CURVE_ONLY = "curve-only"


def run_2023(out: Path = OUT, frontier_file: str = "frontier_2023.csv", frozen: dict = None,
             results_file: str = "replay_2023_results.csv", group_col: str = None, figure: bool = True) -> pd.DataFrame:
    """CURVE-ONLY March 2023 replay (model_spec s9 item (ii)). Frozen allocations = frontier_2023.csv (hash checked),
    built on the 2022-12-30 curve and IORB with the 4Q25 pool structure, LCR inputs and Tier 1 (no 2022 bank data).
    Same contractual replay as run_all; no USB LCR/NII comparison and no claim about USB in 2023.
    Options (defaults = the base replay): another frozen frontier file with its hash dict, its results file name,
    `group_col` (e.g. 'variant', carried into the results; benchmarks get 'benchmark') and `figure`."""
    check_freeze(FROZEN_2023 if frozen is None else frozen)
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    inp = assets.build_inputs(snapshot_date="2022-12-30")
    wcols = [f"w_{a}" for a in inp["assets"]]
    fr = pd.read_csv(OUT / frontier_file)
    fr = fr[fr["status"].isin(["optimal", "not_binding"])]   # not_binding rows carry the unconstrained optimum
    keep = ["set", "cap_pct_tier1", "theta"] + wcols + ([group_col] if group_col else [])
    fr = fr.assign(set="frozen_loss_cap_curve_only")[keep]
    fr["label"] = [f"{CURVE_ONLY} " + (f"{g} " if group_col else "") + f"cap={c:g}" for c, g in
                   zip(fr["cap_pct_tier1"], fr[group_col] if group_col else fr["cap_pct_tier1"])]
    bm = benchmarks(inp)
    bm.insert(0, "set", "benchmark")
    bm = bm.rename(columns={"benchmark": "label"})
    bm["label"] = [f"{b} ({CURVE_ONLY})" for b in bm["label"]]
    if group_col:
        bm[group_col] = "benchmark"
    rows = []
    for _, a in pd.concat([fr, bm], ignore_index=True).iterrows():
        w = a[wcols].to_numpy(float)
        for wname, (s, e) in WINDOWS_2023.items():
            r = replay(w, s, e, inp)
            row = _result_row(a, wname, wcols, r)
            rows.append(dict({group_col: a[group_col]}, **row) if group_col else row)
    res = pd.DataFrame(rows)
    res.to_csv(out / results_file, index=False)
    if figure:
        _figure(out, res, "stress_feb28_mar31", "frozen_loss_cap_curve_only", "fig_replay_2023.png",
                "loss cap, % of Tier 1 (curve-only: 2022-12-30 curve on 4Q25 pool structure)",
                "return over 28 Feb-31 Mar 2023, USD bn (curve-only replay)")
    return res


def run_2023_actual(variant: str, out: Path = OUT) -> pd.DataFrame:
    """March 2023 replay on USB's actual 4Q22 balance sheet ('USB N.A. 4Q22' or 'USB N.A. + Union Bank 4Q22').
    Frozen allocations = frontier_2023_actual_<variant>.csv (hash checked before anything is read), replayed over the
    run_2023 windows with the same contractual replay; benchmarks use the 4Q22 reported mix x0 (inputs from
    assets.build_inputs_2022). No claim about USB's actual behaviour; the LCR inputs are holding-company consolidated."""
    check_freeze(FROZEN_2023_ACTUAL)
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    inp = assets.build_inputs_2022(variant)
    lab, setname = inp["label"], f"frozen_loss_cap_actual_{variant}"
    wcols = [f"w_{a}" for a in inp["assets"]]
    fr = pd.read_csv(OUT / f"frontier_2023_actual_{variant}.csv")
    fr = fr[fr["status"].isin(["optimal", "not_binding"])]
    fr = fr.assign(set=setname)[["set", "cap_pct_tier1", "theta"] + wcols]
    fr["label"] = [f"{lab} cap={c:g}" for c in fr["cap_pct_tier1"]]
    bm = benchmarks(inp)
    bm.insert(0, "set", "benchmark")
    bm = bm.rename(columns={"benchmark": "label"})
    bm["label"] = [f"{b} ({lab})" for b in bm["label"]]
    rows = []
    for _, a in pd.concat([fr, bm], ignore_index=True).iterrows():
        w = a[wcols].to_numpy(float)
        for wname, (s, e) in WINDOWS_2023.items():
            rows.append(_result_row(a, wname, wcols, replay(w, s, e, inp)))
    res = pd.DataFrame(rows)
    res.to_csv(out / f"replay_2023_actual_{variant}_results.csv", index=False)
    _figure(out, res, "stress_feb28_mar31", setname, f"fig_replay_2023_actual_{variant}.png",
            f"loss cap, % of Tier 1 ({lab}; allocation chosen on 2022-12-30)",
            "return over 28 Feb-31 Mar 2023, USD bn (replay of a model allocation)")
    return res


if __name__ == "__main__":
    import sys
    if "--build-2023" in sys.argv:
        print("frontier written to", build_frontier_2023())
        for v in assets.VARIANTS_2022:
            print("frontier written to", build_frontier_2023_actual(v))
    else:
        run_all()
        run_2023()
        for v in assets.VARIANTS_2022:
            run_2023_actual(v)
        print("outputs written to", OUT)
