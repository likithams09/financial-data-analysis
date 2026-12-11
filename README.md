# BudgetPlanner: Household Financial Data Analysis & Predictive Forecasting

[![Launch Live Dashboard](https://img.shields.io/badge/Launch_Live_Dashboard-BudgetPlanner-10B981?style=for-the-badge&logo=streamlit&logoColor=white)](https://financial-data-analysis-fithijddtqfnzgarvjcdd4.streamlit.app/)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11+-2563EB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)

> **Turn 2,461 raw ledger entries into clear cashflow intelligence, automated anomaly detection, and 3-month financial forecasts.**

---

## 1. Project Overview

* **What It Is:** An end-to-end financial analytics pipeline and dark-themed interactive dashboard built in Python and Streamlit.
* **The Core Problem:** Raw household logs mix routine expenses with mutual fund SIPs, internal transfers, and missing labels—making monthly burn look artificially high.
* **The Solution:** Separates consumption expenses (`INR 9,66,994`) from investments/transfers (`INR 27,53,168`), audits recurring subscriptions, flags spending spikes via Machine Learning, and forecasts upcoming cashflow.
* **Interactive Edge:** Supports live PDF/CSV expense uploads, manual transaction entry, dynamic date/account slicers, and instant CSV exports.

---

## 2. Project Objectives

* **Track True Cashflow:** Measure monthly income, consumption expenses, net savings, and savings rate across `45` months (`Jan 2015 – Sep 2018`).
* **Benchmark Budgets:** Compare Essential (Needs) vs. Discretionary (Wants) spending against category limits and the `50/30/20` allocation rule.
* **Expose Hidden Leaks:** Isolate unusual high-value spending spikes with **Isolation Forest** and audit recurring subscription plans.
* **Predict Future Trends:** Evaluate regression models on historical monthly cashflow to forecast the next `3` months of expenses and savings.

---

## 3. Dataset Information

* **Source:** Kaggle — *Daily Household Transactions* (Single-household Indian financial ledger)
* **Scale:** `2,461` raw records (`2,452` clean rows after deduplication) across `8` raw columns and `3` engineered features (`YearMonth`, `Clean_Type`, `Priority`)
* **Key Fields:**
  * `Date` & `YearMonth`: Standardized timestamps spanning `Jan 2015 – Sep 2018` (`44` complete months used for trend modeling)
  * `Mode`: `12` payment channels (`Saving Bank account 1`, `Cash`, `Credit Card`, `Mutual Funds`, `PPF`, `Fixed Deposit`, `Recurring Deposit`)
  * `Category` & `Subcategory`: `27` spending categories split into **Essential** (`Food`, `Transportation`, `Household`, `Health`) and **Discretionary** (`Subscription`, `Shopping`, `Entertainment`)
  * `Clean_Type`: Separates `Income`, `Expense` (consumption), and `Investment/Transfer`

---

## 4. Tools & Technologies

* **Core Language:** Python 3.11+
* **Data Engineering:** Pandas, NumPy
* **Machine Learning:** Scikit-Learn (`IsolationForest`, `Ridge`, `LinearRegression`, `RandomForestRegressor`)
* **Dashboard & Visuals:** Streamlit, Plotly (`plotly.graph_objects`), Custom Dark CSS
* **Document Parsing & Hosting:** `pypdf`, Git, GitHub, Streamlit Community Cloud

---

## 5. Project Workflow

* **Step 1 — Data Audit & Cleaning (`scripts/01_data_cleaning.py`):**
  * Removed `9` duplicate rows (`2,452` clean records retained).
  * Imputed `635` missing `Subcategory` entries and `521` missing `Note` entries.
  * Separated `INR 27,53,168` in wealth transfers/investments from `INR 9,66,994` in consumption expenses.
* **Step 2 — Cashflow & Budget Engine (`scripts/02_eda_and_budget.py`):**
  * Built monthly income, expense, and net savings summaries (`monthly_cashflow.csv`).
  * Computed category budget targets and monthly variances (`budget_vs_actual.csv`).
* **Step 3 — Anomaly & Subscription Detection (`scripts/03_expense_anomaly_model.py`):**
  * Trained an **Isolation Forest** (`n_estimators=200`, `contamination=0.05`) to flag `100` unusual spending spikes (`detected_anomalies.csv`).
  * Audited recurring billing cycles across `13` active subscriptions (`subscription_audit.csv`).
* **Step 4 — Predictive Forecasting (`scripts/04_forecasting_model.py`):**
  * Trained on the first `36` complete months and evaluated on `8` unseen test months (`Jan 2018 – Aug 2018`) to generate a 3-month forecast (`future_forecast.csv`).
* **Step 5 — Interactive Deployment (`app.py`):**
  * Deployed a multi-page dark-themed dashboard with authentication, KPI header cards, interactive filters, and live PDF/CSV ingestion.

---

financial-data-analysis/
├── .streamlit/
│   └── config.toml                        # Dark theme settings
├── assets/
│   └── style.css                          # Custom KPI card & dark UI styles
├── data/
│   ├── raw/
│   │   └── Daily Household Transactions.csv
│   └── processed/
│       ├── cleaned_transactions.csv       # Deduplicated & categorized ledger
│       ├── monthly_cashflow.csv           # Monthly cashflow summary
│       ├── budget_vs_actual.csv           # Category budget vs. actual spend
│       ├── detected_anomalies.csv         # 100 Isolation Forest outliers
│       ├── subscription_audit.csv         # Recurring subscription charges
│       ├── model_evaluation_metrics.csv   # MAE, RMSE & MAPE benchmark table
│       └── future_forecast.csv            # Historical + 3-month forecast
├── scripts/
│   ├── 01_data_cleaning.py                # Data audit, cleaning & type split
│   ├── 02_eda_and_budget.py               # Cashflow & budget variance engine
│   ├── 03_expense_anomaly_model.py        # Isolation Forest & subscription audit
│   └── 04_forecasting_model.py            # Regression evaluation & forecast
├── .gitignore                             # Excludes .venv & cache files
├── app.py                                 # Main Streamlit dashboard
├── requirements.txt                       # Python dependencies
└── README.md                              # Project documentation
---

## 7. Dashboard Preview

* **Live Interactive App:** [![Open BudgetPlanner](https://img.shields.io/badge/Live_Demo-Click_Here_to_Explore-2563EB?style=flat-square)](https://financial-data-analysis-fithijddtqfnzgarvjcdd4.streamlit.app/)
* **Authentication Portal:** Sign In, Create Account, and One-Click Demo Access.
* **Executive Dashboard:** Header-band KPIs (`Income`, `Expenses`, `Bills & Subs`, `Net Savings`, `Investments`), recent transaction table, and recurring bill tracker.
* **Cash Flow & Allocation Tabs:** Monthly Income vs. Expense trend line, category spending donut chart, and `50/30/20` allocation check.
* **ML & Budget Planner Tabs:** Isolation Forest outlier table, subscription audit, model benchmark table, 3-month forecast chart, and weekly/monthly budget calculator.

---

## 8. Model Evaluation Results

Evaluated chronologically on unseen test months (`Jan 2018 – Aug 2018`):

| Model | MAE (INR) | RMSE (INR) | MAPE (%) |
| :--- | :---: | :---: | :---: |
| **Ridge Regression (Selected)** | **443.24** | **475.61** | **1.97%** |
| Linear Regression | 444.50 | 476.83 | 1.98% |
| Random Forest Regressor | 21,750.13 | 28,811.83 | 87.78% |

---

## 9. How to Run Locally

```bash
git clone [https://github.com/likithams09/financial-data-analysis.git](https://github.com/likithams09/financial-data-analysis.git)
cd financial-data-analysis
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python scripts/01_data_cleaning.py
python scripts/02_eda_and_budget.py
python scripts/03_expense_anomaly_model.py
python scripts/04_forecasting_model.py
streamlit run app.py

```

## 10. Key Insights & Recommendations

* **High Savings Rate (`68.2%`):** Earned **INR 30,42,397** against **INR 9,66,994** in consumption expenses across `45` months, generating **INR 20,75,404** in net cash savings.
* **Disciplined Investing:** Routed **INR 27,53,168** into `Mutual Funds`, `PPF`, `Fixed Deposits`, and `Recurring Deposits`.
* **Top Expense Drivers:** Spending concentrates in **Transportation**, **Household**, **Subscriptions** (`INR 1,14,588` across `13` services), and **Food**.
* **Actionable Next Steps:**
  * Consolidate overlapping plans among the `13` recurring subscriptions to trim fixed monthly costs.
  * Build a dedicated sinking fund for lumpy expenses (travel, vehicle installments, bulk purchases) flagged by the anomaly model.
  * Use the **Budget Settings** calculator (`~INR 21,870/month` historical average spend) to enforce a weekly spending cap.
 
  ---
  
  ## 11. Contributors-
      
** Contributors: Likitha M S
** GitHub: github.com/likithams09
