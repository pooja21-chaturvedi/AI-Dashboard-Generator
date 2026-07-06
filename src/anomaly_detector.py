"""
anomaly_detector.py
Flags unusual rows (e.g. suspicious transactions, unusually large orders)
using scikit-learn's IsolationForest on the numeric columns.
"""

import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler


def detect_anomalies(df: pd.DataFrame, numeric_cols: list, contamination: float = 0.03):
    """
    Returns:
        df_with_flag: original df + an 'Is Anomaly' boolean column
        anomalies_df: subset of rows flagged as anomalies, sorted by anomaly score
    """
    if len(numeric_cols) == 0 or len(df) < 10:
        result = df.copy()
        result["Is Anomaly"] = False
        return result, result.iloc[0:0]

    work_df = df[numeric_cols].fillna(df[numeric_cols].median())
    scaler = StandardScaler()
    X = scaler.fit_transform(work_df)

    model = IsolationForest(contamination=contamination, random_state=42, n_estimators=200)
    preds = model.fit_predict(X)          # -1 = anomaly, 1 = normal
    scores = model.decision_function(X)   # lower = more anomalous

    result = df.copy()
    result["Is Anomaly"] = preds == -1
    result["Anomaly Score"] = scores

    anomalies_df = result[result["Is Anomaly"]].sort_values("Anomaly Score")
    return result, anomalies_df
