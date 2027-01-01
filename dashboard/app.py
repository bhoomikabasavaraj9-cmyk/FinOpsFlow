
from pathlib import Path

import duckdb
import plotly.graph_objects as go
import plotly.express as px
import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATABASE_PATH = PROJECT_ROOT / "data" / "processed" / "finops.db"

PROVIDER_COLORS = {
    "AWS": "#3988E8",
    "Azure": "#20B99A",
    "GCP": "#E5A642"
}


st.set_page_config(
    page_title="FinOpsFlow | Cloud Cost Intelligence",
    page_icon="📊",
    layout="wide"
)


# Dashboard heading
st.title("FinOpsFlow")
st.subheader("Cloud Cost Intelligence & Unit Economics Engine")

st.markdown(
    "Monitor cloud spending across providers and understand "
    "your application cost efficiency."
)


# Dashboard styling

st.markdown("""
<style>
    .stApp {
        background-color: #F3F6FB;
    }

    h1, h2, h3 {
        color: #17365D !important;
        font-weight: 700 !important;
    }

    p, label, .stMarkdown {
        color: #334155;
    }

    [data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #D5DFEB;
        padding: 22px;
        border-radius: 14px;
        box-shadow: 0 3px 10px rgba(20, 40, 70, 0.06);
    }

    [data-testid="stMetricLabel"] {
        color: #52647A !important;
        font-weight: 600;
    }

    [data-testid="stMetricValue"] {
        color: #17365D !important;
        font-weight: 700;
    }

    [data-testid="stDateInput"] input {
        background-color: #FFFFFF !important;
        color: #17365D !important;
        border: 1px solid #CBD5E1 !important;
        border-radius: 8px;
    }

    div[data-testid="stPlotlyChart"] {
        background-color: #FFFFFF;
        padding: 14px;
        border-radius: 14px;
        border: 1px solid #DCE5F0;
        box-shadow: 0 3px 10px rgba(20, 40, 70, 0.04);
    }

    div[data-testid="stDataFrame"] {
        background-color: #FFFFFF;
        border-radius: 12px;
    }

    hr {
        border-color: #DCE5F0;
    }
</style>
""", unsafe_allow_html=True)



# Consistent Plotly chart styling

def style_chart(chart):
    chart.update_layout(
        template="plotly_white",
        height=450,
        autosize=True,
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(
            family="Arial",
            color="#334155",
            size=14
        ),
        title_font=dict(
            size=20,
            color="#17365D"
        ),
        margin=dict(l=40, r=40, t=70, b=50),
        xaxis=dict(
            showgrid=False,
            zeroline=False
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor="#E8EEF5",
            zeroline=False
        ),
        legend_title_text="Cloud Provider"
    )
    return chart


@st.cache_resource
def get_connection():
    if not DATABASE_PATH.exists():
        raise FileNotFoundError(
            f"DuckDB database not found: {DATABASE_PATH}"
        )

    return duckdb.connect(str(DATABASE_PATH), read_only=True)

def get_unit_economics_data(con):
    query = """
        SELECT *
        FROM fct_daily_unit_economics
        ORDER BY UsageDate
    """
    return con.execute(query).fetchdf()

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
        # Load filtered unit economics data
    unit_economics_data = get_unit_economics_data(con)

    unit_economics_data = unit_economics_data[
        (unit_economics_data["UsageDate"].dt.date >= start_date)
        & (unit_economics_data["UsageDate"].dt.date <= end_date)
    ]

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

    # Service-wise cloud spending
    service_data = con.execute("""
        SELECT
            Provider,
            ServiceCategory,
            ROUND(SUM(BilledCost), 2) AS TotalCost
        FROM combined_focus
        WHERE CAST(ChargePeriodStart AS DATE)
        BETWEEN ? AND ?
        GROUP BY Provider, ServiceCategory
        ORDER BY TotalCost DESC
    """, [start_date, end_date]).fetchdf()

    # Monthly cloud spending
    monthly_data = con.execute("""
        SELECT
            DATE_TRUNC('month', ChargePeriodStart) AS BillingMonth,
            Provider,
            ROUND(SUM(BilledCost), 2) AS MonthlyCost
        FROM combined_focus
        WHERE CAST(ChargePeriodStart AS DATE)
        BETWEEN ? AND ?
        GROUP BY BillingMonth, Provider
        ORDER BY BillingMonth
    """, [start_date, end_date]).fetchdf()

    # Daily cloud spending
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
    col3.metric(
        "Cloud Providers",
        provider_data["Provider"].nunique()
    )

    # Provider spending chart
    st.divider()
    st.subheader("Provider-wise Cloud Spending")

    if not provider_data.empty:
        provider_chart = px.bar(
            provider_data,
            x="Provider",
            y="TotalCost",
            color="Provider",
            color_discrete_map=PROVIDER_COLORS,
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

        st.plotly_chart(
            style_chart(provider_chart),
            width="stretch"
        )
    else:
        st.info("No billing records found for this date range.")

    # Service-wise spending chart
    st.divider()
    st.subheader("Service-wise Cloud Cost Breakdown")

    if not service_data.empty:
        service_chart = px.bar(
            service_data,
            x="ServiceCategory",
            y="TotalCost",
            color="Provider",
            color_discrete_map=PROVIDER_COLORS,
            barmode="group",
            text_auto=",.2f",
            title="Cloud Spending by Service Category",
            labels={
                "ServiceCategory": "Service Category",
                "TotalCost": "Total Cost (USD)",
                "Provider": "Cloud Provider"
            }
        )

        service_chart.update_layout(
            xaxis_title="Service Category",
            yaxis_title="Total Cost (USD)",
            xaxis_tickangle=-30
        )

        st.plotly_chart(
            style_chart(service_chart),
            width="stretch"
        )
    else:
        st.info("No service cost data available for this period.")


    # Service cost distribution donut chart
    st.divider()
    st.subheader("Cloud Cost Distribution")

    if not service_data.empty:
        distribution_chart = px.pie(
            service_data,
            names="ServiceCategory",
            values="TotalCost",
            color="Provider",
            color_discrete_map=PROVIDER_COLORS,
            hole=0.55,
            title="Cloud Spending Distribution by Service",
            hover_data=["Provider"],
        )

        distribution_chart.update_traces(
            textposition="inside",
            textinfo="percent",
            hole=0.55
        )

        st.plotly_chart(
            style_chart(distribution_chart),
            width="stretch"
        )
    else:
        st.info("No cost distribution data available.")


    # Sankey cloud cost allocation diagram
    st.divider()
    st.subheader("Cloud Cost Allocation Flow")

    if not service_data.empty:
        providers = service_data["Provider"].unique().tolist()
        services = service_data["ServiceCategory"].unique().tolist()

        labels = providers + services

        provider_index = {
            name: index for index, name in enumerate(providers)
        }

        service_index = {
            name: len(providers) + index
            for index, name in enumerate(services)
        }

        sources = [
            provider_index[row["Provider"]]
            for _, row in service_data.iterrows()
        ]

        targets = [
            service_index[row["ServiceCategory"]]
            for _, row in service_data.iterrows()
        ]

        values = service_data["TotalCost"].tolist()

        sankey_chart = go.Figure(
            data=[
                go.Sankey(
                    node=dict(
                        pad=25,
                        thickness=22,
                        label=labels,
                        color=["#3988E8"] * len(providers)
                        + ["#20B99A"] * len(services)
                    ),
                    link=dict(
                        source=sources,
                        target=targets,
                        value=values,
                        color="rgba(100, 140, 180, 0.30)"
                    )
                )
            ]
        )

        sankey_chart.update_layout(
            title="Cloud Provider to Service Cost Flow",
            height=500,
            template="plotly_white",
            paper_bgcolor="#FFFFFF",
            font=dict(
                size=14,
                color="#334155"
            )
        )

        st.plotly_chart(
            sankey_chart,
            width="stretch"
        )
    else:
        st.info("No data available for the Sankey diagram.")


    # Cloud cost waterfall chart
    st.divider()
    st.subheader("Cloud Cost Waterfall Analysis")

    if not service_data.empty:
        waterfall_data = service_data.copy()

        waterfall_data["ServiceLabel"] = (
            waterfall_data["Provider"]
            + " - "
            + waterfall_data["ServiceCategory"]
        )

        waterfall_chart = go.Figure(
            go.Waterfall(
                name="Cloud Cost",
                orientation="v",
                measure=(
                    ["relative"] * len(waterfall_data) + ["total"]
                ),
                x=(
                    waterfall_data["ServiceLabel"].tolist()
                    + ["Total Cloud Cost"]
                ),
                y=(
                    waterfall_data["TotalCost"].tolist()
                    + [0]
                ),
                connector={"line": {"color": "#94A3B8"}},
                increasing={"marker": {"color": "#3988E8"}},
                totals={"marker": {"color": "#20B99A"}},
                text=[
                    f"${value:,.2f}"
                    for value in waterfall_data["TotalCost"]
                ] + [f"${waterfall_data['TotalCost'].sum():,.2f}"],
                textposition="outside"
            )
        )

        waterfall_chart.update_layout(
            title="Service Contributions to Total Cloud Spending",
            template="plotly_white",
            height=500,
            paper_bgcolor="#FFFFFF",
            plot_bgcolor="#FFFFFF",
            yaxis_title="Cloud Cost (USD)",
            xaxis_title="Cloud Services",
            xaxis_tickangle=-30
        )

        st.plotly_chart(
            waterfall_chart,
            width="stretch"
        )
    else:
        st.info("No data available for the waterfall chart.")

    # Monthly spending chart
    st.divider()
    st.subheader("Monthly Cloud Spending Analysis")

    if not monthly_data.empty:
        monthly_chart = px.bar(
            monthly_data,
            x="BillingMonth",
            y="MonthlyCost",
            color="Provider",
            color_discrete_map=PROVIDER_COLORS,
            barmode="group",
            text_auto=",.2f",
            title="Monthly Cloud Spending by Provider",
            labels={
                "BillingMonth": "Billing Month",
                "MonthlyCost": "Monthly Cost (USD)",
                "Provider": "Cloud Provider"
            }
        )

        monthly_chart.update_layout(
            xaxis_title="Billing Month",
            yaxis_title="Monthly Cost (USD)"
        )

        st.plotly_chart(
            style_chart(monthly_chart),
            width="stretch"
        )
    else:
        st.info("No monthly spending data available.")

    # Daily spending chart
    st.divider()
    st.subheader("Daily Cloud Spending Trend")

    if not daily_data.empty:
        daily_chart = px.line(
            daily_data,
            x="BillingDate",
            y="DailyCost",
            color="Provider",
            color_discrete_map=PROVIDER_COLORS,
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

        st.plotly_chart(
            style_chart(daily_chart),
            width="stretch"
        )
    else:
        st.info("No daily spending data available for this period.")

    st.caption(
        "AWS billing data covers November 2026, while Azure "
        "billing data covers June 2024. Their billing periods "
        "do not overlap."
    )

        # Unit economics dashboard
    st.divider()
    st.subheader("Application Unit Economics")

    if not unit_economics_data.empty:
        total_premium_users = unit_economics_data["PremiumUsers"].sum()
        total_free_users = unit_economics_data["FreeUsers"].sum()
        total_api_requests = unit_economics_data["APIRequests"].sum()

        total_premium_cost = unit_economics_data[
            "PremiumAllocatedCost"
        ].sum()

        total_free_cost = unit_economics_data[
            "FreeAllocatedCost"
        ].sum()

        total_usage_cost = unit_economics_data[
            "TotalCloudCost"
        ].sum()

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Cost per Premium User",
            f"${total_premium_cost / total_premium_users:.4f}"
            if total_premium_users else "N/A"
        )

        col2.metric(
            "Cost per Free User",
            f"${total_free_cost / total_free_users:.4f}"
            if total_free_users else "N/A"
        )

        col3.metric(
            "Cost per API Request",
            f"${total_usage_cost / total_api_requests:.6f}"
            if total_api_requests else "N/A"
        )

        economics_chart = px.line(
            unit_economics_data,
            x="UsageDate",
            y=[
                "CostPerPremiumUser",
                "CostPerFreeUser",
                "CostPerAPIRequest"
            ],
            title="Daily Application Unit Cost Trends",
            labels={
                "UsageDate": "Date",
                "value": "Cost (USD)",
                "variable": "Metric"
            }
        )

        st.plotly_chart(
            style_chart(economics_chart),
            width="stretch"
        )

        st.caption(
            "Unit economics use synthetic application usage data "
            "and AWS cloud costs for November 2026. Costs are "
            "allocated proportionally by user count."
        )

    else:
        st.info(
            "No unit economics data available for the selected period."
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
