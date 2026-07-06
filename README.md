# 📊 AI Dashboard Generator

Upload any CSV and instantly get an interactive analytics dashboard — KPIs, charts, AI-written insights, a natural-language "chat with your data" box, forecasting, anomaly detection, and one-click PDF / Excel / PowerPoint export. Built with Python, Pandas, scikit-learn, and Streamlit.

---

## 📌 Project Overview

Business teams normally have to open Excel, build pivot tables, create charts, calculate KPIs, and write up insights by hand every time they get a new CSV (sales data, HR data, bank transactions, e-commerce orders, customer data...). This app automates that entire workflow:

```text
Upload CSV
    │
    ▼
Read Dataset (Pandas)
    │
    ▼
Detect Column Types (Numeric / Date / Category)
    │
    ▼
Generate KPIs
    │
    ▼
Generate Charts
    │
    ▼
Generate AI Insights
    │
    ▼
Interactive Dashboard
```

---

## 🚀 Features

✅ Upload any CSV — no fixed schema required
✅ Automatic column type detection (numeric / categorical / datetime)
✅ Auto-generated KPIs (totals, averages, top category, date range, missing data %)
✅ Auto-generated charts (distributions, category breakdowns, time trends, correlation heatmap)
✅ AI-written plain-English insights (trend direction, outliers, correlations, top segments)
✅ **Chat with Your Data** — ask questions like *"Which product had the highest profit?"* or *"Show monthly sales"*
✅ **Forecasting** — project any numeric metric forward using a transparent linear trend model
✅ **Anomaly Detection** — flag unusual/suspicious records with Isolation Forest
✅ **Export** — download the full report as PDF, Excel, or PowerPoint
✅ Interactive Streamlit web application

---

## 🛠️ Tech Stack

- Python
- Pandas / NumPy
- Scikit-learn (LinearRegression, IsolationForest)
- Streamlit
- Matplotlib / Seaborn
- openpyxl (Excel export)
- ReportLab (PDF export)
- python-pptx (PowerPoint export)

---

## 📂 Project Structure

```text
AI-Dashboard-Generator/
│
├── app/
│   └── app.py
│
├── data/
│   └── sample_sales_data.csv
│
├── src/
│   ├── data_loader.py          # CSV loading + column type detection
│   ├── kpi_generator.py        # KPI calculation
│   ├── chart_generator.py      # Auto chart generation
│   ├── insights_generator.py   # AI-written insight generation
│   ├── chat_with_data.py       # Natural language query engine
│   ├── sales_predictor.py      # Forecasting (linear trend)
│   ├── anomaly_detector.py     # Isolation Forest anomaly detection
│   ├── export_report.py        # PDF / Excel / PPTX export
│   └── generate_sample_data.py # Synthetic sample dataset generator
│
├── notebooks/
│   └── EDA.ipynb
│
├── screenshots/
│   ├── overview_page.png
│   ├── charts_page.png
│   ├── chat_with_data.png
│   └── forecast_page.png
│
├── requirements.txt
└── README.md
```

---

## 📊 Sample Dataset

- Source: Programmatically generated (`src/generate_sample_data.py`) — a realistic 2-year e-commerce sales dataset with regional and product variation, seasonality, year-over-year growth, a few injected anomalies (for the Anomaly Detection demo), and some missing values (for the Missing Data feature).
- ~4,880 transactions across 5 regions, 8 products, 4 categories.
- You can of course upload your **own** CSV instead — every feature works generically on any dataset, driven entirely by automatic column-type detection.

---

## ⚙️ How Each Feature Works

| Feature | How it works |
|---|---|
| Column type detection | Checks dtype, then attempts date-parsing on object/string columns to catch date columns stored as text |
| KPIs | Picks a "primary metric" (prioritizing revenue/sales/profit/amount-like columns), computes totals/averages/min/max, top category, date range |
| Charts | Histograms for numeric columns, bar charts for top categories, a time-trend line chart if a date column exists, and a correlation heatmap |
| AI Insights | Rule-based analysis translated into sentences — missing data, top segments, trend direction, IQR outlier counts, strongest correlation |
| Chat with Data | Pattern-matches your question against actual column names + aggregation keywords (highest/lowest/average/total/count/trend), then runs the matching Pandas operation — fully offline, no external API needed |
| Forecast | Aggregates the chosen metric by month and fits a scikit-learn Linear Regression on the time index to project forward |
| Anomaly Detection | Scales numeric columns and runs Isolation Forest to flag statistically unusual records |
| Export | Excel (openpyxl), PDF (ReportLab), PowerPoint (python-pptx) — each includes KPIs, insights, and charts |

---

## 🏠 Overview Page

![Overview Page](screenshots/overview_page.png)

---

## 📈 Charts Page

![Charts Page](screenshots/charts_page.png)

---

## 💬 Chat with Data

![Chat with Data](screenshots/chat_with_data.png)

---

## 🔮 Forecast

![Forecast Page](screenshots/forecast_page.png)

---

## ▶️ Run Locally

### Clone the repository

```bash
https://github.com/pooja21-chaturvedi/AI-Dashboard-Generator.git
```

### Move into the project directory

```bash
cd AI-Dashboard-Generator
```

### Create virtual environment

```bash
python3 -m venv venv
```

### Activate environment

```bash
source venv/bin/activate
```

### Install dependencies

```bash
pip install -r requirements.txt
```

### (Optional) Regenerate the sample dataset

```bash
cd src
python generate_sample_data.py
cd ..
```

### Run Streamlit

```bash
cd app
streamlit run app.py
```

---

## 🎬 Example Questions to Try in "Chat with Data"

```text
Which Product had the highest Profit?
What is the average Revenue?
Show monthly Revenue trend
How many records are there?
Show Region breakdown
```

---

## 📌 Future Improvements

- Support Excel (.xlsx) file uploads, not just CSV
- Auto-select the best forecasting model (linear vs. seasonal) instead of always linear
- More advanced NLP for "Chat with Data" (semantic matching instead of keyword matching)
- Drill-down / filter controls on the dashboard
- Multi-file comparison (e.g. this month vs. last month)
- User accounts to save and revisit past dashboards

---

## 👨‍💻 Author

**Pooja Chaturvedi**

B.Tech Student
Machine Learning Enthusiast

---

## ⭐ If you like this project, give it a star on GitHub.
