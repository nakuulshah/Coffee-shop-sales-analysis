import pandas as pd
import streamlit as st
import plotly.express as px

st.title("Afficionado Coffee Roasters")
st.write("Product Optimization and Revenue Contribution Analysis")

# load the data
df = pd.read_csv("Transactions.csv")
df["revenue"] = df.transaction_qty * df.unit_price

# sidebar filters
st.sidebar.header("Filters")

store = st.sidebar.selectbox("Store location", ["All"] + list(df["store_location"].unique()))
category = st.sidebar.selectbox("Product category", ["All"] + list(df["product_category"].unique()))
top_n = st.sidebar.slider("Top N products", 5, 30, 10)

# apply the filters
if store != "All":
    df = df[df["store_location"] == store]
if category != "All":
    df = df[df["product_category"] == category]

ptype = st.sidebar.selectbox("Product type", ["All"] + list(df["product_type"].unique()))
if ptype != "All":
    df = df[df["product_type"] == ptype]

# KPI cards
total_revenue = df["revenue"].sum()
total_units = df["transaction_qty"].sum()
total_products = df["product_id"].nunique()

col1, col2, col3 = st.columns(3)
col1.metric("Total Revenue", "$" + str(round(total_revenue, 2)))
col2.metric("Units Sold", total_units)
col3.metric("Total SKUs", total_products)

# product level table
prod_rev = df.groupby("product_detail")["revenue"].sum().reset_index()
prod_qty = df.groupby("product_detail")["transaction_qty"].sum().reset_index()
products = prod_rev.merge(prod_qty, on="product_detail")
products["revenue_share"] = products["revenue"] / total_revenue * 100
products = products.sort_values("revenue", ascending=False)
products = products.reset_index(drop=True)

# top products by revenue
st.header("Top Products by Revenue")
top_rev = products.head(top_n).sort_values("revenue")
fig1 = px.bar(top_rev, x="revenue", y="product_detail", orientation="h")
st.plotly_chart(fig1)

# top products by units sold
st.header("Top Products by Units Sold")
top_qty = products.sort_values("transaction_qty", ascending=False).head(top_n)
top_qty = top_qty.sort_values("transaction_qty")
fig2 = px.bar(top_qty, x="transaction_qty", y="product_detail", orientation="h")
st.plotly_chart(fig2)

# category revenue pie chart
st.header("Category Revenue Share")
cat_rev = df.groupby("product_category")["revenue"].sum().reset_index()
fig3 = px.pie(cat_rev, names="product_category", values="revenue")
st.plotly_chart(fig3)

# product type revenue inside the selected category
st.header("Product Type Revenue")
type_rev = df.groupby("product_type")["revenue"].sum().reset_index()
type_rev = type_rev.sort_values("revenue")
fig4 = px.bar(type_rev, x="revenue", y="product_type", orientation="h")
st.plotly_chart(fig4)

# scatter plot - popularity vs revenue
st.header("Popularity vs Revenue")
fig5 = px.scatter(products, x="transaction_qty", y="revenue", hover_name="product_detail")
st.plotly_chart(fig5)
st.write("Products on the right sell a lot. Products on the top earn a lot.")

# pareto chart
st.header("Pareto Analysis (80/20 Rule)")
products["cumulative_share"] = products["revenue_share"].cumsum()
products["rank"] = products.index + 1
fig6 = px.line(products, x="rank", y="cumulative_share")
fig6.add_hline(y=80, line_dash="dash", line_color="red")
st.plotly_chart(fig6)

count = 0
for share in products["cumulative_share"]:
    count = count + 1
    if share >= 80:
        break
st.write(str(count) + " products out of " + str(len(products)) + " make 80% of the revenue")

# long tail products
st.header("Low Performing Products (Long Tail)")
st.dataframe(products.tail(10))

# full table
st.header("Full Product Table")
st.dataframe(products)