"""
chart_generator.py
Auto-generates a set of matplotlib charts appropriate to whatever column
types are present in the uploaded dataset: numeric distributions,
categorical bar charts, time trends, and a correlation heatmap.
Each function returns (title, matplotlib Figure) tuples so app.py can
render them with st.pyplot() and also reuse them for PDF/PPTX export.
"""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd

PALETTE = "#2563eb"


def numeric_distribution_charts(df: pd.DataFrame, numeric_cols: list, max_charts: int = 4):
    charts = []
    for col in numeric_cols[:max_charts]:
        fig, ax = plt.subplots(figsize=(6, 3.5))
        sns.histplot(df[col].dropna(), bins=30, color=PALETTE, ax=ax, kde=True)
        ax.set_title(f"Distribution of {col}")
        ax.set_xlabel(col)
        fig.tight_layout()
        charts.append((f"Distribution of {col}", fig))
    return charts


def categorical_count_charts(df: pd.DataFrame, categorical_cols: list, max_charts: int = 3, top_n: int = 8):
    charts = []
    for col in categorical_cols[:max_charts]:
        vc = df[col].value_counts().head(top_n)
        if vc.empty:
            continue
        fig, ax = plt.subplots(figsize=(6, 3.5))
        ax.barh(vc.index[::-1].astype(str), vc.values[::-1], color=PALETTE)
        ax.set_title(f"Top {col} Categories")
        ax.set_xlabel("Count")
        fig.tight_layout()
        charts.append((f"Top {col} Categories", fig))
    return charts


def time_trend_chart(df: pd.DataFrame, date_col: str, value_col: str, freq: str = "ME"):
    ts = df[[date_col, value_col]].dropna()
    if ts.empty:
        return None
    ts = ts.set_index(date_col).resample(freq)[value_col].sum().reset_index()

    fig, ax = plt.subplots(figsize=(8, 3.8))
    ax.plot(ts[date_col], ts[value_col], color=PALETTE, marker="o", markersize=3, linewidth=2)
    ax.set_title(f"{value_col} Over Time")
    ax.set_xlabel("Date")
    ax.set_ylabel(value_col)
    fig.autofmt_xdate()
    fig.tight_layout()
    return (f"{value_col} Over Time", fig)


def correlation_heatmap(df: pd.DataFrame, numeric_cols: list):
    if len(numeric_cols) < 2:
        return None
    corr = df[numeric_cols].corr()
    fig, ax = plt.subplots(figsize=(6, 5))
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="Blues", ax=ax, cbar=True)
    ax.set_title("Correlation Heatmap")
    fig.tight_layout()
    return ("Correlation Heatmap", fig)


def generate_all_charts(df: pd.DataFrame, col_types: dict, primary_numeric_col: str = None):
    """Convenience function: builds the full standard chart set for the dashboard."""
    charts = []

    numeric_cols = col_types.get("numeric", [])
    categorical_cols = col_types.get("categorical", [])
    datetime_cols = col_types.get("datetime", [])

    if datetime_cols and (primary_numeric_col or numeric_cols):
        value_col = primary_numeric_col or numeric_cols[0]
        trend = time_trend_chart(df, datetime_cols[0], value_col)
        if trend:
            charts.append(trend)

    charts.extend(categorical_count_charts(df, categorical_cols))
    charts.extend(numeric_distribution_charts(df, numeric_cols))

    corr = correlation_heatmap(df, numeric_cols)
    if corr:
        charts.append(corr)

    return charts
