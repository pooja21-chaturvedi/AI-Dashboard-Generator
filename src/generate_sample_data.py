"""
generate_sample_data.py
Creates a realistic synthetic sales dataset (data/sample_sales_data.csv) so the
AI Dashboard Generator has something to demo out of the box. Users can of course
upload their own CSV instead — this file is just a working example.

No internet access is available in this build environment, so rather than
depending on a Kaggle download, we generate a dataset with genuine structure:
seasonality, regional/product variation, and a handful of injected outliers
so the Anomaly Detection feature has something real to find.
"""

import random
from pathlib import Path
from datetime import date, timedelta

import numpy as np
import pandas as pd

random.seed(7)
np.random.seed(7)

REGIONS = ["North", "South", "East", "West", "Central"]
PRODUCTS = {
    "Laptop": (45000, 90000),
    "Smartphone": (12000, 45000),
    "Headphones": (800, 4500),
    "Smartwatch": (2500, 15000),
    "Tablet": (15000, 40000),
    "Monitor": (7000, 25000),
    "Keyboard": (500, 3000),
    "Printer": (5000, 18000),
}
CATEGORY_MAP = {
    "Laptop": "Computers", "Tablet": "Computers", "Monitor": "Computers",
    "Keyboard": "Accessories", "Headphones": "Accessories",
    "Smartphone": "Mobile", "Smartwatch": "Mobile",
    "Printer": "Office Equipment",
}
PAYMENT_METHODS = ["Credit Card", "Debit Card", "UPI", "Net Banking", "Cash on Delivery"]


def generate_sales_data(start_date=date(2023, 1, 1), n_days=730, rows_per_day=(3, 9)):
    rows = []
    order_id = 100000

    for day_offset in range(n_days):
        current_date = start_date + timedelta(days=day_offset)
        # simple yearly seasonality: boost sales in Oct-Dec (festive/holiday season)
        month = current_date.month
        seasonal_multiplier = 1.6 if month in (10, 11, 12) else (0.85 if month in (1, 2) else 1.0)
        # slight upward year-over-year growth trend
        growth_multiplier = 1.0 + (day_offset / n_days) * 0.35

        n_orders_today = max(1, int(random.randint(*rows_per_day) * seasonal_multiplier))

        for _ in range(n_orders_today):
            order_id += 1
            product = random.choice(list(PRODUCTS.keys()))
            low, high = PRODUCTS[product]
            unit_price = round(random.uniform(low, high) * growth_multiplier, 2)
            quantity = random.choice([1, 1, 1, 2, 2, 3])
            revenue = round(unit_price * quantity, 2)
            cost_ratio = random.uniform(0.55, 0.75)
            profit = round(revenue * (1 - cost_ratio), 2)

            rows.append({
                "Order ID": order_id,
                "Order Date": current_date.isoformat(),
                "Region": random.choice(REGIONS),
                "Product": product,
                "Category": CATEGORY_MAP[product],
                "Quantity": quantity,
                "Unit Price": unit_price,
                "Revenue": revenue,
                "Profit": profit,
                "Payment Method": random.choice(PAYMENT_METHODS),
                "Customer Age": random.randint(18, 65),
            })

    df = pd.DataFrame(rows)

    # --- inject a handful of realistic anomalies for the Anomaly Detection demo ---
    anomaly_idx = np.random.choice(df.index, size=12, replace=False)
    for idx in anomaly_idx:
        kind = random.choice(["huge_revenue", "huge_quantity", "negative_profit"])
        if kind == "huge_revenue":
            df.loc[idx, "Revenue"] = round(df.loc[idx, "Revenue"] * random.uniform(8, 15), 2)
        elif kind == "huge_quantity":
            df.loc[idx, "Quantity"] = random.randint(40, 80)
            df.loc[idx, "Revenue"] = round(df.loc[idx, "Unit Price"] * df.loc[idx, "Quantity"], 2)
        else:
            df.loc[idx, "Profit"] = -round(abs(df.loc[idx, "Profit"]) * random.uniform(3, 6), 2)

    # inject a small amount of missing data, common in real-world CSVs
    for col in ["Payment Method", "Customer Age"]:
        missing_idx = np.random.choice(df.index, size=int(len(df) * 0.02), replace=False)
        df.loc[missing_idx, col] = np.nan

    df = df.sample(frac=1, random_state=7).reset_index(drop=True)
    return df


if __name__ == "__main__":
    out_path = Path(__file__).resolve().parent.parent / "data" / "sample_sales_data.csv"
    df = generate_sales_data()
    df.to_csv(out_path, index=False)
    print(f"Saved {len(df)} rows -> {out_path}")
    print(df.head())
