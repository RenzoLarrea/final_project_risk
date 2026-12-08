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
