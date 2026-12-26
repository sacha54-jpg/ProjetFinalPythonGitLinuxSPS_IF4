import pandas as pd
import pytest

from analytics.comparison import (
    align_prices,
    to_wide_prices,
)
from config import TICKERS


def test_align_prices_keeps_common_dates(misaligned_long):
    wide = to_wide_prices(misaligned_long)
    aligned, dropped = align_prices(wide)
    assert tuple(aligned.columns) == TICKERS
    assert aligned.index.tolist() == [
        pd.Timestamp("2026-01-06"),
        pd.Timestamp("2026-01-08"),
    ]
    assert dropped == 2
    assert not aligned.isna().any().any()


def test_align_prices_no_common_date(misaligned_long):
    wide = to_wide_prices(misaligned_long)
    incomplete = wide.loc[["2026-01-05", "2026-01-07"]]
    with pytest.raises(ValueError):
        align_prices(incomplete)


def test_align_prices_empty():
    with pytest.raises(ValueError):
        align_prices(pd.DataFrame(columns=TICKERS))
