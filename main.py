import streamlit as st
import pandas as pd
import sqlite3
import os
from datetime import date

# Page Configuration
st.set_page_config(
    page_title="Personal Expense Tracker",
    page_icon="💰",
    layout="wide"
)

# Create Database Folder
os.makedirs("database", exist_ok=True)

# Database Connection
conn = sqlite3.connect(
    "database/expenses.db",
    check_same_thread=False
)

cursor = conn.cursor()

# Create Table
cursor.execute("""
CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    amount REAL,
    category TEXT,
    expense_date TEXT
)
""")

# Add date column for older databases
cursor.execute("PRAGMA table_info(expenses)")
columns = [column[1] for column in cursor.fetchall()]

if "expense_date" not in columns:
    cursor.execute(
        "ALTER TABLE expenses ADD COLUMN expense_date TEXT"
    )

conn.commit()

# Application Title
st.title("💰 Personal Expense Tracker")
st.write("Manage your daily expenses easily.")

st.divider()

# Add Expense
st.header("➕ Add New Expense")

col1, col2 = st.columns(2)

with col1:
    amount = st.number_input(
        "Enter Amount (₹)",
        min_value=0.0,
        step=10.0
    )

with col2:
    category = st.selectbox(
        "Select Category",
        ["Food", "Travel", "Shopping", "Education", "Bills", "Others"]
    )

expense_date = st.date_input(
    "Select Date",
    value=date.today()
)

if st.button("Add Expense"):
    if amount > 0:
        cursor.execute(
            """
            INSERT INTO expenses
            (amount, category, expense_date)
            VALUES (?, ?, ?)
            """,
            (amount, category, expense_date.isoformat())
        )
        conn.commit()
        st.success("Expense added successfully!")
        st.rerun()
    else:
        st.warning("Please enter an amount greater than zero.")

st.divider()

# Fetch Data
df = pd.read_sql_query(
    "SELECT * FROM expenses ORDER BY id DESC",
    conn
)

# Dashboard
st.header("📊 Expense Dashboard")

total_expense = df["amount"].sum() if not df.empty else 0
total_transactions = len(df)

col1, col2 = st.columns(2)

col1.metric("Total Expense", f"₹{total_expense:,.2f}")
col2.metric("Total Transactions", total_transactions)

st.divider()

# Expense Details
st.header("📋 All Expense Details")

if not df.empty:

    st.dataframe(df, use_container_width=True)

    # CSV Download
    csv = df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="📥 Download Expense Report",
        data=csv,
        file_name="expense_report.csv",
        mime="text/csv"
    )

    # Delete Expense
    st.subheader("🗑️ Delete Expense")

    selected_id = st.selectbox(
        "Select Expense ID",
        df["id"].tolist()
    )

    if st.button("Delete Selected Expense"):
        cursor.execute(
            "DELETE FROM expenses WHERE id = ?",
            (selected_id,)
        )
        conn.commit()
        st.success("Expense deleted successfully!")
        st.rerun()

else:
    st.info("No expenses added yet.")

st.divider()

# Category-wise Chart
st.header("📈 Category-wise Expense Report")

if not df.empty:
    category_data = df.groupby("category")["amount"].sum()
    st.bar_chart(category_data)
else:
    st.info("Add expenses to view the chart.")

st.divider()

# Monthly Report
st.header("📅 Monthly Expense Report")

if not df.empty:

    df["expense_date"] = pd.to_datetime(
        df["expense_date"],
        errors="coerce"
    )

    valid_dates = df.dropna(subset=["expense_date"]).copy()

    if not valid_dates.empty:

        valid_dates["month"] = (
            valid_dates["expense_date"]
            .dt.to_period("M")
            .astype(str)
        )

        monthly_data = (
            valid_dates.groupby("month")["amount"].sum()
        )

        st.bar_chart(monthly_data)

        st.subheader("Monthly Summary")

        st.dataframe(
            monthly_data.reset_index(),
            use_container_width=True
        )

    else:
        st.info("No dated expenses available.")

st.divider()

st.caption("Personal Expense Tracker | Python Capstone Project")

conn.close()
