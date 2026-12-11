import pandas as pd
import numpy as np

CLEAN_PATH = "data/processed/cleaned_transactions.csv"
df = pd.read_csv(CLEAN_PATH)

# 1. Monthly Cashflow Summary
monthly_cf = (
    df[df["Clean_Type"].isin(["Income", "Expense", "Investment/Transfer"])]
    .pivot_table(
        index="YearMonth",
        columns="Clean_Type",
        values="Amount",
        aggfunc="sum",
        fill_value=0,
    )
    .reset_index()
    .sort_values("YearMonth")
)
for col in ["Income", "Expense", "Investment/Transfer"]:
    if col not in monthly_cf.columns:
        monthly_cf[col] = 0.0

monthly_cf["Net_Savings"] = monthly_cf["Income"] - monthly_cf["Expense"]
monthly_cf["Savings_Rate_Pct"] = np.where(
    monthly_cf["Income"] > 0, (monthly_cf["Net_Savings"] / monthly_cf["Income"]) * 100, 0.0
).round(2)

monthly_cf.to_csv("data/processed/monthly_cashflow.csv", index=False)

# 2. Budget vs. Actual Comparison
exp_df = df[df["Clean_Type"] == "Expense"]
total_months = max(df["YearMonth"].nunique(), 1)

benchmarks = (
    exp_df.groupby(["Category", "Priority"], as_index=False)["Amount"]
    .sum()
    .rename(columns={"Amount": "Total_Spend"})
)
benchmarks["Avg_Monthly"] = benchmarks["Total_Spend"] / total_months
benchmarks["Monthly_Budget"] = np.where(
    benchmarks["Priority"] == "Essential",
    (benchmarks["Avg_Monthly"] * 1.05).round(-2),
    (benchmarks["Avg_Monthly"] * 0.85).round(-2),
).clip(min=100)

months = sorted(df["YearMonth"].unique())
grid = pd.MultiIndex.from_product(
    [months, benchmarks["Category"].unique()], names=["YearMonth", "Category"]
).to_frame(index=False)

actuals = (
    exp_df.groupby(["YearMonth", "Category"], as_index=False)["Amount"]
    .sum()
    .rename(columns={"Amount": "Actual_Spend"})
)

bva = grid.merge(actuals, on=["YearMonth", "Category"], how="left")
bva["Actual_Spend"] = bva["Actual_Spend"].fillna(0.0)
bva = bva.merge(benchmarks[["Category", "Priority", "Monthly_Budget"]], on="Category", how="left")
bva["Variance"] = bva["Monthly_Budget"] - bva["Actual_Spend"]
bva["Status"] = np.where(bva["Variance"] < 0, "Over Budget", "Within Budget")

bva.to_csv("data/processed/budget_vs_actual.csv", index=False)
print("Saved monthly_cashflow.csv and budget_vs_actual.csv.")