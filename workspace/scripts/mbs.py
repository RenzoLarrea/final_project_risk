"""MBS extension frontiers and sensitivities (model_spec 13; plan docs/plans/2026-12-07-mbs-pool-extension.md Task 4).

`build(out)` writes frontier_mbs.csv (9 variants x theta {none, 1.0} x caps 0-15), frontier_mbs_2023.csv (M0 and M_BUY on the
2022-12-30 curve, curve-only, no coverage row) and mbs_summary.csv (caps 3/5/10). Allocations only: the hashes of the two
frontier files are recorded (global_plan.md addendum, validate.FROZEN_MBS*) before any replay code exists.
Formula sources: LP custom (formula_provenance 'One-period LP'); LCR and Level 2 cap rows 12 CFR 249.21(d)(1) (custom hard row);
dPV Hull (2023) eq (14.8); MBS inputs A-16..A-19 (model_spec 13). Says nothing about what USB holds or would do.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import assets  # noqa: E402
import frontier  # noqa: E402
import optimize  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "outputs"
THETAS = (None, 1.0)
SUMMARY_CAPS = (3.0, 5.0, 10.0)
SLEEVES = ("mbs_l1", "mbs_l2a", "mbs_nonhqla")

# name -> build_inputs kwargs. Sensitivities of A-16 (L2A split), A-17 (C, D), A-18 (wedge), A-19/D6 (buy).
MBS_VARIANTS = {
    "M0": {},
    "M_L2A0": dict(mbs_l2a=0.0),
    "M_L2AMAX": dict(mbs_l2a="max"),
    "M_C0": dict(mbs_conv_scale=0.0),
    "M_Dp1": dict(mbs_dur_shift=1.0),
    "M_Dm1": dict(mbs_dur_shift=-1.0),
    "M_W40": dict(mbs_wedge=0.0040),
    "M_W90": dict(mbs_wedge=0.0090),
    "M_BUY": dict(allow_mbs_buy=True),
}


def _inputs(variant: str, snapshot_date: str = "2025-12-31") -> dict:
    return assets.build_inputs(snapshot_date=snapshot_date, include_mbs=True, **MBS_VARIANTS[variant])


def _lcr_and_l2(inputs: dict, x: np.ndarray):
    """LCR = HQLA_w(x)/(alpha TNCO) and Level 2 cap slack (USD bn, >= 0 when the cap holds)."""
    f = np.asarray(inputs["hqla_factor"], float)
    hq = inputs["hqla_weighted_usd_bn"] + f @ (x - inputs["reported_mix_usd_bn"])
    m1, m2 = optimize._levels_mask(inputs, "L1"), optimize._levels_mask(inputs, "L2A")
    l1 = inputs["fixed_level1_usd_bn"] + x[m1].sum()
    l2 = inputs["fixed_level2a_unw_usd_bn"] + x[m2].sum()
    return hq / (inputs["outflow_adjustment"] * inputs["tnco_usd_bn"]), optimize.L2_CAP_RATIO * l1 - 0.85 * l2


def _sweep(variant: str, theta, snapshot_date: str = "2025-12-31") -> pd.DataFrame:
    inp = _inputs(variant, snapshot_date)
    d = frontier.sweep(inp, frontier.CAPS, theta)
    w = d[[f"w_{a}" for a in inp["assets"]]].to_numpy(float)
    ok = (d["status"] != "infeasible").to_numpy()
    lcr, slack = np.full(len(d), np.nan), np.full(len(d), np.nan)
    for k in np.where(ok)[0]:
        lcr[k], slack[k] = _lcr_and_l2(inp, w[k])
    d["lcr"], d["l2_cap_slack_usd_bn"] = lcr, slack
    d.insert(0, "variant", variant)
    return d


def build(out: Path = OUT) -> list:
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    main = pd.concat([_sweep(v, th) for v in MBS_VARIANTS for th in THETAS], ignore_index=True)
    p1 = out / "frontier_mbs.csv"; main.to_csv(p1, index=False)
    d23 = pd.concat([_sweep(v, None, "2022-12-30") for v in ("M0", "M_BUY")], ignore_index=True)
    p2 = out / "frontier_mbs_2023.csv"; d23.to_csv(p2, index=False)
    p3 = out / "mbs_summary.csv"; summary(main).to_csv(p3, index=False)
    return [p1, p2, p3]


def summary(df: pd.DataFrame) -> pd.DataFrame:
    """Per variant, theta and cap in 3/5/10: income, gain over x0, MBS sold by sleeve, realized loss, LCR, binding rows,
    and the worst-scenario Basel loss of x0 on the MBS pool as % of Tier 1. Infeasible rows are kept with status."""
    rows = []
    for v in MBS_VARIANTS:
        inp = _inputs(v)
        x0 = np.asarray(inp["reported_mix_usd_bn"], float)
        kmbs = [i for i, k in enumerate(inp["asset_kinds"]) if k == "mbs"]
        loss_mbs = -np.asarray(inp["dpv_per_usd"])[:, kmbs] @ x0[kmbs]
        loss_x0 = optimize.losses(inp, x0)
        inc0 = float(np.asarray(inp["income_rate"]) @ x0)
        for th in THETAS:
            d = df[(df["variant"] == v) & (df["theta"].isna() if th is None else df["theta"] == th)]
            for cap in SUMMARY_CAPS:
                r = d[d["cap_pct_tier1"] == cap].iloc[0]
                row = dict(variant=v, theta=th, cap_pct_tier1=cap, status=r["status"], binding=r["binding"],
                           reason=r["reason"], income=r["income"], income_x0=inc0, income_gain=r["income"] - inc0)
                if r["status"] != "infeasible":
                    x = np.array([r[f"w_{a}"] for a in inp["assets"]], float)
                    rm = optimize.report_metrics(inp, x)
                    row.update({f"mbs_sold_{n}": max(x0[inp["assets"].index(n)] - x[inp["assets"].index(n)], 0.0) for n in SLEEVES})
                    row.update(mbs_sold_total=sum(row[f"mbs_sold_{n}"] for n in SLEEVES),
                               mbs_new_bought=float(x[inp["assets"].index("mbs_new")]) if "mbs_new" in inp["assets"] else 0.0,
                               realized_loss_ub_usd_bn=rm["realized_loss_ub_usd_bn"],
                               realized_loss_mbs_ub_usd_bn=rm["realized_loss_mbs_ub_usd_bn"],
                               book_income_usd_bn=rm["book_income_usd_bn"], lcr=r["lcr"],
                               l2_cap_slack_usd_bn=r["l2_cap_slack_usd_bn"], worst_scenario=r["worst_scenario"])
                row.update(x0_mbs_worst_loss_usd_bn=float(loss_mbs.max()),
                           x0_mbs_worst_loss_pct_tier1=float(100 * loss_mbs.max() / inp["tier1_usd_bn"]),
                           x0_mbs_worst_scenario=inp["scenarios"][int(np.argmax(loss_mbs))],
                           x0_pool_worst_loss_pct_tier1=float(100 * loss_x0.max() / inp["tier1_usd_bn"]),
                           x0_pool_worst_scenario=inp["scenarios"][int(np.argmax(loss_x0))])
                rows.append(row)
    return pd.DataFrame(rows)


def main(out: Path = OUT) -> list:
    paths = build(out)
    print("MBS frontiers written:", ", ".join(p.name for p in paths))
    return paths


if __name__ == "__main__":
    main()
