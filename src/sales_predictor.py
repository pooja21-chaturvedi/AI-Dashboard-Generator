"""
sales_predictor.py
Simple, explainable forecasting: aggregates the chosen numeric metric by
month and fits a linear trend (scikit-learn LinearRegression on a time
index) to project the next N months. This is intentionally simple and
transparent rather than a black-box model — easy to explain in an
interview, and robust even on small datasets.
"""

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def forecast_monthly(df: pd.DataFrame, date_col: str, value_col: str, periods_ahead: int = 3):
    """
    Returns:
        history_df: DataFrame with columns [date_col, value_col] (actuals, monthly)
        forecast_df: DataFrame with columns [date_col, value_col] (predicted future months)
        fig: matplotlib Figure showing history + forecast
    """
    ts = df[[date_col, value_col]].dropna().set_index(date_col)
    monthly = ts.resample("ME")[value_col].sum().reset_index()

    if len(monthly) < 3:
        return monthly, pd.DataFrame(), None, None

    monthly["t"] = np.arange(len(monthly))
    X = monthly[["t"]].values
    y = monthly[value_col].values

    model = LinearRegression()
    model.fit(X, y)

    future_t = np.arange(len(monthly), len(monthly) + periods_ahead).reshape(-1, 1)
    future_preds = model.predict(future_t)
    future_preds = np.maximum(future_preds, 0)  # sales/revenue shouldn't go negative

    last_date = monthly[date_col].iloc[-1]
    future_dates = pd.date_range(last_date, periods=periods_ahead + 1, freq="ME")[1:]

    forecast_df = pd.DataFrame({date_col: future_dates, value_col: future_preds})

    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(monthly[date_col], monthly[value_col], marker="o", color="#2563eb", label="Actual")
    ax.plot(forecast_df[date_col], forecast_df[value_col], marker="o", linestyle="--",
            color="#dc2626", label="Forecast")
    ax.axvline(last_date, color="gray", linestyle=":", linewidth=1)
    ax.set_title(f"{value_col} Forecast (next {periods_ahead} months)")
    ax.set_xlabel("Month")
    ax.set_ylabel(value_col)
    ax.legend()
    fig.autofmt_xdate()
    fig.tight_layout()

    r2 = model.score(X, y)
    return monthly.drop(columns="t"), forecast_df, fig, round(r2, 3)
