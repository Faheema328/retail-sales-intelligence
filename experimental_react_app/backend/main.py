from functools import lru_cache
from pathlib import Path
from typing import Optional
import numpy as np
import pandas as pd
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

DATA_DIR = Path(__file__).resolve().parents[2]
SALES_FILE = DATA_DIR / "retail_sales_cleaned.csv"
SEGMENTS_FILE = DATA_DIR / "customer_segments.csv"

app = FastAPI(title="Retail Sales Intelligence API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load datasets once at startup
sales_df = pd.read_csv(
    SALES_FILE,
    dtype={"InvoiceNo": str, "StockCode": str, "Description": str, "Country": str},
    low_memory=False,
)
sales_df["InvoiceDate"] = pd.to_datetime(sales_df["InvoiceDate"], errors="coerce")
sales_df = sales_df.dropna(subset=["InvoiceDate", "TotalRevenue"])
sales_df["YearMonth"] = sales_df["InvoiceDate"].dt.to_period("M").astype(str)
sales_df["Date"] = sales_df["InvoiceDate"].dt.date.astype(str)

segments_df = pd.read_csv(SEGMENTS_FILE).dropna(subset=["CustomerID", "Segment"])

MIN_DATE = str(sales_df["Date"].min())
MAX_DATE = str(sales_df["Date"].max())
ALL_COUNTRIES = sorted(sales_df["Country"].dropna().unique().tolist())
ALL_SEGMENTS = sorted(segments_df["Segment"].dropna().unique().tolist())


def _filter_sales(start_date: str, end_date: str, countries: tuple[str, ...]) -> pd.DataFrame:
    df = sales_df[(sales_df["Date"] >= start_date) & (sales_df["Date"] <= end_date)]
    if countries:
        df = df[df["Country"].isin(countries)]
    return df


def _compute_monthly(df: pd.DataFrame) -> pd.DataFrame:
    monthly = (
        df.groupby("YearMonth", as_index=False)
        .agg(
            Revenue=("TotalRevenue", "sum"),
            Orders=("InvoiceNo", "nunique"),
            Units=("Quantity", "sum"),
            Customers=("CustomerID", "nunique"),
            MinDate=("InvoiceDate", "min"),
            MaxDate=("InvoiceDate", "max"),
        )
        .sort_values("YearMonth")
        .reset_index(drop=True)
    )
    monthly["MaxDay"] = monthly["MaxDate"].dt.day
    monthly["IsComplete"] = monthly["MaxDay"] >= 20
    monthly["MoM_Growth_%"] = monthly["Revenue"].pct_change() * 100.0
    return monthly


def _compute_3mma(monthly_df: pd.DataFrame):
    complete = monthly_df[monthly_df["IsComplete"]].copy().reset_index(drop=True)
    if len(complete) < 4:
        return complete, pd.DataFrame(), {"mae": 0.0, "mape": 0.0, "next_month": None, "next_forecast": 0.0, "eval_count": 0}
    complete["Forecast_3MMA"] = complete["Revenue"].shift(1).rolling(window=3).mean()
    eval_df = complete.dropna(subset=["Forecast_3MMA"]).copy()
    eval_df["Error"] = eval_df["Revenue"] - eval_df["Forecast_3MMA"]
    eval_df["AbsError"] = eval_df["Error"].abs()
    eval_df["APE_%"] = np.where(eval_df["Revenue"] != 0, (eval_df["AbsError"] / eval_df["Revenue"].abs()) * 100.0, np.nan)
    mae = float(eval_df["AbsError"].mean()) if not eval_df.empty else 0.0
    mape = float(eval_df["APE_%"].mean()) if not eval_df.empty else 0.0
    last_3_avg = float(complete["Revenue"].tail(3).mean())
    last_period = pd.Period(complete["YearMonth"].iloc[-1], freq="M")
    metrics = {
        "mae": mae,
        "mape": mape,
        "next_month": str(last_period + 1),
        "next_forecast": last_3_avg,
        "eval_count": int(len(eval_df)),
    }
    return complete, eval_df, metrics


@app.get("/api/meta")
def get_meta():
    return {
        "min_date": MIN_DATE,
        "max_date": MAX_DATE,
        "countries": ALL_COUNTRIES,
        "segments": ALL_SEGMENTS,
    }


@lru_cache(maxsize=128)
def _cached_module(
    mod_id: int,
    start_date: str,
    end_date: str,
    countries: tuple[str, ...],
    segments: tuple[str, ...],
    top_n: int,
    exclude_uk: bool,
):
    df = _filter_sales(start_date, end_date, countries)
    seg_df = segments_df[segments_df["Segment"].isin(segments)] if segments else segments_df
    header = {
        "transactions": int(len(df)),
        "start_date": start_date,
        "end_date": end_date,
        "countries": int(df["Country"].nunique()),
    }

    if mod_id == 1:
        total_rev = float(df["TotalRevenue"].sum())
        total_orders = int(df["InvoiceNo"].nunique())
        total_units = int(df["Quantity"].sum())
        active_customers = int(df["CustomerID"].dropna().nunique())
        aov = total_rev / total_orders if total_orders else 0.0
        monthly = _compute_monthly(df)
        top_c = df.groupby("Country", as_index=False)["TotalRevenue"].sum().sort_values("TotalRevenue", ascending=False).head(6)
        return {
            "header": header,
            "kpis": {"total_rev": total_rev, "total_orders": total_orders, "total_units": total_units, "active_customers": active_customers, "aov": aov},
            "monthly": monthly[["YearMonth", "Revenue"]].to_dict(orient="records"),
            "top_countries": top_c.to_dict(orient="records"),
        }

    if mod_id == 2:
        monthly = _compute_monthly(df)
        monthly["Status"] = np.where(monthly["IsComplete"], "Complete Month", "Incomplete Month")
        dow_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        dow_df = df.groupby("DayName", as_index=False)["TotalRevenue"].sum()
        dow_df["DayName"] = pd.Categorical(dow_df["DayName"], categories=dow_order, ordered=True)
        dow_df = dow_df.sort_values("DayName")
        return {
            "header": header,
            "monthly": monthly[["YearMonth", "Revenue", "Orders", "Units", "Customers", "MoM_Growth_%", "IsComplete", "Status"]].fillna(0).to_dict(orient="records"),
            "dow": dow_df.to_dict(orient="records"),
        }

    if mod_id == 3:
        prod_df = df.groupby(["StockCode", "Description"], as_index=False).agg(Revenue=("TotalRevenue", "sum"), Units=("Quantity", "sum"), Orders=("InvoiceNo", "nunique")).sort_values("Revenue", ascending=False)
        country_df = df.groupby("Country", as_index=False).agg(Revenue=("TotalRevenue", "sum"), Orders=("InvoiceNo", "nunique"), Customers=("CustomerID", "nunique")).sort_values("Revenue", ascending=False)
        tot = country_df["Revenue"].sum()
        country_df["Share_%"] = (country_df["Revenue"] / tot) * 100.0 if tot else 0.0
        plot_c = country_df[country_df["Country"] != "United Kingdom"] if exclude_uk else country_df
        return {
            "header": header,
            "top_prod_rev": prod_df.head(top_n).to_dict(orient="records"),
            "top_prod_qty": prod_df.sort_values("Units", ascending=False).head(top_n).to_dict(orient="records"),
            "top_countries": plot_c.head(top_n).to_dict(orient="records"),
            "country_table": country_df.to_dict(orient="records"),
            "unique_products": int(prod_df["StockCode"].nunique()),
            "max_units": int(prod_df["Units"].max()) if len(prod_df) else 0,
            "top_prod_rev_val": float(prod_df.iloc[0]["Revenue"]) if len(prod_df) else 0.0,
        }

    if mod_id == 4:
        seg_sum = seg_df.groupby("Segment", as_index=False).agg(Customers=("CustomerID", "count"), Avg_Recency=("Recency", "mean"), Avg_Frequency=("Frequency", "mean"), Avg_Monetary=("Monetary", "mean"), Total_Monetary=("Monetary", "sum")).sort_values("Total_Monetary", ascending=False)
        return {
            "header": header,
            "kpis": {
                "count": int(len(seg_df)),
                "avg_recency": float(seg_df["Recency"].mean()) if len(seg_df) else 0.0,
                "avg_frequency": float(seg_df["Frequency"].mean()) if len(seg_df) else 0.0,
                "avg_monetary": float(seg_df["Monetary"].mean()) if len(seg_df) else 0.0,
            },
            "summary": seg_sum.to_dict(orient="records"),
            "scatter": seg_df[["CustomerID", "Recency", "Frequency", "Monetary", "Segment"]].to_dict(orient="records"),
        }

    if mod_id == 5:
        seg_rev = seg_df.groupby("Segment", as_index=False).agg(Customers=("CustomerID", "count"), Total_Revenue=("Monetary", "sum"), Avg_Customer_Value=("Monetary", "mean")).sort_values("Total_Revenue", ascending=False)
        tot = seg_rev["Total_Revenue"].sum()
        seg_rev["Revenue_Share_%"] = (seg_rev["Total_Revenue"] / tot) * 100.0 if tot else 0.0
        seg_rev["Customer_Share_%"] = (seg_rev["Customers"] / seg_rev["Customers"].sum()) * 100.0 if len(seg_rev) else 0.0
        return {"header": header, "seg_rev": seg_rev.to_dict(orient="records")}

    if mod_id in (6, 7):
        monthly = _compute_monthly(df)
        complete, eval_df, metrics = _compute_3mma(monthly)
        return {
            "header": header,
            "complete": complete[["YearMonth", "Revenue"]].to_dict(orient="records"),
            "eval": eval_df[["YearMonth", "Revenue", "Forecast_3MMA", "Error", "AbsError", "APE_%"]].to_dict(orient="records") if not eval_df.empty else [],
            "metrics": metrics,
        }

    if mod_id == 8:
        monthly = _compute_monthly(df)
        _, _, metrics = _compute_3mma(monthly)
        country_df = df.groupby("Country", as_index=False)["TotalRevenue"].sum().sort_values("TotalRevenue", ascending=False)
        tot_rev = df["TotalRevenue"].sum()
        top_c = country_df.iloc[0]["Country"] if len(country_df) else "N/A"
        top_c_share = float(country_df.iloc[0]["TotalRevenue"] / tot_rev * 100.0) if tot_rev else 0.0
        seg_tot = segments_df.groupby("Segment").agg(Count=("CustomerID", "count"), Revenue=("Monetary", "sum"))
        tot_seg = seg_tot["Revenue"].sum()
        return {
            "header": header,
            "champ_share": float(seg_tot.loc["Champions", "Revenue"] / tot_seg * 100.0) if "Champions" in seg_tot.index else 0.0,
            "at_risk": int(seg_tot.loc["At Risk", "Count"]) if "At Risk" in seg_tot.index else 0,
            "hibernating": int(seg_tot.loc["Hibernating", "Count"]) if "Hibernating" in seg_tot.index else 0,
            "top_country": top_c,
            "top_country_share": top_c_share,
            "metrics": metrics,
        }

    return {"header": header}


@app.get("/api/module/{mod_id}")
def get_module(
    mod_id: int,
    start_date: str = Query(MIN_DATE),
    end_date: str = Query(MAX_DATE),
    countries: Optional[str] = Query(None),
    segments: Optional[str] = Query(None),
    top_n: int = Query(10),
    exclude_uk: bool = Query(False),
):
    c_tuple = tuple(sorted(countries.split(","))) if countries else ()
    s_tuple = tuple(sorted(segments.split(","))) if segments else tuple(ALL_SEGMENTS)
    return _cached_module(mod_id, start_date, end_date, c_tuple, s_tuple, top_n, exclude_uk)


# Pre-warm default-filter cache for all 8 modules at startup
for _m in range(1, 9):
    _cached_module(_m, MIN_DATE, MAX_DATE, (), tuple(ALL_SEGMENTS), 10, False)

# Serve React production build (single-host deployment)
DIST_DIR = Path(__file__).resolve().parents[1] / "frontend" / "dist"
if DIST_DIR.exists():
    app.mount("/assets", StaticFiles(directory=DIST_DIR / "assets"), name="assets")

    @app.get("/{full_path:path}")
    def serve_spa(full_path: str):
        return FileResponse(DIST_DIR / "index.html")
