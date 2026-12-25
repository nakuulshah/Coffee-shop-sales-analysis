# Streamlit dashboard for the coffee shop data
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

st.title("Afficionado Coffee Roasters Dashboard")

# load data
df = pd.read_csv("Transactions.csv")
df = df[(df["transaction_qty"] > 0) & (df["unit_price"] > 0)]
df["revenue"] = df["transaction_qty"] * df["unit_price"]

# sidebar filters
st.sidebar.header("Filters")

stores = sorted(df["store_location"].unique())
store = st.sidebar.multiselect("Store location", stores, default=stores)
df = df[df["store_location"].isin(store)]

categories = sorted(df["product_category"].unique())
category = st.sidebar.multiselect("Category", categories, default=categories)
df = df[df["product_category"].isin(category)]

types = sorted(df["product_type"].unique())
ptype = st.sidebar.multiselect("Product type (empty = all)", types)
if len(ptype) > 0:
    df = df[df["product_type"].isin(ptype)]

top_n = st.sidebar.slider("Top N products", 5, 30, 10)

if len(df) == 0:
    st.warning("No data. Please change the filters.")
    st.stop()

# product table
products = df.groupby("product_detail")[["transaction_qty", "revenue"]].sum()
total_revenue = df["revenue"].sum()
products["share_percent"] = products["revenue"] / total_revenue * 100

# KPIs
col1, col2, col3 = st.columns(3)
col1.metric("Total revenue", f"${total_revenue:,.0f}")
col2.metric("Units sold", f"{df['transaction_qty'].sum():,}")
col3.metric("Revenue per product", f"${total_revenue / len(products):,.0f}")

top10_share = products["share_percent"].nlargest(10).sum()
st.write(f"Top 10 products make **{top10_share:.1f}%** of revenue.")

# rankings
st.header("Product ranking")
choice = st.radio("Rank by", ["revenue", "transaction_qty"], horizontal=True)

top = products.sort_values(choice, ascending=False).head(top_n)
fig, ax = plt.subplots()
ax.barh(top.index, top[choice])
ax.invert_yaxis()
ax.set_xlabel(choice)
st.pyplot(fig)

st.subheader("Least performing products")
st.dataframe(products.sort_values(choice).head(top_n))

# category distribution
st.header("Revenue by category")
cat = df.groupby("product_category")["revenue"].sum().sort_values()
fig, ax = plt.subplots()
ax.barh(cat.index, cat)
ax.set_xlabel("revenue")
st.pyplot(fig)

# scatter plot
st.header("Popularity vs revenue")
st.scatter_chart(products, x="transaction_qty", y="revenue")

# pareto
st.header("Pareto analysis")
pareto = products.sort_values("revenue", ascending=False)
pareto["cumulative_percent"] = pareto["share_percent"].cumsum()
count_80 = len(pareto[pareto["cumulative_percent"] <= 80])
st.write(f"{count_80} of {len(pareto)} products make about 80% of revenue.")

fig, ax = plt.subplots()
ax.plot(range(1, len(pareto) + 1), pareto["cumulative_percent"])
ax.axhline(80, color="red")
ax.set_xlabel("Number of products")
ax.set_ylabel("Cumulative revenue %")
st.pyplot(fig)

# drill down table
st.header("Product details")
product = st.selectbox("Choose a product", products.index)
st.dataframe(products.loc[[product]])
st.dataframe(df[df["product_detail"] == product].groupby("store_location")[["transaction_qty", "revenue"]].sum())