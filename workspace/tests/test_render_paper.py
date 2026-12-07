"""Tests for render_paper.py: token replacement, loud failure on unknown keys, unused-key report."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "workspace" / "scripts"))
import render_paper as rp

CSV = "key,value,formatted,source_file,selector,column\n" \
      "a.income,2.3330020034,2.333,f.csv,x=1,income\n" \
      "a.rate,-0.0731,-0.073,f.csv,x=2,rate\n" \
      "a.unused,1.0,1.000,f.csv,x=3,u\n"


def test_replaces_tokens(tmp_path):
    reg = rp.load_registry(_w(tmp_path, CSV))
    out, used = rp.render_text("Income \\${{a.income}} bn, spaced {{ a.rate }}.", reg)
    assert out == "Income \\$2.333 bn, spaced -0.073."
    assert used == {"a.income", "a.rate"}


def test_format_override(tmp_path):
    reg = rp.load_registry(_w(tmp_path, CSV))
    out, _ = rp.render_text("{{a.income:d2}} / {{a.rate:-d3}} / {{a.rate:pct1}}", reg)
    assert out == "2.33 / 0.073 / -7.3"


def test_unknown_key_fails_loudly(tmp_path):
    reg = rp.load_registry(_w(tmp_path, CSV))
    with pytest.raises(KeyError, match="a.missing"):
        rp.render_text("x {{a.missing}} y", reg)


def test_zero_tokens_ok_and_text_unchanged(tmp_path):
    reg = rp.load_registry(_w(tmp_path, CSV))
    text = "No tokens $$\\frac{a}{b}$$ and {braces} here.\n"
    out, used = rp.render_text(text, reg)
    assert out == text and used == set()


def test_round_trip_file(tmp_path):
    csv = _w(tmp_path, CSV)
    src = tmp_path / "paper.md"
    src.write_text("# T\n\nIncome {{a.income}}.\n", encoding="utf-8")
    dst = tmp_path / "build" / "paper.md"
    unused = rp.render_file(src, dst, csv)
    assert dst.read_text(encoding="utf-8") == "# T\n\nIncome 2.333.\n"
    assert unused == ["a.rate", "a.unused"]
    assert "a.rate" in (tmp_path / "build" / "unused_keys.txt").read_text()


def test_unknown_key_leaves_no_output(tmp_path):
    csv = _w(tmp_path, CSV)
    src = tmp_path / "paper.md"
    src.write_text("{{nope}}", encoding="utf-8")
    dst = tmp_path / "build" / "paper.md"
    with pytest.raises(KeyError):
        rp.render_file(src, dst, csv)
    assert not dst.exists()


def _w(tmp, text):
    p = tmp / "paper_numbers.csv"
    p.write_text(text, encoding="utf-8")
    return p
