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
IORB_FILE = curves.DATA_DIR / "fred_IORB.csv"
LCR_FILE = OUT_DIR / "usb_lcr_quarterly.csv"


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
    df = pd.read_csv(LCR_FILE)
    r = df[df["quarter_end"] == "2025-12-31"].iloc[0]
    k = lambda c: float(r[c]) / 1000.0
    return dict(hqla_w=k("row_29_weighted"), level1=k("row_2_weighted"), level2a_unw=k("row_3_unweighted"),
                level2a_w=k("row_3_weighted"), outflows_w=k("row_19_weighted"), tnco=k("row_32_weighted"),
                adj_tnco=k("row_34_weighted"), alpha=float(r["outflow_adjustment_pct"]) / 100.0)


def build_inputs(snapshot_date: str = "2025-12-31", buckets=(2.0, 5.0, 10.0), bill_maturity: float = 0.25,
                 pool: str = "base", reserve_path: str = "a", reserve_spread_shift: float = 0.0,
                 tier1: str = "consol", fixed_duration: float = 5.0, l2a_duration: float = 5.0,
                 agencies_l2a: bool = False, reserves_floor: float = 0.0, alpha: float = None, x0_split=None,
                 outflow_multiplier: float = 1.0, bill_split: float = MD_1Y, sizes: dict = None) -> dict:
    """Build the `inputs` dict of model_spec section 7 for the 31 Dec 2025 snapshot.

    pool: base (63.244, F33) | upper (67.976, F15) | no_agency_bank_level (A-06 i) | rck_reserves (A-06 iii).
    buckets: Treasury maturities in years (A-01; P5). reserve_path: a (forward-consistent, A-03a) | b (flat IORB).
    """
    sizes = sizes or SIZES
    curve = curves.load_curve(snapshot_date)
    grid, df = bootstrap_discount(curve)
    iorb0 = _iorb(snapshot_date)
    lc = _lcr_4q25()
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
    bills0 = min(bill_split, ust_pool)
    ust0 = ust_pool - bills0
    P = res0 + ust_pool

    names = ["reserves", "tbills"] + (["treasuries"] if len(buckets) == 1 else [f"treasuries_{b:g}y" for b in buckets])
    kinds = ["reserves", "tbill"] + ["treasury"] * len(buckets)
    mats = np.array([0.0, bill_maturity] + [float(b) for b in buckets])
    n = len(names)
    x0 = np.zeros(n); x0[0], x0[1] = res0, bills0
    if x0_split is None:   # A-01: all in the bucket nearest the 4.0y wtd-avg maturity (F13)
        x0[2 + int(np.argmin([abs(b - 4.0) for b in buckets]))] = ust0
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

    # fixed HQLA: L1_fix = L1 - pool (pool is all Level 1); durations assumed (A-10)
    l1_fix = lc["level1"] - P
    l2a = lc["level2a_unw"]
    if agencies_l2a:   # A-12 sensitivity: agencies are Level 2A, not Level 1
        l1_fix -= agencies_fixed
        l2a += agencies_fixed
    # A-10: fixed assets are shocked at the tenor of their assumed duration (shock read at that tenor)
    dy_f1 = np.array([asset_shock(curve, s, sizes, fixed_duration, "treasury") for s in curves.SCENARIOS])
    dy_f2 = np.array([asset_shock(curve, s, sizes, l2a_duration, "treasury") for s in curves.SCENARIOS])
    d_l1 = -l1_fix * fixed_duration * dy_f1
    d_2a = -0.85 * l2a * l2a_duration * dy_f2
    t1 = {"consol": T1_CONSOL, "usbna": T1_USBNA}[tier1]
    bounds = [(reserves_floor if i == 0 else 0.0, P) for i in range(n)]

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
    return dict(
        assets=tuple(names), asset_kinds=tuple(kinds), scenarios=curves.SCENARIOS, snapshot_date=snapshot_date,
        pool_usd_bn=float(P), reported_mix_usd_bn=x0, income_rate=g, maturity_years=mats, durations=dur,
        convexities=conv, dpv_per_usd=dpv, dy=dy, tier1_usd_bn=t1,
        hqla_weighted_usd_bn=lc["hqla_w"], level1_usd_bn=lc["level1"], level2a_unweighted_usd_bn=l2a,
        tnco_usd_bn=lc["tnco"], outflows_weighted_usd_bn=lc["outflows_w"], outflow_adjustment=alpha,
        outflow_multiplier=outflow_multiplier, fixed_hqla_dpv_usd_bn=d_l1 + d_2a,
        fixed_level1_dpv_usd_bn=d_l1, bounds_usd_bn=bounds,
        book_yield=BOOK_YIELD, book_loss_rate=(AFS_UST_AGENCY_COST - AFS_UST_AGENCY_FV) / AFS_UST_AGENCY_FV,
        iorb0=iorb0, sizes=sizes, provenance=prov,
    )
