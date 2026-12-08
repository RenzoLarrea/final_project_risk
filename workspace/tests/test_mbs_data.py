"""Tests for the FRED mortgage-rate and MBB price loaders (plan Task 1)."""
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import mbs_data  # noqa: E402


def last_weekly_obs_on_or_before(date: str) -> str:
    df = pd.read_csv(mbs_data.DATA_DIR / "fred_MORTGAGE30US.csv")
    d = pd.to_datetime(df.iloc[:, 0])
    return str(d[d <= pd.Timestamp(date)].max().date())


def test_mortgage_rate_on_or_before_holiday():
    assert mbs_data.mortgage_rate("2025-12-31") == mbs_data.mortgage_rate(
        last_weekly_obs_on_or_before("2025-12-31"))


def test_mortgage_rate_is_decimal():
    assert 0.02 < mbs_data.mortgage_rate("2025-12-31") < 0.10


def test_mbb_close_weekend_uses_prior_day():
    assert mbs_data.mbb_close("2026-02-28") == mbs_data.mbb_close("2026-02-27")


def test_gap_over_7_days_raises():
    with pytest.raises(ValueError):
        mbs_data.mbb_close("1990-01-01")
    with pytest.raises(ValueError):
        mbs_data.mortgage_rate("1960-01-01")  # FRED series starts 1971; MBB starts 2022-12-01


def test_all_replay_dates_available():
    for d in ["2022-12-30", "2023-02-28", "2023-03-31", "2025-12-31", "2026-02-27", "2026-06-30"]:
        assert mbs_data.mbb_close(d) > 0
        assert mbs_data.mortgage_rate(d) > 0


def _raw_mbb():
    df = pd.read_csv(mbs_data.DATA_DIR / mbs_data.MBB_FILE, encoding="utf-8-sig", skipinitialspace=True)
    df.columns = [c.strip() for c in df.columns]
    return df


def test_dividend_row_date_returns_price_row_close():
    df = _raw_mbb()
    div = df[pd.to_numeric(df["Close"], errors="coerce").isna()]
    assert len(div) > 0
    d = pd.to_datetime(div["Date"].iloc[0].strip(), format="%d-%b-%y")
    px = df[df["Date"].str.strip() == div["Date"].iloc[0].strip()]
    px = pd.to_numeric(px["Close"], errors="coerce").dropna()
    if len(px):
        assert mbs_data.mbb_close(str(d.date())) == pytest.approx(float(px.iloc[0]))
    else:  # dividend on a non-trading day: falls back to the prior trading day, a real price
        assert mbs_data.mbb_close(str(d.date())) > 0


def test_close_is_unadjusted_not_adj_close():
    df = _raw_mbb()
    r = df.iloc[0]  # 30-Jun-26 in the committed export
    assert float(r["Close"]) != float(r["Adj Close"])
    assert mbs_data.mbb_close("2026-06-30") == pytest.approx(float(r["Close"]))


def test_series_sorted_ascending_and_start():
    s = mbs_data._load_mbb_close()
    assert s.index.is_monotonic_increasing and str(s.index[0].date()) == "2022-12-01"


def test_dividends_parsed_and_windowed():
    d = mbs_data.mbb_dividends()
    assert len(d) > 30 and (d > 0).all() and d.index.is_monotonic_increasing
    assert d.loc["2022-12-01"] == pytest.approx(0.227)
    assert mbs_data.dividends_between("2025-12-31", "2026-02-27") == pytest.approx(
        d[(d.index > "2025-12-31") & (d.index <= "2026-02-27")].sum())
    assert mbs_data.dividends_between("2025-12-31", "2026-06-30") > mbs_data.dividends_between("2025-12-31", "2026-02-27")
