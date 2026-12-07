"""
ISM2411 Capstone — Retail Sales Analysis
Author: Jose Bautista-Chavez
Date:   12/6/2026

Business Questions:
  1. Which region generates the highest number of sales?
  2. Which months, if any, did other customer segments surpass Corporate in total revenue?
  3. Which customer segment generates the highest overall revenue among product categories?

AI Disclosure: AI was used to figure out how to add number labels to bar graphs (lines 88, 120, 121),
print specific revenue values to compare (lines 97, 98), and research additional attributes I could
add to my charts for visual purposes.

"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# ── 1. LOAD ───────────────────────────────────────────────────
DATA_FILE = "data/capstone_retail.csv"
df = pd.read_csv(DATA_FILE)
print("Raw shape:", df.shape)
print(df.head())
df.info()
print(df.isnull().sum())

# ── 2. CLEAN ──────────────────────────────────────────────────
# Standardize column names
df.columns = df.columns.str.lower().str.replace(" ", "_")

# Drop rows missing essential identifiers
# Reason: cannot attribute revenue without an order date
df = df.dropna(subset=["order_date"])

# Parse order_date — coerce bad dates to NaT
df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")

# Fix unit_price: strip "$" and ",", convert to float
df["unit_price"] = df["unit_price"].str.replace("$", "", regex=False)
df["unit_price"] = df["unit_price"].str.replace(",", "", regex=False).astype(float)

# Exclude returns (negative unit_price)
# Reason: question focuses on forward sales; returns analyzed separately
df = df[df["unit_price"] >= 0]

# Remove impossible values that describe() reveals
# Reason: a quantity of 9999 is a placeholder someone typed, not a real order
df = df[df["quantity_sold"] != 9999]

# Fill missing quantity_sold with median (low %, aggregate impact minimal)
df["quantity_sold"] = df["quantity_sold"].fillna(df["quantity_sold"].median())

# Fix category typos: case and spaces first, then the misspellings
# that value_counts() shows
df["product_category"] = df["product_category"].str.strip().str.title()
df["product_category"] = df["product_category"].replace(
    {"Electronix": "Electronics", "Furnitu Re": "Furniture"}
)

# Remove duplicates
df = df.drop_duplicates()
print("Clean shape:", df.shape)

# ── 3. DERIVED COLUMNS ────────────────────────────────────────
df["revenue"] = df["unit_price"] * df["quantity_sold"]
df["month"] = df["order_date"].dt.month
df["quarter"] = df["order_date"].dt.quarter

# ── 4. DESCRIPTIVE SUMMARY ───────────────────────────────────
print("\nDescriptive stats (clean):")
print(df.describe())
print("\nRevenue by region:")
print(df.groupby("region")["revenue"].sum().sort_values(ascending=False))

# ── 5. BUSINESS QUESTION 1 ────────────────────────────────────
# Which region had the highest number of sales?

region_totals = df.groupby("region")["quantity_sold"].sum().reset_index()
print(region_totals)

plt.figure(figsize=(10, 5))
sns.barplot(data=region_totals, x="region", y="quantity_sold", color="#006747", edgecolor="#CFC493")
plt.title("Total Quantity Sold By Regions")
plt.xlabel("Region")
plt.ylabel("Quantity Sold")
plt.bar_label(plt.gca().containers[0], fmt="%.0f", padding=3)
plt.tight_layout()
plt.savefig("charts/region_totals.png", dpi=150, bbox_inches="tight")
plt.show()
# The South region had the highest number of sales for the business, with 5,312.

# ── 6. BUSINESS QUESTION 2 ────────────────────────────────────
# Which months, if any, did other customer segments surpass Corporate in total revenue?
monthly_segments = (df.groupby(["month", "customer_segment"])["revenue"].sum().reset_index())
print(monthly_segments)
print(f"Consumer February Revenue: ${df[(df['customer_segment'] == 'Consumer') & (df['order_date'].dt.month == 2)]['revenue'].sum():,.2f}")
print(f"Corporate February Revenue: ${df[(df['customer_segment'] == 'Corporate') & (df['order_date'].dt.month == 2)]['revenue'].sum():,.2f}")

plt.figure(figsize=(10, 5))
sns.lineplot(data=monthly_segments,x="month", y="revenue", hue="customer_segment", palette=["#006747", "#CFC493", "#000000"], marker="o", linewidth=2.5)
plt.title("Monthly Revenue Trends by Customer Segment")
plt.xlabel("Order Month")
plt.ylabel("Revenue ($)")
plt.legend(title="Customer Segment")
plt.tight_layout()
plt.savefig("charts/monthly_revenues.png", dpi=150, bbox_inches="tight")
plt.show()
# The Consumer segment ($65,128.45) had more total revenue than the Corporate segment ($58,621.53) only for the month of February.

# ── 7. BUSINESS QUESTION 3 ────────────────────────────────────
# Which customer segment generates the highest overall revenue across product categories?

category_totals = df.groupby(["customer_segment", "product_category"])["revenue"].sum().reset_index()
filter = category_totals[category_totals["customer_segment"].isin(["Consumer", "Home Office", "Corporate"])]
print(filter)

plt.figure(figsize=(10, 5))
sns.barplot(data=filter, x="revenue", y="product_category", hue="customer_segment", color="#006747", edgecolor="#CFC493")
for container in plt.gca().containers:
    plt.gca().bar_label(container, fmt="%.2f", padding=3)
plt.title("Product Category Revenues Across All Customer Segments")
plt.xlabel("Product Category")
plt.ylabel("Revenue ($)")
plt.legend(title="Customer Segment")
plt.tight_layout()
plt.savefig("charts/categories.png", dpi=150, bbox_inches="tight")
plt.show()
# Corporate leads in 7 out of 8 categories, while Consumer only leads in the "Toys" category.

# ── 8. SAVE CLEAN DATA ────────────────────────────────────────
df.to_csv("data/clean_data.csv", index=False)
print("\nCapstone complete. Clean data saved to data/clean_data.csv")