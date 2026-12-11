import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.metrics import (
    mean_absolute_error,
    mean_absolute_percentage_error,
    mean_squared_error,
)

monthly_cf = pd.read_csv("data/processed/monthly_cashflow.csv")

# Exclude partial final month (Sept 2018) so model trains on complete months only
full_months = monthly_cf.iloc[:-1].copy().reset_index(drop=True)
full_months["Time_Idx"] = np.arange(len(full_months))
full_months["Month_Num"] = pd.to_datetime(full_months["YearMonth"]).dt.month
full_months["Lag_1_Expense"] = full_months["Expense"].shift(1).bfill()
full_months["Lag_2_Expense"] = full_months["Expense"].shift(2).bfill()
full_months["Rolling_3M_Expense"] = full_months["Expense"].rolling(3, min_periods=1).mean()

feature_cols = [
    "Time_Idx",
    "Month_Num",
    "Lag_1_Expense",
    "Lag_2_Expense",
    "Rolling_3M_Expense",
]

# Chronological 82% Train / 18% Test Split
split_idx = int(len(full_months) * 0.82)
train_df = full_months.iloc[:split_idx]
test_df = full_months.iloc[split_idx:]

X_train, y_train = train_df[feature_cols], train_df["Expense"]
X_test, y_test = test_df[feature_cols], test_df["Expense"]

models = {
    "Ridge Regression": Ridge(alpha=10.0),
    "Linear Regression": LinearRegression(),
    "Random Forest Regressor": RandomForestRegressor(n_estimators=200, max_depth=5, random_state=42),
}

eval_rows = []
for name, model in models.items():
    model.fit(X_train, y_train)
    preds = model.predict(X_test)
    eval_rows.append({
        "Model": name,
        "MAE_INR": round(mean_absolute_error(y_test, preds), 2),
        "RMSE_INR": round(np.sqrt(mean_squared_error(y_test, preds)), 2),
        "MAPE_Pct": round(mean_absolute_percentage_error(y_test, preds) * 100, 2),
    })

eval_df = pd.DataFrame(eval_rows).sort_values("MAE_INR").reset_index(drop=True)
eval_df.to_csv("data/processed/model_evaluation_metrics.csv", index=False)
print("--- MODEL EVALUATION RESULTS ---")
print(eval_df.to_string(index=False))

# Retrain winning model on all 44 full months and predict next 3 months
winner_name = eval_df.iloc[0]["Model"]
winner_model = models[winner_name]
winner_model.fit(full_months[feature_cols], full_months["Expense"])

inc_model = Ridge(alpha=10.0).fit(full_months[["Time_Idx", "Month_Num"]], full_months["Income"])

history_exp = list(full_months["Expense"])
last_idx = int(full_months["Time_Idx"].iloc[-1])
last_period = pd.Period(full_months["YearMonth"].iloc[-1], freq="M")

future_rows = []
for step in range(1, 4):
    next_period = last_period + step
    t_idx = last_idx + step
    m_num = next_period.month
    X_next = pd.DataFrame(
        [[t_idx, m_num, history_exp[-1], history_exp[-2], np.mean(history_exp[-3:])]],
        columns=feature_cols,
    )
    pred_exp = float(winner_model.predict(X_next)[0])
    pred_inc = float(
        inc_model.predict(pd.DataFrame([[t_idx, m_num]], columns=["Time_Idx", "Month_Num"]))[0]
    )
    history_exp.append(pred_exp)
    future_rows.append({
        "YearMonth": str(next_period),
        "Income": round(pred_inc, 2),
        "Expense": round(pred_exp, 2),
        "Net_Savings": round(pred_inc - pred_exp, 2),
        "Type": "Forecast",
    })

hist_df = full_months[["YearMonth", "Income", "Expense", "Net_Savings"]].copy()
hist_df["Type"] = "Historical"
combined_forecast = pd.concat([hist_df, pd.DataFrame(future_rows)], ignore_index=True)
combined_forecast.to_csv("data/processed/future_forecast.csv", index=False)
print(f"\nSaved 3-month forecast using {winner_name} to future_forecast.csv")