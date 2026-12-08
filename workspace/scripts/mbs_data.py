"""Market data loaders for the MBS extension: FRED 30y mortgage rate and iShares MBB closes.

Sources (retrieved 2026-12-07, see inputs/SOURCES.md):
  fred_MORTGAGE30US.csv  FRED series MORTGAGE30US (Freddie Mac PMMS, weekly, percent)
  mbb_daily.csv          iShares MBS ETF (MBB) daily closes, Stooq export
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


def mortgage_rate(date: str) -> float:
    """FRED MORTGAGE30US as a decimal (percent / 100), last weekly value on or before `date`."""
    return _on_or_before(_load("fred_MORTGAGE30US.csv", None), date, "MORTGAGE30US") / 100.0


def mbb_close(date: str) -> float:
    """MBB close (USD per share), last trading day on or before `date`."""
    return _on_or_before(_load("mbb_daily.csv", "Close"), date, "MBB close")
