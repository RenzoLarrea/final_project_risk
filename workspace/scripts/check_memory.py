"""Check that every entry in a memory file carries source, verified_on and status.

Entry = a Markdown bullet (- or *) or a table row. Fields are given either as
`key: value` segments separated by `|` or `;`, or as table columns named
source / verified_on / status. Usage: check_memory.py FILE [FILE...] [--max-age-days N]
"""
import argparse
import re
import sys
from datetime import date

FIELDS = ("source", "verified_on", "status")
STATUSES = {"Unverified", "Verified", "Contradicted", "Superseded"}
_SEPARATOR = re.compile(r"^\|?[\s:\-|]+\|?$")


def _cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def _kv_fields(text):
    out = {}
    for seg in re.split(r"[|;]", text):
        key, sep, val = seg.partition(":")
        key = key.strip().lstrip("-* ").strip()
        if sep and key in FIELDS:
            out[key] = val.strip()
    return out


def _validate(label, fields, max_age_days, today):
    problems = []
    for name in FIELDS:
        if not fields.get(name):
            problems.append(f"{label}: missing {name}")
    status = fields.get("status")
    if status and status not in STATUSES:
        problems.append(f"{label}: invalid status '{status}'")
    raw = fields.get("verified_on")
    if raw:
        try:
            age = (today - date.fromisoformat(raw)).days
        except ValueError:
            problems.append(f"{label}: bad verified_on '{raw}'")
        else:
            if age > max_age_days:
                problems.append(f"{label}: stale, verified {age} days ago (max {max_age_days})")
    return problems


def check_file(path, max_age_days, today):
    lines = open(path, encoding="utf-8").read().splitlines()
    problems = []
    header = None
    for n, line in enumerate(lines, 1):
        s = line.strip()
        label = f"{path}:{n}"
        if s.startswith("|"):
            if _SEPARATOR.match(s):
                continue
            nxt = lines[n].strip() if n < len(lines) else ""
            if _SEPARATOR.match(nxt) and nxt.startswith("|"):
                header = [c.lower() for c in _cells(s)]
                continue
            fields = _kv_fields(s)
            if header:
                cells = _cells(s)
                for col, val in zip(header, cells):
                    if col in FIELDS and val:
                        fields.setdefault(col, val)
            problems += _validate(label, fields, max_age_days, today)
        else:
            header = None
            if re.match(r"[-*]\s", s):
                problems += _validate(label, _kv_fields(s), max_age_days, today)
    return problems


def check_gate_log(path):
    """Every gate-log row marked approved must also record 'consolidated: <date or note>'."""
    problems = []
    for n, line in enumerate(open(path, encoding="utf-8").read().splitlines(), 1):
        cells = _cells(line) if line.strip().startswith("|") else []
        if len(cells) >= 3 and re.fullmatch(r"S\d", cells[0]):
            outcome = cells[2].lower()
            done = re.search(r"consolidated:\s*(?!pending)\S", outcome)
            if "approved" in outcome and not done:
                problems.append(f"{path}:{n}: stage {cells[0]} approved without 'consolidated:' entry")
    return problems


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--max-age-days", type=int, default=30)
    args = ap.parse_args(argv)
    problems = []
    for f in args.files:
        if f.endswith("global_plan.md"):
            problems += check_gate_log(f)  # a log, not source/status entries
        else:
            problems += check_file(f, args.max_age_days, date.today())
    for p in problems:
        print(p)
    if problems:
        sys.exit(1)
    print("memory check: no problems")


if __name__ == "__main__":
    main()
