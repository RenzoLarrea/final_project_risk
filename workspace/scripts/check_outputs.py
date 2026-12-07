"""Check that every file in workspace/outputs has a row in MANIFEST.md and vice versa.

Usage: check_outputs.py [OUTPUT_DIR]
A row is a table line whose first cell is a file name. Each row must also name a
command (column 'command') and a producer (column 'produced by').
"""
import sys
from pathlib import Path

SUFFIXES = {".csv", ".png", ".xlsx", ".pdf", ".json"}


def check_outputs(out_dir):
    out = Path(out_dir)
    manifest = out / "MANIFEST.md"
    if not manifest.exists():
        return [f"{manifest}: missing"]
    header, rows = None, {}
    for line in manifest.read_text(encoding="utf-8").splitlines():
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cells[0].lower() == "file":
            header = [c.lower() for c in cells]
        elif header and not set(cells[0]) <= set("-: "):
            rows[cells[0]] = dict(zip(header, cells))
    problems = []
    files = {p.name for p in out.iterdir() if p.suffix in SUFFIXES}
    for f in sorted(files - rows.keys()):
        problems.append(f"{f}: no manifest row")
    root = out.resolve().parents[1]  # rows named like docs/x.md are paths from the repo root
    for f in sorted(rows.keys() - files):
        if "/" in f and (root / f).exists():
            continue
        problems.append(f"{f}: manifest row but no file")
    for f, r in rows.items():
        for col in ("produced by", "command", "inputs", "what it shows"):
            if not r.get(col):
                problems.append(f"{f}: empty '{col}'")
    return problems


if __name__ == "__main__":
    d = sys.argv[1] if len(sys.argv) > 1 else "workspace/outputs"
    probs = check_outputs(d)
    print("\n".join(probs) if probs else "output check: no problems")
    sys.exit(1 if probs else 0)
