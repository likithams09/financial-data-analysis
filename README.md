# BudgetPlanner: Household Financial Data Analysis & Predictive Forecasting

**Turning 2,461 raw household ledger entries into an interactive cashflow intelligence engine, anomaly detector, and short-horizon financial forecaster.**

Built with Python, Scikit-Learn, Plotly, and Streamlit, **BudgetPlanner** separates true consumption expenses from wealth transfers, benchmarks spending against budget targets, isolates unusual spending spikes, and forecasts upcoming monthly cashflow.

**Live Interactive Dashboard:** [Launch BudgetPlanner App](https://financial-data-analysis-fithijddtqfnzgarvjcdd4.streamlit.app/)

---

## 1. Project Overview

### What is the Project?
**BudgetPlanner** is an end-to-end personal finance analytics pipeline and dark-themed interactive dashboard that transforms raw household transaction records into actionable financial insights. It integrates automated data cleaning, budget variance tracking, unsupervised anomaly detection, recurring subscription auditing, and regularized regression forecasting inside a single analyst interface.

### What Problem Does It Solve?
Raw personal finance logs frequently blend routine living expenses with internal account transfers, mutual fund SIPs, inconsistent timestamp formats, and missing transaction labels. When wealth transfers are counted alongside daily expenses, monthly spending appears artificially inflated, savings rates are distorted, and budget forecasting breaks down.

### Why is This Project Useful?
- **True Cashflow Clarity:** Isolates consumption spending (`INR 9,66,994`) from wealth allocation and transfers (`INR 27,53,168`) to reveal accurate monthly burn and savings rates.
- **Automated Anomaly & Subscription Auditing:** Flags rare high-value spending spikes (`100` outliers) and tracks recurring service commitments (`13` active plans) without manual spreadsheet inspection.
- **Live What-If & External Ingestion:** Allows users to upload external PDF/CSV expense statements, log manual transactions, and test custom weekly/monthly budget limits in real time.

---

## 2. Project Objectives

1. **Analyze Monthly Income and Expenses:** Quantify cash inflows, consumption outflows, net savings, and savings rates across 45 months (`Jan 2015 – Sep 2018`).
2. **Compare Budgets Against Actual Spending:** Benchmark Essential (Needs) vs. Discretionary (Wants) categories against monthly targets and 50/30/20 allocation rules.
3. **Identify Unnecessary Expenses and Recurring Subscriptions:** Detect spending outliers using an **Isolation Forest** model and audit recurring service charges.
4. **Forecast Future Financial Trends:** Train and evaluate regression models on historical monthly cashflow to project expenses and savings for the next 3 months.
5. **Deliver an Interactive Analyst Dashboard:** Provide dynamic date, account, and category slicers, external PDF/CSV ingestion, manual transaction logging, and CSV export.

---

## 3. Dataset Information

- **Dataset Source:** Kaggle — *Daily Household Transactions* (Single-household Indian financial ledger)
- **Raw Records:** `2,461` rows (`2,452` clean records after deduplication)
- **Columns:** `8` raw columns (`Date`, `Mode`, `Category`, `Subcategory`, `Note`, `Amount`, `Income/Expense`, `Currency`) enriched with engineered analytical features (`YearMonth`, `Clean_Type`, `Priority`)
- **Key Features:**
  - `Date` & `YearMonth`: Standardized timestamps spanning `Jan 2015` to `Sep 2018` (`45` months; `44` complete months used for trend modeling)
  - `Mode`: `12` payment accounts (`Saving Bank account 1`, `Cash`, `Credit Card`, `Mutual Funds`, `PPF`, `Fixed Deposit`, `Recurring Deposit`, etc.)
  - `Category` & `Subcategory`: `27` primary categories grouped into **Essential** (`Food`, `Transportation`, `Household`, `Health`) and **Discretionary** (`Subscription`, `Shopping`, `Entertainment`, etc.)
  - `Clean_Type`: Separates `Income`, `Expense` (consumption), and `Investment/Transfer`
  - `Amount`: Transaction value in Indian Rupees (`INR`)

---

## 4. Tools and Technologies

- **Language:** Python 3.11+
- **Data Processing & Analysis:** Pandas, NumPy
- **Machine Learning:** Scikit-Learn (`IsolationForest`, `Ridge`, `LinearRegression`, `RandomForestRegressor`)
- **Visualization & UI:** Streamlit, Plotly (`plotly.graph_objects`), Custom CSS
- **Document Parsing:** `pypdf` (for external PDF expense extraction)
- **Version Control & Cloud Hosting:** Git, GitHub, Streamlit Community Cloud

---

## 5. Project Workflow

1. **Data Collection:** Ingested the raw household ledger (`Daily Household Transactions.csv`) into `data/raw/`.
2. **Data Cleaning (`scripts/01_data_cleaning.py`):**
   - Audited `2,461` raw records and removed `9` exact duplicate rows (`2,452` clean rows retained).
   - Imputed `635` missing `Subcategory` values and `521` missing `Note` values.
   - Standardized mixed date formats and separated `INR 27,53,168` in investments/transfers from `INR 9,66,994` in true consumption expenses.
3. **Data Transformation & Budget Benchmarking (`scripts/02_eda_and_budget.py`):**
   - Aggregated monthly income, expenses, and net savings (`monthly_cashflow.csv`).
   - Built category-level monthly budget targets and computed monthly variance (`budget_vs_actual.csv`).
4. **Anomaly & Subscription Modeling (`scripts/03_expense_anomaly_model.py`):**
   - Trained an **Isolation Forest** (`n_estimators=200`, `contamination=0.05`) on transaction amount, category, and month to flag `100` unusual spending spikes (`detected_anomalies.csv`).
   - Audited recurring service charges across `13` subscription plans (`subscription_audit.csv`).
5. **Time-Series Forecasting (`scripts/04_forecasting_model.py`):**
   - Split complete historical months chronologically into Train (`36` months) and unseen Test (`8` months) sets.
   - Evaluated **Ridge Regression**, **Linear Regression**, and **Random Forest Regressor** using `MAE`, `RMSE`, and `MAPE`, generating a 3-month forecast (`future_forecast.csv`).
6. **Visualization & Deployment (`app.py`):** Built a multi-page dark-themed Streamlit dashboard with authentication, interactive slicers, external PDF/CSV import, and live cloud deployment.

---

## 6. Dashboard Preview & Screenshots

> **Live App:** [https://financial-data-analysis-fithijddtqfnzgarvjcdd4.streamlit.app/](https://financial-data-analysis-fithijddtqfnzgarvjcdd4.streamlit.app/)

- **Authentication Portal:** Sign In, Account Creation, and One-Click Demo Access for rapid walkthroughs.
- **Executive Overview Dashboard:** Header-band KPI cards (`Income`, `Expenses`, `Bills & Subs`, `Net Savings`, `Investments`), recent transaction ledger, and recurring bill tracker.
- **Cash Flow & Allocation Views:** Interactive monthly Income vs. Expense line chart, category spending donut chart, and 50/30/20 allocation benchmark table.
- **ML Anomaly & Forecasting Tabs:** Isolation Forest outlier table, subscription audit, model evaluation comparison, and 3-month Ridge Regression forecast plot.

---

## 7. Key Insights & Recommendations

### Key Financial Findings
- **High Household Savings Discipline:** Across `45` months, the household earned **INR 30,42,397** against **INR 9,66,994** in consumption expenses, generating **INR 20,75,404** in net cash savings (**68.2% savings rate**).
- **Systematic Wealth Allocation:** **INR 27,53,168** was directed into long-term wealth instruments (`Mutual Funds`, `PPF`, `Recurring Deposits`, and `Fixed Deposits`).
- **Primary Spending Drivers:** Consumption expenditure is concentrated in **Transportation**, **Household**, **Subscription** (`INR 1,14,588` across `13` active services), and **Food**.
- **Outlier-Driven Monthly Volatility:** Isolation Forest isolated `100` high-value spikes (vehicle installments, travel bookings, bulk electronics) responsible for sharp single-month expense surges.

### Actionable Recommendations
1. **Audit Recurring Subscriptions:** Consolidate underutilized plans among the `13` recurring services (`INR 1,14,588` cumulative spend) to reduce fixed monthly overhead.
2. **Create a Sinking Fund for Lumpy Expenses:** Set aside a dedicated monthly reserve for irregular high-ticket items (travel, insurance, vehicle maintenance) flagged by the anomaly detector.
3. **Anchor Discretionary Caps to Historical Baseline:** Use the **Budget Settings** planner (`~INR 21,870/month` historical average spend) to maintain weekly spending discipline.

---

## 8. Model Evaluation & Results

Evaluated chronologically on unseen test months (`Jan 2018 – Aug 2018`):

| Model | MAE (INR) | RMSE (INR) | MAPE (%) |
| :--- | :---: | :---: | :---: |
| **Ridge Regression (Selected)** | **443.24** | **475.61** | **1.97%** |
| Linear Regression | 444.50 | 476.83 | 1.98% |
| Random Forest Regressor | 21,750.13 | 28,811.83 | 87.78% |

---

## 9. Counter-Arguments & Analytical Trade-Offs

To maintain rigorous analytical objectivity, three key methodological counter-arguments were evaluated during model and dashboard design:

1. **Why Regularized Linear Models Over Tree Ensembles?**
   - *Counter-Argument:* Tree-based models like Random Forest capture complex non-linear interactions that linear models miss.
   - *Resolution:* With `44` complete monthly observations, tree ensembles partition sparse data into step functions and fail to extrapolate trends, yielding an `87.78%` test MAPE. **Ridge Regression** (`1.97%` MAPE) constrains coefficient variance and generalizes reliably on small macroeconomic/household series.
2. **Statistical Outliers vs. Truly "Unnecessary" Expenses:**
   - *Counter-Argument:* An Isolation Forest flags statistically rare high-amount transactions, which does not automatically mean a purchase was wasteful (e.g., an annual insurance premium or medical bill is essential despite being large).
   - *Resolution:* Anomaly flags are paired with **Essential vs. Discretionary** priority tags and a dedicated **Subscription Audit** so analysts distinguish unavoidable lumpy bills from genuine discretionary overspending.
3. **Static Historical Benchmarks vs. Inflation-Adjusted Budgets:**
   - *Counter-Argument:* Fixed category budgets derived from multi-year averages ignore seasonal spikes (festivals, travel) and cost-of-living inflation.
   - *Resolution:* The **Budget Settings** module provides interactive weekly/monthly target sliders so users can stress-test budgets dynamically rather than relying solely on static historical averages.

---

## 10. Current Limitations

- **Single-Household Scope:** The underlying Kaggle dataset tracks one household's financial ledger over `45` months (`Jan 2015 – Sep 2018`), meaning findings cannot be generalized across different income brackets or family sizes without multi-household data.
- **Ephemeral Session Storage:** Manual expense entries and uploaded PDF/CSV records are stored in `st.session_state` for live simulation and reset when the browser session restarts.
- **Heuristic PDF Line Parsing:** The built-in PDF uploader uses regex pattern matching to extract descriptions and INR amounts, which works well for standard text-based receipts/statements but may miss complex multi-column tables or scanned image PDFs.
- **Short-Horizon Forecast Window:** Projections are calibrated for a 3-month tactical horizon; longer multi-year forecasts would require macroeconomic variables (inflation rate, salary increments, interest rate changes).

---

## 11. Future Enhancements

- **Persistent Cloud Database (PostgreSQL / Supabase):** Persist user accounts, custom category budgets, and uploaded/manual transactions across sessions with full CRUD support.
- **Table-Aware Bank Statement Extraction (`pdfplumber` + LLM Fallback):** Upgrade PDF ingestion to parse multi-page bank and credit card statements with automatic merchant categorization.
- **Multi-Household & Cohort Benchmarking:** Extend the schema with a `Household_ID` dimension so financial advisors can compare savings rates and expense ratios across multiple client profiles.
- **Automated Drift & Anomaly Alerts:** Trigger scheduled email or webhook notifications when monthly category spend crosses 80% of its budget ceiling or when a new transaction exceeds the Isolation Forest threshold.

---

## 12. Project Structure

```text
financial-data-analysis/
├── .streamlit/
│   └── config.toml                        # Dark theme configuration for Streamlit
├── assets/
│   └── style.css                          # Custom CSS for header-band KPI cards & layout
├── data/
│   ├── raw/
│   │   └── Daily Household Transactions.csv
│   └── processed/
│       ├── cleaned_transactions.csv       # Deduplicated & categorized transaction ledger
│       ├── monthly_cashflow.csv           # Monthly income, expense & net savings summary
│       ├── budget_vs_actual.csv           # Category budget targets vs. actual spending
│       ├── detected_anomalies.csv         # 100 Isolation Forest spending outliers
│       ├── subscription_audit.csv         # Recurring subscription charges summary
│       ├── model_evaluation_metrics.csv   # MAE, RMSE & MAPE model comparison
│       └── future_forecast.csv            # Historical + 3-month Ridge Regression forecast
├── scripts/
│   ├── 01_data_cleaning.py                # Data audit, deduplication & type separation
│   ├── 02_eda_and_budget.py               # Cashflow aggregation & budget variance
│   ├── 03_expense_anomaly_model.py        # Isolation Forest & subscription audit
│   └── 04_forecasting_model.py            # Regression model evaluation & 3-month forecast
├── .gitignore                             # Excludes .venv and Python cache files
├── app.py                                 # Main Streamlit interactive dashboard
├── requirements.txt                       # Project dependencies
└── README.md                              # Project documentation
