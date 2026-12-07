"""Switches R2-R5 (model_spec section 12): metrics, variant frontier, summary table, figure.

R2 reinvest_only, R3 nii_down_limit and the R4 objective switch live in optimize.solve (inputs options,
default off = base). This module holds the R4 metrics (tr_fwd, tr_static), R5 (m_star, m_star_0), payback_years,
and the grid V0-V5 written to workspace/outputs/frontier_switches.csv, switch_summary.csv, fig_switches.png and
docs/switch_tables.md. Allocations only: no replay is run here (anti-lookahead; freeze hash first).

Sources: tr_fwd and the 1/D(1) identity: Hull App B forward factors (eq B.1 discount-factor form); tr_static:
custom, uses validate.clean_price (formula_provenance row 25); holding-period return, m*, payback_years: custom
definitions (model_spec 12).
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import assets  # noqa: E402
import curves  # noqa: E402
import frontier  # noqa: E402
import optimize  # noqa: E402
import validate  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "workspace" / "outputs"
DOC = ROOT / "docs" / "switch_tables.md"

# (label, reinvest_only, nii_down_limit, objective)
VARIANTS = [("V0", False, False, "accrual"), ("V1", True, False, "accrual"), ("V2", False, True, "accrual"),
            ("V3", False, False, "tr_static"), ("V4", True, True, "accrual"), ("V5", True, True, "tr_static")]
DESC = {"V0": "base", "V1": "R2 reinvest-only", "V2": "R3 NII-down limit", "V3": "R4 objective tr_static",
        "V4": "R2 + R3", "V5": "R2 + R3 + R4 objective"}


def tr_fwd(inputs: dict) -> np.ndarray:
    """12-month holding-period return if the snapshot forward curve is realized (model_spec 12 R4).

    Bills and Treasuries: 1/D(1) - 1 (the 6-month coupon is reinvested to t = 1 at D(0.5)/D(1)); reserves: g_R."""
    curve = curves.load_curve(inputs["snapshot_date"])
    grid, df = assets.bootstrap_discount(curve)
    r = 1.0 / assets.interp_df(grid, df, 1.0) - 1.0
    out = np.full(len(inputs["assets"]), r)
    out[[i for i, k in enumerate(inputs["asset_kinds"]) if k == "reserves"]] = inputs["income_rate"][0]
    return out


def tr_static(inputs: dict) -> np.ndarray:
    """12-month holding-period return if the snapshot par curve is unchanged (model_spec 12 R4)."""
    curve = curves.load_curve(inputs["snapshot_date"])
    y = lambda t: float(assets._y_at(curve, t))
    out = np.zeros(len(inputs["assets"]))
    for i, (k, M) in enumerate(zip(inputs["asset_kinds"], inputs["maturity_years"])):
        if k == "reserves":
            out[i] = inputs["iorb0"]
        elif k == "tbill":
            out[i] = (1.0 + y(M) * M) ** (1.0 / M) - 1.0
        else:
            c = y(M)
            out[i] = (c + (validate.clean_price(c, M - 1.0, y(M - 1.0)) - 100.0) / 100.0
                      + (c / 2.0) * y(0.5) * 0.5)
    return out


def m_star_0(inputs: dict) -> float:
    """Unshocked break-even outflow multiplier; independent of x (model_spec 4a, 12 R5)."""
    return 1.0 + (inputs["hqla_weighted_usd_bn"] / inputs["outflow_adjustment"] - inputs["tnco_usd_bn"]) \
        / inputs["outflows_weighted_usd_bn"]


def m_star(inputs: dict, x) -> float:
    """min over scenarios of m at which stressed coverage SC(x, s, m) = 1 (model_spec 12 R5)."""
    h = inputs["hqla_weighted_usd_bn"] + np.asarray(inputs["fixed_hqla_dpv_usd_bn"], float) - optimize.losses(inputs, x)
    return float(np.min(1.0 + (h / inputs["outflow_adjustment"] - inputs["tnco_usd_bn"])
                        / inputs["outflows_weighted_usd_bn"]))


def payback_years(realized_loss_ub: float, income_gain: float) -> float:
    """realized_loss_ub / (income - income_x0); NaN (n/a) when the denominator is <= 0 (model_spec 12)."""
    return float(realized_loss_ub / income_gain) if income_gain > 0 else float("nan")


def switch_frontier(base: dict, caps, variants=VARIANTS, thetas=(None, 1.0)) -> pd.DataFrame:
    """One row per (variant, theta, cap); infeasible rows stay in."""
    trf, trs = tr_fwd(base), tr_static(base)
    inc0 = float(np.asarray(base["income_rate"]) @ np.asarray(base["reported_mix_usd_bn"]))
    parts = []
    for lab, r2, r3, obj in variants:
        inp = dict(base, reinvest_only=r2, nii_down_limit=r3, objective=obj, tr_static=trs)
        for th in thetas:
            d = frontier.sweep(inp, caps, th)
            ok = d["status"] != "infeasible"
            for col in ("realized_loss_ub_usd_bn", "dnii_m200_usd_bn", "sold_usd_bn", "sc_min_m1"):
                if col not in d:    # every row infeasible: sweep wrote no metric columns
                    d[col] = np.nan
            W = d[[f"w_{a}" for a in base["assets"]]].to_numpy(float)
            d.insert(0, "variant", lab); d.insert(1, "description", DESC[lab])
            d.insert(2, "reinvest_only", r2); d.insert(3, "nii_down_limit", r3); d.insert(4, "objective", obj)
            d["tr_fwd"] = np.where(ok, np.nan_to_num(W) @ trf, np.nan)
            d["tr_static"] = np.where(ok, np.nan_to_num(W) @ trs, np.nan)
            d["m_star"] = [m_star(base, w) if o else np.nan for w, o in zip(W, ok)]
            d["m_star_0"] = m_star_0(base)
            d["m_star_below_1"] = np.where(ok, d["m_star"] < 1.0, False)
            d["income_x0"] = inc0
            d["payback_years"] = [payback_years(l, i - inc0) if o else np.nan
                                  for l, i, o in zip(d["realized_loss_ub_usd_bn"], d["income"], ok)]
            parts.append(d)
    df = pd.concat(parts, ignore_index=True)
    df = df.rename(columns={"realized_loss_ub_usd_bn": "realized_loss_ub", "dnii_m200_usd_bn": "dnii_m200"})
    first = ["variant", "description", "reinvest_only", "nii_down_limit", "objective", "theta", "cap_pct_tier1",
             "status", "income", "tr_fwd", "tr_static"] + [f"w_{a}" for a in base["assets"]] + \
            ["worst_loss_usd_bn", "worst_scenario", "realized_loss_ub", "sold_usd_bn", "payback_years", "dnii_m200",
             "m_star", "m_star_0", "m_star_below_1", "sc_min_m1", "income_x0", "binding", "reason"]
    return df[first]


CAPS_SHOW = (3.0, 5.0, 10.0)


def summary(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (v, th), d in df.groupby(["variant", df["theta"].fillna(-1)], sort=True):
        ok = d[d["status"] != "infeasible"]
        row = dict(variant=v, description=d["description"].iloc[0], theta="none" if th == -1 else f"{th:g}",
                   lowest_feasible_cap=float(ok["cap_pct_tier1"].min()) if len(ok) else np.nan)
        for c in CAPS_SHOW:
            r = d[d["cap_pct_tier1"] == c].iloc[0]
            row[f"status_{c:g}"] = r["status"]
            row[f"income_{c:g}"] = r["income"]
            row[f"tr_static_{c:g}"] = r["tr_static"]
            row[f"payback_{c:g}"] = r["payback_years"]
        rows.append(row)
    return pd.DataFrame(rows)


def _f(v):
    return "n/a" if pd.isna(v) else f"{v:.4f}"


def write_doc(summ: pd.DataFrame, path: Path = DOC):
    h = ["Variant", "theta", "Lowest feasible cap (% T1)"]
    for c in CAPS_SHOW:
        h += [f"Income @{c:g}%", f"tr_static @{c:g}%", f"Payback yrs @{c:g}%"]
    lines = ["# Switch variants V0-V5 (generated by workspace/scripts/switches.py; numbers copied from switch_summary.csv)",
             "", "Income = 12-month accrual income of the pool, USD bn; tr_static = static-curve holding-period return, "
             "USD bn on the pool; payback = years of extra accrual to recover the realized-loss upper bound; "
             "n/a = infeasible cap or no income gain.", "",
             "| " + " | ".join(h) + " |", "|" + "---|" * len(h)]
    for _, r in summ.iterrows():
        cells = [f"{r['variant']} {r['description']}", r["theta"], _f(r["lowest_feasible_cap"])]
        for c in CAPS_SHOW:
            cells += [_f(r[f"income_{c:g}"]), _f(r[f"tr_static_{c:g}"]), _f(r[f"payback_{c:g}"])]
        lines.append("| " + " | ".join(cells) + " |")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def figure(df: pd.DataFrame, base: dict, path: Path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    cols = [frontier.C[k] for k in ("black", "blue", "green", "orange", "verm", "purple")]
    fig, ax = plt.subplots(figsize=(7.5, 4.8))
    for (v, *_), col, ls in zip(VARIANTS, cols, ("-", "-", "--", "-.", ":", "-")):
        d = df[(df["variant"] == v) & df["theta"].isna() & (df["status"] != "infeasible")]
        ax.plot(d["cap_pct_tier1"], d["income"], color=col, ls=ls, lw=1.8, label=f"{v} {DESC[v]}")
    x0 = np.asarray(base["reported_mix_usd_bn"], float)
    ax.scatter([100 * optimize.losses(base, x0).max() / base["tier1_usd_bn"]],
               [float(np.asarray(base["income_rate"]) @ x0)], color="k", marker="D", zorder=5, label="reported mix x0")
    ax.set_xlabel("Cap on worst-of-six pool loss (% of Tier 1)")
    ax.set_ylabel("12-month accrual income of the pool (USD bn)")
    ax.set_title("Income frontier by switch variant (no coverage rows), 31 Dec 2025")
    ax.legend(fontsize=8, loc="lower right"); ax.grid(alpha=0.3)
    fig.tight_layout(); fig.savefig(path, dpi=150); plt.close(fig)


def main(out: Path = OUT):
    base = assets.build_inputs()
    df = switch_frontier(base, frontier.CAPS)
    df.to_csv(out / "frontier_switches.csv", index=False)
    s = summary(df)
    s.to_csv(out / "switch_summary.csv", index=False)
    write_doc(s)
    figure(df, base, out / "fig_switches.png")


if __name__ == "__main__":
    main()
    print("switch outputs written to", OUT)
