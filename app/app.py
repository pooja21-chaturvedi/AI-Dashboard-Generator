"""
app.py
AI Dashboard Generator - Streamlit Web App

Upload any CSV and instantly get KPIs, charts, AI-written insights,
a natural-language "chat with your data" box, a simple sales/metric
forecast, anomaly detection, and one-click PDF/Excel/PowerPoint export.

Run with:
    cd app
    streamlit run app.py
"""

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT / "src"))

from data_loader import load_csv, detect_column_types, coerce_types, missing_value_summary   # noqa: E402
from kpi_generator import generate_kpis, numeric_stats_table, categorical_stats_table         # noqa: E402
from chart_generator import generate_all_charts                                              # noqa: E402
from insights_generator import generate_insights                                             # noqa: E402
from chat_with_data import answer_query                                                      # noqa: E402
from sales_predictor import forecast_monthly                                                 # noqa: E402
from anomaly_detector import detect_anomalies                                                # noqa: E402
from export_report import export_excel, export_pdf, export_pptx                              # noqa: E402

st.set_page_config(page_title="AI Dashboard Generator", page_icon="📊", layout="wide")

SAMPLE_DATA_PATH = ROOT / "data" / "sample_sales_data.csv"


# --------------------------------------------------------------------------
# Session state helpers
# --------------------------------------------------------------------------
def _load_dataframe(file_bytes: bytes):
    df = load_csv(file_bytes)
    col_types = detect_column_types(df)
    df = coerce_types(df, col_types)
    return df, col_types


if "df" not in st.session_state:
    st.session_state.df = None
    st.session_state.col_types = None


# --------------------------------------------------------------------------
# Sidebar
# --------------------------------------------------------------------------
st.sidebar.title("📊 AI Dashboard Generator")
st.sidebar.markdown("Upload a CSV and get an instant, interactive dashboard.")

uploaded_file = st.sidebar.file_uploader("Upload your CSV", type=["csv"])
use_sample = st.sidebar.button("Use sample sales dataset")

if uploaded_file is not None:
    st.session_state.df, st.session_state.col_types = _load_dataframe(uploaded_file.read())
elif use_sample:
    with open(SAMPLE_DATA_PATH, "rb") as f:
        st.session_state.df, st.session_state.col_types = _load_dataframe(f.read())

page = st.sidebar.radio(
    "Go to",
    ["🏠 Overview", "📈 Charts", "🧠 AI Insights", "💬 Chat with Data",
     "🔮 Forecast", "⚠️ Anomalies", "📤 Export"],
)

st.sidebar.markdown("---")
st.sidebar.caption("Built with Python, Pandas, scikit-learn & Streamlit.")

df = st.session_state.df
col_types = st.session_state.col_types

if df is None:
    st.title("📊 AI Dashboard Generator")
    st.markdown(
        "Upload any CSV — sales data, HR data, bank transactions, e-commerce orders, "
        "customer data — and this app automatically builds a full analytics dashboard: "
        "KPIs, charts, AI-written insights, a chat box for your data, forecasting, "
        "anomaly detection, and exportable reports."
    )
    st.info("👈 Upload a CSV from the sidebar, or click **Use sample sales dataset** to try it instantly.")
    st.subheader("🚀 Features")
    col1, col2 = st.columns(2)
    with col1:
        st.markdown(
            "- ✅ Automatic column type detection\n"
            "- ✅ Auto-generated KPIs\n"
            "- ✅ Auto-generated charts\n"
            "- ✅ AI-written plain-English insights\n"
        )
    with col2:
        st.markdown(
            "- ✅ Chat with your data (natural language Q&A)\n"
            "- ✅ Simple forecast for any numeric metric\n"
            "- ✅ Anomaly / suspicious transaction detection\n"
            "- ✅ Export as PDF, Excel, or PowerPoint\n"
        )
    st.stop()

kpis = generate_kpis(df, col_types)
primary_metric = kpis.get("Primary Metric")


# --------------------------------------------------------------------------
# Overview
# --------------------------------------------------------------------------
if page == "🏠 Overview":
    st.title("🏠 Dataset Overview")

    st.subheader("📌 Key Performance Indicators")
    kpi_items = [(k, v) for k, v in kpis.items() if k != "Primary Metric"]
    cols = st.columns(4)
    for i, (k, v) in enumerate(kpi_items):
        cols[i % 4].metric(k, v)

    st.markdown("---")
    st.subheader("👀 Data Preview")
    st.dataframe(df.head(50), use_container_width=True)

    st.markdown("---")
    col_a, col_b = st.columns(2)
    with col_a:
        st.subheader("🧬 Detected Column Types")
        st.write(f"**Numeric ({len(col_types['numeric'])}):** {', '.join(col_types['numeric']) or 'None'}")
        st.write(f"**Categorical ({len(col_types['categorical'])}):** {', '.join(col_types['categorical']) or 'None'}")
        st.write(f"**Datetime ({len(col_types['datetime'])}):** {', '.join(col_types['datetime']) or 'None'}")
    with col_b:
        st.subheader("🕳️ Missing Values")
        missing = missing_value_summary(df)
        if missing.empty:
            st.success("No missing values detected.")
        else:
            st.dataframe(missing, use_container_width=True)

    if col_types["numeric"]:
        st.markdown("---")
        st.subheader("📐 Numeric Column Statistics")
        st.dataframe(numeric_stats_table(df, col_types["numeric"]), use_container_width=True)


# --------------------------------------------------------------------------
# Charts
# --------------------------------------------------------------------------
elif page == "📈 Charts":
    st.title("📈 Auto-Generated Charts")
    charts = generate_all_charts(df, col_types, primary_numeric_col=primary_metric)
    if not charts:
        st.warning("Not enough numeric/categorical data to generate charts.")
    else:
        cols = st.columns(2)
        for i, (title, fig) in enumerate(charts):
            with cols[i % 2]:
                st.pyplot(fig, use_container_width=True)


# --------------------------------------------------------------------------
# AI Insights
# --------------------------------------------------------------------------
elif page == "🧠 AI Insights":
    st.title("🧠 AI Generated Insights")
    insights = generate_insights(df, col_types, primary_numeric_col=primary_metric)
    for insight in insights:
        st.markdown(f"- {insight}")


# --------------------------------------------------------------------------
# Chat with Data
# --------------------------------------------------------------------------
elif page == "💬 Chat with Data":
    st.title("💬 Chat with Your Data")
    st.caption(
        "Ask things like: *Which Product had the highest Revenue?* · "
        "*What is the average Profit?* · *Show monthly Revenue trend* · *How many records are there?*"
    )
    question = st.text_input("Ask a question about your data")
    if question:
        result = answer_query(df, col_types, question)
        st.markdown(result["text"])
        if result["table"] is not None:
            st.dataframe(result["table"], use_container_width=True)
        if result["chart_data"] is not None:
            st.bar_chart(result["chart_data"])


# --------------------------------------------------------------------------
# Forecast
# --------------------------------------------------------------------------
elif page == "🔮 Forecast":
    st.title("🔮 Forecast")
    if not col_types["datetime"]:
        st.warning("This dataset has no detected date column, so forecasting isn't available.")
    elif not col_types["numeric"]:
        st.warning("This dataset has no numeric column to forecast.")
    else:
        col1, col2, col3 = st.columns(3)
        date_col = col1.selectbox("Date column", col_types["datetime"])
        value_col = col2.selectbox(
            "Metric to forecast", col_types["numeric"],
            index=col_types["numeric"].index(primary_metric) if primary_metric in col_types["numeric"] else 0,
        )
        periods = col3.slider("Months to forecast", 1, 12, 3)

        history, forecast, fig, r2 = forecast_monthly(df, date_col, value_col, periods_ahead=periods)
        if fig is None:
            st.warning("Not enough historical months of data to build a reliable forecast (need at least 3).")
        else:
            st.pyplot(fig, use_container_width=True)
            st.caption(f"Linear trend model fit quality (R²): {r2}")
            st.subheader("Forecasted Values")
            st.dataframe(forecast, use_container_width=True)


# --------------------------------------------------------------------------
# Anomalies
# --------------------------------------------------------------------------
elif page == "⚠️ Anomalies":
    st.title("⚠️ Anomaly / Suspicious Record Detection")
    if not col_types["numeric"]:
        st.warning("No numeric columns available to run anomaly detection.")
    else:
        contamination = st.slider("Expected anomaly rate", 0.01, 0.15, 0.03, 0.01)
        flagged_df, anomalies_df = detect_anomalies(df, col_types["numeric"], contamination=contamination)
        st.metric("Anomalies Detected", f"{len(anomalies_df):,} / {len(df):,} records")
        if anomalies_df.empty:
            st.success("No anomalies detected at this sensitivity level.")
        else:
            st.dataframe(anomalies_df, use_container_width=True)


# --------------------------------------------------------------------------
# Export
# --------------------------------------------------------------------------
elif page == "📤 Export":
    st.title("📤 Export Dashboard Report")
    insights = generate_insights(df, col_types, primary_numeric_col=primary_metric)
    charts = generate_all_charts(df, col_types, primary_numeric_col=primary_metric)

    st.write("Download the full dashboard — KPIs, insights, charts, and raw data — in your preferred format.")

    col1, col2, col3 = st.columns(3)
    with col1:
        excel_bytes = export_excel(df, kpis, insights)
        st.download_button(
            "⬇️ Download Excel", data=excel_bytes,
            file_name="dashboard_report.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
    with col2:
        pdf_bytes = export_pdf(kpis, insights, charts)
        st.download_button(
            "⬇️ Download PDF", data=pdf_bytes,
            file_name="dashboard_report.pdf", mime="application/pdf",
        )
    with col3:
        pptx_bytes = export_pptx(kpis, insights, charts)
        st.download_button(
            "⬇️ Download PowerPoint", data=pptx_bytes,
            file_name="dashboard_report.pptx",
            mime="application/vnd.openxmlformats-officedocument.presentationml.presentation",
        )
