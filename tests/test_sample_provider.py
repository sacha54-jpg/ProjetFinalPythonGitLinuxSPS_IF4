"""Tests of the offline sample provider."""

import pandas as pd
import pytest

from data.sample_provider import load_sample_prices
from data.schema import CANONICAL_COLUMNS


def test_load_returns_canonical_rows(tmp_path, misaligned_long):
    path = tmp_path / "sample.csv"
    misaligned_long.to_csv(path, index=False)

    rows = load_sample_prices(path)

    assert rows.columns.tolist() == CANONICAL_COLUMNS
    assert rows["date"].iloc[0] == pd.Timestamp("2026-01-05")
    assert rows["adj_close"].tolist() == misaligned_long["adj_close"].tolist()


def test_missing_column_raises_value_error(tmp_path, misaligned_long):
    path = tmp_path / "sample.csv"
    misaligned_long.drop(columns="volume").to_csv(path, index=False)

    with pytest.raises(ValueError, match="volume"):
        load_sample_prices(path)
