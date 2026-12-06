"""Cap sweep and the full set of runs for Task 5 (model_spec sections 6, 8). Writes workspace/outputs/.

`sweep` builds the income-risk frontier from `optimize.solve`; `main` runs the base case, theta, outflow,
assumption-range sweeps, the shock check, and figures. No validation or replay (Task 6).
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import assets  # noqa: E402
import curves  # noqa: E402
import optimize  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "outputs"
CAPS = [round(0.5 * i, 1) for i in range(0, 31)]       # 0-15, step 0.5 (A-13)


def sweep(inputs: dict, caps, coverage_min=None) -> pd.DataFrame:
    """One row per cap: status, weights, income, binding rows, shadow prices, metrics."""
    rows = []
    for c in caps:
        r = optimize.solve(inputs, float(c), coverage_min)
        row = dict(cap_pct_tier1=float(c), theta=coverage_min, status=r["status"], income=r["income"],
                   binding=";".join(r["binding"]), restrictive=";".join(r["restrictive"]),
                   worst_scenario=r["worst_scenario"], worst_loss_usd_bn=(float(np.max(r["losses"]))
                                                                          if r["status"] != "infeasible" else np.nan),
                   # duals are not unique at a degenerate vertex (several binding rows): report NaN then
                   shadow_cap=(np.nan if len(r["binding"]) > 1 else
                               sum(v for k, v in r["shadow_price"].items() if k.startswith("cap:"))),
                   shadow_cov=(np.nan if len(r["binding"]) > 1 else
                               sum(v for k, v in r["shadow_price"].items() if k.startswith("cov:"))),
                   implied_cap_pct=r["implied_cap_pct_tier1"], lcr_pub=r["lcr_pub"], reason=r["reason"])
        for a, w in zip(inputs["assets"], r["weights"]):
            row[f"w_{a}"] = w
        if r["status"] != "infeasible":
            if "reported_mix_usd_bn" in inputs:
                m = optimize.report_metrics(inputs, r["weights"])
                row.update({k: v for k, v in m.items() if not isinstance(v, np.ndarray)})
            row["sc_min_m1"] = float(optimize.sc_by_scenario(inputs, r["weights"], 1.0).min())
            row["sc_min_m1.5"] = float(optimize.sc_by_scenario(inputs, r["weights"], 1.5).min())
            row["sc_l1_min_m1"] = float(optimize.sc_by_scenario(inputs, r["weights"], 1.0, True).min())
        rows.append(row)
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- runs

# Okabe-Ito colour-blind-safe palette
C = dict(black="#000000", orange="#E69F00", sky="#56B4E9", green="#009E73", yellow="#F0E442",
         blue="#0072B2", verm="#D55E00", purple="#CC79A7")
SELECT_CAPS = [0.0, 2.5, 5.0, 10.0, 15.0]


def variants():
    """(group, label, build kwargs). One-at-a-time around the base (model_spec 8)."""
    v = [("base", "base", {})]
    v += [("A-01", f"single bucket M_T={m:g}y", dict(buckets=(float(m),))) for m in range(2, 8)]
    v += [("A-02", f"bill maturity {m:.3g}y", dict(bill_maturity=m)) for m in (1 / 12, 0.5, 1.0)]
    v += [("A-03", "reserve path b: flat IORB", dict(reserve_path="b")),
          ("A-03", "reserve spread +0.25%", dict(reserve_spread_shift=0.0025)),
          ("A-03", "reserve spread -0.25%", dict(reserve_spread_shift=-0.0025))]
    v += [("A-05", "bills 0 in x0", dict(bill_split=0.0))]
    v += [("A-06", "pool upper bound (agencies kept in pool)", dict(pool="upper")),
          ("A-06", "pool (i) bank-level UST, no agencies", dict(pool="no_agency_bank_level")),
          ("A-06", "pool (iii) RC-K avg reserves", dict(pool="rck_reserves"))]
    v += [("A-07", "Tier 1 USBNA 61.820", dict(tier1="usbna"))]
    v += [("A-08", "alpha 1.00 (Category II)", dict(alpha=1.0))]
    v += [("A-10", f"fixed duration {d:g}y", dict(fixed_duration=float(d), l2a_duration=float(d))) for d in (3, 7)]
    v += [("A-12", "agencies Level 2A", dict(agencies_l2a=True))]
    v += [("A-14", f"reserves floor {f:g}", dict(reserves_floor=float(f))) for f in (10, 20)]
    return v


def _kappa_star(df):
    nb = df[df["status"] == "not_binding"]
    return float(nb["cap_pct_tier1"].iloc[0]) if len(nb) else float("nan")


def run_all(out: Path = OUT):
    out.mkdir(parents=True, exist_ok=True)
    base = assets.build_inputs()
    curve = curves.load_curve(base["snapshot_date"])

    # 1. shock check (Hull 14.8 caveat): every maturity used, six scenarios
    mats = sorted({1 / 12, 0.25, 0.5, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 10.0})
    chk = assets.shock_check_table(curve, mats)
    chk.to_csv(out / "shock_check.csv", index=False)
    summ = chk.groupby("maturity").agg(
        max_abs_dpv_cashflow=("cashflow_zero", lambda s: s.abs().max()),
        max_abs_gap_second_vs_cashflow=("gap_second_vs_cashflow", lambda s: s.abs().max()),
        max_abs_gap_full_vs_cashflow=("gap_full_vs_cashflow", lambda s: s.abs().max()),
        max_abs_gap_dur_vs_cashflow=("gap_dur_vs_cashflow", lambda s: s.abs().max()),
        max_abs_convexity_term=("convexity_term", lambda s: s.abs().max())).reset_index()
    worst = chk.loc[chk.groupby("maturity")["gap_second_vs_cashflow"].apply(lambda s: s.abs().idxmax())]
    summ["worst_scenario"] = worst["scenario"].to_numpy()
    summ["rel_gap_at_worst"] = (worst["gap_second_vs_cashflow"].abs() / worst["cashflow_zero"].abs()).to_numpy()
    summ.to_csv(out / "shock_check_summary.csv", index=False)

    # 2. base frontier, with and without coverage; outflow m = 1 and 1.5 reported in the columns
    fb0 = sweep(base, CAPS, None)
    fb1 = sweep(base, CAPS, 1.0)
    fb = pd.concat([fb0, fb1], ignore_index=True)
    fb.to_csv(out / "frontier_base.csv", index=False)

    # 3. risk of each asset held alone and the cap at which it is the whole pool
    P, T1 = base["pool_usd_bn"], base["tier1_usd_bn"]
    rows = []
    for i, a in enumerate(base["assets"]):
        L = -base["dpv_per_usd"][:, i] * P
        rows.append(dict(asset=a, income_rate=base["income_rate"][i], duration=base["durations"][i],
                         convexity=base["convexities"][i], worst_scenario=base["scenarios"][int(np.argmax(L))],
                         all_in_worst_loss_usd_bn=float(L.max()), all_in_cap_pct_tier1=float(100 * L.max() / T1),
                         income_per_unit_worst_loss=float((base["income_rate"][i] - base["income_rate"][0]) / max(-base["dpv_per_usd"][:, i].min(), 1e-12))
                         if i else 0.0,
                         **{f"dpv_{s}": base["dpv_per_usd"][k, i] for k, s in enumerate(base["scenarios"])}))
    pd.DataFrame(rows).to_csv(out / "asset_risk.csv", index=False)

    # 4. coverage budgets and implied caps per scenario; regulatory LCR and m = 1.5 report
    rows = []
    for theta in (0.95, 1.0, 1.05, 1.10):
        H = optimize.coverage_budgets(base, theta)
        for s, h in zip(base["scenarios"], H):
            rows.append(dict(theta=theta, scenario=s, H_usd_bn=h, implied_cap_pct_tier1=100 * h / T1,
                             fixed_hqla_dpv_usd_bn=base["fixed_hqla_dpv_usd_bn"][base["scenarios"].index(s)]))
    pd.DataFrame(rows).to_csv(out / "coverage_budgets.csv", index=False)
    a_, t_, o_ = base["outflow_adjustment"], base["tnco_usd_bn"], base["outflows_weighted_usd_bn"]
    pd.DataFrame([
        dict(item="published LCR 4Q25 = HQLA_w/(alpha*TNCO)", value=base["hqla_weighted_usd_bn"] / (a_ * t_)),
        dict(item="HQLA_w / (alpha*TNCO(1.5)), any mix, no shock", value=base["hqla_weighted_usd_bn"] / (a_ * (t_ + 0.5 * o_))),
        dict(item="HQLA_w minus alpha*TNCO (USD bn headroom)", value=base["hqla_weighted_usd_bn"] - a_ * t_),
        dict(item="movable share P/HQLA_w", value=base["pool_usd_bn"] / base["hqla_weighted_usd_bn"]),
        dict(item="upper-bound movable share (pool 'upper')/HQLA_w",
             value=assets.build_inputs(pool="upper")["pool_usd_bn"] / base["hqla_weighted_usd_bn"]),
    ]).to_csv(out / "lcr_check.csv", index=False)

    # 5. sc by scenario for selected caps (m = 1, 1.5, and Level-1-only variant)
    rows = []
    for th in (None, 1.0):
        for c in SELECT_CAPS:
            r = optimize.solve(base, c, th)
            for m in (1.0, 1.5):
                for lvl1 in (False, True):
                    sc = optimize.sc_by_scenario(base, r["weights"], m, lvl1)
                    for s, v in zip(base["scenarios"], sc):
                        rows.append(dict(theta=th, cap_pct=c, m=m, level1_only=lvl1, scenario=s, sc=v))
    pd.DataFrame(rows).to_csv(out / "stressed_coverage_selected.csv", index=False)

    # 6. reported mix x0, its placement sensitivity, and distance to the frontier (context; replay is Task 6)
    rows = []
    for lab, kw in (("x0 all Treasuries in 5y (base A-05/A-01)", {}),
                    ("x0 Treasuries 1/3 in 2y + 2/3 in 5y", dict(x0_split=(1 / 3, 2 / 3, 0.0))),
                    ("x0 Treasuries all in 10y (extreme)", dict(x0_split=(0.0, 0.0, 1.0)))):
        inp = assets.build_inputs(**kw)
        x0 = inp["reported_mix_usd_bn"]
        m0 = optimize.report_metrics(inp, x0)
        L0 = optimize.losses(inp, x0)
        cap0 = float(100 * L0.max() / T1)
        inc0 = float(inp["income_rate"] @ x0)
        row = dict(item=lab, income=inc0, worst_loss_usd_bn=float(L0.max()), worst_loss_pct_tier1=cap0,
                   worst_scenario=inp["scenarios"][int(np.argmax(L0))],
                   sc_min_m1=float(optimize.sc_by_scenario(inp, x0, 1.0).min()))
        for th in (None, 1.0):
            r = optimize.solve(inp, min(max(cap0, 0.0), 15.0), th)
            key = "nocov" if th is None else "cov1"
            row[f"frontier_income_{key}"] = r["income"]
            row[f"gap_to_frontier_{key}"] = r["income"] - inc0
            row[f"gap_pct_{key}"] = 100 * (r["income"] - inc0) / r["income"] if r["status"] != "infeasible" else np.nan
        row.update({f"w_{a}": v for a, v in zip(inp["assets"], x0)})
        rows.append(row)
    pd.DataFrame(rows).to_csv(out / "reported_mix.csv", index=False)

    # 6b. A-10 band: fixed-asset duration 3/5/7y -> coverage budget, implied cap, income with theta = 1
    rows = []
    for d in (3.0, 5.0, 7.0):
        inp = assets.build_inputs(fixed_duration=d, l2a_duration=d)
        H = optimize.coverage_budgets(inp, 1.0)
        dd = sweep(inp, CAPS, 1.0)
        feas = dd[dd["status"] != "infeasible"]
        first = dd[dd["binding"].str.contains("cov:")]
        rows.append(dict(fixed_duration=d, min_H_usd_bn=float(H.min()), implied_cap_pct_tier1=float(100 * H.min() / T1),
                         binding_scenario=inp["scenarios"][int(np.argmin(H))],
                         status_theta1="infeasible" if len(feas) == 0 else "feasible",
                         coverage_binds_from_cap=float(first["cap_pct_tier1"].iloc[0]) if len(first) else np.nan,
                         income_cap5_theta1=float(dd.loc[dd["cap_pct_tier1"] == 5.0, "income"].iloc[0]),
                         income_cap15_theta1=float(dd.loc[dd["cap_pct_tier1"] == 15.0, "income"].iloc[0])))
    pd.DataFrame(rows).to_csv(out / "a10_band.csv", index=False)

    # 7. theta variants and alpha
    fts = []
    for th in (0.95, 1.0, 1.05, 1.10):
        fts.append(sweep(base, CAPS, th))
    pd.concat(fts, ignore_index=True).to_csv(out / "frontier_theta.csv", index=False)

    # 8. sensitivities (A-01, A-02, A-03, A-05, A-06, A-07, A-08, A-10, A-12, A-14)
    allrows, srows = [], []
    for grp, lab, kw in variants():
        inp = assets.build_inputs(**kw)
        for th in (None, 1.0):
            d = sweep(inp, CAPS, th)
            d.insert(0, "group", grp); d.insert(1, "variant", lab)
            allrows.append(d)
            row = dict(group=grp, variant=lab, theta=th, pool=inp["pool_usd_bn"], g_reserves=inp["income_rate"][0],
                       kappa_star=_kappa_star(d), status_at_5=d.loc[d["cap_pct_tier1"] == 5.0, "status"].iloc[0])
            for c in SELECT_CAPS:
                row[f"income_{c:g}"] = float(d.loc[d["cap_pct_tier1"] == c, "income"].iloc[0])
            first = d[d["binding"].str.contains("cov:")]
            row["coverage_binds_from_cap"] = float(first["cap_pct_tier1"].iloc[0]) if len(first) else float("nan")
            srows.append(row)
    pd.concat(allrows, ignore_index=True).to_csv(out / "sensitivity_frontiers.csv", index=False)
    sens = pd.DataFrame(srows)
    sens.to_csv(out / "sensitivity_summary.csv", index=False)

    # 9. switching points: M_T at which g_T = g_R
    sw = []
    ms = np.arange(1.05, 30.01, 0.05)   # Treasury bucket needs M_T > 1y (A-01)
    for path in ("a", "b"):
        gR = assets.build_inputs(reserve_path=path)["income_rate"][0]
        yy = np.interp(ms, curve.index.to_numpy(float), curve.to_numpy(float))
        above = np.where(yy > gR)[0]
        sw.append(dict(reserve_path=path, g_reserves=gR, first_maturity_above_reserves=float(ms[above[0]]) if len(above) else float("nan"),
                       g_at_4y=float(np.interp(4.0, curve.index, curve.values))))
    pd.DataFrame(sw).to_csv(out / "switching_points.csv", index=False)

    # 10. joint grid M_T x reserve path x cap
    jr = []
    for m in range(2, 8):
        for path in ("a", "b"):
            inp = assets.build_inputs(buckets=(float(m),), reserve_path=path)
            for c in SELECT_CAPS:
                r = optimize.solve(inp, c, None)
                jr.append(dict(M_T=m, reserve_path=path, cap_pct=c, status=r["status"], income=r["income"],
                               w_T=r["weights"][2], binding=";".join(r["binding"])))
    pd.DataFrame(jr).to_csv(out / "joint_grid.csv", index=False)

    figures(out, base, fb, sens, pd.concat(allrows, ignore_index=True), chk)
    return base, fb, sens, chk


def figures(out, base, fb, sens, allr, chk):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    T1 = base["tier1_usd_bn"]
    f0 = fb[fb["theta"].isna()]
    f1 = fb[fb["theta"] == 1.0]
    x0 = base["reported_mix_usd_bn"]
    L0 = optimize.losses(base, x0).max()

    # fig 1: frontier with sensitivity band (theta none, pool-variants excluded from the band)
    fig, ax = plt.subplots(figsize=(7.5, 4.8))
    band = allr[(allr["theta"].isna()) & (allr["status"] != "infeasible") & (allr["group"] != "A-06")]
    g = band.groupby("cap_pct_tier1")["income"]
    ax.fill_between(g.min().index, g.min().values, g.max().values, color=C["sky"], alpha=0.35,
                    label="range across A-01..A-14 variants (pool 63.244)")
    ax.plot(f0["cap_pct_tier1"], f0["income"], color=C["blue"], lw=2, label="base, loss cap only")
    ax.plot(f1["cap_pct_tier1"], f1["income"], color=C["verm"], lw=2, ls="--", label="base, plus stressed coverage theta = 1.00")
    ax.scatter([100 * L0 / T1], [float(base["income_rate"] @ x0)], color=C["black"], zorder=5, marker="D",
               label="reported mix x0 (A-05 split)")
    ax.set_xlabel("Cap on worst-of-six pool loss (% of Tier 1 = USD 58.917bn)")
    ax.set_ylabel("12-month carry income of the pool (USD bn)")
    ax.set_title("Income-risk frontier of the movable pool, 31 Dec 2025")
    ax.legend(fontsize=8, loc="lower right"); ax.grid(alpha=0.3)
    fig.tight_layout(); fig.savefig(out / "fig_frontier.png", dpi=150); plt.close(fig)

    # fig 2: weights vs cap, with and without coverage
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.5), sharey=True)
    cols = [C["black"], C["sky"], C["green"], C["orange"], C["verm"], C["purple"], C["yellow"]]
    for ax, d, title in ((axs[0], f0, "loss cap only"), (axs[1], f1, "loss cap + stressed coverage theta = 1.00")):
        ax.stackplot(d["cap_pct_tier1"], *[d[f"w_{a}"] for a in base["assets"]], labels=base["assets"], colors=cols[:len(base["assets"])])
        ax.set_xlabel("Cap on worst-of-six pool loss (% of Tier 1)"); ax.set_title(title); ax.grid(alpha=0.3)
    axs[0].set_ylabel("Holding (USD bn)"); axs[1].legend(fontsize=8, loc="center left", bbox_to_anchor=(1.01, 0.5))
    fig.tight_layout(); fig.savefig(out / "fig_weights.png", dpi=150); plt.close(fig)

    # fig 3: income at 5% cap by variant
    fig, ax = plt.subplots(figsize=(8, 7))
    s5 = sens[(sens["theta"].isna()) & (sens["status_at_5"] != "infeasible")].reset_index(drop=True)
    ax.barh(range(len(s5)), s5["income_5"], color=[C["blue"] if g != "A-06" else C["orange"] for g in s5["group"]])
    ax.set_yticks(range(len(s5))); ax.set_yticklabels([f"{g}: {v}" for g, v in zip(s5["group"], s5["variant"])], fontsize=7)
    ax.axvline(float(s5.loc[0, "income_5"]), color=C["black"], lw=1, ls=":")
    ax.set_xlabel("Income at 5% cap (USD bn per year; orange = different pool size)")
    ax.set_title("One-at-a-time assumption sensitivity (loss cap only)")
    ax.invert_yaxis(); fig.tight_layout(); fig.savefig(out / "fig_sensitivity.png", dpi=150); plt.close(fig)

    # fig 4: shock check
    fig, ax = plt.subplots(figsize=(8, 4.5))
    for s, col in zip(curves.SCENARIOS, [C["blue"], C["sky"], C["green"], C["orange"], C["verm"], C["purple"]]):
        d = chk[chk["scenario"] == s]
        ax.plot(d["maturity"], 100 * d["gap_second_vs_cashflow"], marker="o", ms=3, color=col, label=s)
    ax.axhline(0, color=C["black"], lw=0.8)
    ax.set_xscale("log"); ax.set_xlabel("Maturity (years, log scale)")
    ax.set_ylabel("2nd-order minus cash-flow repricing\n(% of price)")
    ax.set_title("Maturity-point shock vs cash-flow zero-curve repricing"); ax.legend(fontsize=8); ax.grid(alpha=0.3)
    fig.tight_layout(); fig.savefig(out / "fig_shock_check.png", dpi=150); plt.close(fig)


if __name__ == "__main__":
    run_all()
    print("outputs written to", OUT)
