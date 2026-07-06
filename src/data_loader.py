"""
data_loader.py
Loads an uploaded CSV and automatically figures out which columns are
numeric, categorical, or datetime. This "column typing" step is what
lets the rest of the app (KPIs, charts, insights, prediction, anomaly
detection) work generically on ANY uploaded CSV, not just the sample one.
"""

import io
import pandas as pd


def load_csv(file_bytes: bytes) -> pd.DataFrame:
    """Read CSV bytes into a DataFrame, trying a couple of common encodings."""
    for encoding in ("utf-8", "latin-1", "cp1252"):
        try:
            df = pd.read_csv(io.BytesIO(file_bytes), encoding=encoding)
            break
        except (UnicodeDecodeError, pd.errors.ParserError):
            continue
    else:
        raise ValueError("Could not parse this CSV file. Please check its format/encoding.")

    df.columns = [str(c).strip() for c in df.columns]
    return df


def _looks_like_date(series: pd.Series) -> bool:
    """Heuristic: try parsing a sample of non-null values as dates."""
    sample = series.dropna().astype(str).head(20)
    if sample.empty:
        return False
    try:
        parsed = pd.to_datetime(sample, errors="coerce", format="mixed")
    except (ValueError, TypeError):
        parsed = pd.to_datetime(sample, errors="coerce")
    success_rate = parsed.notna().mean()
    return success_rate > 0.8


def detect_column_types(df: pd.DataFrame) -> dict:
    """
    Returns a dict:
        {
            "numeric": [...],
            "categorical": [...],
            "datetime": [...],
        }
    """
    numeric_cols, categorical_cols, datetime_cols = [], [], []

    for col in df.columns:
        series = df[col]

        if pd.api.types.is_numeric_dtype(series):
            # a numeric column with very few unique values and no decimals
            # (e.g. "Star Rating" 1-5, or an ID-like column) still counts as numeric;
            # we don't over-engineer this since KPI/chart code handles it fine.
            numeric_cols.append(col)
            continue

        if pd.api.types.is_datetime64_any_dtype(series):
            datetime_cols.append(col)
            continue

        if series.dtype == object or pd.api.types.is_string_dtype(series):
            if _looks_like_date(series):
                datetime_cols.append(col)
                continue

        categorical_cols.append(col)

    return {
        "numeric": numeric_cols,
        "categorical": categorical_cols,
        "datetime": datetime_cols,
    }


def coerce_types(df: pd.DataFrame, col_types: dict) -> pd.DataFrame:
    """Return a copy of df with datetime columns actually converted to datetime dtype."""
    df = df.copy()
    for col in col_types["datetime"]:
        try:
            df[col] = pd.to_datetime(df[col], errors="coerce", format="mixed")
        except (ValueError, TypeError):
            df[col] = pd.to_datetime(df[col], errors="coerce")
    return df


def missing_value_summary(df: pd.DataFrame) -> pd.DataFrame:
    missing = df.isna().sum()
    pct = (missing / len(df) * 100).round(2)
    summary = pd.DataFrame({"Missing Values": missing, "Missing %": pct})
    return summary[summary["Missing Values"] > 0].sort_values("Missing Values", ascending=False)
