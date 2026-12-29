# Retail Sales Intelligence & Business Insights

An interactive Streamlit dashboard for retail sales analytics, RFM customer segmentation, and 3-Month Moving Average (3-MMA) revenue forecasting.

## Features
1. **Executive Dashboard** — KPI cards (Revenue, Orders, Units Sold, Active Customers, AOV) and high-level trends.
2. **Monthly Sales Revenue Analysis** — Monthly revenue breakdown, MoM growth, day-of-week patterns, and incomplete-month detection.
3. **Top Products & Countries** — Interactive Top-N product and country performance rankings.
4. **RFM Customer Segmentation** — Segment distribution, Recency vs. Frequency scatter analysis, and RFM metrics.
5. **Revenue Contribution by Segment** — Revenue share and average customer value across RFM segments.
6. **Three-Month Moving Average Revenue Forecast** — Historical revenue vs. 3-MMA forecast (excluding incomplete months).
7. **Forecast Accuracy (MAE & MAPE)** — Error metrics, residual chart, and month-by-month evaluation table.
8. **Business Recommendations** — Data-driven strategic recommendations derived from live dataset metrics.

## Local Setup
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deployment (Streamlit Community Cloud)
1. Push this repository to GitHub (ensure `app.py`, `requirements.txt`, `retail_sales_cleaned.csv`, and `customer_segments.csv` are included).
2. Connect your GitHub repository in [Streamlit Community Cloud](https://share.streamlit.io/).
3. Set the main file path to `app.py` and deploy.
