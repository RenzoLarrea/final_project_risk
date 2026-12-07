"""Reporting additions after the 2026-12-07 paper gap review (docs/review/review_2026-12-07_paper.md).

Eight NEW output files; no model, objective, constraint or snapshot change, and no existing output is rewritten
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
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import assets  # noqa: E402
import optimize  # noqa: E402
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
              "no loss in report_metrics); pickup = sum sold_i*(market yield_i - 2.61% book yield), the amount sold being "
              "re-bought in the same bucket at the 31 Dec 2025 market yield (P4 convention); earn-back = loss/pickup, "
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
                pick = float((sold * (g - inp["book_yield"])).sum())
                rows.append(dict(
                    section="A_reposition" if f == 1.0 else "B_tranche", placement=pname, scope=scope, fraction=f,
                    cap_pct_tier1=np.nan, sold_usd_bn=float(sold.sum()), realized_loss_ub_usd_bn=loss,
                    loss_pct_cet1=100 * loss / CET1_USD_BN, loss_pct_tier1=100 * loss / TIER1_USD_BN,
                    book_pickup_usd_bn=pick, earnback_years=earnback(loss, pick),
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
                book_pickup_usd_bn=np.nan, earnback_years=np.nan, worst_loss_x0_usd_bn=worst0,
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


if __name__ == "__main__":
    main()
    print("review outputs written to", OUT)
