import os
import pandas as pd

RAW_PATH = "data/raw/Daily Household Transactions.csv"
OUT_DIR = "data/processed"
os.makedirs(OUT_DIR, exist_ok=True)

# 1. Load raw data
df = pd.read_csv(RAW_PATH)
print("--- STEP 1: RAW DATA AUDIT ---")
print(f"Total raw rows: {len(df)}")
print("Missing values before cleaning:\n", df.isnull().sum())

# 2. Remove exact duplicates
dup_count = df.duplicated().sum()
df = df.drop_duplicates().copy()
print(f"\nRemoved {dup_count} duplicate rows. Remaining rows: {len(df)}")

# 3. Standardize mixed date formats (DD/MM/YYYY and DD/MM/YYYY HH:MM:SS)
df["Date"] = pd.to_datetime(df["Date"], dayfirst=True, format="mixed")
df["YearMonth"] = df["Date"].dt.to_period("M").astype(str)
df["Month_Num"] = df["Date"].dt.month
df["DayOfWeek"] = df["Date"].dt.day_name()

# 4. Handle missing text fields and standardize casing
df["Category"] = df["Category"].str.strip().str.title()
df["Subcategory"] = df["Subcategory"].fillna("Unspecified").str.strip()
df["Note"] = df["Note"].fillna("No Note").str.strip()
df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce").fillna(0.0).abs()

# 5. Reclassify wealth transfers/investments so they do not inflate consumption expenses
investment_transfer_cats = {
    "Investment",
    "Public Provident Fund",
    "Recurring Deposit",
    "Money Transfer",
}
df["Clean_Type"] = df["Income/Expense"]
df.loc[
    (df["Income/Expense"] == "Expense") & (df["Category"].isin(investment_transfer_cats)),
    "Clean_Type",
] = "Investment/Transfer"

# 6. Tag each category as Essential vs. Discretionary
essential_cats = {
    "Household", "Food", "Transportation", "Health", "Rent", "Maid",
    "Cook", "Utilities", "Documents", "Education", "Garbage Disposal",
    "Water (Jar /Tanker)",
}
df["Priority"] = df["Category"].apply(
    lambda c: "Essential" if c in essential_cats else "Discretionary"
)

out_path = os.path.join(OUT_DIR, "cleaned_transactions.csv")
df.to_csv(out_path, index=False)
print(f"\nSaved cleaned dataset to: {out_path}")