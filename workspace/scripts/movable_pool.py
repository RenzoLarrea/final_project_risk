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
- The buffer is a proxy, not HQLA: it is built from CSV rows (reserves,
  tbill, treasury, mbs, htm, afs) at fair value with no haircuts and
  includes non-HQLA AFS/HTM lines. The numerator excludes maturing and new
  money and includes agencies. The share is therefore provisional until the
  LCR disclosure HQLA total is available (buffer_basis flags this).
- Unknown categories, missing columns and negative amounts raise ValueError.
- below_threshold = share < 0.10 (stop trigger, spec 10a.1).
"""
import csv

THRESHOLD = 0.10
MOVABLE = ("reserves", "tbill", "treasury")
ALLOWED = {"reserves", "tbill", "treasury", "mbs", "other_hqla", "htm", "afs"}
BUFFER = MOVABLE + ("mbs", "htm", "afs")


def movable_pool(snapshot_csv: str) -> dict:
    totals: dict[str, float] = {}
    with open(snapshot_csv, newline="") as f:
        reader = csv.DictReader(f)
        missing = {"amount_usd_bn", "category"} - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"missing columns: {sorted(missing)}")
        for row in reader:
            cat = row["category"].strip()
            if cat not in ALLOWED:
                raise ValueError(f"unknown category: {cat!r}")
            amt = float(row["amount_usd_bn"])
            if amt < 0:
                raise ValueError(f"negative amount: {amt} ({cat})")
            totals[cat] = totals.get(cat, 0.0) + amt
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
            "share": share, "buffer_basis": "proxy_csv_rows_not_HQLA", "below_threshold": share < THRESHOLD}
