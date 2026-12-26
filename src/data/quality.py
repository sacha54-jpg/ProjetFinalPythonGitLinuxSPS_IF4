"""Quality checks: remove unusable rows and report what was removed."""

from dataclasses import dataclass, field

import pandas as pd

from data.schema import CANONICAL_COLUMNS, PRICE_COLUMNS


@dataclass
class QualityReport:
    """Number of rows before and after cleaning, with the reason of each removal."""

    rows_in: int
    rows_out: int
    duplicates_removed: int = 0
    invalid_prices_removed: int = 0
    missing_prices_removed: int = 0
    warnings: list[str] = field(default_factory=list)


def clean_prices(frame: pd.DataFrame) -> tuple[pd.DataFrame, QualityReport]:
    """Remove duplicate rows, missing adjusted prices and prices <= 0."""
    missing_columns = [column for column in CANONICAL_COLUMNS if column not in frame.columns]
    if missing_columns:
        raise ValueError(f"Missing columns: {', '.join(missing_columns)}")

    unique = frame.drop_duplicates(subset=["date", "ticker"], keep="last")
    priced = unique.dropna(subset=["adj_close"])
    valid = priced[~(priced[PRICE_COLUMNS] <= 0).any(axis="columns")]

    report = QualityReport(
        rows_in=len(frame),
        rows_out=len(valid),
        duplicates_removed=len(frame) - len(unique),
        missing_prices_removed=len(unique) - len(priced),
        invalid_prices_removed=len(priced) - len(valid),
    )
    if report.duplicates_removed:
        report.warnings.append(f"{report.duplicates_removed} duplicate date/ticker row(s) removed")
    if report.missing_prices_removed:
        report.warnings.append(f"{report.missing_prices_removed} row(s) without price removed")
    if report.invalid_prices_removed:
        report.warnings.append(f"{report.invalid_prices_removed} row(s) with a price <= 0 removed")
    return valid.reset_index(drop=True), report
