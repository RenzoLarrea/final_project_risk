"""Movable pool and buffer from a balance-sheet snapshot CSV (spec 10a.1).

Columns: item, amount_usd_bn, category, source, page.
Categories: reserves | tbill | treasury | mbs | other_hqla | htm | afs.

Rules (each row has exactly one category, so no row is counted twice):
- Movable = reserves + tbill + treasury. A 'treasury' row is an AFS Treasury
  line (the real CSV labels HTM Treasuries 'htm' and other AFS 'afs'), so
  HTM Treasuries stay fixed.
- Buffer = reserves + tbill + treasury + mbs + htm + afs (all given rows
  except other_hqla). HTM and MBS are in the buffer but not movable.
- other_hqla is excluded from the buffer: in the real snapshot it is a
  liquidity-table proxy that overlaps the AFS/HTM lines; adding it would
  double count. Total HQLA from the LCR disclosure was unavailable.
- ValueError if reserves or both of tbill/treasury are absent, or the
  buffer is zero or the file has no rows.
- below_threshold = share < 0.10 (stop trigger, spec 10a.1).
"""
import csv

THRESHOLD = 0.10
MOVABLE = ("reserves", "tbill", "treasury")
BUFFER = MOVABLE + ("mbs", "htm", "afs")


def movable_pool(snapshot_csv: str) -> dict:
    totals: dict[str, float] = {}
    with open(snapshot_csv, newline="") as f:
        for row in csv.DictReader(f):
            cat = row["category"].strip()
            totals[cat] = totals.get(cat, 0.0) + float(row["amount_usd_bn"])
    if not totals:
        raise ValueError("snapshot has no rows")
    if "reserves" not in totals:
        raise ValueError("required category missing: reserves")
    if "tbill" not in totals and "treasury" not in totals:
        raise ValueError("required category missing: tbill or treasury")
    buffer_ = sum(totals.get(c, 0.0) for c in BUFFER)
    if buffer_ <= 0:
        raise ValueError("buffer is zero")
    movable = sum(totals.get(c, 0.0) for c in MOVABLE)
    share = movable / buffer_
    return {"buffer_usd_bn": buffer_, "movable_usd_bn": movable,
            "share": share, "below_threshold": share < THRESHOLD}
