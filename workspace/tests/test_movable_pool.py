import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from movable_pool import movable_pool  # noqa: E402

HDR = "item,amount_usd_bn,category,source,page\n"


def _csv(tmp_path, rows):
    p = tmp_path / "s.csv"
    p.write_text(HDR + "".join(f"{i},{a},{c},src,1\n" for i, a, c in rows))
    return str(p)


def test_share_025(tmp_path):
    r = movable_pool(_csv(tmp_path, [("r", 10, "reserves"), ("t", 15, "treasury"),
                                     ("m", 50, "mbs"), ("h", 25, "htm")]))
    assert r["buffer_usd_bn"] == pytest.approx(100)
    assert r["movable_usd_bn"] == pytest.approx(25)
    assert r["share"] == pytest.approx(0.25)
    assert r["below_threshold"] is False


def test_share_005_below(tmp_path):
    r = movable_pool(_csv(tmp_path, [("r", 2, "reserves"), ("b", 3, "tbill"),
                                     ("m", 95, "mbs")]))
    assert r["share"] == pytest.approx(0.05)
    assert r["below_threshold"] is True


def test_other_hqla_proxy_not_double_counted(tmp_path):
    r = movable_pool(_csv(tmp_path, [("r", 10, "reserves"), ("t", 10, "treasury"),
                                     ("p", 500, "other_hqla")]))
    assert r["buffer_usd_bn"] == pytest.approx(20)


def test_empty_raises(tmp_path):
    with pytest.raises(ValueError):
        movable_pool(_csv(tmp_path, []))


def test_missing_category_raises(tmp_path):
    with pytest.raises(ValueError):
        movable_pool(_csv(tmp_path, [("m", 5, "mbs")]))


def test_zero_buffer_raises(tmp_path):
    with pytest.raises(ValueError):
        movable_pool(_csv(tmp_path, [("r", 0, "reserves"), ("t", 0, "treasury")]))


def test_real_csv_loads():
    p = Path(__file__).resolve().parents[1] / "outputs" / "usb_snapshot_2025-12-31.csv"
    r = movable_pool(str(p))
    assert r["movable_usd_bn"] == pytest.approx(67.976)
    assert r["buffer_usd_bn"] == pytest.approx(197.123)
    assert r["share"] == pytest.approx(0.345, abs=1e-3)
    assert r["buffer_basis"] == "proxy_csv_rows_not_HQLA"


def test_htm_treasury_not_movable(tmp_path):
    r = movable_pool(_csv(tmp_path, [("r", 10, "reserves"), ("t", 10, "treasury"),
                                     ("h", 80, "htm")]))
    assert r["movable_usd_bn"] == pytest.approx(20)


def test_tbill_and_treasury_both(tmp_path):
    r = movable_pool(_csv(tmp_path, [("r", 5, "reserves"), ("b", 3, "tbill"),
                                     ("t", 2, "treasury"), ("m", 90, "mbs")]))
    assert r["movable_usd_bn"] == pytest.approx(10)


def test_boundary_exactly_ten_percent(tmp_path):
    r = movable_pool(_csv(tmp_path, [("r", 5, "reserves"), ("t", 5, "treasury"),
                                     ("m", 90, "mbs")]))
    assert r["share"] == pytest.approx(0.10)
    assert r["below_threshold"] is False


def test_unknown_category_raises(tmp_path):
    with pytest.raises(ValueError, match="Treasury"):
        movable_pool(_csv(tmp_path, [("r", 5, "reserves"), ("t", 5, "Treasury")]))


def test_missing_columns_raises(tmp_path):
    p = tmp_path / "x.csv"
    p.write_text("item,amount\na,1\n")
    with pytest.raises(ValueError, match="missing columns"):
        movable_pool(str(p))


def test_negative_amount_raises(tmp_path):
    with pytest.raises(ValueError, match="negative"):
        movable_pool(_csv(tmp_path, [("r", -5, "reserves"), ("t", 5, "treasury")]))
