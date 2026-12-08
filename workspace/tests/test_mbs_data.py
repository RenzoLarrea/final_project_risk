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
        mbs_data.mortgage_rate("1990-01-01")


def test_all_replay_dates_available():
    for d in ["2022-12-30", "2023-02-28", "2023-03-31", "2025-12-31", "2026-02-27", "2026-06-30"]:
        assert mbs_data.mbb_close(d) > 0
        assert mbs_data.mortgage_rate(d) > 0
