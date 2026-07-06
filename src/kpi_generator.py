"""
kpi_generator.py
Computes headline KPIs and a per-numeric-column stats table from any
uploaded dataset, using the column types detected by data_loader.py.
"""

import pandas as pd


def generate_kpis(df: pd.DataFrame, col_types: dict) -> dict:
    """Returns a dict of headline KPI label -> value (already formatted as needed)."""
    kpis = {}
    kpis["Total Records"] = f"{len(df):,}"
    kpis["Total Columns"] = str(len(df.columns))

    missing_pct = round(df.isna().sum().sum() / (len(df) * len(df.columns)) * 100, 2) if len(df) else 0
    kpis["Missing Data"] = f"{missing_pct}%"

    numeric_cols = col_types.get("numeric", [])
    if numeric_cols:
        primary_col = _pick_primary_numeric_col(df, numeric_cols)
        kpis["Primary Metric"] = primary_col
        kpis[f"Total {primary_col}"] = f"{df[primary_col].sum():,.2f}"
        kpis[f"Average {primary_col}"] = f"{df[primary_col].mean():,.2f}"
        kpis[f"Max {primary_col}"] = f"{df[primary_col].max():,.2f}"
        kpis[f"Min {primary_col}"] = f"{df[primary_col].min():,.2f}"

    datetime_cols = col_types.get("datetime", [])
    if datetime_cols:
        dcol = datetime_cols[0]
        valid_dates = df[dcol].dropna()
        if len(valid_dates):
            kpis["Date Range"] = f"{valid_dates.min().date()} to {valid_dates.max().date()}"

    categorical_cols = col_types.get("categorical", [])
    if categorical_cols:
        ccol = categorical_cols[0]
        vc = df[ccol].value_counts()
        if len(vc):
            kpis[f"Top {ccol}"] = f"{vc.index[0]} ({vc.iloc[0]:,} records)"

    return kpis


def _pick_primary_numeric_col(df: pd.DataFrame, numeric_cols: list) -> str:
    """Pick the numeric column that looks most like a 'business metric'
    (highest variance relative to mean, excluding obvious ID-like columns)."""
    candidates = [c for c in numeric_cols if "id" not in c.lower()]
    if not candidates:
        candidates = numeric_cols
    # prefer columns with common money/metric-sounding names
    priority_keywords = ["revenue", "sales", "profit", "amount", "total", "price", "value"]
    for kw in priority_keywords:
        for c in candidates:
            if kw in c.lower():
                return c
    # fallback: column with the highest sum (usually the "big" business metric)
    sums = {c: df[c].abs().sum() for c in candidates}
    return max(sums, key=sums.get)


def numeric_stats_table(df: pd.DataFrame, numeric_cols: list) -> pd.DataFrame:
    if not numeric_cols:
        return pd.DataFrame()
    stats = df[numeric_cols].agg(["count", "mean", "sum", "min", "max", "std"]).T
    stats.columns = ["Count", "Mean", "Sum", "Min", "Max", "Std Dev"]
    return stats.round(2)


def categorical_stats_table(df: pd.DataFrame, categorical_cols: list, top_n: int = 5) -> dict:
    """Returns {col_name: value_counts_series} for each categorical column."""
    return {col: df[col].value_counts().head(top_n) for col in categorical_cols}
