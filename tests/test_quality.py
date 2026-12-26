"""Tests of each cleaning rule."""

import pandas as pd
import pytest
from conftest import make_long

from data.quality import clean_prices


def test_clean_rows_are_unchanged(misaligned_long):
    cleaned, report = clean_prices(misaligned_long)

    pd.testing.assert_frame_equal(cleaned, misaligned_long)
    assert report.rows_in == report.rows_out == 10
    assert report.warnings == []


def test_duplicates_keep_the_last_row():
    frame = make_long([("2026-01-05", "MAR", 50.0), ("2026-01-05", "MAR", 51.0)])

    cleaned, report = clean_prices(frame)

    assert cleaned["adj_close"].tolist() == [51.0]
    assert report.duplicates_removed == 1


def test_same_date_for_two_tickers_is_not_a_duplicate():
    frame = make_long([("2026-01-05", "MAR", 50.0), ("2026-01-05", "ABNB", 100.0)])

    cleaned, report = clean_prices(frame)

    assert len(cleaned) == 2
    assert report.duplicates_removed == 0


def test_missing_prices_are_removed():
    frame = make_long([("2026-01-05", "MAR", 50.0), ("2026-01-06", "MAR", float("nan"))])

    cleaned, report = clean_prices(frame)

    assert cleaned["adj_close"].tolist() == [50.0]
    assert report.missing_prices_removed == 1
    assert report.invalid_prices_removed == 0


@pytest.mark.parametrize("price", [0.0, -5.0])
def test_non_positive_prices_are_removed(price):
    frame = make_long([("2026-01-05", "MAR", 50.0), ("2026-01-06", "MAR", price)])

    cleaned, report = clean_prices(frame)

    assert cleaned["adj_close"].tolist() == [50.0]
    assert report.invalid_prices_removed == 1


def test_report_counts_every_removal():
    frame = make_long(
        [
            ("2026-01-05", "MAR", 50.0),
            ("2026-01-05", "MAR", 51.0),
            ("2026-01-06", "MAR", float("nan")),
            ("2026-01-07", "MAR", 0.0),
        ]
    )

    _, report = clean_prices(frame)

    assert (report.rows_in, report.rows_out) == (4, 1)
    assert len(report.warnings) == 3


def test_missing_column_raises_value_error(misaligned_long):
    with pytest.raises(ValueError, match="adj_close"):
        clean_prices(misaligned_long.drop(columns="adj_close"))
