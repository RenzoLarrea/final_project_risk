"""Treasury par yield curve loading and Basel IRRBB interest rate shocks.

Shock formulas: BCBS Basel Framework SRP31.91 (parameterisation) and SRP31.92
(worked examples), https://www.bis.org/basel_framework/chapter/SRP/31.htm?inforce=20260101&published=20240716
(retrieved 2026-12-06). Shock sizes (USD parallel 200bp, short 300bp, long 225bp)
are SRP31.90 Table 2 and are passed in by the caller via `sizes`.

With t the tenor in years and x = 4 (SRP31.91 footnote 8), s(t) = exp(-t / x):
  parallel_up/down : +/- R_parallel
  short_up/down    : +/- R_short * s(t)
  long (internal)  :     R_long  * (1 - s(t))
  steepener        : -0.65 * R_short * s(t) + 0.90 * R_long * (1 - s(t))
  flattener        : +0.80 * R_short * s(t) - 0.60 * R_long * (1 - s(t))
Check (SRP31.92, t = 3.5y, 100bp): s = 0.417, steepener +25.4bp, flattener -1.6bp.
The paper applies the formula at each curve tenor rather than at the 19 bucket
midpoints. No post-shock floor is applied (SRP31.93 allows a floor <= 0).
"""
from pathlib import Path

import numpy as np
import pandas as pd

DATA_DIR = Path(__file__).resolve().parents[2] / "inputs" / "market_data"
DECAY_X = 4.0

_TENORS = {
    "1 Mo": 1 / 12, "1.5 Month": 1.5 / 12, "2 Mo": 2 / 12, "3 Mo": 0.25,
    "4 Mo": 4 / 12, "6 Mo": 0.5, "1 Yr": 1.0, "2 Yr": 2.0, "3 Yr": 3.0,
    "5 Yr": 5.0, "7 Yr": 7.0, "10 Yr": 10.0, "20 Yr": 20.0, "30 Yr": 30.0,
}
SCENARIOS = ("parallel_up", "parallel_down", "steepener", "flattener",
             "short_up", "short_down")


def load_curve(date: str) -> pd.Series:
    """Treasury par yield curve for `date` (YYYY-MM-DD): maturity in years -> decimal yield."""
    d = pd.Timestamp(date)
    path = DATA_DIR / f"treasury_par_yield_{d.year}.csv"
    if not path.exists():
        raise FileNotFoundError(f"no Treasury file for year {d.year}: {path}")
    df = pd.read_csv(path)
    df["Date"] = pd.to_datetime(df["Date"], format="%m/%d/%Y")
    row = df[df["Date"] == d]
    if row.empty:
        raise ValueError(f"no Treasury curve for {date} (non-business day or outside downloaded range)")
    r = row.iloc[0].drop("Date").astype(float).dropna()
    s = pd.Series(r.values / 100.0, index=[_TENORS[c] for c in r.index], name=date)
    return s.sort_index()


def apply_shock(curve: pd.Series, scenario: str, sizes: dict) -> pd.Series:
    """Return curve shifted by the Basel scenario. `sizes` keys: parallel, short, long (decimal)."""
    if scenario not in SCENARIOS:
        raise ValueError(f"unknown scenario {scenario!r}; expected one of {SCENARIOS}")
    t = curve.index.to_numpy(dtype=float)
    s = np.exp(-t / DECAY_X)
    short, long_ = sizes["short"] * s, sizes["long"] * (1 - s)
    if scenario == "parallel_up":
        d = np.full_like(t, sizes["parallel"])
    elif scenario == "parallel_down":
        d = np.full_like(t, -sizes["parallel"])
    elif scenario == "short_up":
        d = short
    elif scenario == "short_down":
        d = -short
    elif scenario == "steepener":
        d = -0.65 * short + 0.90 * long_
    else:  # flattener
        d = 0.80 * short - 0.60 * long_
    return curve + d
