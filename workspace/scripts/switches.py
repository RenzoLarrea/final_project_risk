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
             "Labels: all thresholds and limits here are the authors' choices, not USB limits or regulatory requirements. "
             "theta (1, 0.95) = our stressed-coverage threshold (model_spec 4b, A-15). R3 NII-down limit = ours, anchored at "
             "the model x0 (no more exposure to falling rates than x0). x0 = USB's reported reserves and AFS Treasury totals "
             "placed in model buckets by assumption (A-05/A-01: all Treasuries in 5y); its maturity split is ours, not USB's.", "",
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


OIL = "oil_feb27_jun30"


def run_replay(out: Path = OUT) -> pd.DataFrame:
    """Phase B: replay (validate.replay, all three windows of run_all) every feasible row of the frozen
    frontier_switches.csv on the 31 Dec 2025 inputs, plus the four benchmarks (variant = 'benchmark')."""
    validate.check_freeze(validate.FROZEN_SWITCHES)
    inp = assets.build_inputs()
    wcols = [f"w_{a}" for a in inp["assets"]]
    fr = pd.read_csv(out / "frontier_switches.csv")
    fr = fr[fr["status"].isin(["optimal", "not_binding"])].copy()
    fr["set"] = "switch_" + fr["variant"]
    fr["label"] = [f"{v} cap={c:g} theta={'' if pd.isna(t) else t}" for v, c, t in
                   zip(fr["variant"], fr["cap_pct_tier1"], fr["theta"])]
    bm = validate.benchmarks(inp)
    bm.insert(0, "set", "benchmark")
    bm = bm.rename(columns={"benchmark": "label"})
    bm["variant"] = "benchmark"
    rows = []
    for _, a in pd.concat([fr[["variant", "set", "label", "cap_pct_tier1", "theta"] + wcols], bm], ignore_index=True).iterrows():
        w = a[wcols].to_numpy(float)
        for wname, (s, e) in validate.WINDOWS.items():
            row = validate._result_row(a, wname, wcols, validate.replay(w, s, e, inp))
            rows.append(dict(variant=a["variant"], **row))
    res = pd.DataFrame(rows)
    res.to_csv(out / "replay_switches.csv", index=False)
    return res


def oil_summary(res: pd.DataFrame, caps=CAPS_SHOW, window: str = OIL) -> pd.DataFrame:
    """Oil window per variant, theta and cap: income, MTM, income net of MTM (= total return), difference to the
    x0 benchmark and rank among the variants plus x0 (1 = highest net). Copies replay numbers; ranks only."""
    o = res[res["window"] == window]
    bmk = o[o["variant"] == "benchmark"]
    x0 = float(bmk[bmk["label"].str.startswith("reported_mix")]["total_return_usd_bn"].iloc[0])
    bnet = bmk["total_return_usd_bn"].to_numpy(float)
    rows = []
    for th in sorted(o.loc[o["variant"] != "benchmark", "theta"].fillna(-1).unique()):
        for c in caps:
            d = o[(o["variant"] != "benchmark") & (o["theta"].fillna(-1) == th) & (o["cap_pct_tier1"] == c)]
            for _, r in d.iterrows():
                net = r["total_return_usd_bn"]
                rows.append(dict(variant=r["variant"], theta="none" if th == -1 else f"{th:g}", cap_pct_tier1=c,
                                 income=r["accrued_income_usd_bn"], mtm=r["mtm_change_usd_bn"], net=net,
                                 x0_net=x0, net_minus_x0=net - x0,
                                 rank_vs_x0=1 + int((d["total_return_usd_bn"] > net).sum()) + int(x0 > net),
                                 n_ranked=len(d) + 1,
                                 rank_vs_benchmarks=1 + int((d["total_return_usd_bn"] > net).sum()) + int((bnet > net).sum()),
                                 n_ranked_benchmarks=len(d) + len(bnet)))
    return pd.DataFrame(rows)


def write_oil_doc(oil: pd.DataFrame, path: Path = DOC,
                  title="## 2026 oil window (27 Feb-30 Jun 2026), frozen allocations from 31 Dec 2025",
                  source="switch_oil_summary.csv (replay_switches.csv)"):
    h = ["Variant", "theta", "Cap (% T1)", "Income", "MTM", "Income net of MTM", "Net minus x0", "Rank vs x0 (of n)",
         "Rank vs x0 and 4 benchmarks (of n)"]
    lines = ["", title, "",
             "USD bn; net = accrued income + MTM; x0 = reported mix; rank 1 = highest net among the variants "
             "feasible at that cap plus x0 (first rank) or plus all four benchmarks (second rank). "
             f"Numbers copied from {source}.", "",
             "| " + " | ".join(h) + " |", "|" + "---|" * len(h)]
    for _, r in oil.iterrows():
        lines.append("| " + " | ".join([r["variant"], r["theta"], f"{r['cap_pct_tier1']:g}", _f(r["income"]), _f(r["mtm"]),
                                         _f(r["net"]), _f(r["net_minus_x0"]), f"{r['rank_vs_x0']} of {r['n_ranked']}",
                                         f"{r['rank_vs_benchmarks']} of {r['n_ranked_benchmarks']}"]) + " |")
    with open(path, "a", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")


def build_2023(out: Path = OUT) -> Path:
    """BUILD ONLY (no replay): V0-V5 on the 2022-12-30 curve and IORB with the 4Q25 pool structure (curve-only,
    as validate.build_frontier_2023), no coverage rows."""
    p = out / "frontier_switches_2023.csv"
    switch_frontier(assets.build_inputs(snapshot_date="2022-12-30"), frontier.CAPS, thetas=(None,)).to_csv(p, index=False)
    return p


def main(out: Path = OUT, replay: bool = False):
    base = assets.build_inputs()
    df = switch_frontier(base, frontier.CAPS)
    df.to_csv(out / "frontier_switches.csv", index=False)
    df95 = switch_frontier(base, frontier.CAPS, thetas=(0.95,))   # BUILD ONLY, no replay (A-15 grid)
    df95.to_csv(out / "frontier_switches_095.csv", index=False)
    s = summary(pd.concat([df, df95], ignore_index=True))
    s.to_csv(out / "switch_summary.csv", index=False)
    figure(df, base, out / "fig_switches.png")
    build_2023(out)
    write_doc(s)
    if replay:
        oil = oil_summary(run_replay(out))
        oil.to_csv(out / "switch_oil_summary.csv", index=False)
        write_oil_doc(oil)
        validate.check_freeze(validate.FROZEN_SWITCHES_2023)
        r23 = validate.run_2023(out, "frontier_switches_2023.csv", validate.FROZEN_SWITCHES_2023,
                                "replay_switches_2023.csv", group_col="variant", figure=False)
        o23 = oil_summary(r23, window="stress_feb28_mar31")
        o23.to_csv(out / "switch_2023_summary.csv", index=False)
        write_oil_doc(o23, title="## March 2023 curve-only stress window (28 Feb-31 Mar 2023), frozen allocations from 2022-12-30 "
                      "(curve-only: 2022 curve on the 2025 pool structure; no claim about USB in 2023)",
                      source="switch_2023_summary.csv (replay_switches_2023.csv)")


if __name__ == "__main__":
    main(replay="--replay" in sys.argv)
    print("switch outputs written to", OUT)
