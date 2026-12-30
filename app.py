import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

# -----------------------------------------------------------------------------
# Page Configuration
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Retail Sales Intelligence & Business Insights",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# -----------------------------------------------------------------------------
# Custom Styling (Charcoal Financial Analytics Theme)
# -----------------------------------------------------------------------------
st.markdown(
    """
    <style>
    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    }

    .stApp {
        background: radial-gradient(circle at 15% 15%, rgba(255, 255, 255, 0.03) 0%, transparent 45%),
                    radial-gradient(circle at 85% 85%, rgba(255, 255, 255, 0.025) 0%, transparent 45%),
                    linear-gradient(180deg, #171717 0%, #1b1b1d 55%, #141414 100%);
        color: #d4d4d8;
    }

    .block-container {
        padding: 1.25rem 2rem 2rem 2rem;
        max-width: 100%;
    }

    /* Subtle Colourful Section Dividers */
    hr {
        border: none !important;
        height: 1.5px !important;
        background: linear-gradient(90deg, #a855f7, #ec4899, #f97316, #10b981, transparent) !important;
        margin: 1.25rem 0 !important;
    }

    /* Sidebar Styling */
    section[data-testid="stSidebar"] {
        min-width: 300px !important;
        width: 300px !important;
        background: #202124 !important;
        border-right: 1px solid rgba(255, 255, 255, 0.08);
    }
    section[data-testid="stSidebar"] > div {
        overflow: hidden !important;
    }
    section[data-testid="stSidebar"] * {
        color: #f5f5f5 !important;
    }
    section[data-testid="stSidebar"] .stRadio > div {
        gap: 0.6rem;
    }
    section[data-testid="stSidebar"] .stRadio label {
        background: #28292d;
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 12px;
        padding: 0.7rem 0.95rem;
        font-size: 1.0rem;
        font-weight: 500;
        transition: all 0.2s ease;
    }
    section[data-testid="stSidebar"] .stRadio label:hover {
        background: linear-gradient(90deg, rgba(168, 85, 247, 0.22), rgba(236, 72, 153, 0.22));
        border-color: rgba(236, 72, 153, 0.55);
        box-shadow: 0 4px 14px rgba(168, 85, 247, 0.18);
        transform: translateX(4px);
    }
    section[data-testid="stSidebar"] .stRadio label[data-checked="true"],
    section[data-testid="stSidebar"] .stRadio div[role="radiogroup"] label:has(input:checked) {
        background: linear-gradient(90deg, rgba(168, 85, 247, 0.48), rgba(236, 72, 153, 0.48));
        border: 1.5px solid #ec4899;
        box-shadow: 0 0 16px rgba(236, 72, 153, 0.30);
        font-weight: 700;
    }

    /* Headings */
    h1 {
        background: linear-gradient(90deg, #22D3EE 0%, #3B82F6 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 2.2rem !important;
        font-weight: 800 !important;
        letter-spacing: -0.02em;
        margin-bottom: 0.25rem !important;
    }
    h2, h3 {
        color: #FFFFFF !important;
        font-size: 1.55rem !important;
        font-weight: 700 !important;
        border-left: 4px solid #C084FC;
        padding-left: 0.85rem;
        margin-top: 0.4rem !important;
        margin-bottom: 0.85rem !important;
    }
    .module-heading {
        font-size: 1.55rem;
        font-weight: 700;
        padding-left: 0.85rem;
        margin: 0.4rem 0 0.9rem 0;
        line-height: 1.3;
    }
    p, span, label {
        color: #D4D4D8;
    }
    section[data-testid="stSidebar"] h1 {
        font-size: 1.45rem !important;
        margin-bottom: 0.15rem !important;
    }
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3 {
        color: #C084FC !important;
        border-left: none !important;
        padding-left: 0 !important;
    }

    /* Built-in st.metric cards */
    div[data-testid="stMetric"] {
        background: #202124;
        border: 1.5px solid rgba(168, 85, 247, 0.45);
        border-radius: 14px;
        padding: 16px 20px;
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.35);
        transition: transform 0.22s ease, box-shadow 0.22s ease, border-color 0.22s ease;
    }
    div[data-testid="stMetric"]:hover {
        transform: translateY(-4px);
        border-color: #ec4899;
        box-shadow: 0 10px 26px rgba(168, 85, 247, 0.25), 0 0 14px rgba(236, 72, 153, 0.20);
    }
    div[data-testid="stMetric"] label {
        color: #a1a1aa !important;
        font-weight: 600;
        font-size: 0.85rem;
        text-transform: uppercase;
        letter-spacing: 0.04em;
    }
    div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
        color: #ffffff !important;
        font-weight: 800;
    }

    /* Custom Responsive KPI Grid */
    .kpi-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(205px, 1fr));
        gap: 1.1rem;
        margin-bottom: 1.25rem;
    }
    .kpi-card {
        background: linear-gradient(145deg, #202124 0%, #26272b 100%);
        border-radius: 16px;
        padding: 22px 22px;
        border: 2px solid rgba(255, 255, 255, 0.12);
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.40);
        transition: transform 0.22s ease, box-shadow 0.22s ease, border-color 0.22s ease;
    }
    .kpi-card:hover {
        transform: translateY(-6px);
    }

    .kpi-purple { border-color: rgba(168, 85, 247, 0.75); }
    .kpi-purple:hover { box-shadow: 0 10px 28px rgba(168, 85, 247, 0.38); border-color: #c084fc; }

    .kpi-pink { border-color: rgba(236, 72, 153, 0.75); }
    .kpi-pink:hover { box-shadow: 0 10px 28px rgba(236, 72, 153, 0.38); border-color: #f472b6; }

    .kpi-emerald { border-color: rgba(16, 185, 129, 0.75); }
    .kpi-emerald:hover { box-shadow: 0 10px 28px rgba(16, 185, 129, 0.38); border-color: #34d399; }

    .kpi-orange { border-color: rgba(249, 115, 22, 0.75); }
    .kpi-orange:hover { box-shadow: 0 10px 28px rgba(249, 115, 22, 0.38); border-color: #fb923c; }

    .kpi-cyan { border-color: rgba(6, 182, 212, 0.75); }
    .kpi-cyan:hover { box-shadow: 0 10px 28px rgba(6, 182, 212, 0.38); border-color: #22d3ee; }

    .kpi-header {
        display: flex;
        align-items: center;
        gap: 8px;
        margin-bottom: 8px;
    }
    .kpi-icon {
        font-size: 1.45rem;
    }
    .kpi-label {
        color: #a1a1aa;
        font-weight: 700;
        font-size: 0.9rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    .kpi-value {
        color: #ffffff;
        font-weight: 800;
        font-size: clamp(1.6rem, 2.2vw, 2.05rem);
        line-height: 1.2;
        white-space: nowrap;
    }
    .kpi-purple .kpi-value { color: #C084FC; }
    .kpi-pink .kpi-value { color: #F472B6; }
    .kpi-emerald .kpi-value { color: #34D399; }
    .kpi-orange .kpi-value { color: #FB923C; }
    .kpi-cyan .kpi-value { color: #22D3EE; }

    .section-note {
        background: #202124;
        border-left: 4px solid #ec4899;
        padding: 0.85rem 1.1rem;
        border-radius: 0 10px 10px 0;
        margin-bottom: 1.1rem;
        color: #e4e4e7;
        font-size: 0.92rem;
    }

    /* Dark Theme Tables & Expanders */
    div[data-testid="stDataFrame"] {
        background-color: #202124 !important;
        border: 1.5px solid rgba(192, 132, 252, 0.35) !important;
        border-radius: 12px !important;
        padding: 4px !important;
        transition: border-color 0.2s ease, box-shadow 0.2s ease;
    }
    div[data-testid="stDataFrame"]:hover {
        border-color: rgba(34, 211, 238, 0.65) !important;
        box-shadow: 0 6px 20px rgba(34, 211, 238, 0.15) !important;
    }
    div[data-testid="stExpander"] {
        background-color: #202124 !important;
        border: 1px solid rgba(255, 255, 255, 0.12) !important;
        border-radius: 12px !important;
    }
    .dark-table-wrap {
        background-color: #202124;
        border: 1.5px solid rgba(34, 211, 238, 0.30);
        border-radius: 12px;
        overflow-x: auto;
        margin-top: 0.5rem;
        margin-bottom: 1rem;
    }
    .dark-table-wrap table {
        width: 100%;
        border-collapse: collapse;
        font-size: 0.92rem;
        color: #E4E4E7;
    }
    .dark-table-wrap th {
        background-color: #1a1b1e;
        color: #22D3EE;
        font-weight: 700;
        text-align: left;
        padding: 12px 14px;
        border-bottom: 2px solid rgba(192, 132, 252, 0.45);
    }
    .dark-table-wrap td {
        padding: 10px 14px;
        border-bottom: 1px solid rgba(255, 255, 255, 0.06);
        color: #E4E4E7;
    }
    .dark-table-wrap tr:nth-child(even) td {
        background-color: #292d35;
    }
    .dark-table-wrap tr:nth-child(odd) td {
        background-color: #202124;
    }
    .dark-table-wrap tbody tr:hover td {
        background-color: rgba(192, 132, 252, 0.16);
        transition: background-color 0.18s ease;
    }
div[data-testid=stTabs]{display:block;} div[data-testid=stTabs] div[role=tablist]{position:fixed;top:165px;left:16px;width:268px;z-index:1000000 !important;display:flex;flex-direction:column;gap:0.30rem;background:#202124;padding:0.45rem;border-radius:12px;border:1px solid rgba(192,132,252,0.35);box-shadow:0 10px 28px rgba(0,0,0,0.75);} div[data-testid=stTabs] button[role=tab]{width:100%;justify-content:flex-start;text-align:left;background:#28292d;border:1px solid rgba(255,255,255,0.08);border-radius:10px;padding:0.65rem 0.9rem;color:#f5f5f5;font-size:0.95rem;font-weight:500;transition:all 0.2s ease;} div[data-testid=stTabs] button[role=tab]:hover{background:linear-gradient(90deg,rgba(168,85,247,0.22),rgba(236,72,153,0.22));border-color:rgba(236,72,153,0.55);transform:translateX(3px);} div[data-testid=stTabs] button[role=tab][aria-selected=true]{background:linear-gradient(90deg,rgba(168,85,247,0.48),rgba(236,72,153,0.48));border:1.5px solid #ec4899;box-shadow:0 0 14px rgba(236,72,153,0.30);color:#ffffff;font-weight:700;} div[data-testid=stTabs] div[role=tabpanel]{flex:1;min-width:0;}
    </style>
    """,
    unsafe_allow_html=True,
)

DATA_DIR = Path(__file__).parent
SALES_FILE = DATA_DIR / "retail_sales_cleaned.csv"
SEGMENTS_FILE = DATA_DIR / "customer_segments.csv"

CURRENCY_SYMBOL = "£"

SEGMENT_COLORS = {
    "Champions": "#34D399",
    "Loyal Customers": "#22D3EE",
    "Potential Loyalists": "#C084FC",
    "Other Customers": "#FB923C",
    "At Risk": "#FBBF24",
    "Hibernating": "#F472B6",
}


# -----------------------------------------------------------------------------
# Data Loading & Preprocessing
# -----------------------------------------------------------------------------
@st.cache_data(show_spinner="Loading retail sales dataset...")
def load_sales_data(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"Dataset not found: {path}")

    df = pd.read_csv(
        path,
        dtype={"InvoiceNo": str, "StockCode": str, "Description": str, "Country": str},
        low_memory=False,
    )
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], errors="coerce")
    df = df.dropna(subset=["InvoiceDate", "TotalRevenue"])
    df["YearMonth"] = df["InvoiceDate"].dt.to_period("M").astype(str)
    df["Date"] = df["InvoiceDate"].dt.date
    return df


@st.cache_data(show_spinner="Loading customer segments...")
def load_segments_data(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"Dataset not found: {path}")

    df = pd.read_csv(path)
    df = df.dropna(subset=["CustomerID", "Segment"])
    return df


def module_heading(title: str, color: str) -> None:
    st.markdown(
        f"<div class='module-heading' style='color: {color}; border-left: 4px solid {color};'>{title}</div>",
        unsafe_allow_html=True,
    )


def render_kpi_cards(cards: list[tuple[str, str, str, str]]) -> None:
    """Render responsive colourful KPI cards: (color_key, icon, label, value)."""
    html_cards = "".join(
        f"<div class='kpi-card kpi-{c}'><div class='kpi-header'><span class='kpi-icon'>{ico}</span>"
        f"<span class='kpi-label'>{lbl}</span></div><div class='kpi-value'>{val}</div></div>"
        for c, ico, lbl, val in cards
    )
    st.markdown(f"<div class='kpi-grid'>{html_cards}</div>", unsafe_allow_html=True)


def style_chart(fig, title_color: str = "#22D3EE", height: int = 420):
    """Apply consistent charcoal background and readable colourful typography to Plotly charts."""
    fig.update_layout(
        height=height,
        paper_bgcolor="#202124",
        plot_bgcolor="#202124",
        title_font_color=title_color,
        title_font_size=18,
        font=dict(size=14, color="#D4D4D8"),
        legend=dict(font=dict(size=13, color="#D4D4D8")),
    )
    fig.update_xaxes(gridcolor="rgba(255,255,255,0.08)", tickfont=dict(color="#D4D4D8"))
    fig.update_yaxes(gridcolor="rgba(255,255,255,0.08)", tickfont=dict(color="#D4D4D8"))
    return fig


def render_dark_table(styler) -> None:
    """Render a Pandas Styler as a dark-charcoal HTML table with alternating rows and hover."""
    html = styler.hide(axis="index").to_html()
    st.markdown(f"<div class='dark-table-wrap'>{html}</div>", unsafe_allow_html=True)


def format_currency(val: float) -> str:
    if abs(val) >= 1_000_000:
        return f"{CURRENCY_SYMBOL}{val / 1_000_000:,.2f}M"
    if abs(val) >= 1_000:
        return f"{CURRENCY_SYMBOL}{val / 1_000:,.1f}K"
    return f"{CURRENCY_SYMBOL}{val:,.2f}"


@st.cache_data(show_spinner=False)
def get_sales_metadata(_df: pd.DataFrame) -> tuple:
    """Cache static sidebar filter metadata once."""
    return (
        _df["Date"].min(),
        _df["Date"].max(),
        sorted(_df["Country"].dropna().unique().tolist()),
    )


@st.cache_data(show_spinner=False)
def compute_exec_kpis(_df: pd.DataFrame, cache_key: tuple) -> tuple:
    total_rev = float(_df["TotalRevenue"].sum())
    total_orders = int(_df["InvoiceNo"].nunique())
    total_units = int(_df["Quantity"].sum())
    active_customers = int(_df["CustomerID"].dropna().nunique())
    country_count = int(_df["Country"].nunique())
    return total_rev, total_orders, total_units, active_customers, country_count


@st.cache_data(show_spinner=False)
def compute_dow_revenue(_df: pd.DataFrame, cache_key: tuple) -> pd.DataFrame:
    dow_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    dow_df = _df.groupby("DayName", as_index=False)["TotalRevenue"].sum()
    dow_df["DayName"] = pd.Categorical(dow_df["DayName"], categories=dow_order, ordered=True)
    return dow_df.sort_values("DayName")


@st.cache_data(show_spinner=False)
def compute_product_country_stats(_df: pd.DataFrame, cache_key: tuple) -> tuple[pd.DataFrame, pd.DataFrame]:
    prod_df = (
        _df.groupby(["StockCode", "Description"], as_index=False)
        .agg(Revenue=("TotalRevenue", "sum"), Units=("Quantity", "sum"), Orders=("InvoiceNo", "nunique"))
        .sort_values("Revenue", ascending=False)
    )
    country_df = (
        _df.groupby("Country", as_index=False)
        .agg(Revenue=("TotalRevenue", "sum"), Orders=("InvoiceNo", "nunique"), Customers=("CustomerID", "nunique"))
        .sort_values("Revenue", ascending=False)
    )
    total_country_rev = country_df["Revenue"].sum()
    country_df["Share_%"] = (country_df["Revenue"] / total_country_rev) * 100.0 if total_country_rev else 0.0
    return prod_df, country_df


@st.cache_data(show_spinner=False)
def filter_sales_data(_df: pd.DataFrame, start_date, end_date, countries: tuple) -> pd.DataFrame:
    """Cache filtered sales DataFrame without hashing the 524k-row input."""
    filtered = _df[(_df["Date"] >= start_date) & (_df["Date"] <= end_date)]
    if countries:
        filtered = filtered[filtered["Country"].isin(countries)]
    return filtered


@st.cache_data(show_spinner=False)
def compute_monthly_series(_df: pd.DataFrame, cache_key: tuple) -> pd.DataFrame:
    """Aggregate monthly revenue and detect incomplete months."""
    monthly = (
        _df.groupby("YearMonth", as_index=False)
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
    # A month is marked incomplete if data stops well before month-end (e.g. max day < 20)
    monthly["MaxDay"] = monthly["MaxDate"].dt.day
    monthly["DaysInMonth"] = monthly["MaxDate"].dt.days_in_month
    monthly["IsComplete"] = monthly["MaxDay"] >= 20
    monthly["MoM_Growth_%"] = monthly["Revenue"].pct_change() * 100.0
    return monthly


@st.cache_data(show_spinner=False)
def compute_3mma_forecast(_monthly_df: pd.DataFrame, cache_key: tuple) -> tuple[pd.DataFrame, dict]:
    """Compute 3-Month Moving Average on complete months only."""
    complete = _monthly_df[_monthly_df["IsComplete"]].copy().reset_index(drop=True)
    if len(complete) < 4:
        return complete, {"mae": np.nan, "mape": np.nan, "next_month": None, "next_forecast": np.nan}

    complete["Forecast_3MMA"] = complete["Revenue"].shift(1).rolling(window=3).mean()
    eval_df = complete.dropna(subset=["Forecast_3MMA"]).copy()
    eval_df["Error"] = eval_df["Revenue"] - eval_df["Forecast_3MMA"]
    eval_df["AbsError"] = eval_df["Error"].abs()
    eval_df["APE_%"] = np.where(
        eval_df["Revenue"] != 0,
        (eval_df["AbsError"] / eval_df["Revenue"].abs()) * 100.0,
        np.nan,
    )

    mae = float(eval_df["AbsError"].mean()) if not eval_df.empty else np.nan
    mape = float(eval_df["APE_%"].mean()) if not eval_df.empty else np.nan

    # Out-of-sample next month forecast using the last 3 complete months
    last_3_avg = float(complete["Revenue"].tail(3).mean())
    last_period = pd.Period(complete["YearMonth"].iloc[-1], freq="M")
    next_month = str(last_period + 1)

    metrics = {
        "mae": mae,
        "mape": mape,
        "next_month": next_month,
        "next_forecast": last_3_avg,
        "eval_count": len(eval_df),
    }
    return eval_df, metrics


# -----------------------------------------------------------------------------
# Load Data
# -----------------------------------------------------------------------------
try:
    sales_df = load_sales_data(SALES_FILE)
    segments_df = load_segments_data(SEGMENTS_FILE)
except Exception as exc:
    st.error(f"Failed to load datasets: {exc}")
    st.stop()


# -----------------------------------------------------------------------------
# Sidebar Navigation & Filters
# -----------------------------------------------------------------------------
st.sidebar.title("📊 Retail Intelligence")
st.sidebar.caption("PDS Engineering Project")
st.sidebar.divider()
st.sidebar.markdown("<div style='height: 340px;'></div>", unsafe_allow_html=True)

MODULES = [
    "📊 1. Executive Dashboard",
    "📈 2. Monthly Sales Revenue",
    "🏆 3. Top Products & Countries",
    "🎯 4. RFM Customer Segmentation",
    "🥧 5. Revenue by Segment",
    "🔮 6. 3-Month Moving Avg Forecast",
    "📏 7. Forecast Accuracy (MAE & MAPE)",
    "💡 8. Business Recommendations",
]

# Tabs navigation

st.sidebar.divider()
with st.sidebar.container(height=240):
    st.subheader("Interactive Filters")

    min_date, max_date, all_countries = get_sales_metadata(sales_df)
    date_range = st.date_input(
        "Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )

    if isinstance(date_range, tuple) and len(date_range) == 2:
        start_date, end_date = date_range
    else:
        start_date, end_date = min_date, max_date

    selected_countries = st.multiselect(
        "Countries (leave empty for all)",
        options=all_countries,
        default=[],
    )

    all_segments = sorted(segments_df["Segment"].dropna().unique().tolist())
    selected_segments = st.multiselect(
        "Customer Segments (RFM modules)",
        options=all_segments,
        default=all_segments,
    )

# Apply cached filters to sales_df
filter_key = (start_date, end_date, tuple(selected_countries))
filtered_sales = filter_sales_data(sales_df, start_date, end_date, tuple(selected_countries))

filtered_segments = segments_df[segments_df["Segment"].isin(selected_segments)] if selected_segments else segments_df

if filtered_sales.empty:
    st.warning("No sales records match the current filter selection. Please adjust your filters.")
    st.stop()


total_rev, total_orders, total_units, active_customers, country_count = compute_exec_kpis(filtered_sales, filter_key)

# -----------------------------------------------------------------------------
# Header
# -----------------------------------------------------------------------------
st.title("Retail Sales Intelligence & Business Insights")
st.caption(
    f"Showing **{len(filtered_sales):,}** transactions from **{start_date}** to **{end_date}** "
    f"across **{country_count}** countries."
)


# -----------------------------------------------------------------------------
# Module 1: Executive Dashboard
# -----------------------------------------------------------------------------
tabs = st.tabs(MODULES)

with tabs[0]:
    module_heading("Executive Dashboard", "#C084FC")

    aov = total_rev / total_orders if total_orders else 0.0

    st.markdown(
        f"""
        <div class="kpi-grid">
            <div class="kpi-card kpi-purple">
                <div class="kpi-header"><span class="kpi-icon">💰</span><span class="kpi-label">Total Revenue</span></div>
                <div class="kpi-value">{format_currency(total_rev)}</div>
            </div>
            <div class="kpi-card kpi-pink">
                <div class="kpi-header"><span class="kpi-icon">🛒</span><span class="kpi-label">Total Orders</span></div>
                <div class="kpi-value">{total_orders:,}</div>
            </div>
            <div class="kpi-card kpi-emerald">
                <div class="kpi-header"><span class="kpi-icon">📦</span><span class="kpi-label">Units Sold</span></div>
                <div class="kpi-value">{total_units:,}</div>
            </div>
            <div class="kpi-card kpi-orange">
                <div class="kpi-header"><span class="kpi-icon">👥</span><span class="kpi-label">Active Customers</span></div>
                <div class="kpi-value">{active_customers:,}</div>
            </div>
            <div class="kpi-card kpi-cyan">
                <div class="kpi-header"><span class="kpi-icon">💎</span><span class="kpi-label">Avg Order Value</span></div>
                <div class="kpi-value">{CURRENCY_SYMBOL}{aov:,.2f}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.divider()
    col_left, col_right = st.columns([2, 1])

    monthly = compute_monthly_series(filtered_sales, filter_key)
    with col_left:
        fig_trend = px.area(
            monthly,
            x="YearMonth",
            y="Revenue",
            title="Monthly Revenue Trend",
            labels={"YearMonth": "Month", "Revenue": f"Revenue ({CURRENCY_SYMBOL})"},
            template="plotly_dark",
        )
        fig_trend.update_traces(line_color="#a855f7", fillcolor="rgba(168, 85, 247, 0.22)")
        fig_trend.update_layout(height=420, paper_bgcolor="#202124", plot_bgcolor="#202124", title_font_color="#22D3EE", title_font_size=18, font=dict(size=14, color="#D4D4D8"), legend=dict(font=dict(size=13)))
        st.plotly_chart(fig_trend, use_container_width=True)

    with col_right:
        top_countries = (
            filtered_sales.groupby("Country", as_index=False)["TotalRevenue"]
            .sum()
            .sort_values("TotalRevenue", ascending=False)
            .head(6)
        )
        fig_c = px.bar(
            top_countries,
            x="TotalRevenue",
            y="Country",
            orientation="h",
            title="Top Countries by Revenue",
            labels={"TotalRevenue": f"Revenue ({CURRENCY_SYMBOL})", "Country": ""},
            template="plotly_dark",
            color="TotalRevenue",
            color_continuous_scale="Magenta",
        )
        fig_c.update_layout(height=420, yaxis={"categoryorder": "total ascending"}, coloraxis_showscale=False, paper_bgcolor="#202124", plot_bgcolor="#202124", title_font_color="#F472B6", title_font_size=18, font=dict(size=14, color="#D4D4D8"), legend=dict(font=dict(size=13)))
        st.plotly_chart(fig_c, use_container_width=True)


# -----------------------------------------------------------------------------
# Module 2: Monthly Sales Revenue Analysis
# -----------------------------------------------------------------------------
with tabs[1]:
    module_heading("Monthly Sales Revenue Analysis", "#22D3EE")
    monthly = compute_monthly_series(filtered_sales, filter_key)

    incomplete_months = monthly[~monthly["IsComplete"]]["YearMonth"].tolist()
    complete_only = monthly[monthly["IsComplete"]]
    peak_rev = complete_only["Revenue"].max() if not complete_only.empty else monthly["Revenue"].max()
    avg_rev = complete_only["Revenue"].mean() if not complete_only.empty else monthly["Revenue"].mean()
    latest_mom = monthly["MoM_Growth_%"].dropna().iloc[-1] if not monthly["MoM_Growth_%"].dropna().empty else 0.0

    render_kpi_cards([
        ("emerald", "📈", "Peak Complete Month", format_currency(peak_rev)),
        ("purple", "📊", "Avg Monthly Revenue", format_currency(avg_rev)),
        ("pink" if latest_mom < 0 else "cyan", "⚡", "Latest MoM Growth", f"{latest_mom:+.1f}%"),
        ("orange", "⚠️", "Incomplete Months", f"{len(incomplete_months)}"),
    ])

    if incomplete_months:
        st.markdown(
            f"<div class='section-note' style='border-left-color: #FBBF24;'>Note: Month(s) <b style='color:#FBBF24;'>{', '.join(incomplete_months)}</b> "
            "contain partial-month data and are flagged in amber below. They are excluded from forecasting evaluation.</div>",
            unsafe_allow_html=True,
        )

    monthly["Status"] = np.where(monthly["IsComplete"], "Complete Month", "Incomplete Month")

    fig_m = px.bar(
        monthly,
        x="YearMonth",
        y="Revenue",
        color="Status",
        title="Monthly Revenue (Complete vs. Incomplete Months)",
        labels={"YearMonth": "Month", "Revenue": f"Revenue ({CURRENCY_SYMBOL})"},
        color_discrete_map={"Complete Month": "#34D399", "Incomplete Month": "#FBBF24"},
        template="plotly_dark",
    )
    style_chart(fig_m, title_color="#22D3EE", height=420)
    st.plotly_chart(fig_m, use_container_width=True)

    col1, col2 = st.columns(2)
    with col1:
        mom_df = monthly.dropna(subset=["MoM_Growth_%"]).copy()
        mom_df["Direction"] = np.where(mom_df["MoM_Growth_%"] >= 0, "Positive", "Negative")
        fig_mom = px.bar(
            mom_df,
            x="YearMonth",
            y="MoM_Growth_%",
            color="Direction",
            color_discrete_map={"Positive": "#34D399", "Negative": "#F472B6"},
            title="Month-over-Month Revenue Growth (%)",
            labels={"YearMonth": "Month", "MoM_Growth_%": "MoM Growth (%)"},
            template="plotly_dark",
        )
        fig_mom.add_hline(y=0, line_dash="dash", line_color="#A1A1AA")
        style_chart(fig_mom, title_color="#34D399", height=380)
        st.plotly_chart(fig_mom, use_container_width=True)

    with col2:
        dow_df = compute_dow_revenue(filtered_sales, filter_key)
        fig_dow = px.bar(
            dow_df,
            x="DayName",
            y="TotalRevenue",
            title="Revenue by Day of Week",
            labels={"DayName": "Day", "TotalRevenue": f"Revenue ({CURRENCY_SYMBOL})"},
            template="plotly_dark",
            color_discrete_sequence=["#C084FC"],
        )
        style_chart(fig_dow, title_color="#C084FC", height=380)
        st.plotly_chart(fig_dow, use_container_width=True)

    with st.expander("View Monthly Summary Table"):
        display_m = monthly[["YearMonth", "Revenue", "Orders", "Units", "Customers", "MoM_Growth_%", "Status"]].copy()
        render_dark_table(
            display_m.style.format({"Revenue": f"{CURRENCY_SYMBOL}{{:,.2f}}", "MoM_Growth_%": "{:+.2f}%"})
        )


# -----------------------------------------------------------------------------
# Module 3: Top Products and Countries
# -----------------------------------------------------------------------------
with tabs[2]:
    module_heading("Top Products and Countries", "#F472B6")

    col_ctrl1, col_ctrl2 = st.columns([1, 2])
    top_n = col_ctrl1.slider("Select Top N", min_value=5, max_value=25, value=10, step=1)
    exclude_uk = col_ctrl2.checkbox("Exclude United Kingdom from Country Chart (to view international markets clearly)", value=False)

    prod_df, country_df = compute_product_country_stats(filtered_sales, filter_key)

    top_prod_name = prod_df.iloc[0]["Description"][:22] + "..." if len(prod_df) else "N/A"
    top_prod_rev = prod_df.iloc[0]["Revenue"] if len(prod_df) else 0.0
    top_prod_units = int(prod_df["Units"].max()) if len(prod_df) else 0

    render_kpi_cards([
        ("purple", "🏆", "Top Product Revenue", format_currency(top_prod_rev)),
        ("cyan", "📦", "Max Units (Single SKU)", f"{top_prod_units:,}"),
        ("emerald", "🌍", "Active Countries", f"{filtered_sales['Country'].nunique():,}"),
        ("pink", "🛍️", "Unique Products", f"{prod_df['StockCode'].nunique():,}"),
    ])

    c1, c2 = st.columns(2)
    with c1:
        top_prod_rev = prod_df.head(top_n)
        fig_pr = px.bar(
            top_prod_rev,
            x="Revenue",
            y="Description",
            orientation="h",
            title=f"Top {top_n} Products by Revenue",
            labels={"Revenue": f"Revenue ({CURRENCY_SYMBOL})", "Description": ""},
            template="plotly_dark",
            color="Revenue",
            color_continuous_scale="Blues",
        )
        fig_pr.update_layout(yaxis={"categoryorder": "total ascending"}, coloraxis_showscale=False)
        style_chart(fig_pr, title_color="#C084FC", height=420)
        st.plotly_chart(fig_pr, use_container_width=True)

    with c2:
        top_prod_qty = prod_df.sort_values("Units", ascending=False).head(top_n)
        fig_pq = px.bar(
            top_prod_qty,
            x="Units",
            y="Description",
            orientation="h",
            title=f"Top {top_n} Products by Units Sold",
            labels={"Units": "Units Sold", "Description": ""},
            template="plotly_dark",
            color="Units",
            color_continuous_scale="Teal",
        )
        fig_pq.update_layout(yaxis={"categoryorder": "total ascending"}, coloraxis_showscale=False)
        style_chart(fig_pq, title_color="#22D3EE", height=420)
        st.plotly_chart(fig_pq, use_container_width=True)

    plot_country_df = country_df[country_df["Country"] != "United Kingdom"] if exclude_uk else country_df
    fig_ctry = px.bar(
        plot_country_df.head(top_n),
        x="Country",
        y="Revenue",
        title=f"Top {top_n} Countries by Revenue" + (" (Excluding UK)" if exclude_uk else ""),
        labels={"Revenue": f"Revenue ({CURRENCY_SYMBOL})", "Country": "Country"},
        template="plotly_white",
        color="Revenue",
        color_continuous_scale="Purples",
    )
    fig_ctry.update_layout(coloraxis_showscale=False)
    style_chart(fig_ctry, title_color="#F472B6", height=400)
    st.plotly_chart(fig_ctry, use_container_width=True)

    with st.expander("Country Performance Table"):
        render_dark_table(
            country_df.style.format({"Revenue": f"{CURRENCY_SYMBOL}{{:,.2f}}", "Share_%": "{:.2f}%"})
        )


# -----------------------------------------------------------------------------
# Module 4: RFM Customer Segmentation
# -----------------------------------------------------------------------------
with tabs[3]:
    module_heading("RFM Customer Segmentation", "#34D399")

    if filtered_segments.empty:
        st.warning("No customer segments selected.")
        st.stop()

    render_kpi_cards([
        ("purple", "👥", "Segmented Customers", f"{len(filtered_segments):,}"),
        ("cyan", "⏱️", "Avg Recency (Days)", f"{filtered_segments['Recency'].mean():.1f}"),
        ("emerald", "🔁", "Avg Frequency", f"{filtered_segments['Frequency'].mean():.1f}"),
        ("pink", "💎", "Avg Monetary", f"{CURRENCY_SYMBOL}{filtered_segments['Monetary'].mean():,.2f}"),
    ])

    seg_summary = (
        filtered_segments.groupby("Segment", as_index=False)
        .agg(
            Customers=("CustomerID", "count"),
            Avg_Recency=("Recency", "mean"),
            Avg_Frequency=("Frequency", "mean"),
            Avg_Monetary=("Monetary", "mean"),
            Total_Monetary=("Monetary", "sum"),
        )
        .sort_values("Total_Monetary", ascending=False)
    )

    col_a, col_b = st.columns(2)
    with col_a:
        fig_cnt = px.bar(
            seg_summary,
            x="Segment",
            y="Customers",
            color="Segment",
            color_discrete_map=SEGMENT_COLORS,
            title="Customer Count by RFM Segment",
            template="plotly_dark",
        )
        fig_cnt.update_layout(showlegend=False)
        style_chart(fig_cnt, title_color="#34D399", height=400)
        st.plotly_chart(fig_cnt, use_container_width=True)

    with col_b:
        fig_scatter = px.scatter(
            filtered_segments,
            x="Recency",
            y="Frequency",
            size="Monetary",
            color="Segment",
            color_discrete_map=SEGMENT_COLORS,
            hover_data=["CustomerID", "R_Score", "F_Score", "M_Score"],
            title="Recency vs. Frequency (Bubble Size = Monetary)",
            render_mode="webgl",
            template="plotly_dark",
        )
        style_chart(fig_scatter, title_color="#22D3EE", height=400)
        st.plotly_chart(fig_scatter, use_container_width=True)

    render_dark_table(
        seg_summary.style.format(
            {
                "Avg_Recency": "{:.1f}",
                "Avg_Frequency": "{:.1f}",
                "Avg_Monetary": f"{CURRENCY_SYMBOL}{{:,.2f}}",
                "Total_Monetary": f"{CURRENCY_SYMBOL}{{:,.2f}}",
            }
        )
    )


# -----------------------------------------------------------------------------
# Module 5: Revenue Contribution by Segment
# -----------------------------------------------------------------------------
with tabs[4]:
    module_heading("Revenue Contribution by Segment", "#FB923C")

    seg_rev = (
        filtered_segments.groupby("Segment", as_index=False)
        .agg(
            Customers=("CustomerID", "count"),
            Total_Revenue=("Monetary", "sum"),
            Avg_Customer_Value=("Monetary", "mean"),
        )
        .sort_values("Total_Revenue", ascending=False)
    )
    total_seg_rev = seg_rev["Total_Revenue"].sum()
    seg_rev["Revenue_Share_%"] = (seg_rev["Total_Revenue"] / total_seg_rev) * 100.0 if total_seg_rev else 0.0
    seg_rev["Customer_Share_%"] = (seg_rev["Customers"] / seg_rev["Customers"].sum()) * 100.0

    top_seg = seg_rev.iloc[0] if not seg_rev.empty else None
    if top_seg is not None:
        render_kpi_cards([
            ("emerald", "🏆", f"Top Segment ({top_seg['Segment']})", format_currency(top_seg["Total_Revenue"])),
            ("purple", "🥧", "Top Segment Share", f"{top_seg['Revenue_Share_%']:.1f}%"),
            ("cyan", "💎", "Top Avg Customer Value", f"{CURRENCY_SYMBOL}{top_seg['Avg_Customer_Value']:,.2f}"),
        ])

    col1, col2 = st.columns(2)
    with col1:
        fig_pie = px.pie(
            seg_rev,
            names="Segment",
            values="Total_Revenue",
            color="Segment",
            color_discrete_map=SEGMENT_COLORS,
            hole=0.45,
            title="Revenue Share by Customer Segment",
            template="plotly_dark",
        )
        style_chart(fig_pie, title_color="#FB923C", height=420)
        st.plotly_chart(fig_pie, use_container_width=True)

    with col2:
        fig_bar = px.bar(
            seg_rev,
            x="Segment",
            y="Total_Revenue",
            color="Segment",
            color_discrete_map=SEGMENT_COLORS,
            text=seg_rev["Revenue_Share_%"].map(lambda x: f"{x:.1f}%"),
            title="Total Revenue by Segment",
            labels={"Total_Revenue": f"Revenue ({CURRENCY_SYMBOL})"},
            template="plotly_dark",
        )
        fig_bar.update_traces(textposition="outside")
        fig_bar.update_layout(showlegend=False)
        style_chart(fig_bar, title_color="#C084FC", height=420)
        st.plotly_chart(fig_bar, use_container_width=True)

    render_dark_table(
        seg_rev.style.format(
            {
                "Total_Revenue": f"{CURRENCY_SYMBOL}{{:,.2f}}",
                "Avg_Customer_Value": f"{CURRENCY_SYMBOL}{{:,.2f}}",
                "Revenue_Share_%": "{:.2f}%",
                "Customer_Share_%": "{:.2f}%",
            }
        )
    )


# -----------------------------------------------------------------------------
# Module 6: Three-Month Moving Average Revenue Forecast
# -----------------------------------------------------------------------------
with tabs[5]:
    module_heading("Three-Month Moving Average (3-MMA) Revenue Forecast", "#C084FC")

    monthly = compute_monthly_series(filtered_sales, filter_key)
    complete = monthly[monthly["IsComplete"]].copy().reset_index(drop=True)
    eval_df, metrics = compute_3mma_forecast(monthly, filter_key)

    incomplete_months = monthly[~monthly["IsComplete"]]["YearMonth"].tolist()
    st.markdown(
        "<div class='section-note'><b>Methodology:</b> Historical revenue is shown with a solid line. "
        "The 3-Month Moving Average (3-MMA) forecast is shown with a dashed line. "
        + (
            f"Incomplete month(s) (<b>{', '.join(incomplete_months)}</b>) are excluded from the forecast calculation."
            if incomplete_months
            else "All months in the selected range are complete."
        )
        + "</div>",
        unsafe_allow_html=True,
    )

    if len(complete) < 4:
        st.warning("At least 4 complete months are required to compute a 3-Month Moving Average forecast.")
    else:
        fig_fc = go.Figure()
        fig_fc.add_trace(
            go.Scatter(
                x=complete["YearMonth"],
                y=complete["Revenue"],
                mode="lines+markers",
                name="Historical Revenue (Actual)",
                line=dict(color="#22D3EE", width=3),
            )
        )
        fig_fc.add_trace(
            go.Scatter(
                x=eval_df["YearMonth"],
                y=eval_df["Forecast_3MMA"],
                mode="lines+markers",
                name="3-MMA Forecast (In-Sample)",
                line=dict(color="#C084FC", width=2.5, dash="dash"),
            )
        )
        if metrics["next_month"] is not None:
            fig_fc.add_trace(
                go.Scatter(
                    x=[metrics["next_month"]],
                    y=[metrics["next_forecast"]],
                    mode="markers+text",
                    name=f"Next Month Forecast ({metrics['next_month']})",
                    marker=dict(color="#F472B6", size=15, symbol="star"),
                    text=[format_currency(metrics["next_forecast"])],
                    textposition="top center",
                    textfont=dict(color="#F472B6", size=13),
                )
            )
        fig_fc.update_layout(
            title="Historical Revenue vs. 3-Month Moving Average Forecast",
            xaxis_title="Month",
            yaxis_title=f"Revenue ({CURRENCY_SYMBOL})",
            template="plotly_dark",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        )
        style_chart(fig_fc, title_color="#C084FC", height=440)
        st.plotly_chart(fig_fc, use_container_width=True)

        if metrics["next_month"] is not None:
            render_kpi_cards([
                ("pink", "🔮", f"Next-Month Forecast ({metrics['next_month']})", f"{CURRENCY_SYMBOL}{metrics['next_forecast']:,.2f}"),
                ("cyan", "📅", "Complete Months Used", f"{len(complete)}"),
            ])


# -----------------------------------------------------------------------------
# Module 7: Forecast Accuracy using MAE and MAPE
# -----------------------------------------------------------------------------
with tabs[6]:
    module_heading("Forecast Accuracy Evaluation (MAE & MAPE)", "#FBBF24")

    monthly = compute_monthly_series(filtered_sales, filter_key)
    eval_df, metrics = compute_3mma_forecast(monthly, filter_key)

    if eval_df.empty:
        st.warning("Not enough complete months in the selected range to evaluate forecast accuracy.")
    else:
        mape_color = "emerald" if metrics["mape"] < 20 else "orange"
        render_kpi_cards([
            ("cyan", "📏", "Mean Absolute Error (MAE)", f"{CURRENCY_SYMBOL}{metrics['mae']:,.2f}"),
            (mape_color, "🎯", "Mean Absolute % Error (MAPE)", f"{metrics['mape']:.2f}%"),
            ("purple", "📅", "Evaluated Complete Months", f"{metrics['eval_count']}"),
        ])

        fig_err = px.bar(
            eval_df,
            x="YearMonth",
            y="Error",
            title="Forecast Residuals (Actual − Forecast) by Month",
            labels={"YearMonth": "Month", "Error": f"Error ({CURRENCY_SYMBOL})"},
            color="Error",
            color_continuous_scale=["#F472B6", "#C084FC", "#34D399"],
            template="plotly_dark",
        )
        fig_err.add_hline(y=0, line_dash="dash", line_color="#A1A1AA")
        style_chart(fig_err, title_color="#FBBF24", height=400)
        st.plotly_chart(fig_err, use_container_width=True)

        render_dark_table(
            eval_df[["YearMonth", "Revenue", "Forecast_3MMA", "Error", "AbsError", "APE_%"]].style.format(
                {
                    "Revenue": f"{CURRENCY_SYMBOL}{{:,.2f}}",
                    "Forecast_3MMA": f"{CURRENCY_SYMBOL}{{:,.2f}}",
                    "Error": f"{CURRENCY_SYMBOL}{{:+,.2f}}",
                    "AbsError": f"{CURRENCY_SYMBOL}{{:,.2f}}",
                    "APE_%": "{:.2f}%",
                }
            )
        )


# -----------------------------------------------------------------------------
# Module 8: Business Recommendations
# -----------------------------------------------------------------------------
with tabs[7]:
    module_heading("Data-Driven Business Recommendations", "#34D399")

    monthly = compute_monthly_series(filtered_sales, filter_key)
    _, metrics = compute_3mma_forecast(monthly, filter_key)

    _, country_df = compute_product_country_stats(filtered_sales, filter_key)
    top_country = country_df.iloc[0]["Country"] if not country_df.empty else "N/A"
    top_country_share = float(country_df.iloc[0]["Share_%"]) if not country_df.empty else 0.0

    seg_totals = segments_df.groupby("Segment").agg(
        Count=("CustomerID", "count"),
        Revenue=("Monetary", "sum"),
    )
    total_seg_rev = seg_totals["Revenue"].sum()
    champ_share = (
        seg_totals.loc["Champions", "Revenue"] / total_seg_rev * 100.0
        if "Champions" in seg_totals.index
        else 0.0
    )
    at_risk_count = int(seg_totals.loc["At Risk", "Count"]) if "At Risk" in seg_totals.index else 0
    hibernating_count = int(seg_totals.loc["Hibernating", "Count"]) if "Hibernating" in seg_totals.index else 0

    col1, col2 = st.columns(2)
    with col1:
        st.markdown(
            f"""
            <div class="kpi-card kpi-emerald" style="margin-bottom: 1rem;">
                <div class="kpi-header"><span class="kpi-icon">🌟</span><span class="kpi-label" style="color:#34D399;">Positive Opportunity — Champions</span></div>
                <p style="color:#E4E4E7; margin:0; line-height:1.55;">
                    The <b style="color:#FFFFFF;">Champions</b> segment accounts for <b style="color:#34D399;">{champ_share:.1f}%</b> of segmented customer revenue.
                    Introduce VIP loyalty perks, early access to seasonal launches, and personalized bundles to maximize retention.
                </p>
            </div>
            <div class="kpi-card kpi-pink">
                <div class="kpi-header"><span class="kpi-icon">🚨</span><span class="kpi-label" style="color:#F472B6;">Retention Risk — At-Risk & Hibernating</span></div>
                <p style="color:#E4E4E7; margin:0; line-height:1.55;">
                    There are <b style="color:#F472B6;">{at_risk_count:,} At Risk</b> and <b style="color:#F472B6;">{hibernating_count:,} Hibernating</b> customers.
                    Deploy targeted email win-back campaigns with time-limited incentives to reactivate lapsed buyers.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col2:
        st.markdown(
            f"""
            <div class="kpi-card kpi-orange" style="margin-bottom: 1rem;">
                <div class="kpi-header"><span class="kpi-icon">⚠️</span><span class="kpi-label" style="color:#FBBF24;">Market Caution — Geographic Concentration</span></div>
                <p style="color:#E4E4E7; margin:0; line-height:1.55;">
                    <b style="color:#FFFFFF;">{top_country}</b> generates <b style="color:#FBBF24;">{top_country_share:.1f}%</b> of total revenue.
                    While maintaining strong domestic fulfillment, invest in localized marketing for high-potential European markets.
                </p>
            </div>
            <div class="kpi-card kpi-purple">
                <div class="kpi-header"><span class="kpi-icon">🔮</span><span class="kpi-label" style="color:#C084FC;">Strategic Plan — 3-MMA Inventory Forecasting</span></div>
                <p style="color:#E4E4E7; margin:0; line-height:1.55;">
                    The 3-Month Moving Average model achieves a <b style="color:#C084FC;">MAPE of {metrics['mape']:.2f}%</b>
                    (MAE: <b style="color:#22D3EE;">{CURRENCY_SYMBOL}{metrics['mae']:,.2f}</b>).
                    Use this baseline alongside seasonal Q4 peaks to optimize stock levels and reduce stockouts.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
