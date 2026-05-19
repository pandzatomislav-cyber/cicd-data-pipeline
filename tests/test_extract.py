import pytest
from pipeline.extract import extract, generate_market_data


def test_extract_returns_dataframe():
    df = extract()
    assert df is not None
    assert len(df) > 0


def test_extract_has_required_columns():
    df = extract()
    required = {"date", "ticker", "open", "high", "low", "close", "volume"}
    assert required.issubset(set(df.columns))


def test_extract_no_nulls():
    df = extract()
    assert df.isnull().sum().sum() == 0


def test_high_always_gte_low():
    df = extract()
    assert (df["high"] >= df["low"]).all()


def test_volume_positive():
    df = extract()
    assert (df["volume"] > 0).all()


def test_custom_ticker():
    df = generate_market_data(ticker="TEST", days=30)
    assert (df["ticker"] == "TEST").all()
