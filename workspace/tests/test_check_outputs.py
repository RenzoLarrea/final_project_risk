import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import check_outputs

HEAD = "| file | produced by | command | inputs | what it shows |\n|---|---|---|---|---|\n"


def make(tmp_path, rows, files):
    (tmp_path / "MANIFEST.md").write_text(HEAD + rows)
    for f in files:
        (tmp_path / f).write_text("x")


def test_clean(tmp_path):
    make(tmp_path, "| a.csv | s.py | make all | in.csv | shows a |\n", ["a.csv"])
    assert check_outputs.check_outputs(tmp_path) == []


def test_file_without_row_and_row_without_file(tmp_path):
    make(tmp_path, "| a.csv | s.py | make all | in.csv | shows a |\n", ["b.csv"])
    probs = check_outputs.check_outputs(tmp_path)
    assert any("b.csv: no manifest row" in p for p in probs)
    assert any("a.csv: manifest row but no file" in p for p in probs)


def test_empty_command_flagged(tmp_path):
    make(tmp_path, "| a.csv | s.py |  | in.csv | shows a |\n", ["a.csv"])
    assert any("empty 'command'" in p for p in check_outputs.check_outputs(tmp_path))


def test_missing_manifest(tmp_path):
    assert check_outputs.check_outputs(tmp_path)


def test_path_row_resolved_from_repo_root(tmp_path):
    out = tmp_path / "workspace" / "outputs"
    out.mkdir(parents=True)
    (tmp_path / "docs").mkdir()
    make(out, "| docs/t.md | s.py | make all | in.csv | shows t |\n", [])
    assert any("docs/t.md: manifest row but no file" in p for p in check_outputs.check_outputs(out))
    (tmp_path / "docs" / "t.md").write_text("x")
    assert check_outputs.check_outputs(out) == []
