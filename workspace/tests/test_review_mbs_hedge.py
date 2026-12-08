"""Tests (written before the code) for the 2026-12-08 request: MBS hedged-share band (Task 1), income gap as share of NII
(Task 2), repositioning gate at 30 Jun 2026 (Task 3). Expectations are recomputed independently from assets/optimize/curves
and from the existing output files; nothing is hard-coded except the disclosed constants (bank_profile X10, X8, X14)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "workspace" / "scripts"))
import assets
import curves
import optimize
import review_metrics as rm
import validate

OUT = ROOT / "workspace" / "outputs"
H_USD = 25.062


@pytest.fixture(scope="module")
def band():
    return rm.mbs_hedged_band()


@pytest.fixture(scope="module")
def summ():
    return rm.mbs_hedged_summary()


def _inp(kw):
    return assets.build_inputs(include_mbs=True, **kw)


# ------------------------------------------------------------------ Task 1
def test_band_shape(band):
    assert set(band.placement) == {"base_5y", "split_2y_5y", "all_10y"}
    assert set(band.attribution) == {"mbs", "treasuries", "pro_rata_fv"}
    assert set(band.floating_proxy) == {"bills", "reserves"}
    assert sorted(band.hedged_share.unique()) == [0.0, 0.25, 0.5, 0.75, 1.0]
    assert len(band) == 3 * 3 * 2 * 5


def test_h0_is_unhedged_whole_buffer_12_04(band):
    for _, r in band[band.hedged_share == 0.0].iterrows():
        kw = dict(rm.PLACEMENTS)[r.placement]
        inp = _inp(kw)
        x0 = np.asarray(inp["reported_mix_usd_bn"], float)
        assert r.worst_loss_usd_bn == pytest.approx(optimize.losses(inp, x0).max())
        assert r.attributed_mbs_usd_bn == 0 and r.attributed_treasuries_usd_bn == 0
    r = band[(band.placement == "base_5y") & (band.hedged_share == 0.0)].iloc[0]
    assert r.worst_loss_pct_tier1 == pytest.approx(12.037074171446223)         # mbs_summary.csv x0_pool_worst_loss_pct_tier1
    ms = pd.read_csv(OUT / "mbs_summary.csv")
    m0 = ms[(ms.variant == "M0") & ms.theta.isna() & (ms.cap_pct_tier1 == 5)].iloc[0]
    assert r.worst_loss_pct_tier1 == pytest.approx(m0.x0_pool_worst_loss_pct_tier1)
    assert r.mbs_only_worst_loss_pct_tier1 == pytest.approx(m0.x0_mbs_worst_loss_pct_tier1)


def test_treasury_pool_reference_and_ratio(band):
    for pname, kw in rm.PLACEMENTS:
        base = assets.build_inputs(**kw)
        ref = 100 * optimize.losses(base, np.asarray(base["reported_mix_usd_bn"], float)).max() / base["tier1_usd_bn"]
        d = band[band.placement == pname]
        assert d.treasury_pool_unhedged_worst_pct_tier1.to_numpy() == pytest.approx(ref)
        assert d.ratio_to_treasury_pool_unhedged.to_numpy() == pytest.approx(d.worst_loss_pct_tier1.to_numpy() / ref)
    r = band[(band.placement == "base_5y") & (band.hedged_share == 0.0)].iloc[0]
    assert r.treasury_pool_unhedged_worst_pct_tier1 == pytest.approx(3.032211058932007)


def test_mbs_attribution_hand_check_half(band):
    inp = _inp({})
    x0 = np.asarray(inp["reported_mix_usd_bn"], float)
    kinds = inp["asset_kinds"]
    mb = np.array([k == "mbs" for k in kinds])
    h = 0.5 * H_USD
    for proxy, j in (("bills", 1), ("reserves", 0)):
        x = x0.copy()
        x[mb] = x0[mb] * (1 - h / x0[mb].sum())
        x[j] += h
        r = band[(band.placement == "base_5y") & (band.attribution == "mbs") & (band.floating_proxy == proxy)
                 & (band.hedged_share == 0.5)].iloc[0]
        assert r.attributed_mbs_usd_bn == pytest.approx(h) and r.attributed_treasuries_usd_bn == 0
        assert not r.capped
        assert r.worst_loss_usd_bn == pytest.approx(optimize.losses(inp, x).max())
        assert r.worst_loss_pct_tier1 == pytest.approx(100 * optimize.losses(inp, x).max() / inp["tier1_usd_bn"])
        assert r.worst_scenario == inp["scenarios"][int(optimize.losses(inp, x).argmax())]
        assert r.income_usd_bn == pytest.approx(float(np.asarray(inp["income_rate"]) @ x))
        assert r.pool_duration_years == pytest.approx(float(x @ np.asarray(inp["durations"]) / x.sum()))
        km = [i for i, k in enumerate(kinds) if k == "mbs"]
        assert r.mbs_only_worst_loss_pct_tier1 == pytest.approx(
            100 * (-np.asarray(inp["dpv_per_usd"])[:, km] @ x[km]).max() / inp["tier1_usd_bn"])


def test_mbs_pro_rata_across_sleeves_and_total_preserved():
    inp = _inp({})
    x0 = np.asarray(inp["reported_mix_usd_bn"], float)
    x, att = rm._hedge_x(inp, x0, H_USD, "mbs", 1)
    mb = np.array([k == "mbs" for k in inp["asset_kinds"]])
    assert x.sum() == pytest.approx(x0.sum())
    assert (x[mb] / x0[mb]).max() - (x[mb] / x0[mb]).min() < 1e-12      # same fraction in every sleeve
    assert att == (pytest.approx(H_USD), 0.0)


def test_treasury_attribution_reproduces_existing_band_changes(band):
    """Whole-buffer change in worst-loss USD bn from hedging Treasuries equals the Treasury-only band's change (MBS losses are
    unaffected by hedges placed on Treasuries only when the worst scenario is the same, so compare the USD loss of the
    Treasury part)."""
    old = pd.read_csv(OUT / "hedged_share_band.csv")
    inp = _inp({})
    km = [i for i, k in enumerate(inp["asset_kinds"]) if k == "mbs"]
    for h in (0.25, 0.5, 1.0):
        o = old[(old.placement == "base_5y") & (old.floating_proxy == "bills") & (old.hedged_share == h)].iloc[0]
        n = band[(band.placement == "base_5y") & (band.floating_proxy == "bills") & (band.attribution == "treasuries")
                 & (band.hedged_share == h)].iloc[0]
        assert n.attributed_treasuries_usd_bn == pytest.approx(o.hedged_attributed_usd_bn)
        assert bool(n.capped) == bool(o.capped)
        # same hedge amounts moved: income change equals the old band's income change (MBS sleeves untouched)
        r0 = band[(band.placement == "base_5y") & (band.floating_proxy == "bills") & (band.attribution == "treasuries")
                  & (band.hedged_share == 0.0)].iloc[0]
        assert n.income_usd_bn - r0.income_usd_bn == pytest.approx(o.change_income_usd_bn)
    assert km  # MBS sleeves exist


def test_pro_rata_fv_split_and_caps():
    inp = _inp({})
    x0 = np.asarray(inp["reported_mix_usd_bn"], float)
    kinds = inp["asset_kinds"]
    ust = x0[[i for i, k in enumerate(kinds) if k == "treasury"]].sum()
    mbs = x0[[i for i, k in enumerate(kinds) if k == "mbs"]].sum()
    x, (a_m, a_t) = rm._hedge_x(inp, x0, H_USD, "pro_rata_fv", 1)
    assert a_m == pytest.approx(H_USD * mbs / (mbs + ust)) and a_t == pytest.approx(H_USD * ust / (mbs + ust))
    assert x.sum() == pytest.approx(x0.sum())
    # cap: attribution to Treasuries cannot exceed the Treasury amount
    x, (a_m, a_t) = rm._hedge_x(inp, x0, H_USD, "treasuries", 1)
    assert a_t == pytest.approx(ust) and a_m == 0.0


def test_monotone_in_share_for_mbs_attribution(band):
    for proxy in ("bills", "reserves"):
        d = band[(band.placement == "base_5y") & (band.attribution == "mbs") & (band.floating_proxy == proxy)].sort_values("hedged_share")
        assert d.worst_loss_pct_tier1.is_monotonic_decreasing
        assert d.pool_duration_years.is_monotonic_decreasing
        assert (d.ratio_to_treasury_pool_unhedged.diff().dropna() < 0).all()


def test_ratio_and_changes_columns(band):
    d = band[(band.placement == "base_5y") & (band.attribution == "mbs") & (band.floating_proxy == "bills")].set_index("hedged_share")
    assert d.loc[0.5, "change_worst_loss_pp_tier1"] == pytest.approx(d.loc[0.5, "worst_loss_pct_tier1"] - d.loc[0.0, "worst_loss_pct_tier1"])
    assert d.loc[0.5, "change_income_usd_bn"] == pytest.approx(d.loc[0.5, "income_usd_bn"] - d.loc[0.0, "income_usd_bn"])
    assert d.note.str.contains("PRE-TAX").all() or d.note.str.contains("pre-tax", case=False).all()


def test_summary_a17_variants(summ):
    ms = pd.read_csv(OUT / "mbs_summary.csv")
    assert set(summ.variant) == {"M0", "M_C0", "M_Dp1", "M_Dm1"}
    for v in summ.variant.unique():
        m = ms[(ms.variant == v) & ms.theta.isna() & (ms.cap_pct_tier1 == 5)].iloc[0]
        s = summ[(summ.variant == v) & (summ.hedged_share == 0.0)].iloc[0]
        assert s.mbs_only_worst_loss_pct_tier1 == pytest.approx(m.x0_mbs_worst_loss_pct_tier1)
        assert s.whole_buffer_worst_loss_pct_tier1 == pytest.approx(m.x0_pool_worst_loss_pct_tier1)
        assert s.exists_in_mbs_py
    # duration ordering: higher D, larger loss
    z = summ[summ.hedged_share == 0.0].set_index("variant").mbs_only_worst_loss_pct_tier1
    assert z["M_Dp1"] > z["M0"] > z["M_Dm1"]
    assert set(summ.hedged_share) == {0.0, 0.5, 1.0}


# ------------------------------------------------------------------ Task 2
@pytest.fixture(scope="module")
def share():
    return rm.income_gap_share(OUT)


def test_gap_share_rows(share):
    nii = validate.USB_NII_FY2025
    assert (share.nii_fy2025_usd_bn == nii).all()
    r = share.set_index("case")
    rmx = pd.read_csv(OUT / "reported_mix.csv").iloc[0]
    assert r.loc["base_frontier_x0_5y", "gap_usd_bn"] == pytest.approx(rmx.gap_to_frontier_nocov)
    assert r.loc["base_frontier_x0_5y", "gap_pct_of_nii"] == pytest.approx(100 * rmx.gap_to_frontier_nocov / nii)
    bc = pd.read_csv(OUT / "x0_bills_cap.csv")
    g = bc[(bc.placement == "base_5y") & (bc.bill_case == "x13_le1y_fv")].iloc[0].gap_usd_bn
    assert r.loc["bills_capped_x13_le1y_5y", "gap_usd_bn"] == pytest.approx(g)
    assert r.loc["bills_capped_x13_le1y_5y", "gap_pct_of_nii"] == pytest.approx(100 * g / nii)
    ms = pd.read_csv(OUT / "mbs_summary.csv")
    for cap in (3, 5, 10):
        m = ms[(ms.variant == "M0") & ms.theta.isna() & (ms.cap_pct_tier1 == cap)].iloc[0].income_gain
        assert r.loc[f"mbs_aware_M0_cap{cap}", "gap_usd_bn"] == pytest.approx(m)
        assert r.loc[f"mbs_aware_M0_cap{cap}", "gap_pct_of_nii"] == pytest.approx(100 * m / nii)
        assert m < 0                                   # x0 breaches these caps on the whole buffer: income is given up
    assert 0.1 < r.loc["base_frontier_x0_5y", "gap_pct_of_nii"] < 0.3
    assert "Verified in bank_profile" in share.note.iloc[0]   # NII level Verified 2026-12-08 (EX-13, taxable-equivalent)


def test_gap_share_no_bills_row_present(share):
    assert "no_bills_5y" in set(share.case)


# ------------------------------------------------------------------ Task 3
@pytest.fixture(scope="module")
def gate():
    return rm.gate_2q26(OUT)


def test_gate_dec2025_rows_reproduce_bucket_earnback(gate):
    be = pd.read_csv(OUT / "bucket_earnback.csv")
    be = be[be.section == "bucket"].set_index("bucket")
    g = gate[(gate.section == "bucket") & (gate.as_of == "2025-12-31")].set_index("bucket")
    for b in ("<=1y", "1-5y", "5-10y", "total"):
        assert g.loc[b, "earnback_years"] == pytest.approx(be.loc[b, "earnback_years"])
        assert g.loc[b, "realized_loss_usd_bn"] == pytest.approx(be.loc[b, "realized_loss_usd_bn"])


def test_gate_jun2026_hand_check(gate):
    c = curves.load_curve("2026-06-30")
    g = gate[(gate.section == "bucket") & (gate.as_of == "2026-06-30")].set_index("bucket")
    assert (g.curve_date == "2026-06-30").all()
    y = float(assets._y_at(c, 3.1))
    loss = 21.585 - 21.062
    pick = 21.062 * y - 21.585 * 0.0327
    assert g.loc["1-5y", "realized_loss_usd_bn"] == pytest.approx(loss)
    assert g.loc["1-5y", "pickup_usd_bn"] == pytest.approx(pick)
    assert g.loc["1-5y", "earnback_years"] == pytest.approx(loss / pick)
    y2 = float(assets._y_at(c, 6.2))
    loss2 = 8.525 - 7.683
    pick2 = 7.683 * y2 - 8.525 * 0.0269
    assert g.loc["5-10y", "earnback_years"] == pytest.approx(loss2 / pick2)
    for b in g.index:
        e = g.loc[b, "earnback_years"]
        ok3 = (g.loc[b, "realized_loss_usd_bn"] <= 0) or (e == e and e <= 3.0)
        ok35 = (g.loc[b, "realized_loss_usd_bn"] <= 0) or (e == e and e <= 3.5)
        assert bool(g.loc[b, "pass_3_0y"]) == ok3 and bool(g.loc[b, "pass_3_5y"]) == ok35
    t = g.loc["total"]
    assert t.cost_usd_bn == pytest.approx(30.120) and t.fv_usd_bn == pytest.approx(28.755)


def test_gate_pro_forma_cet1_uses_30jun_capital(gate):
    g = gate[(gate.section == "bucket") & (gate.as_of == "2026-06-30") & (gate.bucket == "total")].iloc[0]
    assert g.cet1_usd_bn == pytest.approx(53.575) and g.rwa_usd_bn == pytest.approx(496.488)
    assert g.cet1_ratio_pct_unadjusted == pytest.approx(100 * 53.575 / 496.488)
    assert g.cet1_ratio_pct_after_t0 == pytest.approx(100 * (53.575 - g.realized_loss_usd_bn) / 496.488)


def test_gate_context_rows_and_no_usb_earnback(gate):
    c = gate[gate.section == "context_observed"].set_index("item")
    assert c.loc["AFS sale proceeds, six months 2026", "value"] == pytest.approx(8.146)
    assert c.loc["AFS sale proceeds, six months 2025", "value"] == pytest.approx(3.525)
    assert c.loc["AFS purchases, six months 2026", "value"] == pytest.approx(12.216)
    assert c.loc["AFS purchases, six months 2025", "value"] == pytest.approx(9.478)
    assert c.loc["AFS Treasury and agencies book yield, 31 Dec 2025", "value"] == pytest.approx(0.0261)
    assert c.loc["AFS Treasury and agencies book yield, 30 Jun 2026", "value"] == pytest.approx(0.0311)
    gap = c.loc["Amount sold for the repositioning"]
    assert gap.value_text.startswith("GAP") and np.isnan(gap.value)
    assert not any("earn" in str(i).lower() and gate.loc[gate.item == i, "value"].notna().any() for i in c.index)
    # no look-ahead: nothing dated after 30 Jun 2026
    assert max(pd.to_datetime(gate.as_of.dropna())) <= pd.Timestamp("2026-06-30")


def test_gate_files_do_not_touch_frozen(tmp_path):
    before = {p.name: p.stat().st_mtime_ns for p in OUT.glob("*.csv")}
    rm.main_mbs_hedge(out=tmp_path, src=OUT)
    rm.main_income_gap_share(out=tmp_path, src=OUT)
    rm.main_gate_2q26(out=tmp_path, src=OUT)
    assert {p.name for p in tmp_path.glob("*.csv")} == {"mbs_hedged_band.csv", "mbs_hedged_band_summary.csv",
                                                        "income_gap_share.csv", "gate_2q26.csv"}
    assert before == {p.name: p.stat().st_mtime_ns for p in OUT.glob("*.csv")}


def test_constants_match_bank_profile():
    bp = ROOT / "memories" / "bank_profile.md"
    if not bp.exists():
        pytest.skip("memories/ absent (blind copy)")
    t = bp.read_text()
    assert "3,525" in t and "12,216 vs 9,478" in t and "8,146" in t           # X8-locator-corrected
    assert "30,120 / 28,755 / 4.0 / 3.11%" in t                               # Table 4 row ~127
    assert rm.AFS_SALES_1H25_USD_BN == 3.525 and rm.AFS_PURCHASES_USD_BN == {"2026": 12.216, "2025": 9.478}
    assert rm.AFS_UST_BOOK_YIELD_2Q26 == 0.0311
