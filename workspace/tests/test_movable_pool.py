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
    assert 0 < r["share"] < 1
