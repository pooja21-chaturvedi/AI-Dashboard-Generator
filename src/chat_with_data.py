"""
chat_with_data.py
A lightweight, fully offline "Chat with Your Data" feature. It doesn't call
any external LLM API — instead it parses the user's question with pattern
matching against the actual column names in the uploaded dataset, then runs
the matching pandas operation. This keeps it fast, free, and 100% reliable
for the kinds of questions the project spec calls for
(e.g. "which product had the highest profit", "show monthly sales").
"""

import re
import pandas as pd

AGG_KEYWORDS = {
    "highest": "max", "maximum": "max", "max": "max", "largest": "max", "top": "max",
    "lowest": "min", "minimum": "min", "min": "min", "smallest": "min",
    "average": "mean", "mean": "mean", "avg": "mean",
    "total": "sum", "sum": "sum",
    "count": "count", "number of": "count", "how many": "count",
}

TREND_KEYWORDS = ["trend", "over time", "monthly", "month wise", "by month", "yearly", "by year", "daily"]


def _find_matching_column(question: str, columns: list) -> str:
    q = question.lower()
    # exact/substring match first (longest column name wins to avoid partial mismatches)
    matches = [c for c in columns if c.lower() in q]
    if matches:
        return max(matches, key=len)
    # fallback: token overlap
    q_tokens = set(re.findall(r"[a-z0-9]+", q))
    best_col, best_overlap = None, 0
    for c in columns:
        c_tokens = set(re.findall(r"[a-z0-9]+", c.lower()))
        overlap = len(q_tokens & c_tokens)
        if overlap > best_overlap:
            best_col, best_overlap = c, overlap
    return best_col


def answer_query(df: pd.DataFrame, col_types: dict, question: str):
    """
    Returns a dict: {"text": str, "table": DataFrame|None, "chart_data": Series|None}
    """
    q = question.lower().strip()
    numeric_cols = col_types.get("numeric", [])
    categorical_cols = col_types.get("categorical", [])
    datetime_cols = col_types.get("datetime", [])

    if not q:
        return {"text": "Please type a question about your data.", "table": None, "chart_data": None}

    # ---- 1) Trend / time series questions ----
    if any(kw in q for kw in TREND_KEYWORDS) and datetime_cols:
        value_col = _find_matching_column(q, numeric_cols) or (numeric_cols[0] if numeric_cols else None)
        if value_col:
            freq = "YE" if "year" in q else "D" if "daily" in q else "ME"
            ts = df[[datetime_cols[0], value_col]].dropna().set_index(datetime_cols[0])
            ts = ts.resample(freq)[value_col].sum()
            return {
                "text": f"Here's the trend of **{value_col}** over time:",
                "table": ts.reset_index().rename(columns={value_col: value_col}),
                "chart_data": ts,
            }

    # ---- 2) "Which <category> had the highest/lowest <numeric>" ----
    agg_word = next((kw for kw in AGG_KEYWORDS if kw in q), None)
    if agg_word and (agg_word == "count" or numeric_cols):
        value_col = _find_matching_column(q, numeric_cols)
        group_col = _find_matching_column(q, categorical_cols)
        agg_func = AGG_KEYWORDS[agg_word]

        if group_col and value_col and agg_func in ("max", "min", "sum", "mean"):
            grouped = df.groupby(group_col)[value_col].agg(agg_func).sort_values(ascending=(agg_func == "min"))
            top = grouped.head(1)
            answer = (
                f"**{top.index[0]}** has the {agg_word} {value_col} "
                f"({agg_func}) at **{top.iloc[0]:,.2f}**."
            )
            return {"text": answer, "table": grouped.reset_index().head(10), "chart_data": grouped.head(10)}

        if value_col and agg_func in ("max", "min", "sum", "mean") and not group_col:
            result = getattr(df[value_col], agg_func)()
            return {"text": f"The {agg_word} of **{value_col}** is **{result:,.2f}**.", "table": None, "chart_data": None}

        if agg_func == "count":
            if group_col:
                counts = df[group_col].value_counts()
                return {
                    "text": f"Here are the record counts by **{group_col}**:",
                    "table": counts.reset_index().rename(columns={"index": group_col, group_col: "Count"}).head(15),
                    "chart_data": counts.head(15),
                }
            return {"text": f"There are **{len(df):,}** total records in the dataset.", "table": None, "chart_data": None}

    # ---- 3) "show <categorical column>" or "show <numeric column>" ----
    single_col = _find_matching_column(q, categorical_cols + numeric_cols)
    if single_col and single_col in categorical_cols:
        counts = df[single_col].value_counts().head(15)
        return {
            "text": f"Here's the breakdown of **{single_col}**:",
            "table": counts.reset_index().rename(columns={"index": single_col, single_col: "Count"}),
            "chart_data": counts,
        }
    if single_col and single_col in numeric_cols:
        return {
            "text": (
                f"**{single_col}** summary — total: {df[single_col].sum():,.2f}, "
                f"average: {df[single_col].mean():,.2f}, max: {df[single_col].max():,.2f}, "
                f"min: {df[single_col].min():,.2f}."
            ),
            "table": None,
            "chart_data": None,
        }

    # ---- fallback ----
    example_num = numeric_cols[0] if numeric_cols else "Revenue"
    example_cat = categorical_cols[0] if categorical_cols else "Category"
    return {
        "text": (
            "I couldn't quite match that to your data. Try questions like:\n\n"
            f"- Which {example_cat} had the highest {example_num}?\n"
            f"- What is the average {example_num}?\n"
            f"- Show monthly {example_num} trend\n"
            f"- Show {example_cat} breakdown\n"
            f"- How many records are there?"
        ),
        "table": None,
        "chart_data": None,
    }
