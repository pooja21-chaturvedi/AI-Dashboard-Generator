"""
insights_generator.py
Generates plain-English, data-driven insight bullets from the dataset —
this is the "AI Insights" feature: no LLM call needed, just well-chosen
statistics translated into readable sentences (fast, free, and reliable
to run fully offline).
"""

import numpy as np
import pandas as pd


def generate_insights(df: pd.DataFrame, col_types: dict, primary_numeric_col: str = None) -> list:
    insights = []
    numeric_cols = col_types.get("numeric", [])
    categorical_cols = col_types.get("categorical", [])
    datetime_cols = col_types.get("datetime", [])

    insights.append(f"The dataset contains **{len(df):,} records** across **{len(df.columns)} columns**.")

    # Missing data
    missing = df.isna().sum()
    missing = missing[missing > 0]
    if len(missing):
        worst_col = missing.idxmax()
        pct = round(missing[worst_col] / len(df) * 100, 1)
        insights.append(
            f"Column **'{worst_col}'** has the most missing data ({pct}% of rows) — "
            f"consider cleaning this before deeper analysis."
        )
    else:
        insights.append("No missing values were found in the dataset — data looks complete.")

    # Categorical insights
    for col in categorical_cols[:2]:
        vc = df[col].value_counts()
        if vc.empty:
            continue
        top_val, top_count = vc.index[0], vc.iloc[0]
        pct = round(top_count / len(df) * 100, 1)
        insights.append(
            f"**'{top_val}'** is the most common value in **'{col}'**, appearing in {pct}% of records."
        )

    # Numeric insights
    if primary_numeric_col and primary_numeric_col in numeric_cols:
        col = primary_numeric_col
        total = df[col].sum()
        mean = df[col].mean()
        std = df[col].std()
        insights.append(
            f"Total **{col}** across all records is **{total:,.2f}**, "
            f"averaging **{mean:,.2f}** per record."
        )
        if std and mean:
            cv = std / abs(mean)
            if cv > 0.75:
                insights.append(
                    f"**{col}** shows high variability (values swing widely record to record) — "
                    f"worth investigating outliers in the Anomaly Detection tab."
                )

        # Outlier count via IQR
        q1, q3 = df[col].quantile(0.25), df[col].quantile(0.75)
        iqr = q3 - q1
        lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        outliers = df[(df[col] < lower) | (df[col] > upper)]
        if len(outliers):
            pct_out = round(len(outliers) / len(df) * 100, 2)
            insights.append(
                f"Detected **{len(outliers)} statistical outliers** ({pct_out}%) in **{col}** "
                f"using the IQR method."
            )

    # Trend insight (if a date column + primary numeric column exist)
    if datetime_cols and primary_numeric_col:
        dcol = datetime_cols[0]
        ts = df[[dcol, primary_numeric_col]].dropna().set_index(dcol)
        ts = ts.resample("ME")[primary_numeric_col].sum()
        if len(ts) >= 2:
            first_val, last_val = ts.iloc[0], ts.iloc[-1]
            if first_val != 0:
                pct_change = round((last_val - first_val) / abs(first_val) * 100, 1)
                direction = "increased" if pct_change > 0 else "decreased"
                insights.append(
                    f"**{primary_numeric_col}** has {direction} by **{abs(pct_change)}%** "
                    f"from the first to the most recent period in the data."
                )
            peak_period = ts.idxmax()
            insights.append(
                f"The peak period for **{primary_numeric_col}** was **{peak_period.strftime('%B %Y')}**, "
                f"with a total of {ts.max():,.2f}."
            )

    # Correlation insight
    if len(numeric_cols) >= 2:
        corr = df[numeric_cols].corr().abs().copy()
        corr_values = corr.values.copy()
        np.fill_diagonal(corr_values, 0)
        corr = pd.DataFrame(corr_values, index=corr.index, columns=corr.columns)
        max_corr = corr.max().max()
        if max_corr > 0.6:
            idx = corr.stack().idxmax()
            insights.append(
                f"**'{idx[0]}'** and **'{idx[1]}'** are strongly correlated "
                f"({max_corr:.2f}), suggesting they move together."
            )

    return insights
