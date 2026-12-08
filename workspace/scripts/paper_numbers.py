"""Registry of named numbers for the paper, read from workspace/outputs (or constants the scripts already load).

Usage: paper_numbers.py [OUTPUT_DIR]   -> writes OUTPUT_DIR/paper_numbers.csv
Columns: key, value, formatted, source_file, selector, column.
- csv entries: value = (cell of source_file where selector matches exactly one row, column) * scale.
  selector = "col=val;col2=val2;lab^=prefix" ('=' exact, blank = empty cell, '^=' starts with).
- const entries: a constant or call already used by the scripts (assets.py, validate.py, curves.load_curve).
- derived entries (source_file 'derived'): computed here from other keys or CSV columns; the selector column holds
  the formula, so no derived number is ever typed.
Formats (custom, formatting only): d<n> = n decimals (usd<n> is the same), pct<n> = value x 100 with n decimals
(no % sign), a leading '-' negates first. Rounding is Python's f-string rule, as in s4_tables.py.
Nothing here recomputes model results; derived values are differences, slopes and ratios of listed cells.
"""
import csv
import math
import re
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import assets  # noqa: E402
import curves  # noqa: E402

OUT = ROOT / "workspace" / "outputs"
COLUMNS = ["key", "value", "formatted", "source_file", "selector", "column"]
_FMT = re.compile(r"^(-?)(d|usd|pct)(\d)$")


@dataclass
class Entry:
    key: str
    value: float
    fmt: str
    source_file: str
    selector: str
    column: str
    scale: float = 1.0

    @property
    def formatted(self) -> str:
        return fmt_value(self.value, self.fmt)


def fmt_value(value, fmt: str) -> str:
    m = _FMT.match(fmt)
    if not m:
        raise ValueError(f"unknown format {fmt!r} (use d<n>, usd<n>, pct<n>, optional leading '-')")
    neg, kind, n = m.group(1), m.group(2), int(m.group(3))
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return "n/a"
    v = float(value) * (100.0 if kind == "pct" else 1.0) * (-1.0 if neg else 1.0)
    s = f"{v:.{n}f}"
    return s[1:] if s.startswith("-") and float(s) == 0 else s   # no "-0.000"


_TERM = re.compile(r"^([A-Za-z0-9_.]+)(\^=|=)(.*)$")


def _mask(series: pd.Series, target: str) -> pd.Series:
    if target == "":
        return series.isna() | (series.astype(str) == "")
    m = series.astype(str) == target
    try:
        t = float(target)
        num = pd.to_numeric(series, errors="coerce")
        m = m | pd.Series(np.isclose(num.to_numpy(float), t, rtol=0, atol=1e-9), index=series.index)
    except ValueError:
        pass
    return m


def select_cell(df: pd.DataFrame, selector: str, column: str):
    """The single cell of `column` in the one row of df matching every selector term; error if not exactly one."""
    mask = pd.Series(True, index=df.index)
    for term in selector.split(";"):
        m = _TERM.match(term)
        if not m:
            raise ValueError(f"bad selector term {term!r}")
        col, op, val = m.groups()
        if col not in df.columns:
            raise ValueError(f"selector column {col!r} not in file (columns: {list(df.columns)[:8]}...)")
        mask &= df[col].astype(str).str.startswith(val) if op == "^=" else _mask(df[col], val)
    if mask.sum() != 1:
        raise ValueError(f"selector {selector!r} matched {int(mask.sum())} rows (need exactly 1)")
    return df.loc[mask, column].iloc[0]


class _Builder:
    def __init__(self, out_dir):
        self.out = Path(out_dir)
        self.entries: dict = {}
        self._cache: dict = {}

    def df(self, name):
        if name not in self._cache:
            self._cache[name] = pd.read_csv(self.out / name)
        return self._cache[name]

    def _add(self, e: Entry):
        if e.key in self.entries:
            raise ValueError(f"duplicate key {e.key}")
        self.entries[e.key] = e
        return e

    def csv(self, key, file, selector, column, fmt, scale=1.0):
        cell = select_cell(self.df(file), selector, column)
        v = float(cell) * scale if not (isinstance(cell, float) and math.isnan(cell)) else float("nan")
        return self._add(Entry(key, v, fmt, file, selector, column, scale))

    def const(self, key, value, fmt, source_file, selector, column="value"):
        return self._add(Entry(key, float(value), fmt, source_file, selector, column))

    def derived(self, key, expr, fmt, value=None):
        """expr is a Python expression over v['key'] (earlier entries); evaluated here, shown as the selector."""
        if value is None:
            vv = {k: e.value for k, e in self.entries.items()}
            value = eval(expr, {"__builtins__": {}}, {"v": vv, "abs": abs, "max": max, "min": min})
        return self._add(Entry(key, float(value), fmt, "derived", expr, ""))


def build_registry(out_dir=OUT):
    b = _Builder(out_dir)
    _frontier(b)
    _assets_and_lcr(b)
    _reported_mix_sens(b)
    _switches(b)
    _replays(b)
    _usb_and_filings(b)
    _review(b)
    _draft3(b)
    _bills(b)
    _mbs(b)
    _mbs_hedge(b)
    _nii_gap(b)
    _gate26(b)
    return list(b.entries.values())


# ---------------------------------------------------------------- frontier
def _frontier(b):
    cols = [("income", "income", "d3"), ("w_reserves", "w_reserves", "d3"), ("w_tbills", "w_tbills", "d3"),
            ("w_treasuries_2y", "w_treasuries_2y", "d3"), ("w_treasuries_5y", "w_treasuries_5y", "d3"),
            ("w_treasuries_10y", "w_treasuries_10y", "d3"), ("shadow_cap", "shadow_cap", "d4"),
            ("worst_loss_usd_bn", "worst_loss_usd_bn", "d3"), ("sold_treasuries", "sold_treasuries_usd_bn", "d3"),
            ("realized_loss_ub", "realized_loss_ub_usd_bn", "d3")]
    for cap in (0, 1, 3, 5, 10, 15):
        for alias, col, f in cols:
            b.csv(f"frontier.base.{alias}.cap{cap}", "frontier_base.csv", f"cap_pct_tier1={cap};theta=", col, f)
    for cap in (3, 5, 15):
        for alias, col, f in cols[:6]:
            b.csv(f"frontier.cov1.{alias}.cap{cap}", "frontier_theta.csv", f"theta=1;cap_pct_tier1={cap}", col, f)
    b.derived("frontier.base.income_per_cap_point",
              "(v['frontier.base.income.cap15'] - v['frontier.base.income.cap0']) / 15", "d3")
    b.derived("frontier.base.reserves_moved_per_cap_point",
              "(v['frontier.base.w_reserves.cap0'] - v['frontier.base.w_reserves.cap15']) / 15", "d1")
    b.derived("frontier.base.w10y_added_per_cap_point",
              "(v['frontier.base.w_treasuries_10y.cap15'] - v['frontier.base.w_treasuries_10y.cap0']) / 15", "d1")
    b.csv("sens.base_cov1.coverage_binds_from_cap", "sensitivity_summary.csv", "group=base;variant=base;theta=1",
          "coverage_binds_from_cap", "d0")


# ---------------------------------------------------------------- asset risk, LCR, coverage, shocks
def _assets_and_lcr(b):
    for a in ("reserves", "tbills", "treasuries_2y", "treasuries_5y", "treasuries_10y"):
        s = f"asset={a}"
        b.csv(f"asset.{a}.income_rate", "asset_risk.csv", s, "income_rate", "pct2")
        b.csv(f"asset.{a}.duration", "asset_risk.csv", s, "duration", "d2")
        b.csv(f"asset.{a}.convexity", "asset_risk.csv", s, "convexity", "d2")
        b.csv(f"asset.{a}.loss_parallel_up", "asset_risk.csv", s, "dpv_parallel_up", "-pct2")
        b.csv(f"asset.{a}.all_in_loss_usd_bn", "asset_risk.csv", s, "all_in_worst_loss_usd_bn", "d3")
        b.csv(f"asset.{a}.all_in_cap_pct_tier1", "asset_risk.csv", s, "all_in_cap_pct_tier1", "d1")
        b.csv(f"asset.{a}.income_per_unit_loss", "asset_risk.csv", s, "income_per_unit_worst_loss", "d3")
    for k, item, f, key in [("published_model", "published LCR 4Q25", "pct2", "lcr.model_4q25_pct"),
                            ("cov_m15", "HQLA_w / (alpha*TNCO(1.5)), any mix, no shock", "pct1", "lcr.cov_m1_5_pct"),
                            ("headroom", "HQLA_w minus alpha*TNCO (USD bn headroom)", "d1", "lcr.headroom_usd_bn"),
                            ("share", "movable share P/HQLA_w", "pct0", "lcr.movable_share_pct"),
                            ("share_ub", "upper-bound movable share (pool 'upper')/HQLA_w", "pct0",
                             "lcr.movable_share_upper_pct")]:
        b.csv(key, "lcr_check.csv", f"item^={item[:20]}", "value", f)
    q = b.df("usb_lcr_quarterly.csv")
    for qe in q.quarter_end:
        d = pd.Timestamp(qe)
        b.csv(f"lcr.published_{(d.month - 1) // 3 + 1}q{d.year % 100}", "usb_lcr_quarterly.csv",
              f"quarter_end={qe}", "avg_lcr_pct", "d1")
    b.derived("lcr.min_avg", "", "d1", value=q.avg_lcr_pct.min())
    b.entries["lcr.min_avg"].selector = "min of usb_lcr_quarterly.csv avg_lcr_pct (all quarters)"
    b.derived("lcr.max_avg", "", "d1", value=q.avg_lcr_pct.max())
    b.entries["lcr.max_avg"].selector = "max of usb_lcr_quarterly.csv avg_lcr_pct (all quarters)"
    for alias, col in [("hqla_w", "row_29_weighted"), ("level1", "row_2_weighted"), ("level2a_w", "row_3_weighted"),
                       ("outflows_w", "row_19_weighted"), ("mismatch_addon", "row_31_weighted"),
                       ("tnco", "row_32_weighted"), ("adj_tnco", "row_34_weighted")]:
        b.csv(f"lcr.4q25.{alias}", "usb_lcr_quarterly.csv", "quarter_end=2025-12-31", col, "d3", scale=0.001)
    b.csv("lcr.4q25.alpha_pct", "usb_lcr_quarterly.csv", "quarter_end=2025-12-31", "outflow_adjustment_pct", "d0")
    for th in (0.95, 1.0):
        t = "095" if th == 0.95 else "1"
        s = f"theta={th};scenario=parallel_up"
        b.csv(f"coverage.theta{t}.parallel_up.H_usd_bn", "coverage_budgets.csv", s, "H_usd_bn", "d3")
        b.csv(f"coverage.theta{t}.parallel_up.implied_cap_pct", "coverage_budgets.csv", s, "implied_cap_pct_tier1", "d2")
    for d in (3, 5):
        s = f"fixed_duration={d}"
        for col, f in [("min_H_usd_bn", "d3"), ("implied_cap_pct_tier1", "d2"), ("coverage_binds_from_cap", "d1"),
                       ("income_cap5_theta1", "d3")]:
            b.csv(f"a10.dur{d}.{col}", "a10_band.csv", s, col, f)
    b.csv("shock.maxgap_10y_pct", "shock_check_summary.csv", "maturity=10", "max_abs_gap_second_vs_cashflow", "pct1")
    b.csv("shock.gap_10y_parallel_up_pct", "shock_check.csv", "maturity=10;scenario=parallel_up",
          "gap_second_vs_cashflow", "pct2")


# ---------------------------------------------------------------- reported mix, sensitivity
def _reported_mix_sens(b):
    rows = {"base": "x0 all Treasuries in 5y", "third2y": "x0 Treasuries 1/3 in 2y", "all10y": "x0 Treasuries all in 10y"}
    cols = [("income", "income", "d3"), ("worst_loss_usd_bn", "worst_loss_usd_bn", "d3"),
            ("worst_loss_pct", "worst_loss_pct_tier1", "d2"), ("sc_min_m1_pct", "sc_min_m1", "pct2"),
            ("frontier_income", "frontier_income_nocov", "d3"), ("gap", "gap_to_frontier_nocov", "d3"),
            ("gap_pct", "gap_pct_nocov", "d2"), ("frontier_income_cov1", "frontier_income_cov1", "d3"),
            ("gap_cov1", "gap_to_frontier_cov1", "d3"), ("gap_pct_cov1", "gap_pct_cov1", "d2"),
            ("w_reserves", "w_reserves", "d3"), ("w_tbills", "w_tbills", "d3"),
            ("w_treasuries_5y", "w_treasuries_5y", "d3")]
    for k, prefix in rows.items():
        for alias, col, f in cols:
            b.csv(f"reported_mix.{alias}.{k}", "reported_mix.csv", f"item^={prefix}", col, f)
    b.csv("sens.base.income_0", "sensitivity_summary.csv", "group=base;variant=base;theta=", "income_0", "d3")
    b.csv("sens.iorb_flat.income_0", "sensitivity_summary.csv",
          "group=A-03;variant=reserve path b: flat IORB;theta=", "income_0", "d3")
    for m in (2, 3, 4, 5, 6, 7):
        b.csv(f"sens.bucket{m}y.kappa_star", "sensitivity_summary.csv",
              f"group=A-01;variant=single bucket M_T={m}y;theta=", "kappa_star", "d1")
    for p in ("a", "b"):
        b.csv(f"switching.path_{p}.first_maturity", "switching_points.csv", f"reserve_path={p}",
              "first_maturity_above_reserves", "d2")


# ---------------------------------------------------------------- switch variants
def _switches(b):
    vs = ["V0", "V1", "V2", "V3", "V4", "V5"]
    for v in vs:
        s = f"variant={v};theta=none"
        b.csv(f"switch.{v}.lowest_cap", "switch_summary.csv", s, "lowest_feasible_cap", "d1")
        b.csv(f"switch.{v}.lowest_cap_theta095", "switch_summary.csv", f"variant={v};theta=0.95",
              "lowest_feasible_cap", "d1")
        for cap in (3, 5, 10):
            for alias, col, f in [("income", f"income_{cap}", "d4"), ("tr_static", f"tr_static_{cap}", "d4"),
                                  ("payback", f"payback_{cap}", "d1")]:
                b.csv(f"switch.{v}.{alias}.cap{cap}", "switch_summary.csv", s, col, f)
            fs = f"variant={v};theta=;cap_pct_tier1={cap}"
            for alias, col, f in [("w_reserves", "w_reserves", "d3"), ("w_treasuries_5y", "w_treasuries_5y", "d3"),
                                  ("w_treasuries_10y", "w_treasuries_10y", "d3"), ("m_star", "m_star", "d3"),
                                  ("sc_min_m1_pct", "sc_min_m1", "pct2")]:
                b.csv(f"switch.{v}.{alias}.cap{cap}", "frontier_switches.csv", fs, col, f)
    b.csv("switch.V0.m_star_0.cap0", "frontier_switches.csv", "variant=V0;theta=;cap_pct_tier1=0", "m_star_0", "d3")
    for cap in (5, 10):
        b.derived(f"switch.V0_minus_V1.income.cap{cap}",
                  f"v['switch.V0.income.cap{cap}'] - v['switch.V1.income.cap{cap}']", "d3")
    fs = b.df("frontier_switches.csv")
    nocov = fs[fs.theta.isna() & (fs.status == "optimal")]
    a = nocov[nocov.variant == "V0"].set_index("cap_pct_tier1").income
    c = nocov[nocov.variant == "V3"].set_index("cap_pct_tier1").income
    j = a.index.intersection(c.index)
    b.derived("switch.V3_minus_V0.max_abs_income", "", "d4", value=(c[j] - a[j]).abs().max())
    b.entries["switch.V3_minus_V0.max_abs_income"].selector = (
        "max |income V3 - income V0| over caps where both optimal, frontier_switches.csv theta blank")
    cov = fs[fs.theta.isna() & fs.variant.isin(["V1", "V4", "V5"])]
    b.derived("switch.reinvest.max_sc_min_m1_pct", "", "pct2", value=cov.sc_min_m1.max())
    b.entries["switch.reinvest.max_sc_min_m1_pct"].selector = (
        "max sc_min_m1 over frontier_switches.csv rows variant in (V1,V4,V5), theta blank (no coverage row), all caps; the best any reinvest-only allocation reaches")
    for fname, pre in (("switch_oil_summary.csv", "switchoil"), ("switch_2023_summary.csv", "switch2023")):
        d = b.df(fname)
        for _, r in d[d.theta.astype(str) == "none"].iterrows():
            s = f"variant={r.variant};theta=none;cap_pct_tier1={r.cap_pct_tier1:g}"
            for col, f in [("income", "d3"), ("mtm", "d3"), ("net", "d3"), ("x0_net", "d3"), ("net_minus_x0", "d3"),
                           ("rank_vs_x0", "d0"), ("n_ranked", "d0"), ("rank_vs_benchmarks", "d0"),
                           ("n_ranked_benchmarks", "d0")]:
                b.csv(f"{pre}.{r.variant}.{col}.cap{r.cap_pct_tier1:g}", fname, s, col, f)


# ---------------------------------------------------------------- replays
def _replays(b):
    sets = [("oil", "replay_results.csv", "frozen_loss_cap", "oil_feb27_jun30"),
            ("mar23_curve", "replay_2023_results.csv", "frozen_loss_cap_curve_only", "stress_feb28_mar31"),
            ("mar23_actual", "replay_2023_actual_base_results.csv", "frozen_loss_cap_actual_base", "stress_feb28_mar31"),
            ("mar23_union", "replay_2023_actual_with_union_results.csv", "frozen_loss_cap_actual_with_union",
             "stress_feb28_mar31")]
    mets = [("net", "total_return_usd_bn"), ("income", "accrued_income_usd_bn"), ("mtm", "mtm_change_usd_bn"),
            ("rate_realized", "mtm_rate_effect_usd_bn"), ("rate_pred", "predicted_delta_pv_usd_bn")]
    bench = ["all_reserves", "all_bills", "reported_mix", "equal_weight"]
    for pre, fname, setname, win in sets:
        for cap in (3, 5, 10, 15):
            for m, col in mets:
                b.csv(f"replay.{pre}.{m}.cap{cap}", fname, f"set={setname};cap_pct_tier1={cap};window={win}", col, "d3")
        for bm in bench:
            for m, col in mets:
                b.csv(f"replay.{pre}.{m}.{bm}", fname, f"set=benchmark;label^={bm};window={win}", col, "d3")
        for subj in ("cap5", "cap15", "reported_mix", "equal_weight"):
            b.derived(f"replay.{pre}.pred_err_pct.{subj}",
                      f"abs(v['replay.{pre}.rate_pred.{subj}'] - v['replay.{pre}.rate_realized.{subj}'])"
                      f" / abs(v['replay.{pre}.rate_realized.{subj}']) * 100", "d1")


# ---------------------------------------------------------------- USB comparison and filing facts
def _usb_and_filings(b):
    u = "usb_comparison.csv"
    b.csv("usb.lcr.change_4q25_2q26.usb_pp", u, "item=change 4Q25 to 2Q26, pool MTM only, reported mix", "usb_value", "d1")
    b.csv("usb.lcr.change_4q25_2q26.model_pp", u, "item=change 4Q25 to 2Q26, pool MTM only, reported mix",
          "model_value", "d2")
    for tag, date in (("4q25", "31 Dec 2025"), ("2q26", "30 Jun 2026")):
        for k in ("p200", "m200", "p50", "m50"):
            s = f"item=NII sensitivity {k}, {date}"
            b.csv(f"usb.nii.{tag}.{k}.usb_usd_bn", u, s, "usb_value", "d3")
            b.csv(f"usb.nii.{tag}.{k}.model_usd_bn", u, s, "model_value", "d3")
    import validate  # imported late: heavy module
    vp = "workspace/scripts/validate.py"
    for tag, d in (("4q25", validate.USB_NII_SENS_4Q25), ("2q26", validate.USB_NII_SENS_2Q26)):
        for k, val in d.items():
            b.const(f"usb.nii_sens_{tag}.{k}", val, "d2", vp, f"constant=USB_NII_SENS_{tag.upper()}[{k}]")
    b.const("usb.nii_fy2025_usd_bn", validate.USB_NII_FY2025, "d3", vp, "constant=USB_NII_FY2025")
    ap = "workspace/scripts/assets.py"
    for key, name, f in [("filing.reserves", "RESERVES", "d3"), ("filing.afs_ust_agency_fv", "AFS_UST_AGENCY_FV", "d3"),
                         ("filing.afs_ust_agency_cost", "AFS_UST_AGENCY_COST", "d3"),
                         ("filing.book_yield_pct", "BOOK_YIELD", "pct2"), ("filing.agencies_f33", "AGENCIES_F33", "d3"),
                         ("filing.bills_upper_bound", "MD_1Y", "d3"), ("filing.tier1_consol", "T1_CONSOL", "d3")]:
        b.const(key, getattr(assets, name), f, ap, f"constant={name}")
    inp = assets.build_inputs()
    b.const("inputs.pool_usd_bn", inp["pool_usd_bn"], "d3", ap, "build_inputs()['pool_usd_bn']")
    b.const("inputs.iorb_2025-12-31", inp["iorb0"], "pct2", ap, "build_inputs()['iorb0']")
    for date in ("2025-12-31", "2026-02-27", "2026-06-30"):
        c = curves.load_curve(date)
        for mat, tag in ((0.25, "3m"), (2.0, "2y"), (5.0, "5y"), (10.0, "10y")):
            b.const(f"curve.{date}.{tag}", c.loc[mat], "pct2",
                    f"inputs/market_data/treasury_par_yield_{date[:4]}.csv", f"Date={date}",
                    f"{tag} par yield via curves.load_curve")


# ---------------------------------------------------------------- review_metrics readouts (2026-12-07)
def _review(b):
    """Keys for repositioning, replay ranks, tr_fwd, limit use, pool duration, funding mix, Category II (all readouts)."""
    import review_metrics as rm
    rp = "workspace/scripts/review_metrics.py"
    b.const("review.cet1_usd_bn", rm.CET1_USD_BN, "d3", rp, "constant=CET1_USD_BN")
    f = "repositioning.csv"
    for v, caps in (("V0", (3, 5, 10, 15)), ("V3", (3, 5, 10))):
        for cap in caps:
            s = f"variant={v};theta=;cap_pct_tier1={cap}"
            for alias, col, fm in [("earnback_book", "earnback_book_years", "d1"), ("payback_market", "payback_market_years", "d1"),
                                   ("loss", "realized_loss_ub_usd_bn", "d3"), ("loss_pct_cet1", "loss_pct_cet1", "d2"),
                                   ("loss_pct_tier1", "loss_pct_tier1", "d2"), ("book_gain", "book_gain_usd_bn", "d3"),
                                   ("market_gain", "market_gain_usd_bn", "d3")]:
                b.csv(f"review.repos.{v}.{alias}.cap{cap}", f, s, col, fm)
    b.csv("review.repos.x0.income_book", f, "variant=x0", "income_book_usd_bn", "d3")
    b.csv("review.repos.x0.income_market", f, "variant=x0", "income_market_usd_bn", "d3")
    # repositioning_split.csv (2026-12-07): pure repositioning, tranches, duration add-on
    fsplit = "repositioning_split.csv"
    for pl in ("base_5y", "split_2y_5y", "all_10y"):
        for frac, tag in ((1.0, "full"), (0.2, "t20")):
            sec = "A_reposition" if frac == 1.0 else "B_tranche"
            s = f"section={sec};placement={pl};scope=treasuries;fraction={frac}"
            for alias, col, fm in (("earnback", "earnback_years", "d1"), ("loss_pct_cet1", "loss_pct_cet1", "d2"),
                                   ("loss", "realized_loss_ub_usd_bn", "d3"), ("pickup", "book_pickup_usd_bn", "d3"),
                                   ("worst_new", "worst_loss_new_usd_bn", "d3"), ("worst_x0", "worst_loss_x0_usd_bn", "d3")):
                b.csv(f"review.split.{pl}.{tag}.{alias}", fsplit, s, col, fm)
    for cap in (3, 5, 10):
        s = f"section=C_addon;placement=base_5y;scope=treasuries;cap_pct_tier1={cap}"
        for alias, col in (("income_market", "addon_income_market_usd_bn"), ("income_book", "addon_income_book_usd_bn"),
                           ("worst_loss", "addon_worst_loss_usd_bn")):
            b.csv(f"review.split.addon.{alias}.cap{cap}", fsplit, s, col, "d3")
    short = {"drift_dec31_feb27": "drift", "oil_feb27_jun30": "oil", "full_dec31_jun30": "full"}
    subj = [(f"V0.cap{c}", f"variant=V0;cap_pct_tier1={c}") for c in (3, 5, 10, 15)]
    subj += [(f"{v}.cap{c}", f"variant={v};cap_pct_tier1={c}") for v, cs in (("V1", (3.5, 5, 10)), ("V4", (3.5, 5, 10)),
                                                                          ("V3", (3, 5, 10))) for c in cs]
    subj += [(k, f"variant=benchmark;subject={n}") for k, n in (("x0", "reported_mix"), ("all_reserves", "all_reserves"),
                                                                ("all_bills", "all_bills"), ("equal_weight", "equal_weight"))]
    for win, w in short.items():
        for key, sel in subj:
            b.csv(f"review.rank.{w}.{key}", "replay_windows.csv", f"{sel};window={win}", "rank", "d0")
            b.csv(f"review.net.{w}.{key}", "replay_windows.csv", f"{sel};window={win}", "net_return_usd_bn", "d3")
    b.csv("review.rank.n_ranked", "replay_windows.csv", "subject=reported_mix;window=full_dec31_jun30", "n_ranked", "d0")
    for v in ("V0", "V1"):
        for cap in (3, 5, 10):
            s = f"variant={v};theta=;cap_pct_tier1={cap}"
            for col, fm in (("tr_fwd", "d3"), ("tr_static", "d3"), ("income", "d3")):
                if (v, cap) == ("V1", 3):
                    continue          # V1 infeasible at a 3% cap
                b.csv(f"review.ret.{v}.{col}.cap{cap}", "frontier_returns.csv", s, col, fm)
    for v, cs in (("V0", (3, 5, 10, 15)), ("V1", (3.5, 5, 10))):
        for cap in cs:
            s = f"variant={v};theta=;cap_pct_tier1={cap}"
            for tag in ("oil", "full"):
                b.csv(f"review.limit.{v}.{tag}_pct_tier1.cap{cap}", "limit_utilization.csv", s,
                      f"{tag}_rate_effect_pct_tier1", "-d2")
                b.csv(f"review.limit.{v}.{tag}_over_cap.cap{cap}", "limit_utilization.csv", s, f"{tag}_loss_over_cap", "d2")
    b.csv("review.dur.x0", "pool_duration.csv", "variant=x0", "pool_mod_duration_years", "d2")
    for v, cs in (("V0", (0, 3, 5, 10, 15)), ("V1", (3.5, 5, 10))):
        for cap in cs:
            b.csv(f"review.dur.{v}.cap{cap}", "pool_duration.csv", f"variant={v};theta=;cap_pct_tier1={cap}",
                  "pool_mod_duration_years", "d2")
    for bm in ("all_reserves", "all_bills", "equal_weight"):
        b.csv(f"review.dur.{bm}", "pool_duration.csv", f"variant={bm}", "pool_mod_duration_years", "d2")
    for lab in ("1q24", "4q25", "3q26"):
        for col, fm in [("retail_share", "pct1"), ("unsecured_wholesale_share", "pct1"), ("operational_share", "pct1"),
                        ("non_operational_share", "pct1"), ("secured_share", "pct1"),
                        ("additional_requirements_share", "pct1"), ("other_share", "pct1"),
                        ("total_outflows_usd_bn", "d1"), ("inflows_usd_bn", "d1"), ("tnco_usd_bn", "d1"),
                        ("retail_usd_bn", "d1"), ("unsecured_wholesale_usd_bn", "d1"), ("additional_requirements_usd_bn", "d1")]:
            b.csv(f"review.funding.{lab}.{col}", "funding_profile.csv", f"quarter_label={lab.upper()}", col, fm)
    for lab in ("4q25", "3q26", "1q24"):
        s = f"quarter_label={lab.upper()}"
        for alias, col, fm in [("gap_alpha100_usd_bn", "hqla_minus_1p00_tnco_usd_bn", "d1"),
                               ("gap_alpha085_usd_bn", "hqla_minus_0p85_tnco_usd_bn", "d1"),
                               ("shortfall_alpha100_usd_bn", "shortfall_alpha100_usd_bn", "d1"),
                               ("lcr_alpha100_pct", "lcr_alpha100_pct", "d1"), ("lcr_alpha085_pct", "lcr_alpha085_pct", "d1")]:
            b.csv(f"review.cat2.{lab}.{alias}", "category2_shortfall.csv", s, col, fm)


# ---------------------------------------------------------------- draft-3 outputs (2026-12-07)
def _tag(x):
    """Key-safe tag: '<=1y' -> 'le1y', '1-5y' -> '1_5y'."""
    return str(x).replace("<=", "le").replace("-", "_")


def _bills(b):
    """bills.* keys: reported-mix sensitivity to the bills cap (x0_bills_cap.csv; user decision 2026-12-08, option a)."""
    f = "x0_bills_cap.csv"
    for pl in ("base_5y", "split_2y_5y", "all_10y"):
        for case in ("base_a05", "x13_le1y_fv", "no_bills"):
            s = f"placement={pl};bill_case={case}"
            for alias, col, fm in [("bills_usd_bn", "bills_usd_bn", "d3"), ("income", "income_usd_bn", "d3"),
                                   ("book_income", "book_income_usd_bn", "d3"),
                                   ("worst_loss_pct_tier1", "worst_loss_pct_tier1", "d2"), ("gap_usd_bn", "gap_usd_bn", "d3"),
                                   ("sc_min_m1", "sc_min_m1", "d3"), ("m_star", "m_star", "d4"),
                                   ("pool_duration", "pool_duration_years", "d2")]:
                b.csv(f"bills.{pl}.{case}.{alias}", f, s, col, fm)


def _draft3(b):
    """Keys for bucket_earnback, pro_forma_cet1, uninsured_share, hedged_share_band, x0_m_star, drift_x0_metrics,
    reset_forward_return, tr_static_vs_fwd and pool_to_x13_link (readouts of the CSV cells; no new results)."""
    f = "bucket_earnback.csv"
    for bk in ("<=1y", "1-5y", "5-10y", "total"):
        for alias, col, fm in [("cost", "cost_usd_bn", "d3"), ("fv", "fv_usd_bn", "d3"), ("loss", "realized_loss_usd_bn", "d3"),
                               ("loss_pct_cost", "loss_pct_cost", "d2"), ("pickup", "pickup_usd_bn", "d3"),
                               ("earnback", "earnback_years", "d2"), ("earnback_cost_basis", "earnback_cost_basis_years", "d2")]:
            b.csv(f"review.bucket.{_tag(bk)}.{alias}", f, f"section=bucket;bucket={bk}", col, fm)
    tr = {"lowest_book_yield_first": ("<=1y", "5-10y", "1-5y"), "lowest_earnback_first": ("<=1y", "1-5y", "5-10y")}
    for order, steps in tr.items():
        for i, bk in enumerate(steps, 1):
            s = f"section=tranche_{order};bucket={bk}"
            for alias, col, fm in [("cum_loss", "cum_loss_usd_bn", "d3"), ("cum_pickup", "cum_pickup_usd_bn", "d3"),
                                   ("cum_earnback", "cum_earnback_years", "d2"),
                                   ("cum_earnback_cost_basis", "cum_earnback_cost_basis_years", "d2"),
                                   ("cet1_t0", "cum_cet1_ratio_pct_t0", "d2")]:
                b.csv(f"review.tranche.{order}.step{i}_{_tag(bk)}.{alias}", f, s, col, fm)
    f = "pro_forma_cet1.csv"
    b.csv("review.cet1.unadjusted.t0", f, "scenario=unadjusted", "ratio_pct_t0_2dp", "d2")
    scen = ["full_sale_model_pool", "tranche_20pct_model_pool", "full_sale_x13_line"]
    scen += [f"bucket_{bk}" for bk in ("<=1y", "1-5y", "5-10y")]
    for sc in scen:
        k = _tag(sc)
        s = f"scenario={sc}"
        for alias, col, fm in [("t0", "ratio_pct_t0_2dp", "d2"), ("t21", "ratio_pct_t21_2dp", "d2"),
                               ("chg_bp_t0", "change_bp_t0", "d1"), ("chg_bp_t21", "change_bp_t21", "d1")]:
            b.csv(f"review.cet1.{k}.{alias}", f, s, col, fm)
    d = b.df(f)
    for order in ("lowest_book_yield_first", "lowest_earnback_first"):
        for n in (1, 2, 3):
            sc = d.scenario[d.scenario.str.startswith(f"cum_{order}_{n}_")].iloc[0]
            for alias, col, fm in [("t0", "ratio_pct_t0_2dp", "d2"), ("t21", "ratio_pct_t21_2dp", "d2"),
                                   ("chg_bp_t0", "change_bp_t0", "d1"), ("chg_bp_t21", "change_bp_t21", "d1")]:
                b.csv(f"review.cet1.cum_{order}.step{n}.{alias}", f, f"scenario={sc}", col, fm)
    f = "uninsured_share.csv"
    for tag, dt in (("4q25", "2025-12-31"), ("2q26", "2026-06-30")):
        b.csv(f"review.uninsured.share_{tag}", f, f"date={dt}", "uninsured_share", "pct2")
        b.csv(f"review.uninsured.usd_bn_{tag}", f, f"date={dt}", "uninsured_usd_bn", "d3")
    b.csv("review.uninsured.change_pp", f, "date=2026-06-30", "change_pp_vs_2025", "d2")
    f = "hedged_share_band.csv"
    for h in (0, 25, 50, 75, 100):
        s = f"placement=base_5y;floating_proxy=bills;hedged_share={h / 100}"
        for alias, col, fm in [("worst_loss_pct_tier1", "worst_loss_pct_tier1", "d2"), ("accrual", "income_usd_bn", "d3"),
                               ("tr_fwd", "tr_fwd_usd_bn", "d3")]:
            b.csv(f"review.hedge.base_5y.bills.h{h}.{alias}", f, s, col, fm)
    s100 = "placement=base_5y;floating_proxy=bills;hedged_share=1.0"
    b.csv("review.hedge.base_5y.bills.h100.capped", f, s100, "capped", "d0")
    b.csv("review.hedge.base_5y.bills.h100.attributed_usd_bn", f, s100, "hedged_attributed_usd_bn", "d3")
    f = "x0_m_star.csv"
    for pl in ("base_5y", "split_2y_5y", "all_10y"):
        b.csv(f"review.mstar.{pl}.m_star", f, f"placement={pl}", "m_star", "d4")
        b.csv(f"review.mstar.{pl}.below_1", f, f"placement={pl}", "m_star_below_1", "d0")
    b.csv("review.mstar.m_star_0", f, "placement=base_5y", "m_star_0", "d4")
    f = "drift_x0_metrics.csv"
    for dt in ("2025-12-31", "2026-03-31", "2026-06-30"):
        s = f"placement=base_5y;roll_date={dt};curve_date={dt}"
        for alias, col, fm in [("worst_loss_pct_tier1", "worst_loss_pct_tier1", "d2"), ("duration", "pool_duration_years", "d2"),
                               ("chg_worst_loss_pp", "change_worst_loss_pp", "d2"), ("chg_duration", "change_duration_years", "d2")]:
            b.csv(f"review.drift.base_5y.{dt}.repriced.{alias}" if dt != "2025-12-31" else f"review.drift.base_5y.{dt}.{alias}",
                  f, s, col, fm)
        if dt != "2025-12-31":      # aged only: curve held at 31 Dec 2025
            s = f"placement=base_5y;roll_date={dt};curve_date=2025-12-31"
            for alias, col, fm in [("worst_loss_pct_tier1", "worst_loss_pct_tier1", "d2"), ("duration", "pool_duration_years", "d2"),
                                   ("chg_worst_loss_pp", "change_worst_loss_pp", "d2"),
                                   ("chg_duration", "change_duration_years", "d2")]:
                b.csv(f"review.drift.base_5y.{dt}.aged.{alias}", f, s, col, fm)
    f = "reset_forward_return.csv"
    for fr, tag in ((1.0, "full"), (0.2, "t20")):
        s = f"section=A_model;placement=base_5y;fraction={fr}"
        b.csv(f"review.reset.base_5y.{tag}.tr_fwd_keep", f, s, "tr_fwd_keep_usd_bn", "d3")
        b.csv(f"review.reset.base_5y.{tag}.tr_fwd_reset", f, s, "tr_fwd_reset_usd_bn", "d3")
        b.csv(f"review.reset.base_5y.{tag}.book_pnl_year1", f, s, "book_pnl_diff_year1_usd_bn", "d3")
    for pl in ("base_5y", "split_2y_5y", "all_10y"):
        b.csv(f"review.reset.{pl}.loss_over_pv_shortfall", f, f"section=A_model;placement={pl};fraction=1.0",
              "loss_over_pv_shortfall", "d2")
    f = "tr_static_vs_fwd.csv"
    b.csv("review.static.x0.tr_static", f, "variant=x0", "tr_static", "d3")
    b.csv("review.static.x0.tr_fwd", f, "variant=x0", "tr_fwd", "d3")
    b.csv("review.static.x0.accrual", f, "variant=x0", "income", "d3")
    for cap in (3, 5, 10, 15):
        s = f"variant=V0;cap_pct_tier1={cap}"
        for alias, col in (("tr_static", "tr_static"), ("tr_fwd", "tr_fwd"), ("accrual", "income")):
            b.csv(f"review.static.V0.cap{cap}.{alias}", f, s, col, "d3")
    b.csv("review.link.fv_memo_ratio", "pool_to_x13_link.csv",
          "item^=memo: ratio model Treasury pool / X13 line fair value", "usd_bn", "d3")


# ---------------------------------------------------------------- MBS extension (model_spec 13; paper Section 6.3)
def _mbs(b):
    ap = "assets.py"
    inp = assets.build_inputs(include_mbs=True)
    km = [i for i, k in enumerate(inp["asset_kinds"]) if k == "mbs"]
    x0 = np.asarray(inp["reported_mix_usd_bn"], float)
    sel = "build_inputs(include_mbs=True)"
    for n, tag in zip(("l1", "l2a", "nonhqla"), ("L1", "L2A", "nonhqla")):
        i = inp["assets"].index(f"mbs_{n}")
        b.const(f"mbs.x0.{n}_usd_bn", x0[i], "d3", ap, f"{sel}['reported_mix_usd_bn'][mbs_{n}]")
    b.const("mbs.pool.afs_mbs_fv_usd_bn", x0[km].sum(), "d3", ap, f"{sel}: sum of the three mbs_* x0 sleeves")
    b.const("mbs.pool.p_mbs_usd_bn", inp["pool_usd_bn"], "d3", ap, f"{sel}['pool_usd_bn'] (movable pool incl. AFS MBS)")
    b.const("mbs.pool.mortgage30us_pct", assets.mbs_data.mortgage_rate("2025-12-31"), "pct2", "mbs_data.py",
            "mortgage_rate('2025-12-31') = FRED MORTGAGE30US on or before 2025-12-31")
    b.const("mbs.pool.g_mbs_pct", inp["income_rate"][km[0]], "pct2", ap, f"{sel}['income_rate'][mbs_l1] = MORTGAGE30US - wedge")
    b.const("mbs.pool.realized_loss_rate_pct", inp["book_loss_rate_by_asset"][km[0]], "pct2", ap,
            f"{sel}['book_loss_rate_by_asset'][mbs_l1]")
    b.const("mbs.pool.duration_used", inp["durations"][km[0]], "d2", ap, f"{sel}['durations'][mbs_l1] (value-weighted RMBS/CMBS)")
    b.const("mbs.pool.convexity_used", inp["convexities"][km[0]], "d2", ap, f"{sel}['convexities'][mbs_l1] (x100 units)")
    # x0 on the MBS pool
    f = "mbs_summary.csv"
    s0 = "variant=M0;theta=;cap_pct_tier1=5"
    b.csv("mbs.x0.mbs_worst_loss_pct_tier1", f, s0, "x0_mbs_worst_loss_pct_tier1", "d2")
    b.csv("mbs.x0.mbs_worst_loss_usd_bn", f, s0, "x0_mbs_worst_loss_usd_bn", "d3")
    b.csv("mbs.x0.pool_worst_loss_pct_tier1", f, s0, "x0_pool_worst_loss_pct_tier1", "d2")
    b.csv("mbs.x0.income_usd_bn", f, s0, "income_x0", "d3")
    for cap in (3, 5, 10):
        s = f"variant=M0;theta=;cap_pct_tier1={cap}"
        for alias, col, fm in (("income", "income", "d3"), ("gain", "income_gain", "d3"), ("mbs_sold", "mbs_sold_total", "d3"),
                               ("realized_loss", "realized_loss_ub_usd_bn", "d3"),
                               ("realized_loss_mbs", "realized_loss_mbs_ub_usd_bn", "d3"), ("lcr_pct", "lcr", "pct2")):
            b.csv(f"mbs.M0.cap{cap}.{alias}", f, s, col, fm)
    s = "variant=M_BUY;theta=;cap_pct_tier1=10"
    b.csv("mbs.M_BUY.cap10.gain", f, s, "income_gain", "d3")
    b.csv("mbs.M_BUY.cap10.mbs_bought", f, s, "mbs_new_bought", "d3")
    fr = b.df("frontier_mbs.csv")
    m0 = fr[(fr["variant"] == "M0") & fr["theta"].isna() & (fr["status"] != "infeasible")].sort_values("cap_pct_tier1")
    keep = m0[m0["sold_mbs_usd_bn"].abs() < 1e-9]
    lo = float(keep["cap_pct_tier1"].min()) if len(keep) else float("nan")
    b.derived("mbs.M0.min_cap_keeps_all_mbs", "", "d1", value=lo)
    b.entries["mbs.M0.min_cap_keeps_all_mbs"].selector = ("min cap_pct_tier1 over frontier_mbs.csv rows variant=M0, theta blank, "
                                                          "non-infeasible, |sold_mbs_usd_bn| < 1e-9 (nan if none)")
    ok = fr[fr["status"] != "infeasible"]
    for key, val, fm, how in (("mbs.frontier.min_lcr_pct", ok["lcr"].min(), "pct2", "min of lcr (x100)"),
                              ("mbs.frontier.min_l2_slack_usd_bn", ok["l2_cap_slack_usd_bn"].min(), "d3", "min of l2_cap_slack_usd_bn"),
                              ("mbs.frontier.n_infeasible", float((fr["status"] == "infeasible").sum()), "d0",
                               "count of status == infeasible")):
        b.derived(key, "", fm, value=val)
        b.entries[key].selector = f"{how} over non-infeasible rows of frontier_mbs.csv" if "n_inf" not in key else how
    for cap in (5, 10):
        for v in ("M_L2A0", "M_L2AMAX", "M_C0", "M_Dp1", "M_Dm1", "M_W40", "M_W90"):
            s = f"variant={v};theta=;cap_pct_tier1={cap}"
            b.csv(f"mbs.sens.{v}.cap{cap}.gain", f, s, "income_gain", "d3")
            b.csv(f"mbs.sens.{v}.cap{cap}.mbs_sold", f, s, "mbs_sold_total", "d3")
    # replays
    f = "mbs_replay_summary.csv"
    wins = {"drift": "drift_dec31_feb27", "oil": "oil_feb27_jun30", "full": "full_dec31_jun30"}
    for w, wn in wins.items():
        b.csv(f"mbs.r26.{w}.x0_net", f, f"panel=2026;window={wn};variant=M0;theta=;cap_pct_tier1=5", "x0_net_usd_bn", "d3")
        for v, caps in (("M0", (3, 5, 10)), ("M_BUY", (10,))):
            for cap in caps:
                s = f"panel=2026;window={wn};variant={v};theta=;cap_pct_tier1={cap}"
                for alias, col, fm in (("net_minus_x0", "net_minus_x0_usd_bn", "d3"), ("rank_vs_x0", "rank_vs_x0", "d0"),
                                       ("n_ranked", "n_ranked", "d0"), ("rank_vs_bench", "rank_vs_benchmarks", "d0"),
                                       ("n_bench", "n_ranked_benchmarks", "d0")):
                    b.csv(f"mbs.r26.{w}.{v}.cap{cap}.{alias}", f, s, col, fm)
        s = f"panel=2026;window={wn};variant=M0;theta=;cap_pct_tier1=5"
        b.csv(f"mbs.r26.{w}.M0.cap5.mbs_pred_error", f, s, "mbs_prediction_error_usd_bn", "d3")
        b.csv(f"mbs.r26.{w}.M0.cap5.mbs_mtm_realized", f, s, "mtm_mbs_usd_bn", "d3")
        b.csv(f"mbs.r26.{w}.M0.cap5.mbs_mtm_predicted", f, s, "predicted_dpv_mbs_usd_bn", "d3")
        b.derived(f"mbs.r26.{w}.M0.cap5.pred_over_realized",
                  f"v['mbs.r26.{w}.M0.cap5.mbs_mtm_predicted'] / v['mbs.r26.{w}.M0.cap5.mbs_mtm_realized']", "d2")
    for w, wn in (("drift", "drift_dec30_feb28"), ("stress", "stress_feb28_mar31"), ("full", "full_dec30_mar31")):
        for v, caps in (("M0", (3, 5)), ("M_BUY", (10,))):
            for cap in caps:
                b.csv(f"mbs.r23.{w}.{v}.cap{cap}.net_minus_x0", f,
                      f"panel=2023_curve_only;window={wn};variant={v};theta=;cap_pct_tier1={cap}", "net_minus_x0_usd_bn", "d3")
    b.csv("mbs.r23.stress.M0.cap5.mbs_pred_error", f,
          "panel=2023_curve_only;window=stress_feb28_mar31;variant=M0;theta=;cap_pct_tier1=5", "mbs_prediction_error_usd_bn", "d3")
    # dividend check
    f = "mbs_dividend_check.csv"
    for w, wn in wins.items():
        b.csv(f"mbs.div.{w}.dividend_over_accrual", f, f"panel=2026;window={wn}", "dividend_over_accrual", "d2")
    s = "panel=2026;window=full_dec31_jun30"
    b.csv("mbs.div.full.accrual_usd_bn", f, s, "accrual_usd_bn_on_x0_mbs", "d3")
    b.csv("mbs.div.full.dividends_usd_bn", f, s, "dividends_usd_bn_on_x0_mbs", "d3")
    b.derived("mbs.div.full.gap_usd_bn", "v['mbs.div.full.accrual_usd_bn'] - v['mbs.div.full.dividends_usd_bn']", "d3")
    b.csv("mbs.div.full.dividend_yield_window_pct", f, s, "dividend_yield_window", "pct2")
    b.csv("mbs.div.full.tau_years", f, s, "tau", "d3")
    b.derived("mbs.div.full.annualized_yield_pct",
              "v['mbs.div.full.dividend_yield_window_pct'] / v['mbs.div.full.tau_years']", "pct2")
    # TR basis
    f = "mbs_replay_tr_basis.csv"
    for w, wn in wins.items():
        for v, caps in (("M0", (3, 5, 10)), ("M_BUY", (10,))):
            for cap in caps:
                b.csv(f"mbs.tr.r26.{w}.{v}.cap{cap}.net_minus_x0", f,
                      f"panel=2026;window={wn};variant={v};theta=;cap_pct_tier1={cap}", "net_minus_x0_tr_usd_bn", "d3")
    for v, caps in (("M0", (3, 5, 10)), ("M_BUY", (10,))):
        for cap in caps:
            if v == "M0" and cap == 10:
                continue
            b.csv(f"mbs.tr.r23.stress.{v}.cap{cap}.net_minus_x0", f,
                  f"panel=2023_curve_only;window=stress_feb28_mar31;variant={v};theta=;cap_pct_tier1={cap}",
                  "net_minus_x0_tr_usd_bn", "d3")


# ---------------------------------------------------------------- 2026-12-08 additions (readouts of the new CSVs)
def _mbs_hedge(b):
    """mbshedge.* keys: whole AFS buffer (Treasury pool + AFS agency MBS) worst loss under hedge attributions (mbs_hedged_band.csv)."""
    f = "mbs_hedged_band.csv"
    cols = [("worst_loss_pct_tier1", "worst_loss_pct_tier1", "d2"), ("ratio", "ratio_to_treasury_pool_unhedged", "d2"),
            ("mbs_only_pct", "mbs_only_worst_loss_pct_tier1", "d2"), ("duration", "pool_duration_years", "d2"),
            ("income", "income_usd_bn", "d3")]
    for h in (0, 25, 50, 75, 100):
        for att in ("mbs", "treasuries", "pro_rata_fv"):
            for proxy in ("bills", "reserves"):
                s = f"placement=base_5y;attribution={att};floating_proxy={proxy};hedged_share={h / 100}"
                for alias, col, fm in cols:
                    b.csv(f"mbshedge.base_5y.{att}.{proxy}.h{h}.{alias}", f, s, col, fm)
    for pl in ("split_2y_5y", "all_10y"):
        for h in (0, 50, 100):
            s = f"placement={pl};attribution=mbs;floating_proxy=bills;hedged_share={h / 100}"
            for alias, col, fm in cols[:3]:
                b.csv(f"mbshedge.{pl}.mbs.bills.h{h}.{alias}", f, s, col, fm)
    b.csv("mbshedge.ref.treasury_pool_pct", f, "placement=base_5y;attribution=mbs;floating_proxy=bills;hedged_share=0.0",
          "treasury_pool_unhedged_worst_pct_tier1", "d2")
    b.csv("mbshedge.base_5y.treasuries.bills.h100.capped", f,
          "placement=base_5y;attribution=treasuries;floating_proxy=bills;hedged_share=1.0", "capped", "d0")
    f = "mbs_hedged_band_summary.csv"
    for v in ("M0", "M_C0", "M_Dp1", "M_Dm1"):
        for h in (0, 50, 100):
            s = f"variant={v};hedged_share={h / 100}"
            for alias, col, fm in (("mbs_only_pct", "mbs_only_worst_loss_pct_tier1", "d2"),
                                   ("whole_pct", "whole_buffer_worst_loss_pct_tier1", "d2"),
                                   ("ratio", "ratio_to_treasury_pool_unhedged", "d2")):
                b.csv(f"mbshedge.a17.{v}.h{h}.{alias}", f, s, col, fm)


def _nii_gap(b):
    """nii.* keys: income gap and MBS-aware gain as a share of FY2025 NII (income_gap_share.csv)."""
    import validate  # imported late: heavy module
    f = "income_gap_share.csv"
    b.const("nii.fy2025_usd_bn", validate.USB_NII_FY2025, "d3", "validate.py", "constant=USB_NII_FY2025")
    for case in ("base_frontier_x0_5y", "bills_capped_x13_le1y_5y", "no_bills_5y", "mbs_aware_M0_cap3", "mbs_aware_M0_cap5",
                 "mbs_aware_M0_cap10"):
        b.csv(f"nii.gap.{case}.usd_bn", f, f"case={case}", "gap_usd_bn", "d3")
        b.csv(f"nii.gap.{case}.pct", f, f"case={case}", "gap_pct_of_nii", "d2")


def _gate26(b):
    """gate26.* keys: repositioning gate re-run at 30 Jun 2026 and the 31 Dec 2025 comparison (gate_2q26.csv)."""
    f = "gate_2q26.csv"
    for tag, dt in (("jun", "2026-06-30"), ("dec", "2025-12-31")):
        for bk in ("<=1y", "1-5y", "5-10y", "total"):
            s = f"section=bucket;as_of={dt};bucket={bk}"
            k = f"gate26.{tag}.{_tag(bk)}"
            for alias, col, fm in (("cost", "cost_usd_bn", "d3"), ("fv", "fv_usd_bn", "d3"), ("loss", "realized_loss_usd_bn", "d3"),
                                   ("pickup", "pickup_usd_bn", "d3"), ("earnback", "earnback_years", "d2"),
                                   ("pass_3_0", "pass_3_0y", "d0"), ("pass_3_5", "pass_3_5y", "d0"),
                                   ("cet1_after_t0", "cet1_ratio_pct_after_t0", "d2"), ("market_yield", "market_yield_at_wam", "pct2")):
                b.csv(f"{k}.{alias}", f, s, col, fm)
    b.csv("gate26.jun.cet1_unadjusted", f, "section=bucket;as_of=2026-06-30;bucket=total", "cet1_ratio_pct_unadjusted", "d2")
    for key, item in (("sales_1h26", "AFS sale proceeds, six months 2026"), ("sales_1h25", "AFS sale proceeds, six months 2025"),
                      ("purch_1h26", "AFS purchases, six months 2026"), ("purch_1h25", "AFS purchases, six months 2025"),
                      ("netloss_1h26", "Net securities gains (losses), six months 2026")):
        b.csv(f"gate26.ctx.{key}", f, f"section=context_observed;item={item}", "value", "d3")
    b.csv("gate26.ctx.book_yield_dec25", f, "section=context_observed;item=AFS Treasury and agencies book yield, 31 Dec 2025",
          "value", "pct2")
    b.csv("gate26.ctx.book_yield_jun26", f, "section=context_observed;item=AFS Treasury and agencies book yield, 30 Jun 2026",
          "value", "pct2")


def write_csv(entries, path):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(COLUMNS)
        for e in entries:
            w.writerow([e.key, "" if math.isnan(e.value) else repr(e.value), e.formatted,
                        e.source_file, e.selector, e.column])


if __name__ == "__main__":
    o = Path(sys.argv[1]) if len(sys.argv) > 1 else OUT
    es = build_registry(o)
    write_csv(es, o / "paper_numbers.csv")
    print(f"wrote {o / 'paper_numbers.csv'} ({len(es)} keys)")
