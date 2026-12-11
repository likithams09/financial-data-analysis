# BudgetPlanner: Household Financial Data Analysis & Predictive Forecasting

An end-to-end Data Analytics and Machine Learning project built with Python, Scikit-Learn, Plotly, and Streamlit to analyze household cashflow, track budget vs. actual spending, detect unnecessary expenses, and forecast future financial trends.

## Project Objectives
1. **Analyze Monthly Income & Expenses:** Track cash inflows, consumption outflows, and net savings across 45 months (Jan 2015 – Sep 2018).
2. **Compare Budgets Against Actual Spending:** Benchmark Essential vs. Discretionary spending categories and evaluate 50/30/20 financial allocation rules.
3. **Identify Unnecessary Expenses:** Detect spending anomalies using an Isolation Forest model and audit recurring subscriptions.
4. **Forecast Future Financial Trends:** Train and evaluate regression models on historical monthly cashflow to project the next 3 months.

## Dataset & Data Cleaning Pipeline
- **Source:** Kaggle — Daily Household Transactions (2,461 raw records across 8 columns in INR).
- **Deduplication & Imputation:** Removed 9 exact duplicate rows (2,452 clean records) and filled missing Subcategory (635) and Note (521) fields.
- **Domain Separation:** Separated wealth transfers and investments (Mutual Funds, PPF, Fixed Deposits, Recurring Deposits) from true consumption expenses.

## Machine Learning Models & Evaluation
- **Anomaly Detection (Isolation Forest):** Trained with `n_estimators=200` and `contamination=0.05` on transaction amount, category, and month, flagging 100 high-impact spending spikes.
- **Time-Series Forecasting (Chronological Train/Test Split):** Evaluated on unseen test months (Jan 2018 – Aug 2018):

| Model | MAE (INR) | RMSE (INR) | MAPE (%) |
| :--- | :---: | :---: | :---: |
| **Ridge Regression (Selected)** | **443.24** | **475.61** | **1.97%** |
| Linear Regression | 444.50 | 476.83 | 1.98% |
| Random Forest Regressor | 21,750.13 | 28,811.83 | 87.78% |

## How to Run Locally
```bash
pip install -r requirements.txt
python scripts/01_data_cleaning.py
python scripts/02_eda_and_budget.py
python scripts/03_expense_anomaly_model.py
python scripts/04_forecasting_model.py
streamlit run app.py