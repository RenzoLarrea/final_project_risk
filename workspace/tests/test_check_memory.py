import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import check_memory  # noqa: E402

TODAY = date(2026, 12, 6)


def write(tmp_path, text):
    p = tmp_path / "note.md"
    p.write_text(text)
    return str(p)


def test_flags_missing_source(tmp_path):
    p = write(tmp_path, "- LCR floor is 100% | verified_on: 2026-12-01 | status: Verified\n")
    problems = check_memory.check_file(p, 30, TODAY)
    assert len(problems) == 1
    assert "source" in problems[0]


def test_flags_invalid_status(tmp_path):
    p = write(tmp_path, "- X | source: f.pdf p1 | verified_on: 2026-12-01 | status: Maybe\n")
    problems = check_memory.check_file(p, 30, TODAY)
    assert len(problems) == 1
    assert "status" in problems[0]


def test_flags_stale_entry(tmp_path):
    p = write(tmp_path, "- X | source: f.pdf p1 | verified_on: 2026-01-01 | status: Verified\n")
    problems = check_memory.check_file(p, 30, TODAY)
    assert len(problems) == 1
    assert "stale" in problems[0]


def test_passes_complete_entry(tmp_path):
    p = write(
        tmp_path,
        "Header line, not an entry.\n"
        "- X | source: f.pdf p1 | verified_on: 2026-12-01 | status: Verified\n"
        "| rule | value | source | verified_on | status |\n"
        "|---|---|---|---|---|\n"
        "| LCR | 100% | f.pdf p2 | 2026-12-05 | Unverified |\n",
    )
    assert check_memory.check_file(p, 30, TODAY) == []


def test_flags_bad_date_and_table_gap(tmp_path):
    p = write(
        tmp_path,
        "- X | source: s | verified_on: soon | status: Verified\n"
        "| rule | source | verified_on | status |\n"
        "|---|---|---|---|\n"
        "| LCR |  | 2026-12-05 | Verified |\n",
    )
    assert len(check_memory.check_file(p, 30, TODAY)) == 2


def test_template_header_passes_and_appended_row_missing_date_flagged(tmp_path):
    header = (
        "| rule | value | source | verified_on | status |\n"
        "|---|---|---|---|---|\n"
    )
    p = write(tmp_path, header)
    assert check_memory.check_file(p, 30, TODAY) == []
    Path(p).write_text(header + "| LCR | 100% | f.pdf p2 |  | Unverified |\n")
    problems = check_memory.check_file(p, 30, TODAY)
    assert len(problems) == 1
    assert "verified_on" in problems[0]


def test_gate_log_approved_row_needs_consolidation(tmp_path):
    log = (
        "| stage | date | outcome |\n|---|---|---|\n"
        "| S2 | 2026-12-06 | approved by user |\n"
    )
    p = write(tmp_path, log)
    problems = check_memory.check_gate_log(p)
    assert len(problems) == 1 and "S2" in problems[0]
    Path(p).write_text(log.replace("approved by user", "approved by user; consolidated: 2026-12-07"))
    assert check_memory.check_gate_log(p) == []
    Path(p).write_text(log.replace("approved by user", "built, awaiting gate"))
    assert check_memory.check_gate_log(p) == []
