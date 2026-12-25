import streamlit as st
import sqlite3
import pandas as pd
from datetime import date

# Page settings
st.set_page_config(
    page_title="Smart Expense Tracker",
    page_icon="💰",
    layout="wide"
)

# Connect to database
conn = sqlite3.connect("expenses.db")
cursor = conn.cursor()

# Create expense table
cursor.execute("""
CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    amount REAL,
    category TEXT,
    expense_date TEXT
)
""")
conn.commit()

# Application title
st.title("💰 Smart Expense Tracker")
st.write("Manage your daily expenses easily.")

# Add expense section
st.header("Add New Expense")

with st.form("expense_form"):
    name = st.text_input("Expense Name")

    amount = st.number_input(
        "Amount (₹)",
        min_value=0.0,
        step=10.0
    )

    category = st.selectbox(
        "Category",
        ["Food", "Travel", "Shopping", "Education", "Other"]
    )

    expense_date = st.date_input(
        "Expense Date",
        value=date.today()
    )

    submitted = st.form_submit_button("Add Expense")

    if submitted:
        if name.strip() and amount > 0:
            cursor.execute(
                """INSERT INTO expenses
                (name, amount, category, expense_date)
                VALUES (?, ?, ?, ?)""",
                (name.strip(), amount, category,
                 expense_date.isoformat())
            )

            conn.commit()
            st.success("Expense added successfully!")
        else:
            st.error("Enter a name and an amount greater than zero.")

# Fetch expenses
df = pd.read_sql_query(
    "SELECT * FROM expenses ORDER BY expense_date DESC",
    conn
)

# Dashboard
st.header("Expense Dashboard")

if not df.empty:

    current_month = date.today().strftime("%Y-%m")

    monthly_df = df[
        df["expense_date"].str.startswith(current_month)
    ]

    total = monthly_df["amount"].sum()

    col1, col2 = st.columns(2)

    col1.metric("This Month's Spending", f"₹{total:.2f}")
    col2.metric("Total Transactions", len(df))

    st.subheader("Category-wise Spending")

    category_data = monthly_df.groupby(
        "category"
    )["amount"].sum()

    if not category_data.empty:
        st.bar_chart(category_data)

    st.subheader("All Transactions")
    st.dataframe(df, use_container_width=True)

    # Download report
    csv = df.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download Expense Report",
        data=csv,
        file_name="expenses.csv",
        mime="text/csv"
    )

else:
    st.info("No expenses added yet. Start by adding one!")

conn.close()
