import pytest
import pandas as pd
from pipeline.extract import extract
from pipeline.transform import transform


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
