import os
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from modules.data_generator import generate_sample_data
from modules.analyzer import (
    load_and_clean,
    get_monthly_cashflow,
    get_budget_vs_actual,
    detect_unnecessary_expenses,
)
from modules.forecaster import forecast_financial_trends

st.set_page_config(
    page_title="Financial Data Analysis",
    layout="wide",
)

# Ensure sample data exists on first run
if not os.path.exists("data/transactions.csv") or not os.path.exists("data/monthly_budget.csv"):
    generate_sample_data("data")

st.title("Personal & Household Financial Data Analysis")
st.caption("Monthly cashflow tracking, budget vs. actual variance, waste detection, and 3-month trend forecasting.")

# Sidebar: Data Upload or Sample Data
st.sidebar.header("Data Controls")
uploaded_tx = st.sidebar.file_uploader("Upload Transactions CSV (optional)", type=["csv"])
uploaded_budget = st.sidebar.file_uploader("Upload Budget CSV (optional)", type=["csv"])

tx_source = uploaded_tx if uploaded_tx is not None else "data/transactions.csv"
budget_source = uploaded_budget if uploaded_budget is not None else "data/monthly_budget.csv"

tx_df, budget_df = load_and_clean(tx_source, budget_source)
cashflow_df = get_monthly_cashflow(tx_df)
bva_df = get_budget_vs_actual(tx_df, budget_df)
audit_results = detect_unnecessary_expenses(tx_df, bva_df)
forecast_df = forecast_financial_trends(cashflow_df, periods_ahead=3)

# Month Filter
all_months = ["All Months"] + sorted(tx_df["YearMonth"].unique().tolist())
selected_month = st.sidebar.selectbox("Select Month", all_months)

if selected_month != "All Months":
    filtered_tx = tx_df[tx_df["YearMonth"] == selected_month]
    filtered_bva = bva_df[bva_df["YearMonth"] == selected_month]
else:
    filtered_tx = tx_df
    filtered_bva = (
        bva_df.groupby(["Category", "Priority"], as_index=False)
        .agg({"Monthly_Budget": "sum", "Actual_Spend": "sum"})
    )
    filtered_bva["Variance"] = filtered_bva["Monthly_Budget"] - filtered_bva["Actual_Spend"]
    filtered_bva["Status"] = filtered_bva["Variance"].apply(
        lambda v: "Over Budget" if v < 0 else "Within Budget"
    )

# Top KPI Cards
total_income = filtered_tx[filtered_tx["Type"] == "Income"]["Amount"].sum()
total_expense = filtered_tx[filtered_tx["Type"] == "Expense"]["Amount"].sum()
net_savings = total_income - total_expense
savings_rate = (net_savings / total_income * 100) if total_income > 0 else 0.0
total_overrun = filtered_bva[filtered_bva["Variance"] < 0]["Variance"].abs().sum()

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Total Income", f"INR {total_income:,.0f}")
c2.metric("Total Expenses", f"INR {total_expense:,.0f}")
c3.metric("Net Savings", f"INR {net_savings:,.0f}")
c4.metric("Savings Rate", f"{savings_rate:.1f}%")
c5.metric("Budget Overrun", f"INR {total_overrun:,.0f}")

st.divider()

# Row 1: Monthly Income vs Expense & Budget vs Actual
col_left, col_right = st.columns(2)

with col_left:
    st.subheader("1. Monthly Income, Expenses & Savings")
    fig_cash = go.Figure()
    fig_cash.add_trace(go.Bar(
        x=cashflow_df["YearMonth"], y=cashflow_df["Income"], name="Income", marker_color="#2E86AB"
    ))
    fig_cash.add_trace(go.Bar(
        x=cashflow_df["YearMonth"], y=cashflow_df["Expense"], name="Expense", marker_color="#D9534F"
    ))
    fig_cash.add_trace(go.Scatter(
        x=cashflow_df["YearMonth"], y=cashflow_df["Net_Savings"], name="Net Savings",
        mode="lines+markers", line=dict(color="#28A745", width=3)
    ))
    fig_cash.update_layout(barmode="group", height=380, margin=dict(l=10, r=10, t=30, b=10))
    st.plotly_chart(fig_cash, use_container_width=True)

with col_right:
    st.subheader("2. Budget vs. Actual Spending")
    fig_bva = go.Figure()
    fig_bva.add_trace(go.Bar(
        x=filtered_bva["Category"], y=filtered_bva["Monthly_Budget"],
        name="Budget Limit", marker_color="#6C757D"
    ))
    fig_bva.add_trace(go.Bar(
        x=filtered_bva["Category"], y=filtered_bva["Actual_Spend"],
        name="Actual Spend", marker_color="#F0AD4E"
    ))
    fig_bva.update_layout(barmode="group", height=380, margin=dict(l=10, r=10, t=30, b=10))
    st.plotly_chart(fig_bva, use_container_width=True)

st.divider()

# Row 2: Unnecessary Expenses Audit
st.subheader("3. Unnecessary Expense Identification")
tab1, tab2, tab3 = st.tabs([
    "Discretionary Budget Overruns",
    "Unusual Spending Spikes",
    "Recurring Subscriptions",
])

with tab1:
    st.caption("Non-essential categories where actual spending exceeded the monthly budget.")
    st.dataframe(audit_results["discretionary_overruns"], use_container_width=True, hide_index=True)

with tab2:
    st.caption("Single transactions exceeding 2.5x the category average.")
    st.dataframe(
        audit_results["spikes"][["Date", "Category", "Description", "Amount", "Category_Avg", "Multiple_of_Avg"]],
        use_container_width=True,
        hide_index=True,
    )

with tab3:
    st.caption("Fixed recurring charges detected across 3 or more months.")
    st.dataframe(audit_results["recurring"], use_container_width=True, hide_index=True)

st.divider()

# Row 3: Financial Forecast
st.subheader("4. Future Financial Trend Forecast (Next 3 Months)")
f_left, f_right = st.columns([2, 1])

with f_left:
    fig_fc = px.line(
        forecast_df,
        x="YearMonth",
        y=["Income", "Expense", "Net_Savings"],
        color="Record_Type",
        markers=True,
        title="Historical vs. Projected Cashflow",
    )
    fig_fc.update_layout(height=360, margin=dict(l=10, r=10, t=40, b=10))
    st.plotly_chart(fig_fc, use_container_width=True)

with f_right:
    st.markdown("**Projected Next 3 Months**")
    future_only = forecast_df[forecast_df["Record_Type"] == "Forecast"].drop(columns=["Record_Type"])
    st.dataframe(future_only, use_container_width=True, hide_index=True)