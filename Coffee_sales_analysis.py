import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("Transactions.csv")
print(df.head())
print(df.shape)

# checking up for problems in dataset
print(df.isnull().sum())
print("duplicate rows:", df.duplicated().sum())

# keeping rows with +ve quantity and price
df = df[(df["transaction_qty"] > 0) & (df["unit_price"] > 0)]

# make the revenue column
df["revenue"] = df["transaction_qty"] * df["unit_price"]
total_revenue = df["revenue"].sum()
print("Total revenue:", round(total_revenue, 2))

# total units and revenue for each product
products = df.groupby("product_detail")[["transaction_qty", "revenue"]].sum()
products["share_percent"] = products["revenue"] / total_revenue * 100
products["volume_rank"] = products["transaction_qty"].rank(ascending=False, method="min")
products["revenue_rank"] = products["revenue"].rank(ascending=False, method="min")

print("\nTop 10 by units sold")
print(products.sort_values("transaction_qty", ascending=False).head(10))
print("\nBottom 10 by units sold")
print(products.sort_values("transaction_qty").head(10))
print("\nTop 10 by revenue")
print(products.sort_values("revenue", ascending=False).head(10))

# category and product type
category = df.groupby("product_category")["revenue"].sum().sort_values(ascending=False)
print("\nCategory share (%)")
print(category / total_revenue * 100)

types = df.groupby(["product_category", "product_type"])["revenue"].sum()
print("\nProduct type share inside each category (%)")
print(types / types.groupby(level=0).transform("sum") * 100)

# Applyinh pareto (80/20)
pareto = products.sort_values("revenue", ascending=False)
pareto["cumulative_percent"] = pareto["share_percent"].cumsum()
anchors = pareto[pareto["cumulative_percent"] <= 80]
print("\nProducts making 80% of revenue:", len(anchors), "out of", len(pareto))
print("Top 10 products share:", round(pareto["share_percent"].head(10).sum(), 2), "%")
print("Average revenue per product:", round(total_revenue / len(products), 2))

# save the table for the report
pareto.to_csv("product_summary.csv")

# Prepare charts
category.plot(kind="bar", title="Revenue by category")
plt.tight_layout()
plt.show()

plt.scatter(products["transaction_qty"], products["revenue"])
plt.xlabel("Units sold")
plt.ylabel("Revenue")
plt.title("Popularity vs revenue")
plt.show()

plt.plot(range(1, len(pareto) + 1), pareto["cumulative_percent"])
plt.axhline(80, color="red")
plt.xlabel("Number of products")
plt.ylabel("Cumulative revenue %")
plt.title("Pareto chart")
plt.show()