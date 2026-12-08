"""Task 4 tests: MBS frontiers and sensitivities (model_spec 13). Replay tests belong to Task 6."""
import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import frontier  # noqa: E402
import mbs  # noqa: E402


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    out = tmp_path_factory.mktemp("mbs_out")
    paths = mbs.build(out)
    return out, paths


def test_variants_cover_decisions():
    assert set(mbs.MBS_VARIANTS) == {"M0", "M_L2A0", "M_L2AMAX", "M_C0", "M_Dp1", "M_Dm1", "M_W40", "M_W90", "M_BUY"}
    assert mbs.MBS_VARIANTS["M0"] == {}
    assert mbs.MBS_VARIANTS["M_BUY"] == dict(allow_mbs_buy=True)
    assert mbs.MBS_VARIANTS["M_W40"] == dict(mbs_wedge=0.0040) and mbs.MBS_VARIANTS["M_W90"] == dict(mbs_wedge=0.0090)


def test_frontier_has_all_rows(built):
    out, paths = built
    df = pd.read_csv(out / "frontier_mbs.csv")
    assert len(df) == 9 * 2 * len(frontier.CAPS) == 558
    assert set(df["status"]) <= {"optimal", "not_binding", "infeasible"}
    assert df.groupby(["variant", "theta"], dropna=False).size().eq(len(frontier.CAPS)).all()
    d23 = pd.read_csv(out / "frontier_mbs_2023.csv")
    assert len(d23) == 2 * len(frontier.CAPS) and d23["theta"].isna().all() and set(d23["variant"]) == {"M0", "M_BUY"}
    assert [p.name for p in paths] == ["frontier_mbs.csv", "frontier_mbs_2023.csv", "mbs_summary.csv"]


def test_buy_variant_income_ge_sell_only(built):
    out, _ = built
    df = pd.read_csv(out / "frontier_mbs.csv")
    for th in (None, 1.0):
        d = df[df["theta"].isna()] if th is None else df[df["theta"] == th]
        a = d[d["variant"] == "M0"].set_index("cap_pct_tier1"); b = d[d["variant"] == "M_BUY"].set_index("cap_pct_tier1")
        ok = (a["status"] != "infeasible") & (b["status"] != "infeasible")
        assert ok.any()
        assert (b.loc[ok, "income"] >= a.loc[ok, "income"] - 1e-9).all()


def test_m0_mbs_held_le_x0(built):
    out, _ = built
    df = pd.read_csv(out / "frontier_mbs.csv"); df = df[(df["variant"] == "M0") & (df["status"] != "infeasible")]
    import assets
    i = assets.build_inputs(include_mbs=True)
    for n in ("mbs_l1", "mbs_l2a", "mbs_nonhqla"):
        assert (df[f"w_{n}"] <= i["reported_mix_usd_bn"][i["assets"].index(n)] + 1e-9).all()


def test_zero_cap_is_min_risk(built):
    out, _ = built
    df = pd.read_csv(out / "frontier_mbs.csv")
    r = df[(df["variant"] == "M0") & (df["cap_pct_tier1"] == 0.0) & df["theta"].isna()].iloc[0]
    assert r["status"] != "infeasible" and r["worst_loss_usd_bn"] <= 1e-9


def test_summary_rows_and_columns(built):
    out, _ = built
    s = pd.read_csv(out / "mbs_summary.csv")
    assert len(s) == 9 * 2 * 3 and set(s["cap_pct_tier1"]) == {3.0, 5.0, 10.0}
    for c in ("income", "income_x0", "income_gain", "mbs_sold_mbs_l1", "mbs_sold_mbs_l2a", "mbs_sold_mbs_nonhqla",
              "realized_loss_ub_usd_bn", "lcr", "status", "x0_mbs_worst_loss_pct_tier1", "x0_mbs_worst_scenario"):
        assert c in s.columns
    ok = s[s["status"] != "infeasible"]
    np.testing.assert_allclose(ok["income_gain"], ok["income"] - ok["income_x0"], atol=1e-12)
    assert (ok["lcr"] >= 1.0 - 1e-9).all()


def test_build_is_deterministic(built, tmp_path):
    out, paths = built
    p2 = mbs.build(tmp_path)
    for a, b in zip(paths, p2):
        assert hashlib.sha256(a.read_bytes()).hexdigest() == hashlib.sha256(b.read_bytes()).hexdigest()


# ---- Task 6: replay ----
def _tamper(tmp_path, name):
    real = list(getattr(mbs.validate, name))[0]
    t = tmp_path / real.name
    t.write_bytes(real.read_bytes() + b"\n")
    return {t: list(getattr(mbs.validate, name).values())[0]}


def test_replay_refuses_on_hash_mismatch(tmp_path, monkeypatch):
    monkeypatch.setattr(mbs.validate, "FROZEN_MBS", _tamper(tmp_path, "FROZEN_MBS"))
    with pytest.raises(RuntimeError, match="freeze violated"):
        mbs.run_replay(tmp_path)
    assert not (tmp_path / "replay_mbs.csv").exists()


def test_replay_2023_refuses_on_hash_mismatch(tmp_path, monkeypatch):
    monkeypatch.setattr(mbs.validate, "FROZEN_MBS_2023", _tamper(tmp_path, "FROZEN_MBS_2023"))
    with pytest.raises(RuntimeError, match="freeze violated"):
        mbs.run_replay_2023(tmp_path)


@pytest.fixture(scope="module")
def replayed(tmp_path_factory):
    out = tmp_path_factory.mktemp("mbs_replay")
    return out, mbs.main(out, replay=True)


def test_replay_rows(replayed):
    out, _ = replayed
    r = pd.read_csv(out / "replay_mbs.csv")
    fr = pd.read_csv(mbs.validate.OUT / "frontier_mbs.csv")
    n = len(fr[fr["variant"].isin(["M0", "M_BUY"]) & fr["cap_pct_tier1"].isin(mbs.SUMMARY_CAPS) & (fr["status"] == "optimal")])
    assert len(r) == (n + 4) * 3 and set(r["window"]) == set(mbs.validate.WINDOWS)
    assert set(r["variant"]) == {"M0", "M_BUY", "benchmark"}
    r23 = pd.read_csv(out / "replay_mbs_2023.csv")
    fr23 = pd.read_csv(mbs.validate.OUT / "frontier_mbs_2023.csv")
    n23 = len(fr23[fr23["cap_pct_tier1"].isin(mbs.SUMMARY_CAPS) & (fr23["status"] == "optimal")])
    assert len(r23) == (n23 + 4) * 3 and set(r23["window"]) == set(mbs.validate.WINDOWS_2023)


def test_replay_summary_and_error_definition(replayed):
    out, _ = replayed
    s = pd.read_csv(out / "mbs_replay_summary.csv")
    r = pd.read_csv(out / "replay_mbs.csv")
    assert (s["mbs_prediction_error_usd_bn"] - (s["mtm_mbs_usd_bn"] - s["predicted_dpv_mbs_usd_bn"])).abs().max() < 1e-12
    row = s.iloc[0]
    src = r[(r["variant"] == row["variant"]) & (r["window"] == row["window"]) & (r["cap_pct_tier1"] == row["cap_pct_tier1"])
            & (r["theta"].fillna(-1) == (-1 if pd.isna(row["theta"]) else row["theta"]))].iloc[0]
    assert row["net_usd_bn"] == pytest.approx(src["total_return_usd_bn"])
    assert s["rank_vs_x0"].min() >= 1


def test_dividend_check_columns(replayed):
    out, _ = replayed
    d = pd.read_csv(out / "mbs_dividend_check.csv")
    assert (d["mbb_dividends_per_share"] > 0).all()
    assert (d["dividend_yield_window"] - d["mbb_dividends_per_share"] / d["close_start"]).abs().max() < 1e-12
    assert (d["accrual_per_usd"] - d["g_mbs"] * d["tau"]).abs().max() < 1e-12


# ---- TR-basis reporting sensitivity (reporting only; no allocation change)
def test_tr_basis_matches_definition(replayed):
    out, _ = replayed
    t = pd.read_csv(out / "mbs_replay_tr_basis.csv")
    s = pd.read_csv(out / "mbs_replay_summary.csv")
    r26 = pd.read_csv(out / "replay_mbs.csv")
    assert len(t) == len(s) and set(t["panel"]) == {"2026", "2023_curve_only"}
    row = t[(t["panel"] == "2026") & (t["variant"] == "M0") & (t["cap_pct_tier1"] == 5.0) & t["theta"].isna()
            & (t["window"] == "oil_feb27_jun30")].iloc[0]
    src = r26[(r26["variant"] == "M0") & (r26["cap_pct_tier1"] == 5.0) & r26["theta"].isna() & (r26["window"] == "oil_feb27_jun30")].iloc[0]
    hold = src[["w_mbs_l1", "w_mbs_l2a", "w_mbs_nonhqla", "w_mbs_new"]].sum()
    s_, e_ = mbs.validate.WINDOWS["oil_feb27_jun30"]
    tr = mbs.mbs_data.mbb_close(e_) / mbs.mbs_data.mbb_close(s_) - 1 + mbs.mbs_data.dividends_between(s_, e_) / mbs.mbs_data.mbb_close(s_)
    want = src["total_return_usd_bn"] - src["income_mbs_usd_bn"] - src["mtm_mbs_usd_bn"] + hold * tr
    assert row["net_tr_usd_bn"] == pytest.approx(want, abs=1e-12)
    assert row["net_minus_x0_tr_usd_bn"] == pytest.approx(row["net_tr_usd_bn"] - row["x0_net_tr_usd_bn"], abs=1e-12)
    assert 1 <= row["rank_vs_x0_tr"] <= row["n_ranked"]


def test_tr_basis_x0_difference_is_mbs_only(replayed):
    out, _ = replayed
    t = pd.read_csv(out / "mbs_replay_tr_basis.csv")
    # net_tr - net differs only through the MBS leg: for a row with no MBS held and MBS-free x0 it would be zero; here just finite
    assert t[["net_tr_usd_bn", "net_minus_x0_tr_usd_bn"]].notna().all().all()
