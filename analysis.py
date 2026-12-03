from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "clean" / "orders_clean.csv"
OUT = ROOT / "outputs"
OUT.mkdir(exist_ok=True)
df = pd.read_csv(DATA, parse_dates=["order_date"])

# Summary tables
summary = df[["quantity", "unit_price", "order_value", "delivery_days", "rating"]].describe()
summary.to_csv(OUT / "summary_statistics.csv")
city = (df.groupby("city")["order_value"]
        .agg(order_count="count", mean_order_value="mean", median_order_value="median")
        .sort_values("mean_order_value", ascending=False))
city.to_csv(OUT / "city_analysis.csv")
category = df.groupby("category")["order_value"].sum().sort_values(ascending=False)
category.to_csv(OUT / "category_revenue.csv")
monthly = df.groupby("month")["order_id"].count()
monthly.to_csv(OUT / "monthly_orders.csv")

# Chart 1: average order value by city
ax = city["mean_order_value"].sort_values().plot(kind="barh", figsize=(9, 5))
ax.set_title("Average order value by city")
ax.set_xlabel("Average order value (PKR)")
ax.set_ylabel("City")
plt.tight_layout()
plt.savefig(OUT / "01_average_order_value_by_city.png", dpi=160)
plt.close()

# Chart 2: distribution of order value
fig, ax = plt.subplots(figsize=(9, 5))
df["order_value"].dropna().plot(kind="hist", bins=35, ax=ax)
ax.set_title("Distribution of order value")
ax.set_xlabel("Order value (PKR)")
ax.set_ylabel("Number of orders")
plt.tight_layout()
plt.savefig(OUT / "02_order_value_distribution.png", dpi=160)
plt.close()

# Chart 3: delivery days vs rating
fig, ax = plt.subplots(figsize=(9, 5))
ax.scatter(df["delivery_days"], df["rating"], alpha=0.35)
ax.set_title("Delivery time vs customer rating")
ax.set_xlabel("Delivery days")
ax.set_ylabel("Customer rating (1–5)")
plt.tight_layout()
plt.savefig(OUT / "03_delivery_vs_rating.png", dpi=160)
plt.close()

# Chart 4: monthly order count
fig, ax = plt.subplots(figsize=(9, 5))
monthly.plot(kind="line", marker="o", ax=ax)
ax.set_title("Orders per month")
ax.set_xlabel("Month")
ax.set_ylabel("Number of orders")
plt.tight_layout()
plt.savefig(OUT / "04_monthly_orders.png", dpi=160)
plt.close()

# Evidence-based findings
top_city = city.iloc[0]

slow_data = df[df["delivery_days"] >= 6]
fast_data = df[df["delivery_days"].between(1, 2)]

print("Electronics order count:",
      df[df["category"] == "Electronics"].shape[0])

slow = slow_data["rating"].mean()
fast = fast_data["rating"].mean()

slow_count = slow_data["rating"].count()
fast_count = fast_data["rating"].count()

print("Slow delivery average rating:", slow)
print("Slow delivery order count:", slow_count)

print("Fast delivery average rating:", fast)
print("Fast delivery order count:", fast_count)
cat_share = (category / category.sum() * 100).sort_values(ascending=False)
top_cat = cat_share.index[0]
top_month = monthly.idxmax()
findings = [
    f"{top_city.name} has the highest mean order value at PKR {top_city.mean_order_value:,.0f} "
    f"(n={int(top_city.order_count):,} orders with a calculable order value).",
    f"Orders delivered in 6 or more days have an average rating of {slow:.2f}, "
    f"compared with {fast:.2f} for deliveries taking 1–2 days. This is an association, not proof of causation.",
    f"{top_cat} contributes the largest share of recorded order revenue at {cat_share.iloc[0]:.1f}% "
    f"of revenue with a calculable order value.",
    f"{top_month} has the highest number of orders ({int(monthly.max()):,}). "
    "A single peak month does not by itself establish a long-term trend."
]
(OUT / "findings.txt").write_text("\n".join(f"{i+1}. {x}" for i,x in enumerate(findings)), encoding="utf-8")
print("\n".join(findings))
