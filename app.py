from pathlib import Path
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "clean" / "orders_clean.csv"

st.set_page_config(page_title="ShopLane Data Dashboard", page_icon="🛍️", layout="wide")
st.title("ShopLane — Orders & Insights Dashboard")
st.caption("Interactive exploration of the cleaned synthetic ShopLane dataset.")

@st.cache_data
def load_data():
    return pd.read_csv(DATA, parse_dates=["order_date"])

df = load_data()
cities = sorted(df["city"].dropna().unique())
categories = sorted(df["category"].dropna().unique())
selected_cities = st.sidebar.multiselect("Filter by city", cities, default=cities)
selected_categories = st.sidebar.multiselect("Filter by category", categories, default=categories)
filtered = df[df["city"].isin(selected_cities) & df["category"].isin(selected_categories)]

c1, c2, c3 = st.columns(3)
c1.metric("Orders in view", f"{len(filtered):,}")
c2.metric("Total order value", f"PKR {filtered['order_value'].sum(skipna=True):,.0f}")
c3.metric("Median order value", f"PKR {filtered['order_value'].median():,.0f}" if filtered["order_value"].notna().any() else "N/A")

left, right = st.columns(2)
with left:
    st.subheader("Revenue by category")
    st.bar_chart(filtered.groupby("category")["order_value"].sum().sort_values(ascending=False))
with right:
    st.subheader("Orders by city")
    st.bar_chart(filtered.groupby("city")["order_id"].count().sort_values(ascending=False))

st.subheader("Monthly orders")
monthly = filtered.groupby("month")["order_id"].count()
st.line_chart(monthly)

st.subheader("Delivery time and rating")
st.scatter_chart(filtered.dropna(subset=["delivery_days", "rating"]),
                 x="delivery_days", y="rating", color="city")

st.subheader("Filtered order records")
st.dataframe(filtered, use_container_width=True)
st.caption("Missing delivery days/ratings are retained as missing; summary calculations exclude missing values.")
