"""Asset-level inputs: carry income, value change under shocks, and the snapshot `inputs` dict.

Formula sources (memories/formula_provenance.md):
- dPV = -D dy + 0.5 C dy^2: Hull (2023) s.14.6 eq (14.8); modified duration s.14.5.1.
- Bill D = m/(1+y m), C = 2 m^2/(1+y m)^2 and par-bond D, C: derived from Hull s.14.5-14.6, App B.1.
- Forward factors from discount-factor ratios: Hull App B eq (B.1); rolled bills telescope to 1/D(1) - 1.
- Maturity-point shock vs cash-flow repricing: custom; Hull s.14.8 (duration covers only parallel shifts).
- Shock shapes/sizes: Basel SRP31.90-31.92 via curves.py.
- Reserve income rule, pool, reported metrics: custom (model_spec 2, 11 P4).
Facts carry the F-ids of memories/model_spec.md; inputs not in filings are assumptions A-xx.
"""
from pathlib import Path

import numpy as np
import pandas as pd

import curves
import mbs_data

OUT_DIR = Path(__file__).resolve().parents[1] / "outputs"
SIZES = {"parallel": 0.0200, "short": 0.0300, "long": 0.0225}   # F01

# Facts (USD bn), model_spec table F
RESERVES = 39.206            # F14
AFS_UST_AGENCY_FV = 28.770   # F13
AFS_UST_AGENCY_COST = 30.098  # F13
BOOK_YIELD = 0.0261          # F13
AGENCIES_USBNA = 4.732211    # F19, rounded 4.732 in F33
AGENCIES_F33 = 4.732
UST_BANK_LEVEL = 23.375035   # F19
MD_1Y = 3.390727             # F20 M.2.d: upper bound on bills (A-05)
RESERVES_RCK = 42.407131     # F24
T1_CONSOL, T1_USBNA = 58.917, 61.819590   # F12, F23

# MBS extension (model_spec 13; plan docs/plans/2026-12-07-mbs-pool-extension.md). USD bn at 31 Dec 2025.
# AFS agency MBS, bank_profile MBS-1 / MBS-2 (Note 4, printed p.79); HTM agency MBS, bank_profile MBS-4.
MBS_AFS_RES_FV, MBS_AFS_RES_COST = 38.010, 39.066     # bank_profile MBS-1
MBS_AFS_COM_FV, MBS_AFS_COM_COST = 7.742, 8.703       # bank_profile MBS-2
MBS_HTM_RES_FV, MBS_HTM_COM_FV = 64.479, 1.667        # bank_profile MBS-4 (HQLA split denominator only)
MBS_WAM = 5.8                                         # AFS MBS weighted-average maturity, bank_profile MBS-5
MBS_BOOK_YIELD = 0.0391                               # AFS MBS weighted-average yield, bank_profile MBS-5
# Fuster, Paligorova, Vickery (2026) Table A.4 panel B, PDF p.59 (lit_matrix row 55; NOT Table 1): (D, C quoted)
FUSTER_RMBS, FUSTER_CMBS = (4.68, -1.03), (6.03, -0.20)
MBS_CONV_UNITS = 100.0          # A-17: C in years^2 = 100 x quoted C (industry quote convention, assumed)
MBS_NEW_CONV_MULT = 2.0         # A-19: purchased current-coupon MBS has 2x the RMBS pool convexity (ours, unsourced)
MBS_WEDGE = 0.0065              # A-18: servicing + guarantee-fee wedge (ours, unsourced); range 0.40-0.90pp
# HQLA factors (reg_checklist MBS-1, MBS-2, MBS-4): Level 1 (Ginnie-type) 1.0, Level 2A (GSE) 0.85 (249.21(b)(2)), non-HQLA 0.
MBS_HQLA_FACTORS = {"L1": 1.0, "L2A": 0.85, "none": 0.0}
IORB_FILE = curves.DATA_DIR / "fred_IORB.csv"
LCR_FILE = OUT_DIR / "usb_lcr_quarterly.csv"
LCR_FILE_2022_23 = OUT_DIR / "usb_lcr_quarterly_2022_23.csv"

# 4Q22 Call Report facts, USD thousands as printed (memories/bank_profile.md 'Pre-shock 2022-23 and 2Q26
# additions', all Unverified; PDF page numbers of inputs/bank_filings/*-Call-Report-4Q22.pdf).
# fed = Schedule RC-A item 4 balances due from Federal Reserve Banks (p.20); ust_fv / ust_cost = RC-B item 1
# U.S. Treasury securities, AFS (p.20); agencies_fv = RC-B item 2 AFS fair value (p.20); md_1y = RC-B
# Memorandum 2.d remaining maturity <= 1 yr, all debt securities (p.23); t1 = RC-R item 26 (p.66).
USBNA_4Q22 = dict(fed=32_152_255, ust_fv=12_017_322, ust_cost=13_379_194, agencies_fv=4_791_462, md_1y=35_580,
                  t1=47_126_871)       # USBNA-Call-Report-4Q22.pdf
MUB_4Q22 = dict(fed=6_529_537, ust_fv=1_092_885, ust_cost=1_098_440, agencies_fv=3_518_214, md_1y=249_998,
                t1=10_888_123)         # MUFG-UnionBank-Call-Report-4Q22.pdf


def carry_income(weights: np.ndarray, yields: np.ndarray, horizon: float = 1.0) -> float:
    """Carry over `horizon` years: sum_i w_i * g_i * horizon (model_spec 2).

    Spec-signature helper (plan Task 5 interface); the pipeline builds income_rate in build_inputs and
    uses g @ x, so this is exercised by tests only."""
    return float(np.sum(np.asarray(weights, float) * np.asarray(yields, float)) * horizon)


def delta_pv(weights: np.ndarray, durations: np.ndarray, shock_bp: np.ndarray, convexities=None) -> float:
    """Pool value change, USD: sum_i w_i * (-D_i dy_i + 0.5 C_i dy_i^2), dy in decimal = bp/1e4 (Hull 14.8).

    Spec-signature helper (plan Task 5 interface); the pipeline uses the matrix dpv_per_usd, so this is
    exercised by tests only."""
    w, d = np.asarray(weights, float), np.asarray(durations, float)
    dy = np.asarray(shock_bp, float) / 1e4
    dpv = -d * dy
    if convexities is not None:
        dpv = dpv + 0.5 * np.asarray(convexities, float) * dy ** 2
    return float(np.sum(w * dpv))


# ---------- bond maths ----------

def bill_dur_conv(m: float, y: float):
    """Zero-coupon simple-yield bill: D = m/(1+y m), C = 2 m^2/(1+y m)^2 (model_spec 3)."""
    return m / (1 + y * m), 2 * m ** 2 / (1 + y * m) ** 2


def _cf_times(maturity: float) -> np.ndarray:
    t = np.arange(0.5, maturity + 1e-9, 0.5)
    return t if len(t) and abs(t[-1] - maturity) < 1e-9 else np.append(t, maturity)


def par_bond_price(coupon: float, maturity: float, y_new: float) -> float:
    """Price per 100 of a semiannual bullet with annual `coupon`, discounted at semiannual yield y_new."""
    t = _cf_times(maturity)
    cf = np.full(len(t), 100 * coupon / 2.0)
    cf[-1] += 100.0
    return float(np.sum(cf / (1 + y_new / 2.0) ** (2 * t)))


def par_dur_conv(maturity: float, y: float):
    """Par bullet at coupon = yield: D = [1-(1+y/2)^(-2M)]/y; C = sum CF t (t+1/2)/[P (1+y/2)^(2t+2)] (spec 3)."""
    d = (1 - (1 + y / 2.0) ** (-2 * maturity)) / y
    t = _cf_times(maturity)
    cf = np.full(len(t), 100 * y / 2.0)
    cf[-1] += 100.0
    c = np.sum(cf * t * (t + 0.5) / (100.0 * (1 + y / 2.0) ** (2 * t + 2)))
    return float(d), float(c)


# ---------- curve bootstrap (A-09) ----------

def _y_at(curve: pd.Series, t):
    return np.interp(t, curve.index.to_numpy(float), curve.to_numpy(float))


def bootstrap_discount(curve: pd.Series):
    """Discount factors on a grid: monthly to 1y (simple, D = 1/(1+y t)), semiannual par bootstrap to 30y (A-09)."""
    grid = [0.0] + list(np.arange(1, 13) / 12.0) + list(np.arange(1.5, 30.01, 0.5))
    df = {}
    for t in grid:
        if t <= 1.0 + 1e-12:
            df[t] = 1.0 / (1.0 + float(_y_at(curve, t)) * t)   # t = 0 gives D = 1
    semi = [0.5, 1.0]
    for t in np.arange(1.5, 30.01, 0.5):
        c = float(_y_at(curve, t))
        s = sum(df[k] for k in semi)
        df[t] = (1.0 - c / 2.0 * s) / (1.0 + c / 2.0)
        semi.append(t)
    g = np.array(sorted(df))
    return g, np.array([df[t] for t in g])


def interp_df(grid, df, t: float) -> float:
    """Log-linear interpolation of the discount factor (exact on grid points)."""
    return float(np.exp(np.interp(t, grid, np.log(df))))


def zero_rate(df: float, t: float) -> float:
    """Zero rate from a discount factor: simple for t <= 1, semiannual compounding beyond (A-09 convention)."""
    return (1 / df - 1) / t if t <= 1.0 + 1e-12 else 2 * (df ** (-1 / (2 * t)) - 1)


def df_from_zero(z: float, t: float) -> float:
    return 1 / (1 + z * t) if t <= 1.0 + 1e-12 else (1 + z / 2) ** (-2 * t)


def asset_shock(curve: pd.Series, scenario: str, sizes: dict, maturity: float, kind: str) -> float:
    """Delta y at the asset's maturity (maturity-point shock, custom; model_spec 3). Reserves: 0."""
    if kind == "reserves":
        return 0.0
    d = curves.apply_shock(curve, scenario, sizes) - curve
    return float(np.interp(maturity, curve.index.to_numpy(float), d.to_numpy(float)))


def cashflow_repricing(curve: pd.Series, scenario: str, sizes: dict, maturity: float, kind: str = "treasury") -> float:
    """Relative price change when the Basel shock is applied to each cash flow's zero rate (Hull s.14.8 check).

    Cash flows of a par bullet (coupon = y(M)) or a single bill payment; zero rates come from the
    bootstrapped base curve; shock read at each cash-flow time; full repricing, no Taylor expansion.
    """
    grid, df = bootstrap_discount(curve)
    if kind == "tbill":
        t = np.array([maturity]); cf = np.array([1.0])
    else:
        t = _cf_times(maturity)
        c = float(_y_at(curve, maturity))
        cf = np.full(len(t), c / 2.0); cf[-1] += 1.0
    base_df = np.array([interp_df(grid, df, x) for x in t])
    z = np.array([zero_rate(b, x) for b, x in zip(base_df, t)])
    d = (curves.apply_shock(pd.Series(0.0, index=t), scenario, sizes)).to_numpy()
    new_df = np.array([df_from_zero(zi + di, x) for zi, di, x in zip(z, d, t)])
    return float(np.sum(cf * new_df) / np.sum(cf * base_df) - 1.0)


def shock_check_table(curve: pd.Series, maturities, sizes: dict = SIZES) -> pd.DataFrame:
    """Per maturity and scenario: duration-only, second-order, full repricing at the maturity-point
    shock, and cash-flow zero-curve repricing. Bills (<= 1y) use the zero-coupon formulas."""
    rows = []
    for M in maturities:
        kind = "tbill" if M <= 1.0 else "treasury"
        y = float(_y_at(curve, M))
        d, c = bill_dur_conv(M, y) if kind == "tbill" else par_dur_conv(M, y)
        for s in curves.SCENARIOS:
            dy = asset_shock(curve, s, sizes, M, kind)
            dur_only = -d * dy
            second = dur_only + 0.5 * c * dy ** 2
            if kind == "tbill":
                full = (1 + y * M) / (1 + (y + dy) * M) - 1
            else:
                full = par_bond_price(y, M, y + dy) / 100.0 - 1
            cfr = cashflow_repricing(curve, s, sizes, M, kind)
            rows.append(dict(maturity=M, scenario=s, dy_bp=dy * 1e4, duration_only=dur_only, second_order=second,
                             full_maturity_point=full, cashflow_zero=cfr,
                             convexity_term=0.5 * c * dy ** 2,
                             gap_second_vs_cashflow=second - cfr,
                             gap_full_vs_cashflow=full - cfr,
                             gap_dur_vs_cashflow=dur_only - cfr))
    return pd.DataFrame(rows)


# ---------- snapshot inputs ----------

def _iorb(date: str) -> float:
    df = pd.read_csv(IORB_FILE)
    row = df[df["observation_date"] == date]
    if row.empty:
        raise ValueError(f"no IORB for {date}")
    return float(row.iloc[0]["IORB"]) / 100.0


def _lcr_4q25() -> dict:
    return _lcr_row(LCR_FILE, "2025-12-31")


def _lcr_row(file, quarter_end: str) -> dict:
    df = pd.read_csv(file)
    r = df[df["quarter_end"] == quarter_end].iloc[0]
    k = lambda c: float(r[c]) / 1000.0
    return dict(hqla_w=k("row_29_weighted"), level1=k("row_2_weighted"), level2a_unw=k("row_3_unweighted"),
                level2a_w=k("row_3_weighted"), outflows_w=k("row_19_weighted"), tnco=k("row_32_weighted"),
                adj_tnco=k("row_34_weighted"), alpha=float(r["outflow_adjustment_pct"]) / 100.0)


def build_inputs(snapshot_date: str = "2025-12-31", buckets=(2.0, 5.0, 10.0), bill_maturity: float = 0.25,
                 pool: str = "base", reserve_path: str = "a", reserve_spread_shift: float = 0.0,
                 tier1: str = "consol", fixed_duration: float = 5.0, l2a_duration: float = 5.0,
                 agencies_l2a: bool = False, reserves_floor: float = 0.0, alpha: float = None, x0_split=None,
                 outflow_multiplier: float = 1.0, bill_split: float = MD_1Y, sizes: dict = None,
                 facts: dict = None, include_mbs: bool = False, mbs_l2a="pro_rata", mbs_conv_scale: float = 1.0,
                 mbs_dur_shift: float = 0.0, mbs_wedge: float = MBS_WEDGE, allow_mbs_buy: bool = False) -> dict:
    """Build the `inputs` dict of model_spec section 7 for the 31 Dec 2025 snapshot.

    include_mbs (model_spec 13, default off; every default output is unchanged): appends the AFS agency MBS as
    sleeves mbs_l1, mbs_l2a, mbs_nonhqla (sell-only, bounds (0, x0_i)) and, with allow_mbs_buy, mbs_new (L2A,
    bounds (0, pool)). mbs_l2a: "pro_rata" (A-16 base) | "max" (all reported Level 2A is AFS) | USD bn amount.
    mbs_conv_scale, mbs_dur_shift, mbs_wedge: A-17 / A-18 sensitivities. Adds hqla_factor, hqla_level,
    fixed_level1_usd_bn, fixed_level2a_unw_usd_bn, book_yield_by_asset, book_loss_rate_by_asset.

    pool: base (63.244, F33) | upper (67.976, F15) | no_agency_bank_level (A-06 i) | rck_reserves (A-06 iii).
    buckets: Treasury maturities in years (A-01; P5). reserve_path: a (forward-consistent, A-03a) | b (flat IORB).
    facts: None for the 2025 snapshot. build_inputs_2022 passes a dict (reserves, ust_pool, agencies, bills_ub,
    tier1, lcr, book_yield, book_loss_rate, x0_target, label, provenance) that replaces the 2025 balance-sheet
    constants; every curve-dependent construction below is shared and unchanged.
    """
    sizes = sizes or SIZES
    if allow_mbs_buy and not include_mbs:
        raise ValueError("allow_mbs_buy requires include_mbs=True")
    if include_mbs and (facts or pool != "base" or agencies_l2a):
        raise ValueError("include_mbs supports only the base 2025 pool (no facts, pool='base', agencies_l2a=False)")
    curve = curves.load_curve(snapshot_date)
    grid, df = bootstrap_discount(curve)
    iorb0 = _iorb(snapshot_date)
    lc = facts["lcr"] if facts else _lcr_4q25()
    alpha = lc["alpha"] if alpha is None else alpha

    res0, ust_pool, agencies_fixed = RESERVES, AFS_UST_AGENCY_FV - AGENCIES_F33, AGENCIES_F33
    if pool == "base":
        pass
    elif pool == "upper":
        ust_pool = AFS_UST_AGENCY_FV
    elif pool == "no_agency_bank_level":
        ust_pool = UST_BANK_LEVEL
    elif pool == "rck_reserves":
        res0 = RESERVES_RCK
    else:
        raise ValueError(f"unknown pool {pool!r}")
    if facts:
        if pool != "base":
            raise ValueError("facts supplies its own pool; use pool='base'")
        res0, ust_pool, agencies_fixed = facts["reserves"], facts["ust_pool"], facts["agencies"]
        bill_split = facts["bills_ub"]
    bills0 = min(bill_split, ust_pool)
    ust0 = ust_pool - bills0
    P = res0 + ust_pool

    names = ["reserves", "tbills"] + (["treasuries"] if len(buckets) == 1 else [f"treasuries_{b:g}y" for b in buckets])
    kinds = ["reserves", "tbill"] + ["treasury"] * len(buckets)
    mats = np.array([0.0, bill_maturity] + [float(b) for b in buckets])
    n = len(names)
    x0 = np.zeros(n); x0[0], x0[1] = res0, bills0
    x0_target = facts["x0_target"] if facts else 4.0
    if x0_split is None:   # A-01: all in the bucket nearest the 4.0y wtd-avg maturity (F13)
        x0[2 + int(np.argmin([abs(b - x0_target) for b in buckets]))] = ust0
    else:                  # placement sensitivity: weights over buckets
        if len(x0_split) != len(buckets) or abs(sum(x0_split) - 1.0) > 1e-9:
            raise ValueError("x0_split must give one weight per bucket, summing to 1")
        x0[2:] = ust0 * np.asarray(x0_split, float)

    y_B = float(_y_at(curve, bill_maturity))
    g_B = 1.0 / interp_df(grid, df, 1.0) - 1.0
    if reserve_path == "a":
        g_R = g_B + (iorb0 - y_B) + reserve_spread_shift
    elif reserve_path == "b":
        g_R = iorb0
    else:
        raise ValueError(f"unknown reserve_path {reserve_path!r}")
    g = np.array([g_R, g_B] + [float(_y_at(curve, b)) for b in buckets])

    dur, conv = np.zeros(n), np.zeros(n)
    dur[1], conv[1] = bill_dur_conv(bill_maturity, y_B)
    for j, b in enumerate(buckets):
        dur[2 + j], conv[2 + j] = par_dur_conv(float(b), float(_y_at(curve, b)))
    dy = np.array([[asset_shock(curve, s, sizes, mats[i], kinds[i]) for i in range(n)] for s in curves.SCENARIOS])
    dpv = -dur * dy + 0.5 * conv * dy ** 2

    mbs = _mbs_block(curve, snapshot_date, sizes, lc, P, agencies_fixed, mbs_l2a, mbs_conv_scale, mbs_dur_shift,
                     mbs_wedge, allow_mbs_buy) if include_mbs else None
    P_old = P
    if mbs:
        names += mbs["names"]; kinds += mbs["kinds"]
        mats = np.concatenate([mats, mbs["mats"]]); x0 = np.concatenate([x0, mbs["x0"]])
        g = np.concatenate([g, mbs["g"]]); dur = np.concatenate([dur, mbs["dur"]]); conv = np.concatenate([conv, mbs["conv"]])
        dy = np.hstack([dy, mbs["dy"]]); dpv = np.hstack([dpv, mbs["dpv"]])
        P = P_old + float(mbs["x0"].sum())
        n = len(names)

    # fixed HQLA: L1_fix = L1 - pool (pool is all Level 1); durations assumed (A-10)
    l1_fix = lc["level1"] - P_old
    l2a = lc["level2a_unw"]
    l2a_mbs = 0.0
    if mbs:                     # A-16: the AFS sleeves leave the fixed parts
        l1_fix -= mbs["x0"][0]
        l2a_mbs = float(mbs["x0"][1])
    if agencies_l2a:   # A-12 sensitivity: agencies are Level 2A, not Level 1
        l1_fix -= agencies_fixed
        l2a += agencies_fixed
    # A-10: fixed assets are shocked at the tenor of their assumed duration (shock read at that tenor)
    dy_f1 = np.array([asset_shock(curve, s, sizes, fixed_duration, "treasury") for s in curves.SCENARIOS])
    dy_f2 = np.array([asset_shock(curve, s, sizes, l2a_duration, "treasury") for s in curves.SCENARIOS])
    d_l1 = -l1_fix * fixed_duration * dy_f1
    l2a_fix = l2a - l2a_mbs
    d_2a = -0.85 * l2a_fix * l2a_duration * dy_f2
    t1 = facts["tier1"] if facts else {"consol": T1_CONSOL, "usbna": T1_USBNA}[tier1]
    bounds = [(reserves_floor if i == 0 else 0.0, P) for i in range(len(names) - (len(mbs["names"]) if mbs else 0))]
    if mbs:
        bounds += mbs["bounds"](P)

    F, A = "model_spec F", "model_spec A"
    prov = {
        "assets": f"{A}-01/A-02; P5 | Unverified",
        "pool_usd_bn": f"{F}33, F15, F14, F13, F19 (A-06 variant '{pool}') | Unverified",
        "reported_mix_usd_bn": f"{F}14, F13, F19, F20; split A-05 | Unverified",
        "income_rate": f"curves.load_curve + fred_IORB.csv ({F}27); reserve path {reserve_path} (A-03) | Unverified",
        "maturity_years": f"{A}-01, A-02 | Unverified",
        "durations": f"par/bill formulas, Hull s.14.5 (A-04) | Unverified",
        "convexities": f"par/bill formulas, Hull s.14.6 (A-04) | Unverified",
        "dpv_per_usd": f"section 3 second-order, maturity-point shock (custom) | Unverified",
        "tier1_usd_bn": f"{F}12 / F23 | Verified",
        "hqla_weighted_usd_bn": f"{F}09 (usb_lcr_quarterly.csv row_29) | Verified",
        "level1_usd_bn": f"{F}09 | Verified", "level2a_unweighted_usd_bn": f"{F}09 | Verified",
        "tnco_usd_bn": f"{F}09 | Verified", "outflows_weighted_usd_bn": f"{F}09 | Verified",
        "outflow_adjustment": f"{F}09 | Verified", "outflow_multiplier": f"{A}-08 | Unverified",
        "fixed_hqla_dpv_usd_bn": f"{A}-10 durations {fixed_duration}/{l2a_duration}y; {A}-12 | Unverified",
        "bounds_usd_bn": f"{A}-14 | Unverified",
    }
    by = facts["book_yield"] if facts else BOOK_YIELD
    blr = facts["book_loss_rate"] if facts else (AFS_UST_AGENCY_COST - AFS_UST_AGENCY_FV) / AFS_UST_AGENCY_FV
    if facts:
        prov.update(facts["provenance"])
    out = dict(
        assets=tuple(names), asset_kinds=tuple(kinds), scenarios=curves.SCENARIOS, snapshot_date=snapshot_date,
        pool_usd_bn=float(P), reported_mix_usd_bn=x0, income_rate=g, maturity_years=mats, durations=dur,
        convexities=conv, dpv_per_usd=dpv, dy=dy, tier1_usd_bn=t1,
        hqla_weighted_usd_bn=lc["hqla_w"], level1_usd_bn=lc["level1"], level2a_unweighted_usd_bn=l2a,
        tnco_usd_bn=lc["tnco"], outflows_weighted_usd_bn=lc["outflows_w"], outflow_adjustment=alpha,
        outflow_multiplier=outflow_multiplier, fixed_hqla_dpv_usd_bn=d_l1 + d_2a,
        fixed_level1_dpv_usd_bn=d_l1, bounds_usd_bn=bounds,
        book_yield=by, book_loss_rate=blr,
        iorb0=iorb0, sizes=sizes, provenance=prov,
    )
    if facts:
        out["label"] = facts["label"]
    if mbs:
        k = len(mbs["names"])
        out["hqla_factor"] = np.concatenate([np.ones(n - k), mbs["factor"]])
        out["hqla_level"] = ("L1",) * (n - k) + mbs["level"]
        out["fixed_level1_usd_bn"] = float(l1_fix)
        out["fixed_level2a_unw_usd_bn"] = float(l2a_fix)
        out["book_yield_by_asset"] = np.concatenate([np.full(n - k, by), mbs["book_yield"]])
        out["book_loss_rate_by_asset"] = np.concatenate([np.where(np.array(kinds[:n - k]) == "treasury", blr, 0.0),
                                                         mbs["loss_rate"]])
        prov.update(mbs["prov"])
        prov["pool_usd_bn"] += "; plus AFS agency MBS FV (bank_profile MBS-1, MBS-2; model_spec 13) | Unverified"
        prov["reported_mix_usd_bn"] += "; MBS sleeves A-16 | Unverified"
        prov["fixed_hqla_dpv_usd_bn"] += "; fixed L1/L2A net of the AFS MBS sleeves (A-16) | Unverified"
    return out


def _mbs_block(curve, snapshot_date, sizes, lc, P, agencies_fixed, mbs_l2a, conv_scale, dur_shift, wedge, allow_buy) -> dict:
    """MBS sleeves for build_inputs(include_mbs=True): model_spec 13, assumptions A-16..A-19.

    Split (A-16): MBS-sourced Level 1 = reported Level 1 - pool - fixed agencies; MBS-sourced Level 2A = reported
    Level 2A unweighted (bank_profile MBS-6); each spread over all agency MBS (AFS + HTM, MBS-1, -2, -4) by fair value.
    The AFS remainder is non-HQLA (treated as encumbered; bank_profile MBS-7). Formula sources: dPV = -D dy + 0.5 C dy^2,
    Hull (2023) eq (14.8); split, yield, loss rate: custom.
    """
    afs_fv = MBS_AFS_RES_FV + MBS_AFS_COM_FV
    share = afs_fv / (afs_fv + MBS_HTM_RES_FV + MBS_HTM_COM_FV)
    l1_total = lc["level1"] - P - agencies_fixed
    l2a_rep = lc["level2a_unw"]
    x_l1 = l1_total * share
    if mbs_l2a == "pro_rata":
        x_l2a = l2a_rep * share
    elif mbs_l2a == "max":
        x_l2a = l2a_rep
    else:
        x_l2a = float(mbs_l2a)
    if not 0.0 <= x_l2a <= l2a_rep + 1e-12:
        raise ValueError(f"mbs_l2a_usd_bn={x_l2a:.3f} outside [0, reported Level 2A unweighted {l2a_rep:.3f}] "
                         "(fixed Level 2A would be negative)")
    if l1_total < 0 or x_l1 + x_l2a > afs_fv + 1e-12:
        raise ValueError(f"mbs_l2a_usd_bn={x_l2a:.3f}: AFS Level 1 {x_l1:.3f} + Level 2A exceeds AFS MBS fair value {afs_fv:.3f}")
    x_non = afs_fv - x_l1 - x_l2a
    x0 = np.array([x_l1, x_l2a, x_non])

    w_r, w_c = MBS_AFS_RES_FV / afs_fv, MBS_AFS_COM_FV / afs_fv
    D = w_r * FUSTER_RMBS[0] + w_c * FUSTER_CMBS[0] + dur_shift
    C = MBS_CONV_UNITS * (w_r * FUSTER_RMBS[1] + w_c * FUSTER_CMBS[1]) * conv_scale
    g_m = mbs_data.mortgage_rate(snapshot_date) - wedge
    loss = (MBS_AFS_RES_COST + MBS_AFS_COM_COST - afs_fv) / afs_fv           # D7, bank_profile MBS-1, MBS-2
    names, level = ["mbs_l1", "mbs_l2a", "mbs_nonhqla"], ["L1", "L2A", "none"]
    dur, conv = [D] * 3, [C] * 3
    book, lrate = [MBS_BOOK_YIELD] * 3, [loss] * 3
    x0_all = list(x0)
    if allow_buy:
        names.append("mbs_new"); level.append("L2A")
        dur.append(FUSTER_RMBS[0] + dur_shift)
        conv.append(MBS_CONV_UNITS * MBS_NEW_CONV_MULT * FUSTER_RMBS[1] * conv_scale)
        book.append(0.0); lrate.append(0.0); x0_all.append(0.0)
    m = len(names)
    dur, conv = np.array(dur, float), np.array(conv, float)
    dy_s = np.array([asset_shock(curve, s, sizes, MBS_WAM, "treasury") for s in curves.SCENARIOS])
    dy = np.tile(dy_s[:, None], (1, m))
    A = "model_spec A"
    return dict(
        names=names, kinds=["mbs"] * m, mats=np.full(m, MBS_WAM), x0=np.array(x0_all, float), g=np.full(m, g_m),
        dur=dur, conv=conv, dy=dy, dpv=-dur * dy + 0.5 * conv * dy ** 2,
        factor=np.array([MBS_HQLA_FACTORS[l] for l in level]), level=tuple(level),
        book_yield=np.array(book, float), loss_rate=np.array(lrate, float),
        bounds=lambda P_total: [(0.0, float(v)) for v in x0] + ([(0.0, float(P_total))] if allow_buy else []),
        prov={
            "mbs_split": f"{A}-16 pro rata by fair value over AFS+HTM agency MBS (bank_profile MBS-1, MBS-2, MBS-4, MBS-6; "
                         f"reg_checklist MBS-1, MBS-2); AFS L2A {x_l2a:.3f} | Unverified",
            "mbs_dur_conv": f"{A}-17 Fuster et al. Table A.4 panel B PDF p.59 (lit_matrix row 55), C x{MBS_CONV_UNITS:g}; "
                            f"shock read at WAM {MBS_WAM}y (bank_profile MBS-5) | Unverified",
            "mbs_yield": f"{A}-18 FRED MORTGAGE30US on or before {snapshot_date} minus wedge {wedge:.4f}; "
                         f"book yield {MBS_BOOK_YIELD} (bank_profile MBS-5) | Unverified",
            **({"mbs_new": f"{A}-19 purchased MBS: Level 2A, D {FUSTER_RMBS[0]}, C {MBS_NEW_CONV_MULT:g} x RMBS pool C | Unverified"}
               if allow_buy else {}),
        })


VARIANTS_2022 = {"base": "USB N.A. 4Q22", "with_union": "USB N.A. + Union Bank 4Q22"}


def build_inputs_2022(variant: str = "base", snapshot_date: str = "2022-12-30", **kw) -> dict:
    """`inputs` for the March 2023 replay on the actual 4Q22 balance sheet (custom; mirrors build_inputs).

    variant 'base': USB N.A. alone. 'with_union': USB N.A. plus MUFG Union Bank N.A. (both 4Q22 Call Reports).
    Pool = RC-A item 4 Fed balances (spot, not RC-K averages) + RC-B item 1 AFS Treasury fair value; RC-B item 2
    agencies stay fixed outside the pool. Bills = min(RC-B M.2.d <= 1-yr remaining maturity, Treasury pool)
    (A-05 rule; upper bound, covers all debt securities). Remaining Treasuries sit in the bucket nearest 4.0y
    (A-01 placement kept from 2025: the Call Report has no Treasury-only maturity). Tier 1 = RC-R item 26
    (sum of the two banks in the variant). LCR inputs = holding-company consolidated 4Q22 average-daily row in
    BOTH variants (no bank-level LCR exists). book_yield is carried from 4Q25 (F13, not a 2022 fact; it enters
    only the reported book-income columns, not the allocation). Not a statement about USB's actual behaviour.
    """
    if variant not in VARIANTS_2022:
        raise ValueError(f"unknown variant {variant!r}; use one of {sorted(VARIANTS_2022)}")
    banks = [USBNA_4Q22] + ([MUB_4Q22] if variant == "with_union" else [])
    tot = lambda k: sum(b[k] for b in banks)
    k = 1e-6
    ust_pool = tot("ust_fv") * k
    src = "bank_profile 'Pre-shock 2022-23' rows (USBNA" + (" + MUB" if variant == "with_union" else "") + " 4Q22) | Unverified"
    facts = dict(
        reserves=tot("fed") * k, ust_pool=ust_pool, agencies=tot("agencies_fv") * k,
        bills_ub=tot("md_1y") * k, tier1=tot("t1") * k, lcr=_lcr_row(LCR_FILE_2022_23, "2022-12-31"),
        book_yield=BOOK_YIELD, book_loss_rate=(tot("ust_cost") - tot("ust_fv")) / tot("ust_fv"),
        x0_target=4.0, label=VARIANTS_2022[variant],
        provenance={
            "pool_usd_bn": f"RC-A item 4 + RC-B item 1 AFS FV; {src}",
            "reported_mix_usd_bn": f"RC-A item 4, RC-B item 1, M.2.d (A-05 upper bound); {src}",
            "tier1_usd_bn": f"RC-R item 26; {src}",
            "hqla_weighted_usd_bn": "usb_lcr_quarterly_2022_23.csv 2022-12-31 row_29, holdco consolidated | Unverified",
            "level1_usd_bn": "usb_lcr_quarterly_2022_23.csv 2022-12-31 | Unverified",
            "level2a_unweighted_usd_bn": "usb_lcr_quarterly_2022_23.csv 2022-12-31 | Unverified",
            "tnco_usd_bn": "usb_lcr_quarterly_2022_23.csv 2022-12-31 | Unverified",
            "outflows_weighted_usd_bn": "usb_lcr_quarterly_2022_23.csv 2022-12-31 | Unverified",
            "outflow_adjustment": "usb_lcr_quarterly_2022_23.csv 2022-12-31 (85%) | Unverified",
        })
    return build_inputs(snapshot_date=snapshot_date, facts=facts, **kw)
