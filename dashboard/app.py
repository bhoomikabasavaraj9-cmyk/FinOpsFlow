
from pathlib import Path

import duckdb
import plotly.express as px
import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATABASE_PATH = PROJECT_ROOT / "data" / "processed" / "finops.db"


st.set_page_config(
    page_title="FinOpsFlow | Cloud Cost Intelligence",
    page_icon="📊",
    layout="wide"
)

st.title("FinOpsFlow")
st.subheader("Cloud Cost Intelligence & Unit Economics Engine")

st.markdown(
    "Monitor cloud spending across providers and understand "
    "your application cost efficiency."
)


@st.cache_resource
def get_connection():
    if not DATABASE_PATH.exists():
        raise FileNotFoundError(
            f"DuckDB database not found: {DATABASE_PATH}"
        )

    return duckdb.connect(str(DATABASE_PATH), read_only=True)


try:
    con = get_connection()

    # Billing date filter
    st.subheader("Filter Billing Period")

    min_date, max_date = con.execute("""
        SELECT
            MIN(CAST(ChargePeriodStart AS DATE)),
            MAX(CAST(ChargePeriodStart AS DATE))
        FROM combined_focus
    """).fetchone()

    selected_dates = st.date_input(
        "Select billing date range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
        format="YYYY-MM-DD"
    )

    if len(selected_dates) != 2:
        st.info("Please select both a start date and an end date.")
        st.stop()

    start_date, end_date = selected_dates

    if start_date > end_date:
        st.error("Start date cannot be after end date.")
        st.stop()

    # Filtered KPI metrics
    total_cost = con.execute("""
        SELECT SUM(BilledCost)
        FROM combined_focus
        WHERE CAST(ChargePeriodStart AS DATE)
        BETWEEN ? AND ?
    """, [start_date, end_date]).fetchone()[0] or 0

    total_records = con.execute("""
        SELECT COUNT(*)
        FROM combined_focus
        WHERE CAST(ChargePeriodStart AS DATE)
        BETWEEN ? AND ?
    """, [start_date, end_date]).fetchone()[0]

    provider_data = con.execute("""
        SELECT
            Provider,
            ROUND(SUM(BilledCost), 2) AS TotalCost
        FROM combined_focus
        WHERE CAST(ChargePeriodStart AS DATE)
        BETWEEN ? AND ?
        GROUP BY Provider
        ORDER BY Provider
    """, [start_date, end_date]).fetchdf()

    daily_data = con.execute("""
        SELECT
            CAST(ChargePeriodStart AS DATE) AS BillingDate,
            Provider,
            ROUND(SUM(BilledCost), 2) AS DailyCost
        FROM combined_focus
        WHERE CAST(ChargePeriodStart AS DATE)
        BETWEEN ? AND ?
        GROUP BY BillingDate, Provider
        ORDER BY BillingDate
    """, [start_date, end_date]).fetchdf()

    # KPI metrics
    st.divider()

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Cloud Cost", f"${total_cost:,.2f}")
    col2.metric("Total Billing Records", f"{total_records:,}")
    col3.metric("Cloud Providers", provider_data["Provider"].nunique())

    # Provider spending chart
    st.divider()
    st.subheader("Provider-wise Cloud Spending")

    if not provider_data.empty:
        provider_chart = px.bar(
            provider_data,
            x="Provider",
            y="TotalCost",
            color="Provider",
            text_auto=",.2f",
            title="Total Billed Cost by Cloud Provider",
            labels={
                "Provider": "Cloud Provider",
                "TotalCost": "Billed Cost (USD)"
            }
        )

        provider_chart.update_layout(
            showlegend=False,
            yaxis_title="Billed Cost (USD)",
            xaxis_title="Cloud Provider"
        )

        st.plotly_chart(provider_chart, width="stretch")
    else:
        st.info("No billing records found for this date range.")

    # Daily spending chart
    st.divider()
    st.subheader("Daily Cloud Spending Trend")

    if not daily_data.empty:
        daily_chart = px.line(
            daily_data,
            x="BillingDate",
            y="DailyCost",
            color="Provider",
            markers=True,
            title="Daily Billed Cost by Provider",
            labels={
                "BillingDate": "Billing Date",
                "DailyCost": "Daily Cost (USD)",
                "Provider": "Cloud Provider"
            }
        )

        daily_chart.update_layout(
            yaxis_title="Daily Cost (USD)",
            xaxis_title="Billing Date",
            hovermode="x unified"
        )

        st.plotly_chart(daily_chart, width="stretch")
    else:
        st.info("No daily spending data available for this period.")

    st.caption(
        "AWS billing data covers November 2026, while Azure "
        "billing data covers June 2024. Their billing periods "
        "do not overlap."
    )

    # Provider billing summary
    st.divider()
    st.subheader("Provider Billing Summary")

    billing_summary = con.execute("""
        SELECT
            Provider,
            ROUND(SUM(BilledCost), 2) AS TotalBilledCost,
            COUNT(*) AS BillingRecords,
            MIN(CAST(ChargePeriodStart AS DATE)) AS FirstBillingDate,
            MAX(CAST(ChargePeriodStart AS DATE)) AS LastBillingDate
        FROM combined_focus
        WHERE CAST(ChargePeriodStart AS DATE)
        BETWEEN ? AND ?
        GROUP BY Provider
        ORDER BY Provider
    """, [start_date, end_date]).fetchdf()

    st.dataframe(
        billing_summary,
        width="stretch",
        hide_index=True
    )

except Exception as error:
    st.error(f"Dashboard error: {error}")
