import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "workspace" / "scripts"))
import s4_tables

OUT = ROOT / "workspace" / "outputs"


def parse(md, heading):
    """Rows of the table under `heading` as {first cell: [other cells]}."""
    lines = md.splitlines()
    i = next(k for k, l in enumerate(lines) if l.startswith("###") and heading in l)
    rows = {}
    for l in lines[i + 1:]:
        if l.startswith("###"):
            break
        if l.startswith("|") and not set(l) <= set("|-: "):
            c = [x.strip() for x in l.strip().strip("|").split("|")]
            rows[c[0]] = c[1:]
    return rows


def test_oil_table_equals_csv():
    md = s4_tables.build(OUT)
    rows = parse(md, "2026 oil window")
    d = pd.read_csv(OUT / "replay_results.csv")
    d = d[d.window == "oil_feb27_jun30"]
    cols = ["total_return_usd_bn", "accrued_income_usd_bn", "mtm_change_usd_bn",
            "mtm_rate_effect_usd_bn", "predicted_delta_pv_usd_bn", "prediction_error_usd_bn"]
    for lab in ["all_reserves", "all_bills", "reported_mix", "equal_weight"]:
        r = d[(d.set == "benchmark") & (d.label == lab)].iloc[0]
        got = [float(x) for x in rows[lab]]
        assert got == [round(r[c], 4) for c in cols]
    for cap in (5.0, 15.0):
        r = d[(d.set == "frozen_loss_cap") & (d.cap_pct_tier1 == cap)].iloc[0]
        got = [float(x) for x in rows[f"loss cap {cap:g}% Tier 1"]]
        assert got == [round(r[c], 4) for c in cols]


def test_2023_tables_equal_csv():
    md = s4_tables.build(OUT)
    for head, f in [("curve-only", "replay_2023_results"),
                    ("actual base", "replay_2023_actual_base_results"),
                    ("Union Bank", "replay_2023_actual_with_union_results")]:
        rows = parse(md, head)
        d = pd.read_csv(OUT / f"{f}.csv")
        d = d[d.window == "stress_feb28_mar31"]
        b = d[d.set == "benchmark"]
        assert len(b) == 4
        for _, r in b.iterrows():
            assert float(rows[r.label][0]) == round(r.total_return_usd_bn, 4)
            assert float(rows[r.label][4]) == round(r.predicted_delta_pv_usd_bn, 4)
        c15 = d[d.set.str.startswith("frozen_loss_cap") & (d.cap_pct_tier1 == 15.0)].iloc[0]
        assert float(rows["loss cap 15% Tier 1"][1]) == round(c15.accrued_income_usd_bn, 4)


def test_usb_comparison_rows_equal_csv():
    md = s4_tables.build(OUT)
    rows = parse(md, "USB comparison")
    d = pd.read_csv(OUT / "usb_comparison.csv")
    assert len(rows) - 1 == len(d)  # minus header
    for _, r in d.iterrows():
        cells = rows[r["item"]]
        assert float(cells[1]) == round(r.usb_value, 4)
        if pd.notna(r.model_value):
            assert float(cells[2]) == round(r.model_value, 4)
        else:
            assert cells[2] == "n/a"


def test_captions_name_source_and_dates():
    md = s4_tables.build(OUT)
    assert "replay_results.csv" in md and "2026-02-27" in md and "2026-06-30" in md
    assert "2023-02-28" in md and "2023-03-31" in md and "USD bn" in md
