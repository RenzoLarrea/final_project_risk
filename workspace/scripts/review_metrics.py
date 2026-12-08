"""Reporting additions after the 2026-12-07 paper gap review (docs/review/review_2026-12-07_paper.md).

Eight NEW output files (plus nine draft-3 files from main_draft3, see the block comment below); no model, objective, constraint or snapshot change, and no existing output is rewritten
(validate.check_freeze is run first). Everything is a readout or arithmetic on existing outputs:
  repositioning.csv, replay_windows.csv, frontier_returns.csv, limit_utilization.csv, pool_duration.csv,
  funding_profile.csv, category2_shortfall.csv, repositioning_split.csv.
Sources: all formulas custom (simple ratios and differences) except report_metrics (optimize.py, model_spec s.11 P4
book-basis convention), payback_years (switches.py, model_spec s.12) and the LCR relations (12 CFR 249.30; LCR
template rows 1-35 of the USB public LCR disclosure, p.2 of US-Bank-Public-LCR-Disclosure-4Q25.pdf).

Labelled assumptions (also written to the assumption_note column of repositioning.csv):
- All realized-loss and income figures are PRE-TAX. No tax rate is sourced, so none is applied.
- Realized loss is the model's UPPER BOUND (line-average book loss rate F13 on every Treasury sold).
- CET1 = 51.665 USD bn and Tier 1 = 58.917 USD bn at 31 Dec 2025 (memories/bank_profile.md, Verified).
- Book-basis income: retained securities at the 2.61% book yield (F13), additions at the market yield (P4).
- Category II alpha = 1.00 is a COUNTERFACTUAL for USB, whose published outflow adjustment is 85% (row 33).
"""
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import assets  # noqa: E402
import curves  # noqa: E402
import optimize  # noqa: E402
import switches  # noqa: E402
import validate  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "workspace" / "outputs"

CET1_USD_BN = 51.665      # bank_profile.md, 8-K 2026-01-20 Capital Position table (Verified)
TIER1_USD_BN = 58.917     # = assets.T1_CONSOL
NOTE = ("PRE-TAX (tax rate not sourced, none applied); realized loss = upper bound (F13 line-average rate on every "
        "Treasury sold); book basis = retained securities at 2.61% book yield, additions at market yield (P4); "
        "x0 = reported totals in the A-05/A-01 buckets")
WINDOWS = ("drift_dec31_feb27", "oil_feb27_jun30", "full_dec31_jun30")
CAPS_V0 = (3.0, 5.0, 10.0, 15.0)
CAPS_REINV = (3.5, 5.0, 10.0)
CAPS_V3 = (3.0, 5.0, 10.0)


def earnback(realized_loss: float, gain: float) -> float:
    """realized loss / income gain (years); NaN (n/a) when the gain is <= 0. Same form as switches.payback_years."""
    return float(realized_loss / gain) if gain > 0 else float("nan")


def _is(series, theta):
    return series.isna() if theta is None else series == theta


def _weights(df, base):
    return df[[f"w_{a}" for a in base["assets"]]].to_numpy(float)


# ---------------------------------------------------------------- 1 repositioning
def repositioning(base: dict, fs: pd.DataFrame) -> pd.DataFrame:
    x0 = np.asarray(base["reported_mix_usd_bn"], float)
    m0 = optimize.report_metrics(base, x0)
    book0 = m0["book_income_usd_bn"]
    inc0 = float(np.asarray(base["income_rate"], float) @ x0)

    def row(variant, theta, cap, status, x, income, payback, note=""):
        if x is None:
            nan = float("nan")
            return dict(variant=variant, theta=theta, cap_pct_tier1=cap, status=status, sold_usd_bn=nan,
                        sold_treasuries_usd_bn=nan, realized_loss_ub_usd_bn=nan, loss_pct_cet1=nan, loss_pct_tier1=nan,
                        income_market_usd_bn=nan, income_x0_market_usd_bn=inc0, market_gain_usd_bn=nan,
                        income_book_usd_bn=nan, income_x0_book_usd_bn=book0, book_gain_usd_bn=nan,
                        payback_market_years=nan, earnback_book_years=nan, assumption_note=NOTE)
        m = optimize.report_metrics(base, x)
        loss = m["realized_loss_ub_usd_bn"]
        bg = m["book_income_usd_bn"] - book0
        return dict(variant=variant, theta=theta, cap_pct_tier1=cap, status=status, sold_usd_bn=m["sold_usd_bn"],
                    sold_treasuries_usd_bn=m["sold_treasuries_usd_bn"], realized_loss_ub_usd_bn=loss,
                    loss_pct_cet1=100 * loss / CET1_USD_BN, loss_pct_tier1=100 * loss / TIER1_USD_BN,
                    income_market_usd_bn=income, income_x0_market_usd_bn=inc0, market_gain_usd_bn=income - inc0,
                    income_book_usd_bn=m["book_income_usd_bn"], income_x0_book_usd_bn=book0, book_gain_usd_bn=bg,
                    payback_market_years=payback, earnback_book_years=earnback(loss, bg), assumption_note=NOTE)

    rows = [row("x0", float("nan"), float("nan"), "reported", x0, inc0, float("nan"))]
    rows[0].update(earnback_book_years=float("nan"))
    for v in ("V0", "V2", "V3"):
        d = fs[fs.variant == v]
        for _, r in d.iterrows():
            if r.status == "infeasible":
                rows.append(row(v, r.theta, r.cap_pct_tier1, r.status, None, float("nan"), float("nan")))
                continue
            x = np.array([r[f"w_{a}"] for a in base["assets"]], float)
            if v != "V0" and optimize.report_metrics(base, x)["sold_usd_bn"] <= 0:
                continue                      # V2/V3 listed only where they sell
            rows.append(row(v, r.theta, r.cap_pct_tier1, r.status, x, r.income, r.payback_years))
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- 2 replay windows
def replay_windows(rs: pd.DataFrame) -> pd.DataFrame:
    sel = []
    for v, caps in (("V0", CAPS_V0), ("V1", CAPS_REINV), ("V4", CAPS_REINV), ("V3", CAPS_V3)):
        sel.append(rs[(rs.variant == v) & rs.theta.isna() & rs.cap_pct_tier1.isin(caps)])
    sel.append(rs[rs.variant == "benchmark"])
    d = pd.concat(sel, ignore_index=True)
    out = []
    for win in WINDOWS:
        g = d[d.window == win].copy()
        net = g.total_return_usd_bn.to_numpy(float)
        g["rank"] = [1 + int((net > n).sum()) for n in net]
        g["n_ranked"] = len(g)
        out.append(g)
    g = pd.concat(out, ignore_index=True)
    g = g.rename(columns={"total_return_usd_bn": "net_return_usd_bn", "accrued_income_usd_bn": "accrued_income_usd_bn"})
    g["subject"] = np.where(g.variant == "benchmark", g.label, g.variant + " cap=" + g.cap_pct_tier1.map("{:g}".format))
    cols = ["subject", "variant", "cap_pct_tier1", "theta", "window", "accrued_income_usd_bn", "mtm_change_usd_bn",
            "net_return_usd_bn", "rank", "n_ranked"]
    return g[cols]


# ---------------------------------------------------------------- 3 frontier returns
def frontier_returns(fs: pd.DataFrame) -> pd.DataFrame:
    d = fs[fs.variant.isin(["V0", "V1"])]
    return d[["variant", "theta", "cap_pct_tier1", "status", "income", "tr_fwd", "tr_static"]].reset_index(drop=True)


# ---------------------------------------------------------------- 4 limit utilization
def limit_utilization(rs: pd.DataFrame, tier1: float = TIER1_USD_BN) -> pd.DataFrame:
    d = rs[rs.variant.isin(["V0", "V1"])]
    rows = []
    for (v, th, cap), g in d.groupby(["variant", d.theta.fillna(-1), "cap_pct_tier1"], sort=True):
        r = dict(variant=v, theta=float("nan") if th == -1 else th, cap_pct_tier1=cap)
        for tag, win in (("oil", "oil_feb27_jun30"), ("full", "full_dec31_jun30")):
            e = float(g[g.window == win].mtm_rate_effect_usd_bn.iloc[0])
            pct = 100 * e / tier1
            r[f"{tag}_rate_effect_usd_bn"] = e
            r[f"{tag}_rate_effect_pct_tier1"] = pct
            r[f"{tag}_loss_over_cap"] = -pct / cap if cap > 0 else float("nan")
        r["note"] = ("realized MTM rate effect (negative = loss) over the window, replay of the frozen allocation; "
                     "the cap is on the worst-of-six instantaneous shock, so this is a comparison, not a limit test")
        rows.append(r)
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- 5 pool duration
def pool_duration(base: dict, fs: pd.DataFrame, rs: pd.DataFrame, risk: pd.DataFrame) -> pd.DataFrame:
    D = risk.set_index("asset").duration.reindex(list(base["assets"])).to_numpy(float)
    wc = [f"w_{a}" for a in base["assets"]]

    def one(group, variant, theta, cap, status, x):
        if x is None or np.isnan(x).any():
            return dict(group=group, variant=variant, theta=theta, cap_pct_tier1=cap, status=status,
                        pool_usd_bn=float("nan"), pool_mod_duration_years=float("nan"), dollar_duration_usd_bn_years=float("nan"))
        return dict(group=group, variant=variant, theta=theta, cap_pct_tier1=cap, status=status, pool_usd_bn=float(x.sum()),
                    pool_mod_duration_years=float(x @ D / x.sum()), dollar_duration_usd_bn_years=float(x @ D))
    rows = [one("x0", "x0", float("nan"), float("nan"), "reported", np.asarray(base["reported_mix_usd_bn"], float))]
    for _, r in fs[fs.variant.isin(["V0", "V1"])].iterrows():
        x = None if r.status == "infeasible" else r[wc].to_numpy(float)
        rows.append(one("frontier", r.variant, r.theta, r.cap_pct_tier1, r.status, x))
    bm = rs[(rs.variant == "benchmark") & (rs.window == WINDOWS[0])]
    for _, r in bm.iterrows():
        rows.append(one("benchmark", r.label, float("nan"), float("nan"), "benchmark", r[wc].to_numpy(float)))
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- 6 funding profile and 7 Category II
def _label(qe: str) -> str:
    d = pd.Timestamp(qe)
    return f"{(d.month - 1) // 3 + 1}Q{d.year % 100}"


def funding_profile(q: pd.DataFrame) -> pd.DataFrame:
    """Weighted lines of the LCR disclosure template (rows 1-35; USD millions in the CSV, USD bn here).
    retail = row 5; unsecured wholesale = row 9 = operational (10) + non-operational (11) + unsecured debt (12);
    secured = row 13; additional requirements = row 14 = derivatives/collateral (15) + credit and liquidity
    facilities (16); other = rows 17 (other contractual) + 18 (other contingent); total outflows = row 19;
    inflows = row 28; HQLA = row 29; TNCO = row 32 (after maturity mismatch add-on, row 31)."""
    k = lambda n: q[f"row_{n}_weighted"].to_numpy(float) / 1000.0
    f = pd.DataFrame({"quarter_end": q.quarter_end, "quarter_label": [_label(x) for x in q.quarter_end]})
    f["retail_usd_bn"] = k(5)
    f["retail_brokered_memo_usd_bn"] = k(8)
    f["unsecured_wholesale_usd_bn"] = k(9)
    f["operational_usd_bn"] = k(10)
    f["non_operational_usd_bn"] = k(11)
    f["unsecured_debt_usd_bn"] = k(12)
    f["secured_usd_bn"] = k(13)
    f["additional_requirements_usd_bn"] = k(14)
    f["derivatives_collateral_usd_bn"] = k(15)
    f["credit_liquidity_facilities_usd_bn"] = k(16)
    f["other_usd_bn"] = k(17) + k(18)
    f["total_outflows_usd_bn"] = k(19)
    f["outflow_sum_gap_usd_bn"] = f.total_outflows_usd_bn - (f.retail_usd_bn + f.unsecured_wholesale_usd_bn + f.secured_usd_bn
                                                             + f.additional_requirements_usd_bn + f.other_usd_bn)
    for c in ("retail", "unsecured_wholesale", "operational", "non_operational", "secured", "additional_requirements",
              "credit_liquidity_facilities", "other"):
        f[f"{c}_share"] = f[f"{c}_usd_bn"] / f.total_outflows_usd_bn
    f["inflows_usd_bn"] = k(28)
    f["inflow_to_outflow"] = f.inflows_usd_bn / f.total_outflows_usd_bn
    f["hqla_w_usd_bn"] = k(29)
    f["maturity_mismatch_addon_usd_bn"] = k(31)
    f["tnco_usd_bn"] = k(32)
    f["note"] = ("weighted amounts, quarterly average per USB public LCR disclosure; line map: retail=row5, "
                 "unsecured wholesale=row9 (operational=10, non-operational=11), secured=13, additional=14 "
                 "(derivatives=15, facilities=16), other=17+18, outflows=19, inflows=28, HQLA=29, TNCO=32")
    return f


def category2_shortfall(q: pd.DataFrame) -> pd.DataFrame:
    h = q.row_29_weighted.to_numpy(float) / 1000.0
    t = q.row_32_weighted.to_numpy(float) / 1000.0
    c = pd.DataFrame({"quarter_end": q.quarter_end, "quarter_label": [_label(x) for x in q.quarter_end],
                      "hqla_w_usd_bn": h, "tnco_usd_bn": t})
    c["hqla_minus_1p00_tnco_usd_bn"] = h - 1.00 * t
    c["hqla_minus_0p85_tnco_usd_bn"] = h - 0.85 * t
    c["shortfall_alpha100_usd_bn"] = np.maximum(0.0, -c.hqla_minus_1p00_tnco_usd_bn)
    c["shortfall_alpha085_usd_bn"] = np.maximum(0.0, -c.hqla_minus_0p85_tnco_usd_bn)
    c["lcr_alpha100_pct"] = 100 * h / t
    c["lcr_alpha085_pct"] = 100 * h / (0.85 * t)
    c["published_avg_lcr_pct"] = q.avg_lcr_pct
    c["published_alpha_pct"] = q.outflow_adjustment_pct
    c["note"] = ("negative difference = HQLA shortfall, positive = surplus; alpha = 1.00 is the Category II "
                 "outflow adjustment (12 CFR 249.30(c) Table 1) applied as a COUNTERFACTUAL to USB, whose published "
                 "adjustment is 85% (row 33); quarter-level HQLA/TNCO, not USB's daily average ratio")
    return c


# ---------------------------------------------------------------- 8 repositioning split
PLACEMENTS = (("base_5y", {}), ("split_2y_5y", dict(x0_split=(1 / 3, 2 / 3, 0.0))), ("all_10y", dict(x0_split=(0.0, 0.0, 1.0))))
SCOPES = ("treasuries", "treasuries_and_bills")
FRACTIONS = (0.2, 0.4, 0.6, 0.8, 1.0)
CAPS_ADDON = (3.0, 5.0, 10.0)
SPLIT_NOTE = ("PRE-TAX, no tax rate applied; realized loss = F13 line-average upper bound on Treasuries sold (bills carry "
              "no loss in report_metrics); HEADLINE pickup (proceeds basis, 2026-12-07 correction) = change in book income "
              "when only the proceeds are reinvested = sum sold_i*market yield_i - sold cost_i*2.61% book yield, sold cost = "
              "sold FV x (1 + F13 loss rate) on Treasuries (bills: cost = FV), re-bought in the same bucket at the 31 Dec 2025 "
              "market yield; cost-basis sensitivity (book_pickup_cost_basis_usd_bn) = sold cost x (market yield - book yield) "
              "implicitly reinvests cash the bank does not get; draft-2 variant (book_pickup_draft2_usd_bn) = sold FV x "
              "(market yield - 2.61%); earn-back = loss/pickup on each basis, "
              "independent of the tax rate if loss and pickup are taxed at one rate, and independent of the tranche "
              "fraction (both linear in it); Basel worst loss identical by construction (same buckets, same amounts); "
              "add-on: repositioned lots are bought at market so selling them realizes ~0 loss, add-on income on book basis "
              "keeps repositioned lots at their market yield; V0 theta none, base placement only")


def _scope_mask(base: dict, scope: str) -> np.ndarray:
    kinds = base["asset_kinds"]
    return np.array([k == "treasury" or (scope == "treasuries_and_bills" and k == "tbill") for k in kinds])


def repositioning_split(base: dict, fs: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for pname, kw in PLACEMENTS:
        inp = assets.build_inputs(**kw)
        x0 = np.asarray(inp["reported_mix_usd_bn"], float)
        g = np.asarray(inp["income_rate"], float)
        kinds = inp["asset_kinds"]
        ust = np.array([k == "treasury" for k in kinds])
        worst0 = float(optimize.losses(inp, x0).max())
        for scope in SCOPES:
            mask = _scope_mask(inp, scope)
            for f in FRACTIONS:
                sold = np.where(mask, f * x0, 0.0)
                x_new = x0 - sold + sold          # same buckets, same amounts
                loss = float(sold[ust].sum() * inp["book_loss_rate"])
                cost_sold = sold * np.where(ust, 1.0 + inp["book_loss_rate"], 1.0)      # amortized cost of the lots sold
                pick = float(sold @ g - cost_sold.sum() * inp["book_yield"])            # headline: proceeds reinvested
                pick_cost = float((cost_sold * (g - inp["book_yield"])).sum())           # sensitivity: cost reinvested
                pick_d2 = float((sold * (g - inp["book_yield"])).sum())                  # draft-2 convention
                rows.append(dict(
                    section="A_reposition" if f == 1.0 else "B_tranche", placement=pname, scope=scope, fraction=f,
                    cap_pct_tier1=np.nan, sold_usd_bn=float(sold.sum()), realized_loss_ub_usd_bn=loss,
                    loss_pct_cet1=100 * loss / CET1_USD_BN, loss_pct_tier1=100 * loss / TIER1_USD_BN,
                    book_pickup_usd_bn=pick, earnback_years=earnback(loss, pick),
                    book_pickup_cost_basis_usd_bn=pick_cost, earnback_cost_basis_years=earnback(loss, pick_cost),
                    book_pickup_draft2_usd_bn=pick_d2, earnback_draft2_years=earnback(loss, pick_d2),
                    worst_loss_x0_usd_bn=worst0, worst_loss_new_usd_bn=float(optimize.losses(inp, x_new).max()),
                    addon_income_market_usd_bn=np.nan, addon_income_book_usd_bn=np.nan, addon_worst_loss_usd_bn=np.nan,
                    addon_realized_loss_ub_usd_bn=np.nan, note=SPLIT_NOTE))
    # (C) duration add-on from the fully repositioned mix (base placement) to the V0 frontier point
    x0 = np.asarray(base["reported_mix_usd_bn"], float)
    g = np.asarray(base["income_rate"], float)
    res = np.array([a.startswith("reserves") for a in base["assets"]])
    ust = np.array([k == "treasury" for k in base["asset_kinds"]])
    inc0 = float(g @ x0)
    worst0 = float(optimize.losses(base, x0).max())
    for scope in SCOPES:
        mask = _scope_mask(base, scope)
        y = np.where(mask, g, base["book_yield"])            # lot book yield after repositioning

        def book(x):
            return float((np.minimum(x, x0) * y)[~res].sum() + (np.maximum(x - x0, 0.0) * g)[~res].sum() + (x * g)[res].sum())
        for cap in CAPS_ADDON:
            v = fs[(fs.variant == "V0") & fs.theta.isna() & (fs.cap_pct_tier1 == cap)].iloc[0]
            x = np.array([v[f"w_{a}"] for a in base["assets"]], float)
            sold_old = np.where(ust & ~mask, np.maximum(x0 - x, 0.0), 0.0)   # lots NOT repositioned (none: all UST in scope)
            rows.append(dict(
                section="C_addon", placement="base_5y", scope=scope, fraction=1.0, cap_pct_tier1=cap,
                sold_usd_bn=np.nan, realized_loss_ub_usd_bn=np.nan, loss_pct_cet1=np.nan, loss_pct_tier1=np.nan,
                book_pickup_usd_bn=np.nan, earnback_years=np.nan, book_pickup_cost_basis_usd_bn=np.nan,
                earnback_cost_basis_years=np.nan, book_pickup_draft2_usd_bn=np.nan, earnback_draft2_years=np.nan,
                worst_loss_x0_usd_bn=worst0,
                worst_loss_new_usd_bn=float(v.worst_loss_usd_bn),
                addon_income_market_usd_bn=float(v.income) - inc0,
                addon_income_book_usd_bn=book(x) - book(x0),
                addon_worst_loss_usd_bn=float(v.worst_loss_usd_bn) - worst0,
                addon_realized_loss_ub_usd_bn=float(sold_old.sum() * base["book_loss_rate"]), note=SPLIT_NOTE))
    return pd.DataFrame(rows)


def main(out: Path = OUT, src: Path = OUT):
    validate.check_freeze()
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    base = assets.build_inputs()
    fs = pd.read_csv(src / "frontier_switches.csv")
    rs = pd.read_csv(src / "replay_switches.csv")
    q = pd.read_csv(src / "usb_lcr_quarterly.csv")
    risk = pd.read_csv(src / "asset_risk.csv")
    res = {"repositioning": repositioning(base, fs), "replay_windows": replay_windows(rs),
           "frontier_returns": frontier_returns(fs), "limit_utilization": limit_utilization(rs, base["tier1_usd_bn"]),
           "pool_duration": pool_duration(base, fs, rs, risk), "funding_profile": funding_profile(q),
           "category2_shortfall": category2_shortfall(q),
           "repositioning_split": repositioning_split(base, fs)}
    for name, df in res.items():
        df.to_csv(Path(out) / f"{name}.csv", index=False)
    return res


# =====================================================================================================================
# Draft-3 additions (2026-12-07 request Q2-Q9; gap re-check docs/review/gap_recheck_2026-12-07_draft2.md N2, N3, N5,
# N6, N8, N12 and A-rows 6, 8a, 10). Nine NEW outputs; no model change, nothing frozen is touched.
#   reset_forward_return.csv bucket_earnback.csv pool_to_x13_link.csv pro_forma_cet1.csv uninsured_share.csv
#   hedged_share_band.csv x0_m_star.csv drift_x0_metrics.csv tr_static_vs_fwd.csv
# Inputs come from files: usb_gap_items_2026-12-07.csv (bank_profile rows X1 RWA, X2 CET1, X5-corrected, X6-corrected,
# X13, X14), frontier_returns.csv, assets.py constants, the market-data curves. Two constants not in a CSV, taken from
# memories/bank_profile.md and checked against it by a test: HEDGED_AFS_CARRYING_USD_BN (row X10) and the disclosed
# CET1 ratio 10.8% (row X2).
# Formula sources: bootstrap and tr_fwd identity 1/D(1)-1 = Hull App B (B.1) via assets.py and switches.py; annuity
# factor, PV of coupon shortfall, earn-back = loss/pickup, pro forma CET1 ratio, shares: custom; m*: model_spec s.12
# R5 (switches.m_star); Basel loss: model_spec s.3 (optimize.losses).
# Labelled assumptions: PRE-TAX unless stated; t = 21% is the U.S. federal statutory rate only (no state tax, no DTA
# limit; an assumption, not a USB figure); RWA held constant (AFS Treasuries are 0% risk-weighted under the standardized
# approach, so a sale-and-rebuy does not move RWA; assumption); pickup = cost x (market yield at WAM - book yield) as
# defined in the request; drift keeps the model's par-bullet-at-current-yield convention and Tier 1 at 31 Dec 2025.
# =====================================================================================================================
GAP_KEYS = {
    "rwa_2025": "Risk-weighted assets, standardized, consolidated, 31 Dec 2025",
    "cet1_2025": "CET1 capital, consolidated, 31 Dec 2025",
    "uninsured_2025": "Estimated uninsured deposits, USBNA domestic offices, 31 Dec 2025",
    "uninsured_2026": "Estimated uninsured deposits, USBNA domestic offices, 30 Jun 2026",
    "deposits_2025": "Total deposits in domestic offices, USBNA, 31 Dec 2025",
    "deposits_2026": "Total deposits in domestic offices, USBNA, 30 Jun 2026",
}
BUCKETS = ("<=1y", "1-5y", "5-10y", ">10y")
HEDGED_AFS_CARRYING_USD_BN = 25.062     # bank_profile.md row X10 (Verified): carrying amount of hedged AFS, 31 Dec 2025
DISCLOSED_CET1_RATIO_PCT = 10.8         # bank_profile.md row X2 (Verified): CET1 ratio 31 Dec 2025
TAX_FED = 0.21                          # ASSUMPTION: federal statutory rate only
HEDGE_SHARES = (0.0, 0.25, 0.5, 0.75, 1.0)
DRIFT_DATES = (("2025-12-31", "2025-12-31"), ("2026-03-31", "2025-12-31"), ("2026-03-31", "2026-03-31"),
               ("2026-06-30", "2025-12-31"), ("2026-06-30", "2026-06-30"))   # (roll date, curve date)
FREEZE = "2025-12-31"
Q9_CAPS = {"V0": (3.0, 5.0, 10.0, 15.0), "V1": (3.5, 5.0, 10.0)}


def gap_items(src: Path = OUT) -> dict:
    """Named values (USD bn) from usb_gap_items_2026-12-07.csv; raises if an item is missing or ambiguous."""
    df = pd.read_csv(Path(src) / "usb_gap_items_2026-12-07.csv")
    out = {}
    for key, prefix in GAP_KEYS.items():
        m = df[df["item"].str.startswith(prefix)]
        if len(m) != 1:
            raise ValueError(f"gap item {key!r}: expected 1 row starting {prefix!r}, found {len(m)}")
        out[key] = float(m.iloc[0]["amount_usd_bn"])
    for b in BUCKETS:
        m = df[df["item"].str.startswith(f"AFS U.S. Treasury and agencies {b} amortized cost, 31 Dec 2025")]
        if len(m) != 1:
            raise ValueError(f"gap item bucket {b}: found {len(m)} rows")
        r = m.iloc[0]
        fv = re.search(r"FV ([\d.]+); ([\d.]+) yrs; ([\d.]+)%", str(r["source"]))
        out[f"bucket_{b}"] = (float(r["amount_usd_bn"]),) + ((float(fv[1]), float(fv[2]), float(fv[3]) / 100.0) if fv else (0.0, np.nan, np.nan))
    return out


def x13_buckets(items: dict) -> pd.DataFrame:
    """X13 buckets at 31 Dec 2025 with nonzero amortized cost: cost, fair value (USD bn), WAM (years), book yield."""
    rows = [dict(bucket=b, cost_usd_bn=items[f"bucket_{b}"][0], fv_usd_bn=items[f"bucket_{b}"][1],
                 wam_years=items[f"bucket_{b}"][2], book_yield=items[f"bucket_{b}"][3])
            for b in BUCKETS if items[f"bucket_{b}"][0] > 0]
    return pd.DataFrame(rows)


def _cf_weights(M: float):
    """Payment times counted back from maturity in half-years; weights 0.5 except the earliest (stub = its time), so
    the weights sum to M (same date convention as validate.clean_price)."""
    t = M - 0.5 * np.arange(int(np.ceil(M / 0.5 - 1e-12)))
    t = t[t > 1e-12][::-1]
    w = np.full(len(t), 0.5)
    w[0] = min(0.5, t[0])
    return t, w


def annuity_years(curve: pd.Series, M: float) -> float:
    """PV of 1 per year paid over the remaining life M, discounted on the model's bootstrapped curve (A-09)."""
    grid, df = assets.bootstrap_discount(curve)
    t, w = _cf_weights(M)
    return float(sum(wi * assets.interp_df(grid, df, ti) for ti, wi in zip(t, w)))


def bond_forward_return(curve: pd.Series, coupon: float, M: float) -> float:
    """12-month holding return of a bullet with annual `coupon` if the snapshot forward curve is realized: cash flows
    valued at t = 1 by D(t)/D(1) (coupons before t = 1 reinvested at the forwards), over today's price. Equals
    1/D(1) - 1 for ANY coupon (Hull App B, B.1), which is the model's tr_fwd; computed from cash flows here as a check."""
    grid, df = assets.bootstrap_discount(curve)
    t, w = _cf_weights(M)
    cf = coupon * w
    cf[-1] += 1.0
    d = np.array([assets.interp_df(grid, df, ti) for ti in t])
    d1 = assets.interp_df(grid, df, 1.0)
    return float(np.sum(cf * d / d1) / np.sum(cf * d) - 1.0)


# ---------------------------------------------------------------- Q2 coupon reset: keep versus reset
RESET_NOTE = ("PRE-TAX; economic 12-month total return on market value if the 31 Dec 2025 forward curve is realized "
              "(tr_fwd convention, computed from cash flows): keep and reset are equal because the realized loss is already in "
              "the market value sold; book view: reset year-1 P&L = pickup - realized loss; HEADLINE pickup = proceeds basis = "
              "FV x market yield - cost x book yield (only the proceeds are reinvested); pv_coupon_shortfall = sum of that "
              "pickup x annuity factor at the bucket's maturity (model section A: 2.61% book yield, cost = FV x (1 + F13 loss "
              "rate), scope treasuries; section B: X13 cost, FV, WAM, book yield, loss = cost - FV, tr_fwd on fair value); "
              "_cost_basis columns = cost x (market yield - book yield) sensitivity; _draft2 columns (section A only) = sold FV x "
              "(market yield - 2.61%); bills excluded (no coupon reset); ASSUMPTION: book yield = coupon, no costs, no tax")


def reset_forward_returns(src: Path = OUT) -> pd.DataFrame:
    curve = curves.load_curve(FREEZE)
    rows = []
    for pname, kw in PLACEMENTS:
        inp = assets.build_inputs(**kw)
        x0 = np.asarray(inp["reported_mix_usd_bn"], float)
        g = np.asarray(inp["income_rate"], float)
        ust = np.array([k == "treasury" for k in inp["asset_kinds"]])
        by, blr = inp["book_yield"], inp["book_loss_rate"]
        M = np.asarray(inp["maturity_years"], float)
        A = np.array([annuity_years(curve, m) if u else 0.0 for m, u in zip(M, ust)])
        k_keep = np.array([bond_forward_return(curve, by, m) if u else 0.0 for m, u in zip(M, ust)])
        k_reset = np.array([bond_forward_return(curve, g[i], m) if u else 0.0 for i, (m, u) in enumerate(zip(M, ust))])
        for f in FRACTIONS:
            sold = np.where(ust, f * x0, 0.0)
            loss = float(sold.sum() * blr)
            cost_sold = sold * (1.0 + blr)
            pick = float(sold @ g - cost_sold.sum() * by)                 # headline: proceeds reinvested
            pick_cost = float((cost_sold * (g - by)).sum())
            pick_d2 = float((sold * (g - by)).sum())
            pv = float(((sold * g - cost_sold * by) * A).sum())
            pv_cost = float((cost_sold * (g - by) * A).sum())
            rows.append(dict(
                section="A_model", placement=pname, fraction=f, sold_usd_bn=float(sold.sum()),
                tr_fwd_keep_usd_bn=float(sold @ k_keep), tr_fwd_reset_usd_bn=float(sold @ k_reset),
                tr_fwd_diff_usd_bn=float(sold @ (k_reset - k_keep)),
                book_income_keep_usd_bn=float(cost_sold.sum() * by), book_income_reset_usd_bn=float(sold @ g),
                book_pickup_usd_bn=pick, realized_loss_ub_usd_bn=loss, book_pnl_diff_year1_usd_bn=pick - loss,
                pv_coupon_shortfall_usd_bn=pv, loss_over_pv_shortfall=loss / pv,
                earnback_model_years=earnback(loss, pick), earnback_annuity_years=pv / pick,
                earnback_over_annuity=earnback(loss, pick) / (pv / pick),
                book_pickup_cost_basis_usd_bn=pick_cost, earnback_cost_basis_years=earnback(loss, pick_cost),
                pv_coupon_shortfall_cost_basis_usd_bn=pv_cost, loss_over_pv_shortfall_cost_basis=loss / pv_cost,
                book_pickup_draft2_usd_bn=pick_d2, earnback_draft2_years=earnback(loss, pick_d2), note=RESET_NOTE))
    eb = bucket_earnback(x13_buckets(gap_items(src)), curve)
    for _, r in eb[eb.section == "bucket"].iterrows():
        if r.bucket == "total":
            continue
        k_keep = bond_forward_return(curve, r.book_yield, r.wam_years)
        k_reset = bond_forward_return(curve, r.market_yield_at_wam, r.wam_years)
        pv = r.pickup_usd_bn * r.annuity_years
        pv_cost = r.pickup_cost_basis_usd_bn * r.annuity_years
        rows.append(dict(
            section="B_x13_bucket", placement=r.bucket, fraction=1.0, sold_usd_bn=r.fv_usd_bn,
            tr_fwd_keep_usd_bn=r.fv_usd_bn * k_keep, tr_fwd_reset_usd_bn=r.fv_usd_bn * k_reset,
            tr_fwd_diff_usd_bn=r.fv_usd_bn * (k_reset - k_keep),
            book_income_keep_usd_bn=r.cost_usd_bn * r.book_yield,
            book_income_reset_usd_bn=r.fv_usd_bn * r.market_yield_at_wam, book_pickup_usd_bn=r.pickup_usd_bn,
            realized_loss_ub_usd_bn=r.realized_loss_usd_bn, book_pnl_diff_year1_usd_bn=r.pickup_usd_bn - r.realized_loss_usd_bn,
            pv_coupon_shortfall_usd_bn=pv, loss_over_pv_shortfall=r.realized_loss_usd_bn / pv,
            earnback_model_years=r.earnback_years, earnback_annuity_years=r.annuity_years,
            earnback_over_annuity=r.earnback_years / r.annuity_years,
            book_pickup_cost_basis_usd_bn=r.pickup_cost_basis_usd_bn, earnback_cost_basis_years=r.earnback_cost_basis_years,
            pv_coupon_shortfall_cost_basis_usd_bn=pv_cost, loss_over_pv_shortfall_cost_basis=r.realized_loss_usd_bn / pv_cost,
            book_pickup_draft2_usd_bn=np.nan, earnback_draft2_years=np.nan, note=RESET_NOTE))
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- Q3 bucket earn-back
GATE_YEARS = 3.0      # ASSUMPTION (range 2-5): earn-back gate in years, as set by the 2026-12-07 request
BUCKET_NOTE = ("PRE-TAX; loss = amortized cost - fair value (disclosed, X13); HEADLINE pickup (proceeds basis) = fair value x "
               "market par yield at the bucket WAM on the 31 Dec 2025 curve - cost x bucket book yield, i.e. the change in book "
               "income when only the proceeds are reinvested; earn-back = loss / pickup; *_cost_basis columns = cost x (market "
               "yield - book yield), a sensitivity that implicitly reinvests cash the bank does not get; annuity_years = PV of "
               "1/yr over the WAM on the model curve, pv_shortfall = pickup x annuity; tranche sections sell whole buckets in "
               "the stated order, cumulative; cum_cet1_ratio = (CET1 - cum loss x (1 - t)) / RWA, t0 pre-tax, t21 = 21% "
               "federal ASSUMPTION; passes_3y_gate_* = earn-back <= 3.0 years (ASSUMPTION, range 2-5). line-level: figures are "
               "for the EX-13 line 'U.S. Treasury and agencies' (cost 30.098, FV 28.770), which includes 4.732 FV of agency "
               "debt that the model holds fixed; agency maturity is a GAP; the market yield is the Treasury par curve with no "
               "agency spread, so these figures cannot be read as Treasury-only. ASSUMPTION: bucket WAM stands for the "
               "bucket's maturity, book yield stands for the coupon, no costs")


def bucket_earnback(b: pd.DataFrame, curve: pd.Series, cet1: float = None, rwa: float = None) -> pd.DataFrame:
    e = b.copy()
    e["market_yield_at_wam"] = [float(assets._y_at(curve, w)) for w in e.wam_years]
    e["realized_loss_usd_bn"] = e.cost_usd_bn - e.fv_usd_bn
    e["loss_pct_cost"] = 100 * e.realized_loss_usd_bn / e.cost_usd_bn
    e["pickup_usd_bn"] = e.fv_usd_bn * e.market_yield_at_wam - e.cost_usd_bn * e.book_yield     # headline: proceeds reinvested
    e["earnback_years"] = [earnback(l, p) for l, p in zip(e.realized_loss_usd_bn, e.pickup_usd_bn)]
    e["pickup_cost_basis_usd_bn"] = e.cost_usd_bn * (e.market_yield_at_wam - e.book_yield)       # sensitivity
    e["earnback_cost_basis_years"] = [earnback(l, p) for l, p in zip(e.realized_loss_usd_bn, e.pickup_cost_basis_usd_bn)]
    e["annuity_years"] = [annuity_years(curve, w) for w in e.wam_years]
    e["pv_shortfall_usd_bn"] = e.pickup_usd_bn * e.annuity_years
    e["loss_over_pv_shortfall"] = e.realized_loss_usd_bn / e.pv_shortfall_usd_bn
    e["pv_shortfall_cost_basis_usd_bn"] = e.pickup_cost_basis_usd_bn * e.annuity_years
    line_cost = float(e.cost_usd_bn.sum())
    parts = []
    bk = e.copy(); bk.insert(0, "section", "bucket"); parts.append(bk)
    tot = pd.DataFrame([dict(
        section="bucket", bucket="total", cost_usd_bn=line_cost, fv_usd_bn=float(e.fv_usd_bn.sum()),
        realized_loss_usd_bn=float(e.realized_loss_usd_bn.sum()), pickup_usd_bn=float(e.pickup_usd_bn.sum()),
        pickup_cost_basis_usd_bn=float(e.pickup_cost_basis_usd_bn.sum()))])
    tot["loss_pct_cost"] = 100 * tot.realized_loss_usd_bn / tot.cost_usd_bn
    tot["earnback_years"] = earnback(float(tot.realized_loss_usd_bn.iloc[0]), float(tot.pickup_usd_bn.iloc[0]))
    tot["earnback_cost_basis_years"] = earnback(float(tot.realized_loss_usd_bn.iloc[0]), float(tot.pickup_cost_basis_usd_bn.iloc[0]))
    parts.append(tot)
    for df in (e, tot):
        df["passes_3y_gate_proceeds"] = df.earnback_years <= GATE_YEARS
        df["passes_3y_gate_cost_basis"] = df.earnback_cost_basis_years <= GATE_YEARS
    bk["passes_3y_gate_proceeds"] = e.passes_3y_gate_proceeds.to_numpy()
    bk["passes_3y_gate_cost_basis"] = e.passes_3y_gate_cost_basis.to_numpy()
    for name, key in (("tranche_lowest_book_yield_first", e.book_yield),
                      ("tranche_lowest_loss_rate_first", e.loss_pct_cost),
                      ("tranche_lowest_earnback_first", e.earnback_years.fillna(np.inf))):    # = highest pickup per unit loss
        t = e.loc[key.sort_values(kind="stable").index].copy()
        t.insert(0, "section", name)
        t["cum_cost_usd_bn"] = t.cost_usd_bn.cumsum()
        t["cum_loss_usd_bn"] = t.realized_loss_usd_bn.cumsum()
        t["cum_pickup_usd_bn"] = t.pickup_usd_bn.cumsum()
        t["cum_earnback_years"] = [earnback(l, p) for l, p in zip(t.cum_loss_usd_bn, t.cum_pickup_usd_bn)]
        t["cum_pickup_cost_basis_usd_bn"] = t.pickup_cost_basis_usd_bn.cumsum()
        t["cum_earnback_cost_basis_years"] = [earnback(l, p) for l, p in zip(t.cum_loss_usd_bn, t.cum_pickup_cost_basis_usd_bn)]
        if cet1 is not None and rwa is not None:
            t["cum_cet1_ratio_pct_t0"] = 100 * (cet1 - t.cum_loss_usd_bn) / rwa
            t["cum_cet1_ratio_pct_t21"] = 100 * (cet1 - t.cum_loss_usd_bn * (1 - TAX_FED)) / rwa
        t["cum_share_of_line_cost"] = t.cum_cost_usd_bn / line_cost
        parts.append(t)
    out = pd.concat(parts, ignore_index=True)
    out["note"] = BUCKET_NOTE
    return out


def pool_link(base: dict, b: pd.DataFrame) -> pd.DataFrame:
    """How the X13 line (cost 30.098 / FV 28.770) relates to the model's AFS Treasury pool, computed from the same
    constants assets.build_inputs uses (no hand reconciliation)."""
    x0 = np.asarray(base["reported_mix_usd_bn"], float)
    kinds = base["asset_kinds"]
    ust0 = float(sum(x0[i] for i, k in enumerate(kinds) if k == "treasury"))
    bills0 = float(sum(x0[i] for i, k in enumerate(kinds) if k == "tbill"))
    fv, cost = float(b.fv_usd_bn.sum()), float(b.cost_usd_bn.sum())
    rows = [("X13 line amortized cost", cost, "USB EX-13 Note 4 (bank_profile X13); F13 cost"),
            ("X13 line fair value", fv, "same line; the model sizes the pool on fair value (F13)"),
            ("less agencies held fixed (F33)", assets.AGENCIES_F33, "USBNA Call Report agency AFS fair value, outside the movable pool (assets.AGENCIES_F33)"),
            ("= model pool Treasuries incl. bills (fair value)", fv - assets.AGENCIES_F33, "assets.build_inputs: AFS_UST_AGENCY_FV - AGENCIES_F33"),
            ("less bills upper bound (RC-B M.2.d, A-05)", assets.MD_1Y, "Call Report debt securities with remaining maturity <= 1y (all debt, so an upper bound on bills; assets.MD_1Y)"),
            ("model AFS Treasury pool (non-bill buckets, x0)", ust0, "sum of the x0 Treasury buckets in assets.build_inputs; the base of repositioning_split.csv"),
            ("model bills in x0", bills0, "min(MD_1Y, pool Treasuries)"),
            ("difference to chain (should be 0)", fv - assets.AGENCIES_F33 - assets.MD_1Y - ust0, "check"),
            ("memo: X13 <=1y bucket fair value", float(b[b.bucket == "<=1y"].fv_usd_bn.iloc[0]), "disclosed Treasury-and-agency <=1y bucket; the model's bills bound is larger (all debt securities <=1y)"),
            ("memo: ratio model Treasury pool / X13 line fair value (headline, like for like)", ust0 / fv, "20.647 / 28.770: FV pool over FV line (the line also holds 4.732 agencies and the bills bound)"),
            ("memo: ratio model Treasury pool (FV) / X13 line cost (not like for like)", ust0 / cost, "20.647 / 30.098: divides an FV pool by a cost line; kept only to label the earlier memo ratio")]
    return pd.DataFrame(rows, columns=["item", "usd_bn", "note"])


# ---------------------------------------------------------------- Q4 pro forma CET1
CET1_NOTE = ("pro forma CET1 ratio = (CET1 - loss x (1 - t)) / RWA at 31 Dec 2025 (bank_profile X1, X2); t0 = pre-tax, t21 = "
             "federal statutory 21% (ASSUMPTION: no state tax, no DTA limit); RWA held constant (ASSUMPTION; Treasuries 0% risk "
             "weight so a sale-and-rebuy leaves RWA unchanged); opt-out (AOCI excluded) regime only; loss bases: model pool = "
             "F13 line-average rate on 20.647 (upper bound); x13 line / buckets = disclosed cost - FV; ratio_pct_*_2dp = ratio rounded "
             "to two decimals for quoting (unadjusted 10.75%, disclosed 10.8%). line-level: the x13 / bucket / cum_* rows are for the "
             "EX-13 line 'U.S. Treasury and agencies', which includes 4.732 FV of agency debt that the model holds fixed; agency "
             "maturity is a GAP; so they cannot be read as Treasury-only (the model-pool rows are Treasuries, bills bound included)")


def pro_forma_cet1(items: dict, base: dict, eb: pd.DataFrame) -> pd.DataFrame:
    cet1, rwa = items["cet1_2025"], items["rwa_2025"]
    ust0 = float(sum(x for x, k in zip(base["reported_mix_usd_bn"], base["asset_kinds"]) if k == "treasury"))
    full = ust0 * base["book_loss_rate"]
    cases = [("unadjusted", 0.0, "none"), ("full_sale_model_pool", full, "model pool, line-average rate"),
             ("tranche_20pct_model_pool", 0.2 * full, "model pool, 20% of Treasuries, line-average rate")]
    bk = eb[(eb.section == "bucket") & (eb.bucket != "total")]
    cases.append(("full_sale_x13_line", float(bk.realized_loss_usd_bn.sum()), "X13 line, disclosed cost - FV"))
    for _, r in bk.iterrows():
        cases.append((f"bucket_{r.bucket}", float(r.realized_loss_usd_bn), f"X13 bucket {r.bucket}, disclosed cost - FV"))
    t = eb[eb.section == "tranche_lowest_book_yield_first"].reset_index(drop=True)
    for i, r in t.iterrows():
        cases.append((f"cum_lowest_book_yield_first_{i + 1}_{r.bucket}", float(r.cum_loss_usd_bn),
                      f"X13 buckets {' + '.join(t.bucket[:i + 1])}, cumulative, disclosed cost - FV"))
    t = eb[eb.section == "tranche_lowest_earnback_first"].reset_index(drop=True)
    for i, r in t.iterrows():
        cases.append((f"cum_lowest_earnback_first_{i + 1}_{r.bucket}", float(r.cum_loss_usd_bn),
                      f"X13 buckets {' + '.join(t.bucket[:i + 1])}, cumulative, disclosed cost - FV"))
    u = 100 * cet1 / rwa
    rows = []
    for name, loss, basis in cases:
        r = dict(scenario=name, loss_basis=basis, realized_loss_usd_bn=loss, cet1_usd_bn=cet1, rwa_usd_bn=rwa)
        for tag, tx in (("t0", 0.0), ("t21", TAX_FED)):
            ratio = 100 * (cet1 - loss * (1 - tx)) / rwa
            r[f"cet1_after_{tag}_usd_bn"] = cet1 - loss * (1 - tx)
            r[f"ratio_pct_{tag}"] = ratio
            r[f"change_bp_{tag}"] = 100 * (ratio - u)
            r[f"ratio_pct_{tag}_2dp"] = round(ratio, 2)
        r["disclosed_ratio_pct"] = DISCLOSED_CET1_RATIO_PCT if name == "unadjusted" else np.nan
        r["note"] = CET1_NOTE
        rows.append(r)
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- Q5 uninsured share
def uninsured_share(items: dict) -> pd.DataFrame:
    scope = ("USBNA (bank-only, domestic offices); NOT consolidated: no consolidated uninsured figure is disclosed "
             "(bank_profile X4); numerator RCON 5597 includes accrued interest")
    rows = []
    for d, k in (("2025-12-31", "2025"), ("2026-06-30", "2026")):
        rows.append(dict(date=d, uninsured_usd_bn=items[f"uninsured_{k}"], domestic_deposits_usd_bn=items[f"deposits_{k}"],
                         uninsured_share=items[f"uninsured_{k}"] / items[f"deposits_{k}"], scope=scope,
                         source="bank_profile X5-corrected (RC-O M.2, RCON 5597) / X6-corrected (RC item 13.a)"))
    out = pd.DataFrame(rows)
    out["change_pp_vs_2025"] = 100 * (out.uninsured_share - out.uninsured_share.iloc[0])
    return out


# ---------------------------------------------------------------- Q6 hedged-share band
HEDGE_NOTE = ("hedged AFS carrying amount 25.062 (bank_profile X10) x share is attributed to the pool's AFS Treasuries, "
              "capped at the pool's Treasury amount (non-bill buckets), taken pro rata from the Treasury buckets; CONVENTION: the "
              "hedged notional is converted to floating by a pay-fixed swap, so it reprices like the floating proxy: 'bills' = "
              "the model's 3-month bill asset (income at the bill yield, bill duration), 'reserves' = reserve asset (income g_R, "
              "zero duration); swap spread, basis risk and hedge-adjustment (75m) ignored; the hedged asset class is not "
              "disclosed (X9), so the share is a band, not an estimate; PRE-TAX accrual at market yields; tr_fwd/tr_static "
              "are the model's 12-month returns (switches.py)")


def hedged_band() -> pd.DataFrame:
    rows = []
    for pname, kw in PLACEMENTS:
        inp = assets.build_inputs(**kw)
        x0 = np.asarray(inp["reported_mix_usd_bn"], float)
        kinds = inp["asset_kinds"]
        ust = np.array([k == "treasury" for k in kinds])
        pool_ust = float(x0[ust].sum())
        g, D = np.asarray(inp["income_rate"], float), np.asarray(inp["durations"], float)
        trf, trs = switches.tr_fwd(inp), switches.tr_static(inp)
        res_i, bill_i = kinds.index("reserves"), kinds.index("tbill")
        for proxy, j in (("bills", bill_i), ("reserves", res_i)):
            ref = None
            for f in HEDGE_SHARES:
                want = f * HEDGED_AFS_CARRYING_USD_BN
                h = min(want, pool_ust)
                x = x0.copy()
                x[ust] = x0[ust] * (1 - h / pool_ust)
                x[j] += h
                L = optimize.losses(inp, x)
                m = dict(placement=pname, floating_proxy=proxy, hedged_share=f, hedged_attributed_usd_bn=h,
                         capped=bool(want > pool_ust + 1e-12), worst_loss_usd_bn=float(L.max()),
                         worst_scenario=inp["scenarios"][int(L.argmax())],
                         worst_loss_pct_tier1=100 * float(L.max()) / inp["tier1_usd_bn"],
                         income_usd_bn=float(g @ x), tr_fwd_usd_bn=float(trf @ x), tr_static_usd_bn=float(trs @ x),
                         pool_duration_years=float(x @ D / x.sum()), m_star=switches.m_star(inp, x))
                ref = ref or m
                m["change_worst_loss_pp_tier1"] = m["worst_loss_pct_tier1"] - ref["worst_loss_pct_tier1"]
                m["change_income_usd_bn"] = m["income_usd_bn"] - ref["income_usd_bn"]
                m["change_tr_fwd_usd_bn"] = m["tr_fwd_usd_bn"] - ref["tr_fwd_usd_bn"]
                m["note"] = HEDGE_NOTE
                rows.append(m)
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- Q7 m* of x0
M_NOTE = ("m* = min over the six Basel scenarios of the outflow multiplier m at which stressed coverage SC(x0, s, m) = 1 "
          "(switches.m_star, model_spec s.12 R5); combined stress, rate shock and outflows not linked behaviourally; "
          "x0 placement is an assumption (A-05/A-01; reported_mix.csv rows 1-3); 4Q25 LCR inputs; m*_0 = unshocked")


def x0_mstar() -> pd.DataFrame:
    rows = []
    for pname, kw in PLACEMENTS:
        inp = assets.build_inputs(**kw)
        x0 = np.asarray(inp["reported_mix_usd_bn"], float)
        h = inp["hqla_weighted_usd_bn"] + np.asarray(inp["fixed_hqla_dpv_usd_bn"], float) - optimize.losses(inp, x0)
        per = 1.0 + (h / inp["outflow_adjustment"] - inp["tnco_usd_bn"]) / inp["outflows_weighted_usd_bn"]
        ms = switches.m_star(inp, x0)
        assert abs(float(per.min()) - ms) < 1e-12
        rows.append(dict(placement=pname, m_star=ms, m_star_0=switches.m_star_0(inp), m_star_below_1=bool(ms < 1.0),
                         binding_scenario=inp["scenarios"][int(per.argmin())], worst_loss_usd_bn=float(optimize.losses(inp, x0).max()),
                         note=M_NOTE))
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- Q8 drift
DRIFT_NOTE = ("x0 (31 Dec 2025 holdings, same USD amounts) held and rolled down: Treasury buckets age by (roll date - 31 Dec "
              "2025)/365 years; bills and reserves roll; metrics recomputed with the model's convention (each bucket a par bullet "
              "at the then-current par yield at its remaining maturity, A-04) on the curve of curve_date; curve_date = 31 Dec "
              "2025 rows isolate roll-down, curve_date = roll date rows add the curve move; Tier 1 held at 31 Dec 2025 "
              "(58.917); no re-optimization; LCR inputs not recomputed")


def drift_x0() -> pd.DataFrame:
    rows = []
    for pname, kw in PLACEMENTS:
        base = assets.build_inputs(**kw)
        x0 = np.asarray(base["reported_mix_usd_bn"], float)
        ref = None
        for roll, cdate in DRIFT_DATES:
            tau = (pd.Timestamp(roll) - pd.Timestamp(FREEZE)).days / 365.0
            inp = assets.build_inputs(snapshot_date=cdate, buckets=tuple(b - tau for b in (2.0, 5.0, 10.0)))
            L = optimize.losses(inp, x0)
            m = dict(placement=pname, roll_date=roll, curve_date=cdate, years_aged=tau,
                     worst_loss_usd_bn=float(L.max()), worst_scenario=inp["scenarios"][int(L.argmax())],
                     worst_loss_pct_tier1=100 * float(L.max()) / base["tier1_usd_bn"],
                     pool_duration_years=float(x0 @ np.asarray(inp["durations"], float) / x0.sum()),
                     dollar_duration_usd_bn_years=float(x0 @ np.asarray(inp["durations"], float)))
            ref = ref or m
            m["change_worst_loss_pp"] = m["worst_loss_pct_tier1"] - ref["worst_loss_pct_tier1"]
            m["change_duration_years"] = m["pool_duration_years"] - ref["pool_duration_years"]
            m["note"] = DRIFT_NOTE
            rows.append(m)
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- Q9 tr_static beside tr_fwd
def tr_static_vs_fwd(fr: pd.DataFrame, base: dict) -> pd.DataFrame:
    x0 = np.asarray(base["reported_mix_usd_bn"], float)
    inc0 = float(np.asarray(base["income_rate"], float) @ x0)
    rows = [dict(subject="x0 reported mix", variant="x0", cap_pct_tier1=np.nan, income=inc0,
                 tr_fwd=float(switches.tr_fwd(base) @ x0), tr_static=float(switches.tr_static(base) @ x0))]
    for v, caps in Q9_CAPS.items():
        for c in caps:
            r = fr[(fr.variant == v) & fr.theta.isna() & (fr.cap_pct_tier1 == c)].iloc[0]
            rows.append(dict(subject=f"{v} cap={c:g}", variant=v, cap_pct_tier1=c, income=r.income, tr_fwd=r.tr_fwd,
                             tr_static=r.tr_static))
    d = pd.DataFrame(rows)
    d["static_minus_fwd"] = d.tr_static - d.tr_fwd
    d["income_minus_tr_fwd"] = d.income - d.tr_fwd
    d["note"] = ("USD bn on the pool, 12 months, pre-tax; tr_fwd = forward curve realized (Hull App B), tr_static = par "
                 "curve unchanged (switches.tr_static); income = model accrual at market yields; frontier points as in "
                 "paper Table 3 (V0 caps 3/5/10/15, V1 caps 3.5/5/10, theta none); copied from frontier_returns.csv")
    return d


def main_draft3(out: Path = OUT, src: Path = OUT):
    validate.check_freeze()
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    src = Path(src)
    base = assets.build_inputs()
    items = gap_items(src)
    b = x13_buckets(items)
    eb = bucket_earnback(b, curves.load_curve(FREEZE), cet1=items["cet1_2025"], rwa=items["rwa_2025"])
    res = {"reset_forward_return": reset_forward_returns(src), "bucket_earnback": eb,
           "pool_to_x13_link": pool_link(base, b), "pro_forma_cet1": pro_forma_cet1(items, base, eb),
           "uninsured_share": uninsured_share(items), "hedged_share_band": hedged_band(), "x0_m_star": x0_mstar(),
           "drift_x0_metrics": drift_x0(),
           "tr_static_vs_fwd": tr_static_vs_fwd(pd.read_csv(src / "frontier_returns.csv"), base)}
    for name, df in res.items():
        df.to_csv(out / f"{name}.csv", index=False)
    return res


# ---------------------------------------------------------------- bills cap (user decision 2026-12-08, option a)
BILL_NOTE = ("Reporting-only sensitivity; the frozen reported mix x0 (bills 3.391, A-05) and every frozen output are unchanged. "
             "assets.MD_1Y = 3.390727 (RC-B M.2.d upper bound, A-05) exceeds the disclosed AFS Treasury-and-agencies line maturing "
             "within one year (X13 <=1y, FV 1.701, EX-13 Note 4 printed p.80); the Treasuries absorb the difference at the "
             "placement's bucket(s) (pool total unchanged). Cases: base_a05 (3.391), x13_le1y_fv (bills capped at 1.701), no_bills (0). "
             "Gap = frontier income (V0, theta none, same pool, cap = x0 worst loss, as reported_mix.csv) minus x0 market income; "
             "pre-tax; book income is identical across cases by construction (x0 is retained at the 2.61% book yield in every case; only reserves earn g_R, which is unchanged); sc_min at m = 1; m* as switches.m_star; custom ratios")


def x0_bills_cap(src: Path = OUT) -> pd.DataFrame:
    fv = float(x13_buckets(gap_items(src)).set_index("bucket").loc["<=1y", "fv_usd_bn"])
    cases = (("base_a05", assets.MD_1Y), ("x13_le1y_fv", fv), ("no_bills", 0.0))
    rows = []
    for pname, kw in PLACEMENTS:
        ref = None
        for case, bs in cases:
            inp = assets.build_inputs(**dict(kw, bill_split=bs))
            x0 = np.asarray(inp["reported_mix_usd_bn"], float)
            L = optimize.losses(inp, x0)
            pct = 100 * float(L.max()) / inp["tier1_usd_bn"]
            inc = float(np.asarray(inp["income_rate"], float) @ x0)
            fr = optimize.solve(inp, min(max(pct, 0.0), 15.0), None)
            m = dict(placement=pname, bill_case=case, bill_split_usd_bn=bs, pool_usd_bn=float(x0.sum()),
                     bills_usd_bn=float(x0[1]), treasuries_usd_bn=float(x0[2:].sum()), income_usd_bn=inc,
                     book_income_usd_bn=optimize.report_metrics(inp, x0)["book_income_usd_bn"],
                     worst_loss_usd_bn=float(L.max()), worst_loss_pct_tier1=pct,
                     worst_scenario=inp["scenarios"][int(L.argmax())],
                     frontier_income_usd_bn=float(fr["income"]), gap_usd_bn=float(fr["income"]) - inc,
                     gap_pct=100 * (float(fr["income"]) - inc) / float(fr["income"]),
                     sc_min_m1=float(optimize.sc_by_scenario(inp, x0, 1.0).min()), m_star=switches.m_star(inp, x0),
                     m_star_below_1=bool(switches.m_star(inp, x0) < 1.0),
                     pool_duration_years=float(x0 @ np.asarray(inp["durations"], float) / x0.sum()))
            ref = ref or m
            m["change_worst_loss_pp_vs_base"] = m["worst_loss_pct_tier1"] - ref["worst_loss_pct_tier1"]
            m["change_income_usd_bn_vs_base"] = m["income_usd_bn"] - ref["income_usd_bn"]
            m["note"] = BILL_NOTE
            rows.append(m)
    return pd.DataFrame(rows)


def main_bills_cap(out: Path = OUT, src: Path = OUT):
    validate.check_freeze()
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    d = x0_bills_cap(Path(src))
    d.to_csv(out / "x0_bills_cap.csv", index=False)
    return d


# =====================================================================================================================
# 2026-12-08 additions (request: MBS hedged-share band, income gap as share of NII, repositioning gate at 30 Jun 2026).
# Four NEW outputs: mbs_hedged_band.csv, mbs_hedged_band_summary.csv, income_gap_share.csv, gate_2q26.csv.
# Reporting only: no model, constraint or snapshot change; nothing frozen is rewritten (validate.check_freeze runs first).
# Formula sources: swap convention as hedged_band() (custom, model_spec s.3 repricing via optimize.losses); MBS pool and
# A-16..A-19 as model_spec s.13; earn-back = loss / pickup, proceeds basis, as bucket_earnback (custom); ratios custom.
# =====================================================================================================================
MBS_ATTRIBUTIONS = ("mbs", "treasuries", "pro_rata_fv")
MBS_BAND_SHARES = HEDGE_SHARES
A17_VARIANTS = (("M0", "base: Fuster Table A.4 D 4.68 / 6.03, C -1.03 / -0.20 (A-17)"), ("M_C0", "convexity set to 0 (A-17 range)"),
                ("M_Dp1", "duration +1.0y (A-17 range)"), ("M_Dm1", "duration -1.0y (A-17 range)"))
SUMMARY_SHARES = (0.0, 0.5, 1.0)
MBS_HEDGE_NOTE = ("PRE-TAX accrual at market yields. Whole AFS buffer = Treasury pool (reserves, bills, Treasuries) + AFS agency MBS "
                  "sleeves L1/L2A/non-HQLA at x0 (mbs.py variant M0 inputs, 31 Dec 2025, A-16..A-19); worst loss = max over the six "
                  "Basel scenarios of optimize.losses (model_spec s.3). Hedged AFS carrying amount 25.062 (bank_profile X10) x share "
                  "is attributed per `attribution`: 'mbs' = pro rata across the three MBS sleeves (cap = MBS amount), 'treasuries' = "
                  "pro rata across the Treasury buckets (cap = Treasury amount, as hedged_band), 'pro_rata_fv' = split between "
                  "Treasuries and MBS by fair value, then pro rata within each. CONVENTION as hedged_band(): the hedged notional is "
                  "converted to floating by a pay-fixed swap, so it reprices like the floating proxy ('bills' = 3-month bill asset, "
                  "'reserves' = reserve asset); swap spread, basis risk and the 75m hedge adjustment ignored. The hedged asset class is "
                  "not disclosed (X9), so every share is a band, not an estimate. Prepayment option and convexity of hedged MBS layers "
                  "are not modelled beyond A-17. ratio_to_treasury_pool_unhedged = whole-buffer worst loss / worst loss of the "
                  "Treasury-only x0 pool at the same placement (3.03% of Tier 1 at base_5y)")


def _masks(inp: dict):
    kinds = inp["asset_kinds"]
    return (np.array([k == "treasury" for k in kinds]), np.array([k == "mbs" for k in kinds]))


def _hedge_x(inp: dict, x0: np.ndarray, hedged_usd_bn: float, attribution: str, proxy_index: int):
    """x after moving the attributed hedged notional into the floating proxy asset. Returns (x, (attributed_mbs, attributed_treasuries))."""
    ust, mb = _masks(inp)
    t_tot, m_tot = float(x0[ust].sum()), float(x0[mb].sum())
    if attribution == "mbs":
        a_m, a_t = min(hedged_usd_bn, m_tot), 0.0
    elif attribution == "treasuries":
        a_m, a_t = 0.0, min(hedged_usd_bn, t_tot)
    elif attribution == "pro_rata_fv":
        a_m = min(hedged_usd_bn * m_tot / (m_tot + t_tot), m_tot)
        a_t = min(hedged_usd_bn * t_tot / (m_tot + t_tot), t_tot)
    else:
        raise ValueError(attribution)
    x = x0.copy()
    x[mb] = x0[mb] * (1 - a_m / m_tot)
    x[ust] = x0[ust] * (1 - a_t / t_tot)
    x[proxy_index] += a_m + a_t
    return x, (a_m, a_t)


def _whole_metrics(inp: dict, x: np.ndarray) -> dict:
    L = optimize.losses(inp, x)
    km = [i for i, k in enumerate(inp["asset_kinds"]) if k == "mbs"]
    lm = -np.asarray(inp["dpv_per_usd"], float)[:, km] @ x[km]
    t1 = inp["tier1_usd_bn"]
    return dict(worst_loss_usd_bn=float(L.max()), worst_scenario=inp["scenarios"][int(L.argmax())],
                worst_loss_pct_tier1=100 * float(L.max()) / t1,
                mbs_only_worst_loss_pct_tier1=100 * float(lm.max()) / t1,
                pool_duration_years=float(x @ np.asarray(inp["durations"], float) / x.sum()),
                income_usd_bn=float(np.asarray(inp["income_rate"], float) @ x))


def _treasury_pool_ref_pct(kw: dict) -> float:
    base = assets.build_inputs(**kw)
    return 100 * float(optimize.losses(base, np.asarray(base["reported_mix_usd_bn"], float)).max()) / base["tier1_usd_bn"]


def mbs_hedged_band() -> pd.DataFrame:
    rows = []
    for pname, kw in PLACEMENTS:
        inp = assets.build_inputs(include_mbs=True, **kw)
        x0 = np.asarray(inp["reported_mix_usd_bn"], float)
        kinds = inp["asset_kinds"]
        ref_t = _treasury_pool_ref_pct(kw)
        for att in MBS_ATTRIBUTIONS:
            for proxy, j in (("bills", kinds.index("tbill")), ("reserves", kinds.index("reserves"))):
                ref = None
                for f in MBS_BAND_SHARES:
                    want = f * HEDGED_AFS_CARRYING_USD_BN
                    x, (a_m, a_t) = _hedge_x(inp, x0, want, att, j)
                    m = dict(placement=pname, attribution=att, floating_proxy=proxy, hedged_share=f,
                             hedged_total_usd_bn=want, attributed_mbs_usd_bn=a_m, attributed_treasuries_usd_bn=a_t,
                             capped=bool(a_m + a_t < want - 1e-12), **_whole_metrics(inp, x))
                    m["treasury_pool_unhedged_worst_pct_tier1"] = ref_t
                    m["ratio_to_treasury_pool_unhedged"] = m["worst_loss_pct_tier1"] / ref_t
                    ref = ref or m
                    m["change_worst_loss_pp_tier1"] = m["worst_loss_pct_tier1"] - ref["worst_loss_pct_tier1"]
                    m["change_income_usd_bn"] = m["income_usd_bn"] - ref["income_usd_bn"]
                    m["note"] = MBS_HEDGE_NOTE
                    rows.append(m)
    return pd.DataFrame(rows)


def mbs_hedged_summary() -> pd.DataFrame:
    """A-17 sensitivities that already exist in mbs.py (MBS_VARIANTS M_C0, M_Dp1, M_Dm1 plus base M0): x0 MBS-only and whole-buffer
    worst loss with 0 / 50 / 100% of the hedged AFS attributed to the MBS (bills proxy, base_5y). No variant had to be added."""
    import mbs
    ref_t = _treasury_pool_ref_pct({})
    rows = []
    for v, label in A17_VARIANTS:
        assert v in mbs.MBS_VARIANTS            # defined in mbs.py (line ~30); nothing added here
        inp = assets.build_inputs(include_mbs=True, **mbs.MBS_VARIANTS[v])
        x0 = np.asarray(inp["reported_mix_usd_bn"], float)
        j = inp["asset_kinds"].index("tbill")
        km = inp["asset_kinds"].index("mbs")
        for f in SUMMARY_SHARES:
            x, (a_m, _) = _hedge_x(inp, x0, f * HEDGED_AFS_CARRYING_USD_BN, "mbs", j)
            m = _whole_metrics(inp, x)
            rows.append(dict(variant=v, sensitivity=label, exists_in_mbs_py=True, mbs_duration_used=float(inp["durations"][km]),
                             mbs_convexity_used=float(inp["convexities"][km]), placement="base_5y", attribution="mbs",
                             floating_proxy="bills", hedged_share=f, attributed_mbs_usd_bn=a_m,
                             mbs_only_worst_loss_pct_tier1=m["mbs_only_worst_loss_pct_tier1"],
                             whole_buffer_worst_loss_pct_tier1=m["worst_loss_pct_tier1"], worst_scenario=m["worst_scenario"],
                             treasury_pool_unhedged_worst_pct_tier1=ref_t,
                             ratio_to_treasury_pool_unhedged=m["worst_loss_pct_tier1"] / ref_t,
                             pool_duration_years=m["pool_duration_years"], income_usd_bn=m["income_usd_bn"], note=MBS_HEDGE_NOTE))
    return pd.DataFrame(rows)


def main_mbs_hedge(out: Path = OUT, src: Path = OUT):
    validate.check_freeze()
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    a, s = mbs_hedged_band(), mbs_hedged_summary()
    a.to_csv(out / "mbs_hedged_band.csv", index=False)
    s.to_csv(out / "mbs_hedged_band_summary.csv", index=False)
    return a, s


# ---------------------------------------------------------------- income gap as share of NII
GAP_SHARE_NOTE = ("gap = frontier income (V0, theta none, same pool, loss cap = the x0 worst loss) minus x0 market income, pre-tax, "
                  "copied from the named source file (no recomputation); share = gap / USB FY2025 NII x 100; USB_NII_FY2025 = 16.765 "
                  "USD bn (validate.py; taxable-equivalent, Unverified in bank_profile). Custom ratio. 'mbs_aware_M0_cap<c>' is the "
                  "income gain over x0 of the MBS-aware optimum at a c% cap on the whole AFS buffer (mbs_summary.csv); it is NEGATIVE "
                  "(income given up) because x0 breaches caps below its own 12.04% worst loss and the optimum must sell MBS; a "
                  "different construction from the three gap-to-frontier rows (which hold the loss at x0's own level)")


def income_gap_share(src: Path = OUT) -> pd.DataFrame:
    src = Path(src)
    nii = validate.USB_NII_FY2025
    rmx = pd.read_csv(src / "reported_mix.csv").iloc[0]
    bc = pd.read_csv(src / "x0_bills_cap.csv")
    ms = pd.read_csv(src / "mbs_summary.csv")
    rows = [("base_frontier_x0_5y", float(rmx.gap_to_frontier_nocov), "reported_mix.csv", "row 1 (x0 all Treasuries in 5y), gap_to_frontier_nocov")]
    for case, label in (("x13_le1y_fv", "bills_capped_x13_le1y_5y"), ("no_bills", "no_bills_5y")):
        r = bc[(bc.placement == "base_5y") & (bc.bill_case == case)].iloc[0]
        rows.append((label, float(r.gap_usd_bn), "x0_bills_cap.csv", f"placement=base_5y;bill_case={case}, gap_usd_bn"))
    for cap in (3, 5, 10):
        m0 = ms[(ms.variant == "M0") & ms.theta.isna() & (ms.cap_pct_tier1 == cap)].iloc[0]
        rows.append((f"mbs_aware_M0_cap{cap}", float(m0.income_gain), "mbs_summary.csv",
                     f"variant=M0;theta=;cap_pct_tier1={cap}, income_gain"))
    return pd.DataFrame([dict(case=c, gap_usd_bn=g, nii_fy2025_usd_bn=nii, gap_pct_of_nii=100 * g / nii, source_file=f,
                              selector=sel, note=GAP_SHARE_NOTE) for c, g, f, sel in rows])


def main_income_gap_share(out: Path = OUT, src: Path = OUT):
    validate.check_freeze()
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    d = income_gap_share(Path(src))
    d.to_csv(out / "income_gap_share.csv", index=False)
    return d


# ---------------------------------------------------------------- repositioning gate re-run at 30 Jun 2026
GATE_DATE = "2026-06-30"
GATE_LEVELS = (3.0, 3.5)
# bank_profile.md rows X8-locator-corrected (10-Q 2Q26 PDF p.35 cash flow statement; sales 8.146 is also in usb_gap_items) and row at
# line ~127 (10-Q Table 4 p.8: AFS Treasury and agencies 30,120 / 28,755 / 4.0 / 3.11%; 31 Dec 2025 2.61%); checked by a test
AFS_SALES_1H25_USD_BN = 3.525
AFS_PURCHASES_USD_BN = {"2026": 12.216, "2025": 9.478}
AFS_UST_BOOK_YIELD_2Q26 = 0.0311
GATE_NOTE = ("PRE-TAX. Same construction as bucket_earnback.csv, re-evaluated at 30 Jun 2026 with data dated on or before that date "
             "only: buckets = 10-Q 2Q26 Note 4 maturity table (bank_profile X14; PDF p.39), market yield = Treasury par curve of "
             "2026-06-30 at the bucket WAM, CET1 53.575 and RWA 496.488 at 30 Jun 2026 (10-Q Table 10). loss = amortized cost - fair "
             "value; pickup (proceeds basis) = FV x market yield - cost x book yield; earn-back = loss / pickup; pass = no loss, or "
             "pickup > 0 and earn-back <= level (3.0 and 3.5 years, ASSUMPTION range 2-5). LINE-LEVEL: the line 'U.S. Treasury and "
             "agencies' includes agency debt (no split, maturity a GAP), Treasury par curve without agency spread. This is a gate "
             "on the portfolio as it stood at 30 Jun 2026, NOT an estimate of USB's own trade: the amount sold for the repositioning "
             "is not disclosed (GAP, bank_profile X8-locator-corrected) and no earn-back is inferred for it. The 31 Dec 2025 rows "
             "reproduce bucket_earnback.csv for comparison")


def _bucket_table(src: Path, label: str) -> pd.DataFrame:
    df = pd.read_csv(Path(src) / "usb_gap_items_2026-12-07.csv")
    rows = []
    for b in BUCKETS:
        m = df[df["item"].str.startswith(f"AFS U.S. Treasury and agencies {b} amortized cost, {label}")]
        if len(m) != 1:
            raise ValueError(f"bucket {b} {label}: {len(m)} rows")
        r = m.iloc[0]
        fv = re.search(r"FV ([\d.]+); ([\d.]+) yrs; ([\d.]+)%", str(r["source"]))
        if float(r["amount_usd_bn"]) > 0:
            rows.append(dict(bucket=b, cost_usd_bn=float(r["amount_usd_bn"]), fv_usd_bn=float(fv[1]), wam_years=float(fv[2]),
                             book_yield=float(fv[3]) / 100.0))
    return pd.DataFrame(rows)


def _item(src: Path, prefix: str) -> float:
    df = pd.read_csv(Path(src) / "usb_gap_items_2026-12-07.csv")
    m = df[df["item"].str.startswith(prefix)]
    if len(m) != 1:
        raise ValueError(f"{prefix!r}: {len(m)} rows")
    return float(m.iloc[0]["amount_usd_bn"])


def gate_2q26(src: Path = OUT) -> pd.DataFrame:
    src = Path(src)
    parts = []
    for as_of, label, cdate, cet1_p, rwa_p in (
            (GATE_DATE, "30 Jun 2026", GATE_DATE, "CET1 capital, consolidated, 30 Jun 2026", "Risk-weighted assets, standardized, consolidated, 30 Jun 2026"),
            (FREEZE, "31 Dec 2025", FREEZE, "CET1 capital, consolidated, 31 Dec 2025", "Risk-weighted assets, standardized, consolidated, 31 Dec 2025")):
        e = bucket_earnback(_bucket_table(src, label), curves.load_curve(cdate))
        e = e[e.section == "bucket"].copy()
        cet1, rwa = _item(src, cet1_p), _item(src, rwa_p)
        e.insert(1, "as_of", as_of)
        e["curve_date"] = cdate
        e["cet1_usd_bn"], e["rwa_usd_bn"] = cet1, rwa
        e["cet1_ratio_pct_unadjusted"] = 100 * cet1 / rwa
        e["cet1_ratio_pct_after_t0"] = 100 * (cet1 - e.realized_loss_usd_bn) / rwa
        for lv in GATE_LEVELS:
            tag = f"pass_{lv:.1f}y".replace(".", "_")
            e[tag] = [bool(l <= 0 or (p > 0 and l / p <= lv)) for l, p in zip(e.realized_loss_usd_bn, e.pickup_usd_bn)]
        parts.append(e[["section", "as_of", "curve_date", "bucket", "cost_usd_bn", "fv_usd_bn", "wam_years", "book_yield",
                        "market_yield_at_wam", "realized_loss_usd_bn", "loss_pct_cost", "pickup_usd_bn", "earnback_years",
                        "pickup_cost_basis_usd_bn", "earnback_cost_basis_years", "pass_3_0y", "pass_3_5y", "cet1_usd_bn",
                        "rwa_usd_bn", "cet1_ratio_pct_unadjusted", "cet1_ratio_pct_after_t0"]])
    sales26 = _item(src, "Proceeds from sales of AFS securities, six months 2026")
    nsl = _item(src, "Net securities gains (losses), six months 2026")
    ctx = [("AFS sale proceeds, six months 2026", sales26, "", "USD bn", "bank_profile X8-locator-corrected; usb_gap_items; 10-Q PDF p.35 (all AFS sales, not the repositioning alone)"),
           ("AFS sale proceeds, six months 2025", AFS_SALES_1H25_USD_BN, "", "USD bn", "bank_profile X8-locator-corrected; 10-Q PDF p.35"),
           ("AFS purchases, six months 2026", AFS_PURCHASES_USD_BN["2026"], "", "USD bn", "bank_profile X8-locator-corrected; 10-Q PDF p.35"),
           ("AFS purchases, six months 2025", AFS_PURCHASES_USD_BN["2025"], "", "USD bn", "bank_profile X8-locator-corrected; 10-Q PDF p.35"),
           ("Net securities gains (losses), six months 2026", nsl, "", "USD bn", "usb_gap_items; 10-Q PDF p.7, p.38"),
           ("AFS Treasury and agencies book yield, 31 Dec 2025", assets.BOOK_YIELD, "", "fraction", "EX-13 Table 8 p.29 (F13)"),
           ("AFS Treasury and agencies book yield, 30 Jun 2026", AFS_UST_BOOK_YIELD_2Q26, "", "fraction", "10-Q Table 4 p.8 (bank_profile line ~127)"),
           ("Amount sold for the repositioning", float("nan"), "GAP: not disclosed (bank_profile X8-locator-corrected)", "", "10-Q, releases, call decks"),
           ("USB earn-back for the repositioning", float("nan"), "GAP: not disclosed; none inferred here", "", "bank_profile X8-locator-corrected")]
    c = pd.DataFrame([dict(section="context_observed", as_of=GATE_DATE, item=i, value=v, value_text=t, unit=u, source=s) for i, v, t, u, s in ctx])
    out = pd.concat(parts + [c], ignore_index=True)
    out["note"] = GATE_NOTE
    return out


def main_gate_2q26(out: Path = OUT, src: Path = OUT):
    validate.check_freeze()
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    d = gate_2q26(Path(src))
    d.to_csv(out / "gate_2q26.csv", index=False)
    return d


if __name__ == "__main__":
    main()
    main_draft3()
    main_bills_cap()
    main_mbs_hedge()
    main_income_gap_share()
    main_gate_2q26()
    print("review outputs written to", OUT)
