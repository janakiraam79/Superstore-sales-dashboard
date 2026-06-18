import streamlit as st
import pandas as pd
import plotly.express as px
import os

# -----------------------------
# Page Config
# -----------------------------
st.set_page_config(
    page_title="Superstore Sales Dashboard",
    page_icon="📊",
    layout="wide"
)

# -----------------------------
# Load Data
# -----------------------------
import os

@st.cache_data
def load_data():

    print("Current Folder:", os.getcwd())
    print("Files in Folder:", os.listdir())

    df = pd.read_csv("Sample - Superstore.csv", encoding="latin1")

    df["Order Date"] = pd.to_datetime(df["Order Date"])

    return df

df = load_data()
st.title("📊 Superstore Sales KPI Dashboard")
st.markdown("---")
# -----------------------------
# Sidebar Filters
# -----------------------------
st.sidebar.header("Filters")

region = st.sidebar.multiselect(
    "Select Region",
    options=df["Region"].unique(),
    default=df["Region"].unique()
)

category = st.sidebar.multiselect(
    "Select Category",
    options=df["Category"].unique(),
    default=df["Category"].unique()
)
start_date = st.sidebar.date_input(
    "Start Date",
    df["Order Date"].min().date()
)

end_date = st.sidebar.date_input(
    "End Date",
    df["Order Date"].max().date()
)

filtered_df = df[
    (df["Region"].isin(region))
    &
    (df["Category"].isin(category))
    &
    (df["Order Date"] >= pd.to_datetime(start_date))
    &
    (df["Order Date"] <= pd.to_datetime(end_date))
]

# -----------------------------
# KPI Metrics
# -----------------------------
total_sales = filtered_df["Sales"].sum()
total_profit = filtered_df["Profit"].sum()
total_orders = filtered_df["Order ID"].nunique()
profit_margin = (total_profit / total_sales) * 100

col1, col2, col3, col4 = st.columns(4)

col1.metric("💰 Total Sales", f"${total_sales:,.0f}")
col2.metric("📈 Total Profit", f"${total_profit:,.0f}")
col3.metric("🛒 Orders", total_orders)
col4.metric("📊 Profit Margin", f"{profit_margin:.2f}%")

st.markdown("---")

# -----------------------------
# Monthly Sales Trend
# -----------------------------
st.subheader("Monthly Sales Trend")

monthly_sales = filtered_df.groupby(
    filtered_df["Order Date"].dt.to_period("M")
)["Sales"].sum().reset_index()

monthly_sales["Order Date"] = monthly_sales["Order Date"].astype(str)

fig = px.line(
    monthly_sales,
    x="Order Date",
    y="Sales",
    markers=True
)

st.plotly_chart(fig, use_container_width=True)

# -----------------------------
# Sales by Category
# -----------------------------
col1, col2 = st.columns(2)

with col1:
    st.subheader("Sales by Category")

    category_sales = filtered_df.groupby(
        "Category"
    )["Sales"].sum().reset_index()

    fig = px.bar(
        category_sales,
        x="Category",
        y="Sales"
    )

    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("Profit by Category")

    category_profit = filtered_df.groupby(
        "Category"
    )["Profit"].sum().reset_index()

    fig = px.pie(
        category_profit,
        names="Category",
        values="Profit"
    )

    st.plotly_chart(fig, use_container_width=True)

# -----------------------------
# Top Products
# -----------------------------
st.subheader("Top 10 Products by Sales")

top_products = (
    filtered_df.groupby("Sub-Category")["Sales"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
    .reset_index()
)

fig = px.bar(
    top_products,
    x="Sales",
    y="Sub-Category",
    orientation="h"
)

st.plotly_chart(fig, use_container_width=True)
st.subheader("👥 Top 10 Customers")

top_customers = (
    filtered_df.groupby("Customer Name")["Sales"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
    .reset_index()
)

fig = px.bar(
    top_customers,
    x="Sales",
    y="Customer Name",
    orientation="h",
    title="Top 10 Customers by Sales"
)

st.plotly_chart(fig, use_container_width=True)

# -----------------------------
# Region Analysis
# -----------------------------
st.subheader("Sales by Region")

region_sales = (
    filtered_df.groupby("Region")["Sales"]
    .sum()
    .reset_index()
)

fig = px.bar(
    region_sales,
    x="Region",
    y="Sales"
)

st.plotly_chart(fig, use_container_width=True)

# -----------------------------
# Business Insights
# -----------------------------
st.subheader("Business Insights")

best_region = region_sales.sort_values(
    "Sales",
    ascending=False
).iloc[0]["Region"]

best_category = category_sales.sort_values(
    "Sales",
    ascending=False
).iloc[0]["Category"]

best_customer = (
    filtered_df.groupby("Customer Name")["Sales"]
    .sum()
    .sort_values(ascending=False)
    .index[0]
)

st.success(
    f"Highest sales region: {best_region}"
)

st.info(
    f"Top customer: {best_customer}"
)

st.warning(
    f"Best performing category: {best_category}"
)

# -----------------------------
# Raw Data
# -----------------------------
st.subheader("💡 Business Insights")
with st.expander("View Dataset"):
    st.dataframe(filtered_df)