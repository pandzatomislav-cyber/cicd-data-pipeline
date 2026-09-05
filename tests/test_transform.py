import pytest
import pandas as pd
from pipeline.extract import extract
from pipeline.transform import transform, DataQualityError


@pytest.fixture
def raw_df():
    return extract()


def test_transform_adds_indicators(raw_df):
    df = transform(raw_df)
    for col in ["daily_return", "ma_7", "ma_30", "volatility_30", "trend", "vwap"]:
        assert col in df.columns, f"Missing column: {col}"


def test_transform_removes_nulls(raw_df):
    df = transform(raw_df)
    assert df["ma_30"].isna().sum() == 0


def test_trend_values_valid(raw_df):
    df = transform(raw_df)
    assert set(df["trend"].unique()).issubset({"Bullish", "Bearish", "Neutral"})


def test_row_count_reduced_after_warmup(raw_df):
    df = transform(raw_df)
    assert len(df) < len(raw_df)


def test_vwap_between_low_and_high(raw_df):
    df = transform(raw_df)
    assert (df["vwap"] >= df["low"]).all()
    assert (df["vwap"] <= df["high"]).all()


# ── Regression tests: the quality gate must hold even under `python -O`, ─────
# ── which strips assert statements. Hence DataQualityError, not assert. ──────

def _frame(**overrides):
    base = {
        "date":   [f"2024-01-{d:02d}" for d in range(1, 32)],
        "ticker": "ACME",
        "open":   [100.0] * 31,
        "high":   [101.0] * 31,
        "low":    [99.0] * 31,
        "close":  [100.0] * 31,
        "volume": [1_000_000] * 31,
    }
    base.update(overrides)
    return pd.DataFrame(base)


def test_rejects_null_close():
    df = _frame(close=[None] + [100.0] * 30)
    with pytest.raises(DataQualityError, match="Null values"):
        transform(df)


def test_rejects_high_below_low():
    df = _frame(high=[1.0] * 31, low=[999.0] * 31)
    with pytest.raises(DataQualityError, match="High must be"):
        transform(df)


def test_rejects_non_positive_volume():
    df = _frame(volume=[0] * 31)
    with pytest.raises(DataQualityError, match="Volume must be"):
        transform(df)
