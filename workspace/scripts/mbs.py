"""MBS extension frontiers and sensitivities (model_spec 13; plan docs/plans/2026-12-07-mbs-pool-extension.md Task 4).

`build(out)` writes frontier_mbs.csv (9 variants x theta {none, 1.0} x caps 0-15), frontier_mbs_2023.csv (M0 and M_BUY on the
2022-12-30 curve, curve-only, no coverage row) and mbs_summary.csv (caps 3/5/10). Allocations only: the hashes of the two
frontier files are recorded (global_plan.md addendum, validate.FROZEN_MBS*) before any replay code exists.
`run_replay` / `run_replay_2023` (Task 6, `make mbsreplay`) replay the FROZEN M0 and M_BUY rows at caps 3/5/10 through
validate.replay after validate.check_freeze(FROZEN_MBS / FROZEN_MBS_2023); no allocation is changed after a shock is seen.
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
import mbs_data  # noqa: E402
import optimize  # noqa: E402
import validate  # noqa: E402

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


REPLAY_VARIANTS = ("M0", "M_BUY")
BENCH = ("reported_mix", "all_reserves", "all_bills", "equal_weight")


def _replay_panel(frozen: dict, windows: dict, snapshot: str, thetas, extra_variants_only=False) -> pd.DataFrame:
    """Replay every optimal M0 / M_BUY row at SUMMARY_CAPS from the hash-checked frontier file, plus the four benchmarks
    (built on the M0 pool incl. MBS sleeves; variant = 'benchmark'). validate.check_freeze runs before any file is read."""
    validate.check_freeze(frozen)
    path = list(frozen)[0]
    fr = pd.read_csv(path)
    fr = fr[fr["variant"].isin(REPLAY_VARIANTS) & fr["cap_pct_tier1"].isin(SUMMARY_CAPS) & (fr["status"] == "optimal")]
    rows = []
    for v in REPLAY_VARIANTS:
        inp = _inputs(v, snapshot)
        wc = [f"w_{a}" for a in inp["assets"]]
        for _, a in fr[fr["variant"] == v].iterrows():
            a = a.copy()
            a["set"] = f"mbs_{v}"
            a["label"] = f"{v} cap={a['cap_pct_tier1']:g} theta={'' if pd.isna(a['theta']) else a['theta']}"
            w = a[wc].to_numpy(float)
            for wname, (s, e) in windows.items():
                rows.append(_row(a, v, wname, wc, validate.replay(w, s, e, inp)))
    inp = _inputs("M0", snapshot)
    wc = [f"w_{a}" for a in inp["assets"]]
    bm = validate.benchmarks(inp)
    bm.insert(0, "set", "benchmark")
    bm = bm.rename(columns={"benchmark": "label"})
    for _, a in bm.iterrows():
        for wname, (s, e) in windows.items():
            rows.append(_row(a, "benchmark", wname, wc, validate.replay(a[wc].to_numpy(float), s, e, inp)))
    return pd.DataFrame(rows)


def _row(a, variant, wname, wc, r) -> dict:
    row = validate._result_row(a, wname, wc, r)
    return dict(variant=variant, **row, income_mbs_usd_bn=r["income_mbs"], mtm_mbs_usd_bn=r["mtm_mbs"],
                predicted_dpv_mbs_usd_bn=r["predicted_delta_pv_mbs"],
                mbs_prediction_error_usd_bn=r["mtm_mbs"] - r["predicted_delta_pv_mbs"],
                predicted_dy_tenor_mbs=r["predicted_dy_tenor_mbs"])


def run_replay(out: Path = OUT) -> pd.DataFrame:
    """2026 windows (validate.WINDOWS) on the 31 Dec 2025 snapshot; frozen frontier_mbs.csv."""
    res = _replay_panel(validate.FROZEN_MBS, validate.WINDOWS, "2025-12-31", THETAS)
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    res.to_csv(out / "replay_mbs.csv", index=False)
    return res


def run_replay_2023(out: Path = OUT) -> pd.DataFrame:
    """CURVE-ONLY 2023 windows (validate.WINDOWS_2023) on the 2022-12-30 snapshot; frozen frontier_mbs_2023.csv."""
    res = _replay_panel(validate.FROZEN_MBS_2023, validate.WINDOWS_2023, "2022-12-30", (None,))
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    res.to_csv(out / "replay_mbs_2023.csv", index=False)
    return res


def replay_summary(res: pd.DataFrame, panel: str) -> pd.DataFrame:
    """Per window, variant, theta and cap: net return (income + MTM), difference to x0 (reported mix), rank vs x0 (1 = highest
    among the M0 / M_BUY rows at that theta and cap plus x0), rank vs x0 and the other benchmarks, the four benchmark nets,
    and the MBS prediction error = mtm_mbs - predicted MBS dPV (D3 on the realized 5.8y Treasury change). Ranks only."""
    rows = []
    for wname in res["window"].unique():
        o = res[res["window"] == wname]
        bm = o[o["variant"] == "benchmark"].set_index("label")["total_return_usd_bn"]
        x0 = float(bm["reported_mix"])
        bnet = bm.to_numpy(float)
        for _, r in o[o["variant"] != "benchmark"].iterrows():
            same = o[(o["variant"] != "benchmark") & (o["cap_pct_tier1"] == r["cap_pct_tier1"])
                     & (o["theta"].fillna(-1) == (-1 if pd.isna(r["theta"]) else r["theta"]))]
            net = r["total_return_usd_bn"]
            rows.append(dict(panel=panel, window=wname, variant=r["variant"], theta=r["theta"], cap_pct_tier1=r["cap_pct_tier1"],
                             income_usd_bn=r["accrued_income_usd_bn"], mtm_usd_bn=r["mtm_change_usd_bn"], net_usd_bn=net,
                             x0_net_usd_bn=x0, net_minus_x0_usd_bn=net - x0,
                             rank_vs_x0=1 + int((same["total_return_usd_bn"] > net).sum()) + int(x0 > net), n_ranked=len(same) + 1,
                             rank_vs_benchmarks=1 + int((same["total_return_usd_bn"] > net).sum()) + int((bnet > net).sum()),
                             n_ranked_benchmarks=len(same) + len(bnet),
                             **{f"{b}_net_usd_bn": float(bm[b]) for b in BENCH},
                             income_mbs_usd_bn=r["income_mbs_usd_bn"], mtm_mbs_usd_bn=r["mtm_mbs_usd_bn"],
                             predicted_dpv_mbs_usd_bn=r["predicted_dpv_mbs_usd_bn"],
                             mbs_prediction_error_usd_bn=r["mbs_prediction_error_usd_bn"]))
    return pd.DataFrame(rows)


def tr_basis(r26: pd.DataFrame, r23: pd.DataFrame) -> pd.DataFrame:
    """Reporting-only sensitivity: net return with the MBS sleeve on an MBB total-return basis, i.e. MBS income + MTM
    replaced by holding x (MBB Close(end)/Close(start) - 1 + MBB dividends with ex-date in (start, end] / Close(start)).
    Non-MBS legs and holdings are untouched; allocations stay frozen. Ranks follow replay_summary (M0/M_BUY rows at the same
    theta and cap plus x0). Custom (MBB as the proxy for the MBS holding)."""
    rows = []
    for panel, res, windows in (("2026", r26, validate.WINDOWS), ("2023_curve_only", r23, validate.WINDOWS_2023)):
        wc = [c for c in res.columns if c.startswith("w_mbs_")]
        res = res.copy()
        s_e = {w: windows[w] for w in windows}
        tr = {w: mbs_data.mbb_close(e) / mbs_data.mbb_close(s) - 1 + mbs_data.dividends_between(s, e) / mbs_data.mbb_close(s)
              for w, (s, e) in s_e.items()}
        res["net_tr"] = (res["total_return_usd_bn"] - res["income_mbs_usd_bn"] - res["mtm_mbs_usd_bn"]
                         + res[wc].sum(axis=1) * res["window"].map(tr))
        res["mbs_tr_leg"] = res[wc].sum(axis=1) * res["window"].map(tr)
        for wname in windows:
            o = res[res["window"] == wname]
            x0 = float(o[(o["variant"] == "benchmark") & (o["label"] == "reported_mix")]["net_tr"].iloc[0])
            for _, r in o[o["variant"] != "benchmark"].iterrows():
                same = o[(o["variant"] != "benchmark") & (o["cap_pct_tier1"] == r["cap_pct_tier1"])
                         & (o["theta"].fillna(-1) == (-1 if pd.isna(r["theta"]) else r["theta"]))]
                net = r["net_tr"]
                rows.append(dict(panel=panel, window=wname, variant=r["variant"], theta=r["theta"], cap_pct_tier1=r["cap_pct_tier1"],
                                 mbb_tr_window=tr[wname], mbs_tr_leg_usd_bn=r["mbs_tr_leg"],
                                 mbs_income_plus_mtm_usd_bn=r["income_mbs_usd_bn"] + r["mtm_mbs_usd_bn"],
                                 net_tr_usd_bn=net, x0_net_tr_usd_bn=x0, net_minus_x0_tr_usd_bn=net - x0,
                                 rank_vs_x0_tr=1 + int((same["net_tr"] > net).sum()) + int(x0 > net), n_ranked=len(same) + 1))
    return pd.DataFrame(rows)


def dividend_check() -> pd.DataFrame:
    """Sanity check of the g_mbs accrual (does not change the design): MBB distributions with ex-date in (start, end]
    per USD of MBB at the start close, next to the model accrual g_mbs x tau per USD, and in USD bn on the reported
    AFS MBS holding (sum of the three x0 MBS sleeves). Dividends are distributions, not part of the unadjusted-Close MTM."""
    rows = []
    for panel, snap, windows in (("2026", "2025-12-31", validate.WINDOWS), ("2023_curve_only", "2022-12-30", validate.WINDOWS_2023)):
        inp = _inputs("M0", snap)
        km = [i for i, k in enumerate(inp["asset_kinds"]) if k == "mbs"]
        g = float(inp["income_rate"][km[0]])
        x_mbs = float(np.asarray(inp["reported_mix_usd_bn"], float)[km].sum())
        for wname, (s, e) in windows.items():
            tau = (pd.Timestamp(e) - pd.Timestamp(s)).days / 365.0
            c0, c1 = mbs_data.mbb_close(s), mbs_data.mbb_close(e)
            dv = mbs_data.dividends_between(s, e)
            n = int(((mbs_data.mbb_dividends().index > pd.Timestamp(s)) & (mbs_data.mbb_dividends().index <= pd.Timestamp(e))).sum())
            dy_, acc = dv / c0, g * tau
            rows.append(dict(panel=panel, window=wname, start=s, end=e, tau=tau, close_start=c0, close_end=c1, n_dividends=n,
                             mbb_dividends_per_share=dv, dividend_yield_window=dy_, g_mbs=g, accrual_per_usd=acc,
                             dividend_minus_accrual=dy_ - acc, dividend_over_accrual=dy_ / acc,
                             x0_mbs_usd_bn=x_mbs, dividends_usd_bn_on_x0_mbs=x_mbs * dy_, accrual_usd_bn_on_x0_mbs=x_mbs * acc,
                             mbb_price_return=c1 / c0 - 1))
    return pd.DataFrame(rows)


def main(out: Path = OUT, replay: bool = False) -> list:
    out = Path(out)
    if not replay:
        paths = build(out)
        print("MBS frontiers written:", ", ".join(p.name for p in paths))
        return paths
    else:   # replay mode never rebuilds the frontiers: the frozen files are read after the hash check
        paths = []
        r26, r23 = run_replay(out), run_replay_2023(out)
        s = pd.concat([replay_summary(r26, "2026"), replay_summary(r23, "2023_curve_only")], ignore_index=True)
        s.to_csv(out / "mbs_replay_summary.csv", index=False)
        tr_basis(r26, r23).to_csv(out / "mbs_replay_tr_basis.csv", index=False)
        dividend_check().to_csv(out / "mbs_dividend_check.csv", index=False)
        paths = [out / n for n in ("replay_mbs.csv", "replay_mbs_2023.csv", "mbs_replay_summary.csv", "mbs_replay_tr_basis.csv", "mbs_dividend_check.csv")]
        print("MBS replay written:", ", ".join(p.name for p in paths))
        return paths


if __name__ == "__main__":
    main(replay="--replay" in sys.argv)
