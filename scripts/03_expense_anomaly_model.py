import pandas as pd
from sklearn.ensemble import IsolationForest

df = pd.read_csv("data/processed/cleaned_transactions.csv")
exp_df = df[df["Clean_Type"] == "Expense"].copy()

# Prepare features for Isolation Forest
features = pd.get_dummies(
    exp_df[["Amount", "Category", "Month_Num"]], columns=["Category"], drop_first=False
)

# Train Isolation Forest
iso_forest = IsolationForest(n_estimators=200, contamination=0.05, random_state=42)
exp_df["Anomaly_Flag"] = iso_forest.fit_predict(features)
exp_df["Anomaly_Score"] = iso_forest.decision_function(features).round(4)

anomalies = (
    exp_df[exp_df["Anomaly_Flag"] == -1]
    .sort_values("Amount", ascending=False)
    [["Date", "Category", "Subcategory", "Note", "Amount", "Anomaly_Score"]]
)
anomalies.to_csv("data/processed/detected_anomalies.csv", index=False)

# Subscription Audit
subs = (
    exp_df[exp_df["Category"] == "Subscription"]
    .groupby("Subcategory", as_index=False)
    .agg(
        Transactions=("Amount", "count"),
        Total_Spent=("Amount", "sum"),
        Avg_Charge=("Amount", "mean"),
    )
    .sort_values("Total_Spent", ascending=False)
)
subs["Avg_Charge"] = subs["Avg_Charge"].round(2)
subs.to_csv("data/processed/subscription_audit.csv", index=False)

print(f"Flagged {len(anomalies)} anomalous transactions -> saved to detected_anomalies.csv")
print("Saved subscription_audit.csv")