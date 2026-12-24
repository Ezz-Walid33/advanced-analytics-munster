"""Read and validate the load-profile worksheet."""

from pathlib import Path

import pandas as pd


class WorkbookFormatError(ValueError):
    """Raised when the load-profile worksheet does not match its expected layout."""


def load_profiles(path: str | Path) -> pd.DataFrame:
    """Load customer readings indexed by timestamp; blank readings remain missing."""
    workbook_path = Path(path)
    header = pd.read_excel(
        workbook_path,
        sheet_name="Load profiles",
        header=None,
        nrows=1,
        engine="openpyxl",
    )
    if header.empty or str(header.iat[0, 0]).strip().lower() != "customer number":
        raise WorkbookFormatError(
            "The 'Load profiles' sheet must start with a 'Customer number' header."
        )

    customer_ids = header.iloc[0, 1:].dropna().tolist()
    if not customer_ids:
        raise WorkbookFormatError("No customer columns were found in the workbook.")

    column_names = [f"customer_{customer_id}" for customer_id in customer_ids]
    if len(set(column_names)) != len(column_names):
        raise WorkbookFormatError("Customer identifiers must be unique.")

    records = pd.read_excel(
        workbook_path,
        sheet_name="Load profiles",
        header=None,
        skiprows=3,
        usecols=list(range(len(customer_ids) + 1)),
        engine="openpyxl",
    )
    if records.empty or records.shape[1] != len(customer_ids) + 1:
        raise WorkbookFormatError(
            "The 'Load profiles' sheet must contain timestamps and one column "
            "for each customer."
        )

    timestamps = pd.to_datetime(records.iloc[:, 0], errors="coerce")
    if timestamps.isna().any():
        raise WorkbookFormatError("Every load-profile data row must have a timestamp.")

    raw_values = records.iloc[:, 1:]
    values = raw_values.apply(pd.to_numeric, errors="coerce")
    if (raw_values.notna() & values.isna()).to_numpy().any():
        raise WorkbookFormatError("Load readings must be numeric or blank.")

    values.columns = column_names
    values.index = pd.DatetimeIndex(timestamps, name="timestamp")
    return values


def require_observations(profiles: pd.DataFrame) -> None:
    """Reject an empty template before any model or evaluation is run."""
    if profiles.empty or not profiles.notna().to_numpy().any():
        raise ValueError(
            "No load measurements are populated. Add measured values before "
            "running a forecast or evaluating a model."
        )
