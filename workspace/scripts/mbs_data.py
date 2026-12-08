"""Market data loaders for the MBS extension: FRED 30y mortgage rate and iShares MBB closes.

Sources (retrieved 2026-12-07, see inputs/SOURCES.md):
  fred_MORTGAGE30US.csv  FRED series MORTGAGE30US (Freddie Mac PMMS, weekly, percent)
  mbb_daily_yahoo.csv    iShares MBS ETF (MBB) daily prices, raw Yahoo export (manual download):
                         BOM, newest first, padded headers, d-Mon-yy dates, interleaved dividend rows;
                         the unadjusted 'Close' column is used (never 'Adj Close')
Lookup rule (custom, plan review focus 3): the value on the last observation on or
before `date`; ValueError if that observation is more than MAX_GAP_DAYS calendar
days earlier (or none exists).
"""
from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).resolve().parents[2] / "inputs" / "market_data"
MAX_GAP_DAYS = 7


def _on_or_before(series: pd.Series, date: str, name: str) -> float:
    d = pd.Timestamp(date)
    s = series[series.index <= d]
    if s.empty or (d - s.index[-1]).days > MAX_GAP_DAYS:
        raise ValueError(f"no {name} observation within {MAX_GAP_DAYS} days on or before {date}")
    return float(s.iloc[-1])


def _load(fname: str, value_col: str | None) -> pd.Series:
    df = pd.read_csv(DATA_DIR / fname)
    idx = pd.to_datetime(df.iloc[:, 0])
    col = df[value_col] if value_col else df.iloc[:, 1]
    s = pd.to_numeric(col, errors="coerce")
    s.index = idx
    return s.dropna().sort_index()


MBB_FILE = "mbb_daily_yahoo.csv"


def _load_mbb_close() -> pd.Series:
    """Parse the raw Yahoo export: strip BOM/header spaces, drop dividend rows, sort ascending."""
    df = pd.read_csv(DATA_DIR / MBB_FILE, encoding="utf-8-sig", skipinitialspace=True)
    df.columns = [c.strip() for c in df.columns]
    df["Date"] = df["Date"].astype(str).str.strip()
    idx = pd.to_datetime(df["Date"], format="%d-%b-%y", errors="coerce")
    close = pd.to_numeric(df["Close"], errors="coerce")  # dividend rows have no Close
    s = pd.Series(close.to_numpy(), index=idx)
    return s[s.index.notna()].dropna().sort_index()


def mortgage_rate(date: str) -> float:
    """FRED MORTGAGE30US as a decimal (percent / 100), last weekly value on or before `date`."""
    return _on_or_before(_load("fred_MORTGAGE30US.csv", None), date, "MORTGAGE30US") / 100.0


def mbb_close(date: str) -> float:
    """MBB close (USD per share), last trading day on or before `date`."""
    return _on_or_before(_load_mbb_close(), date, "MBB close")


def mbb_dividends() -> pd.Series:
    """MBB cash distributions (USD per share), indexed by ex-date, from the interleaved 'x.xxx Dividend' rows of the raw export."""
    df = pd.read_csv(DATA_DIR / MBB_FILE, encoding="utf-8-sig", skipinitialspace=True, dtype=str)
    df.columns = [c.strip() for c in df.columns]
    txt = df.iloc[:, 1].astype(str)
    m = txt.str.extract(r"^\s*([0-9.]+)\s+Dividend\s*$")[0]
    idx = pd.to_datetime(df["Date"].astype(str).str.strip(), format="%d-%b-%y", errors="coerce")
    s = pd.Series(pd.to_numeric(m, errors="coerce").to_numpy(), index=idx)
    return s[s.index.notna()].dropna().sort_index()


def dividends_between(start: str, end: str) -> float:
    """Sum of MBB distributions per share with ex-date in (start, end]."""
    d = mbb_dividends()
    return float(d[(d.index > pd.Timestamp(start)) & (d.index <= pd.Timestamp(end))].sum())
