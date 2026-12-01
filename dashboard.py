import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Nellore Restaurant Analytics", layout="wide")
st.title("Nellore Food Delivery & Restaurant Strategy Dashboard")

df = pd.read_csv("nellore_orders.csv")
delivered = df[df["status"] == "Delivered"]

# Sidebar filters
zone_filter = st.sidebar.multiselect(
    "Filter Nellore Locality",
    options=df["nellore_zone"].unique(),
    default=list(df["nellore_zone"].unique()),
)
cuisine_filter = st.sidebar.multiselect(
    "Filter Cuisine",
    options=df["cuisine"].unique(),
    default=list(df["cuisine"].unique()),
)

filtered = delivered[
    (delivered["nellore_zone"].isin(zone_filter))
    & (delivered["cuisine"].isin(cuisine_filter))
]

# Top KPIs
c1, c2, c3, c4 = st.columns(4)
c1.metric("Delivered Orders", f"{len(filtered):,}")
c2.metric("Average Order Value", f"₹{filtered['final_bill'].mean():.0f}")
c3.metric("Avg Net Profit / Order", f"₹{filtered['net_profit'].mean():.1f}")
c4.metric("Avg Rating", f"{filtered['rating'].mean():.2f} / 5")

col1, col2 = st.columns(2)
with col1:
    st.subheader("1. Where to Open: Orders vs. Competitors")
    zone_df = (
        filtered.groupby(["nellore_zone", "zone_competitors"])
        .agg(orders=("order_id", "count"), aov=("final_bill", "mean"))
        .reset_index()
    )
    fig1 = px.scatter(
        zone_df,
        x="zone_competitors",
        y="orders",
        size="aov",
        text="nellore_zone",
        color="nellore_zone",
        labels={"zone_competitors": "Existing Competitors", "orders": "Order Demand"},
    )
    st.plotly_chart(fig1, use_container_width=True)

with col2:
    st.subheader("2. Which Cuisine: Volume & Net Profit")
    cui_df = (
        filtered.groupby("cuisine")
        .agg(orders=("order_id", "count"), avg_profit=("net_profit", "mean"))
        .reset_index()
    )
    fig2 = px.bar(
        cui_df,
        x="cuisine",
        y="orders",
        color="avg_profit",
        color_continuous_scale="Viridis",
    )
    st.plotly_chart(fig2, use_container_width=True)

col3, col4 = st.columns(2)
with col3:
    st.subheader("3. Price Distribution (Final Bill ₹)")
    fig3 = px.histogram(filtered, x="final_bill", nbins=20, color="has_combo")
    st.plotly_chart(fig3, use_container_width=True)

with col4:
    st.subheader("4. Hourly Online Order Demand")
    hr_df = filtered.groupby("order_hour").size().reset_index(name="orders")
    fig4 = px.line(hr_df, x="order_hour", y="orders", markers=True)
    st.plotly_chart(fig4, use_container_width=True)
