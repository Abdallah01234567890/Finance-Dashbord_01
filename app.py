import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# Page config
st.set_page_config(page_title="Finance Dashboard", layout="wide")

st.title("💰 Personal Finance Dashboard")

# Upload or use sample
st.sidebar.header("Upload CSV File")
uploaded_file = st.sidebar.file_uploader("Choose a CSV file", type="csv")

if uploaded_file:
    df = pd.read_csv(uploaded_file)
else:
    df = pd.read_csv("sample_finance_data.csv")

# Preprocessing
df['Date'] = pd.to_datetime(df['Date'])
df['Month'] = df['Date'].dt.to_period('M')

# Summary
monthly_summary = df.groupby(['Month', 'Type'])['Amount'].sum().unstack().fillna(0)
monthly_summary['Net Savings'] = monthly_summary.get('Income', 0) - monthly_summary.get('Expense', 0)

# Display stats
st.subheader("📊 Monthly Summary")
st.dataframe(monthly_summary)

# Line Chart
st.subheader("📈 Income vs Expenses Over Time")
fig, ax = plt.subplots(figsize=(10, 5))
monthly_summary.plot(marker='o', ax=ax)
plt.title("Monthly Financial Trend")
plt.xlabel("Month")
plt.ylabel("Amount (USD)")
plt.grid(True)
st.pyplot(fig)

# Expense Breakdown by Category
st.subheader("🧾 Total Spending by Category")
expense_df = df[df['Type'] == 'Expense']
category_summary = expense_df.groupby('Category')['Amount'].sum().sort_values(ascending=False)
st.bar_chart(category_summary)

# Preprocessing
df['Date'] = pd.to_datetime(df['Date'])
df['Month'] = df['Date'].dt.to_period('M').astype(str)  # Convert to string for select box

# --- Sidebar Filters ---
st.sidebar.header("📅 Filter Data")

# Month filter
selected_month = st.sidebar.selectbox("Select Month", sorted(df['Month'].unique()), index=0)

# Type filter
selected_type = st.sidebar.selectbox("Select Type", ["All", "Income", "Expense"])

# Category filter
available_categories = df['Category'].unique().tolist()
selected_category = st.sidebar.selectbox("Select Category", ["All"] + available_categories)

# Apply filters
filtered_df = df[df['Month'] == selected_month]

if selected_type != "All":
    filtered_df = filtered_df[filtered_df['Type'] == selected_type]

if selected_category != "All":
    filtered_df = filtered_df[filtered_df['Category'] == selected_category]

# Summary based on filters
st.subheader("📊 Filtered Data")
st.dataframe(filtered_df)

# Monthly summary only for selected month
summary = filtered_df.groupby('Type')['Amount'].sum()
net_savings = summary.get('Income', 0) - summary.get('Expense', 0)

# Show financial stats
st.markdown(f"**💵 Income:** ${summary.get('Income', 0):,.2f}")
st.markdown(f"**💸 Expenses:** ${summary.get('Expense', 0):,.2f}")
st.markdown(f"**📈 Net Savings:** ${net_savings:,.2f}")

# Pie Chart for category breakdown
if selected_type == "Expense" or selected_type == "All":
    st.subheader("🍕 Expense Breakdown by Category")
    category_summary = filtered_df[filtered_df['Type'] == 'Expense'].groupby('Category')['Amount'].sum()
    fig, ax = plt.subplots(figsize=(6, 6))
    ax.pie(category_summary, labels=category_summary.index, autopct='%1.1f%%')
    ax.set_title("Expense Breakdown by Category")
    st.pyplot(fig)

