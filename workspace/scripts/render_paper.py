"""Replace {{key}} (or {{key:fmt}}) tokens in docs/paper/paper.md with values from paper_numbers.csv.

Usage: render_paper.py [SRC_MD] [DST_MD] [NUMBERS_CSV]
Defaults: docs/paper/paper.md -> docs/paper/build/paper.md, workspace/outputs/paper_numbers.csv.
An unknown key stops the run with KeyError and writes nothing. Keys never used are listed in
<DST dir>/unused_keys.txt and counted on stdout. Zero tokens is fine. Custom (formatting only).
"""
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from paper_numbers import fmt_value  # noqa: E402

TOKEN = re.compile(r"\{\{\s*([A-Za-z0-9_.\-]+)\s*(?::\s*(-?[a-z]+\d))?\s*\}\}")


def load_registry(path):
    with open(path, newline="", encoding="utf-8") as f:
        return {r["key"]: r for r in csv.DictReader(f)}


def render_text(text, registry):
    used = set()

    def sub(m):
        key, fmt = m.group(1), m.group(2)
        if key not in registry:
            raise KeyError(f"unknown paper number key: {key}")
        used.add(key)
        r = registry[key]
        if fmt is None:
            return r["formatted"]
        return fmt_value(float(r["value"]) if r["value"] != "" else float("nan"), fmt)

    return TOKEN.sub(sub, text), used


def render_file(src, dst, numbers_csv):
    src, dst = Path(src), Path(dst)
    reg = load_registry(numbers_csv)
    out, used = render_text(src.read_text(encoding="utf-8"), reg)   # raises before anything is written
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(out, encoding="utf-8")
    unused = sorted(set(reg) - used)
    (dst.parent / "unused_keys.txt").write_text("\n".join(unused) + "\n", encoding="utf-8")
    return unused


if __name__ == "__main__":
    a = sys.argv[1:]
    src = Path(a[0]) if a else ROOT / "docs" / "paper" / "paper.md"
    dst = Path(a[1]) if len(a) > 1 else ROOT / "docs" / "paper" / "build" / "paper.md"
    csv_path = Path(a[2]) if len(a) > 2 else ROOT / "workspace" / "outputs" / "paper_numbers.csv"
    unused = render_file(src, dst, csv_path)
    n = len(load_registry(csv_path))
    print(f"wrote {dst}; {n - len(unused)} of {n} keys used, {len(unused)} unused (list in "
          f"{dst.parent / 'unused_keys.txt'})")
