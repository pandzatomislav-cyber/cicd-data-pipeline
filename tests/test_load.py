import pytest
import os
from pipeline.extract import extract
from pipeline.transform import transform
from pipeline.load import load, validate_output


@pytest.fixture
def enriched_df():
    return transform(extract())


def test_load_creates_db(enriched_df, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    load(enriched_df)
    assert os.path.exists("output/market_data.db")


def test_load_creates_csv(enriched_df, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    load(enriched_df)
    assert os.path.exists("output/market_data.csv")


def test_validate_output_passes(enriched_df, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    load(enriched_df)
    assert validate_output() is True
