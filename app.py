import os
import re
import pandas as pd
import plotly.graph_objects as go
from pypdf import PdfReader
import streamlit as st

st.set_page_config(
    page_title="BudgetPlanner | Financial Data Analysis",
    layout="wide",
    initial_sidebar_state="expanded",
)

if os.path.exists("assets/style.css"):
    with open("assets/style.css", "r", encoding="utf-8") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

REQUIRED_FILES = [
    "data/processed/cleaned_transactions.csv",
    "data/processed/monthly_cashflow.csv",
    "data/processed/budget_vs_actual.csv",
    "data/processed/detected_anomalies.csv",
    "data/processed/subscription_audit.csv",
    "data/processed/model_evaluation_metrics.csv",
    "data/processed/future_forecast.csv",
]

if any(not os.path.exists(p) for p in REQUIRED_FILES):
    st.error("Processed files missing. Run scripts/01_data_cleaning.py through 04_forecasting_model.py first.")
    st.stop()

# ==============================================================================
# SESSION STATE
# ==============================================================================
if "authenticated" not in st.session_state:
    st.session_state["authenticated"] = False
if "user_name" not in st.session_state:
    st.session_state["user_name"] = "Likitha"
if "users_db" not in st.session_state:
    st.session_state["users_db"] = {
        "analyst@budgetplanner.io": {"name": "Likitha", "password": "123"}
    }
if "external_entries" not in st.session_state:
    st.session_state["external_entries"] = pd.DataFrame(
        columns=["Date", "Mode", "Category", "Subcategory", "Note", "Amount", "Clean_Type", "Priority"]
    )
if "show_import" not in st.session_state:
    st.session_state["show_import"] = False
if "show_add_exp" not in st.session_state:
    st.session_state["show_add_exp"] = False

# ==============================================================================
# LOGIN / SIGN UP SCREEN
# ==============================================================================
if not st.session_state["authenticated"]:
    st.markdown("<div style='height: 36px;'></div>", unsafe_allow_html=True)
    _, center_col, _ = st.columns([1.2, 1.4, 1.2])

    with center_col:
        st.markdown("## BudgetPlanner")
        st.caption("Household Financial Analytics & Predictive Forecasting Portal")
        st.markdown("---")

        if st.button("One-Click Demo Access (Likitha — Financial Analyst)", use_container_width=True):
            st.session_state["authenticated"] = True
            st.session_state["user_name"] = "Likitha"
            st.rerun()

        st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)
        auth_tab1, auth_tab2 = st.tabs(["Sign In", "Create Account"])

        with auth_tab1:
            with st.form("login_form"):
                login_email = st.text_input("Email Address", placeholder="analyst@budgetplanner.io")
                login_pass = st.text_input("Password", type="password", placeholder="Enter password (123)")
                if st.form_submit_button("Sign In to Dashboard", use_container_width=True):
                    email_clean = login_email.strip().lower()
                    user_rec = st.session_state["users_db"].get(email_clean)
                    if user_rec and user_rec["password"] == login_pass:
                        st.session_state["authenticated"] = True
                        st.session_state["user_name"] = user_rec["name"]
                        st.rerun()
                    else:
                        st.error("Incorrect credentials. Click 'One-Click Demo Access' above or create an account.")

        with auth_tab2:
            with st.form("signup_form"):
                new_name = st.text_input("Full Name", placeholder="Enter your name")
                new_email = st.text_input("Email Address", placeholder="you@example.com")
                new_pass = st.text_input("Create Password", type="password")
                if st.form_submit_button("Create Account & Launch", use_container_width=True):
                    if new_name.strip() and new_email.strip() and new_pass.strip():
                        email_key = new_email.strip().lower()
                        st.session_state["users_db"][email_key] = {
                            "name": new_name.strip(),
                            "password": new_pass,
                        }
                        st.session_state["authenticated"] = True
                        st.session_state["user_name"] = new_name.strip()
                        st.rerun()
                    else:
                        st.warning("Please complete all three fields.")

    st.stop()

# ==============================================================================
# LOAD PROCESSED DATASETS
# ==============================================================================
base_df = pd.read_csv("data/processed/cleaned_transactions.csv")
monthly_cf = pd.read_csv("data/processed/monthly_cashflow.csv")
bva_df = pd.read_csv("data/processed/budget_vs_actual.csv")
anomalies = pd.read_csv("data/processed/detected_anomalies.csv")
subs = pd.read_csv("data/processed/subscription_audit.csv")
eval_df = pd.read_csv("data/processed/model_evaluation_metrics.csv")
forecast_df = pd.read_csv("data/processed/future_forecast.csv")

parts = [base_df]
if not st.session_state["external_entries"].empty:
    ext_copy = st.session_state["external_entries"].copy()
    ext_copy["YearMonth"] = pd.to_datetime(ext_copy["Date"]).dt.to_period("M").astype(str)
    parts.append(ext_copy)

df = pd.concat(parts, ignore_index=True)
df["Parsed_Date"] = pd.to_datetime(df["Date"], format="mixed")

# ==============================================================================
# SIDEBAR NAVIGATION
# ==============================================================================
st.sidebar.markdown("## BudgetPlanner")
st.sidebar.caption(f"Analyst: {st.session_state['user_name']} | 1 Household")
st.sidebar.markdown("---")

nav_page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Wallet & Accounts",
        "Transactions",
        "Analytics & ML Forecast",
        "Budget Settings",
    ],
    label_visibility="collapsed",
)

st.sidebar.markdown("---")
if st.sidebar.button("Sign Out", use_container_width=True):
    st.session_state["authenticated"] = False
    st.rerun()

# ==============================================================================
# TOP HEADER BAR (Single-line Horizon Pills + Import + Add Expense + Avatar)
# ==============================================================================
initials = "".join([w[0].upper() for w in st.session_state["user_name"].split()[:2]]) or "BP"

h1, h2, h3, h4, h5 = st.columns([1.6, 2.2, 0.85, 1.05, 0.4])
with h1:
    st.markdown(f"### Welcome, {st.session_state['user_name']}")
with h2:
    horizon_pill = st.radio(
        "Horizon",
        ["1W", "1M", "3M", "1Y", "ALL"],
        index=4,
        horizontal=True,
        label_visibility="collapsed",
    )
with h3:
    if st.button("Import", use_container_width=True):
        st.session_state["show_import"] = not st.session_state["show_import"]
        st.session_state["show_add_exp"] = False
with h4:
    if st.button("+ Add Expense", use_container_width=True):
        st.session_state["show_add_exp"] = not st.session_state["show_add_exp"]
        st.session_state["show_import"] = False
with h5:
    st.markdown(
        f"<div style='background:#1F2636; border:1px solid #334155; border-radius:50%; width:38px; height:38px; display:flex; align-items:center; justify-content:center; font-weight:700; font-size:0.85rem;'>{initials}</div>",
        unsafe_allow_html=True,
    )

# Import Drawer (Only rendered when Import button is toggled on)
if st.session_state["show_import"]:
    st.markdown("**Import External Expenses (PDF or CSV)**")
    up_file = st.file_uploader("Upload PDF or CSV file", type=["pdf", "csv"])
    imp_c1, imp_c2, _ = st.columns([1, 1, 3])
    with imp_c1:
        if up_file is not None and st.button("Merge File", use_container_width=True):
            if up_file.name.lower().endswith(".csv"):
                ext = pd.read_csv(up_file)
                if {"Date", "Category", "Amount"}.issubset(ext.columns):
                    new_rows = pd.DataFrame({
                        "Date": pd.to_datetime(ext["Date"], errors="coerce").fillna(pd.Timestamp.today()).dt.strftime("%Y-%m-%d"),
                        "Mode": ext["Mode"] if "Mode" in ext.columns else "Imported CSV",
                        "Category": ext["Category"].astype(str).str.title(),
                        "Subcategory": "Imported",
                        "Note": ext["Note"] if "Note" in ext.columns else up_file.name,
                        "Amount": pd.to_numeric(ext["Amount"], errors="coerce").fillna(0.0).abs(),
                        "Clean_Type": ext["Type"] if "Type" in ext.columns else "Expense",
                        "Priority": "Discretionary",
                    })
                    st.session_state["external_entries"] = pd.concat(
                        [st.session_state["external_entries"], new_rows[new_rows["Amount"] > 0]], ignore_index=True
                    )
                    st.session_state["show_import"] = False
                    st.rerun()
            elif up_file.name.lower().endswith(".pdf"):
                reader = PdfReader(up_file)
                text = "\n".join(p.extract_text() or "" for p in reader.pages)
                parsed_rows = []
                for line in text.splitlines():
                    m = re.search(r"([A-Za-z][A-Za-z0-9\s\-&]{2,30})\s+(?:INR|Rs\.?|₹)?\s*([0-9]+(?:,[0-9]{3})*(?:\.[0-9]{1,2})?)", line)
                    if m:
                        amt = float(m.group(2).replace(",", ""))
                        if amt > 0:
                            parsed_rows.append({
                                "Date": pd.Timestamp.today().strftime("%Y-%m-%d"),
                                "Mode": "Imported PDF",
                                "Category": "External Expense",
                                "Subcategory": up_file.name,
                                "Note": m.group(1).strip(),
                                "Amount": amt,
                                "Clean_Type": "Expense",
                                "Priority": "Discretionary",
                            })
                if parsed_rows:
                    st.session_state["external_entries"] = pd.concat(
                        [st.session_state["external_entries"], pd.DataFrame(parsed_rows)], ignore_index=True
                    )
                    st.session_state["show_import"] = False
                    st.rerun()
                else:
                    st.warning("No readable expense lines found in that PDF.")
    with imp_c2:
        if st.button("Close Import", use_container_width=True):
            st.session_state["show_import"] = False
            st.rerun()

# Manual Add Expense Drawer (Only rendered when + Add Expense is toggled on)
if st.session_state["show_add_exp"]:
    st.markdown("**Add Manual Expense / Income Entry**")
    with st.form("quick_add_form", clear_on_submit=True):
        fc1, fc2, fc3, fc4, fc5 = st.columns(5)
        in_date = fc1.date_input("Date")
        in_type = fc2.selectbox("Type", ["Expense", "Income"])
        in_cat = fc3.selectbox("Category", ["Food", "Transportation", "Household", "Subscription", "Health", "Salary", "Other"])
        in_mode = fc4.selectbox("Account", ["Saving Bank account 1", "Cash", "Credit Card"])
        in_amt = fc5.number_input("Amount (INR)", min_value=0.0, step=100.0)
        in_note = st.text_input("Note / Merchant Description", placeholder="e.g., Monthly groceries")
        btn_c1, btn_c2, _ = st.columns([1, 1, 3])
        save_clicked = btn_c1.form_submit_button("Save Entry", use_container_width=True)
        cancel_clicked = btn_c2.form_submit_button("Cancel", use_container_width=True)
        if save_clicked and in_amt > 0:
            entry = pd.DataFrame([{
                "Date": str(in_date),
                "Mode": in_mode,
                "Category": in_cat,
                "Subcategory": "Manual Entry",
                "Note": in_note.strip() or "Manual Entry",
                "Amount": float(in_amt),
                "Clean_Type": in_type,
                "Priority": "Essential" if in_cat in {"Food", "Transportation", "Household", "Health"} else "Discretionary",
            }])
            st.session_state["external_entries"] = pd.concat(
                [st.session_state["external_entries"], entry], ignore_index=True
            )
            st.session_state["show_add_exp"] = False
            st.rerun()
        if cancel_clicked:
            st.session_state["show_add_exp"] = False
            st.rerun()

# ==============================================================================
# FILTER BAR
# ==============================================================================
min_d = df["Parsed_Date"].min().date()
max_d = df["Parsed_Date"].max().date()

if horizon_pill == "1W":
    default_start = max(min_d, (df["Parsed_Date"].max() - pd.Timedelta(days=6)).date())
elif horizon_pill == "1M":
    default_start = max(min_d, (df["Parsed_Date"].max() - pd.Timedelta(days=29)).date())
elif horizon_pill == "3M":
    default_start = max(min_d, (df["Parsed_Date"].max() - pd.Timedelta(days=89)).date())
elif horizon_pill == "1Y":
    default_start = max(min_d, (df["Parsed_Date"].max() - pd.Timedelta(days=364)).date())
else:
    default_start = min_d

f1, f2, f3, f4, f5, f6 = st.columns([1, 1, 1.2, 1.2, 1.2, 1.4])
with f1:
    start_date = st.date_input("Start Date", value=default_start, min_value=min_d, max_value=max_d)
with f2:
    end_date = st.date_input("End Date", value=max_d, min_value=min_d, max_value=max_d)
with f3:
    sel_acct = st.selectbox("Account Type", ["All"] + sorted(df["Mode"].unique().tolist()))
with f4:
    sel_inc_src = st.selectbox("Income Source", ["All"] + sorted(df[df["Clean_Type"] == "Income"]["Category"].unique().tolist()))
with f5:
    sel_exp_cat = st.selectbox("Expense Category", ["All"] + sorted(df[df["Clean_Type"] == "Expense"]["Category"].unique().tolist()))
with f6:
    search_txt = st.text_input("Search Ledger", placeholder="Note, category, mode...")

df_view = df[(df["Parsed_Date"].dt.date >= start_date) & (df["Parsed_Date"].dt.date <= end_date)].copy()
if sel_acct != "All":
    df_view = df_view[df_view["Mode"] == sel_acct]
if sel_inc_src != "All":
    df_view = df_view[(df_view["Clean_Type"] != "Income") | (df_view["Category"] == sel_inc_src)]
if sel_exp_cat != "All":
    df_view = df_view[(df_view["Clean_Type"] != "Expense") | (df_view["Category"] == sel_exp_cat)]
if search_txt.strip():
    q = search_txt.strip().lower()
    df_view = df_view[
        df_view["Category"].str.lower().str.contains(q, na=False)
        | df_view["Subcategory"].str.lower().str.contains(q, na=False)
        | df_view["Note"].str.lower().str.contains(q, na=False)
        | df_view["Mode"].str.lower().str.contains(q, na=False)
    ]

# ==============================================================================
# PAGE 1: DASHBOARD (5 Full-Width Header-Band KPIs + 4 Analyst View Tabs)
# ==============================================================================
if nav_page == "Dashboard":
    tot_income = df_view[df_view["Clean_Type"] == "Income"]["Amount"].sum()
    tot_expense = df_view[df_view["Clean_Type"] == "Expense"]["Amount"].sum()
    sub_spend = df_view[df_view["Category"] == "Subscription"]["Amount"].sum()
    net_savings = tot_income - tot_expense
    tot_invest = df_view[df_view["Clean_Type"].isin(["Investment/Transfer", "Transfer-Out"])]["Amount"].sum()
    savings_rate = (net_savings / tot_income * 100) if tot_income > 0 else 0.0
    active_months = max(df_view["YearMonth"].nunique(), 1)

    kpi_items = [
        ("INCOME", f"INR {tot_income:,.0f}", f"Avg INR {tot_income / active_months:,.0f} / mo"),
        ("EXPENSES", f"INR {tot_expense:,.0f}", f"Avg INR {tot_expense / active_months:,.0f} / mo"),
        ("BILLS & SUBS", f"INR {sub_spend:,.0f}", f"{len(subs)} Active Plans"),
        ("NET SAVINGS", f"INR {net_savings:,.0f}", f"{savings_rate:.1f}% Savings Rate"),
        ("INVESTMENTS", f"INR {tot_invest:,.0f}", "MF, PPF, RD & FD"),
    ]

    k_cols = st.columns(5)
    for col, (title, val, sub) in zip(k_cols, kpi_items):
        with col:
            st.markdown(
                f'<div class="hb-card"><div class="hb-top">{title}</div><div class="hb-body"><div class="hb-val">{val}</div><div class="hb-sub">{sub}</div></div></div>',
                unsafe_allow_html=True,
            )

    st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

    tab_ov, tab_left, tab_cf, tab_alloc = st.tabs([
        "OVERVIEW",
        "AMOUNT LEFT",
        "CASH FLOW",
        "ALLOCATION",
    ])

    # TAB 1: OVERVIEW
    with tab_ov:
        c_left, c_right = st.columns([1.4, 1])
        with c_left:
            st.markdown("**Recent Transactions**")
            recent_tbl = (
                df_view.sort_values("Parsed_Date", ascending=False)
                .head(8)[["Date", "Clean_Type", "Category", "Note", "Mode", "Amount"]]
                .rename(columns={"Clean_Type": "Type"})
            )
            st.dataframe(recent_tbl, use_container_width=True, hide_index=True)

        with c_right:
            st.markdown("**Upcoming Recurring Bills & Subscriptions**")
            st.dataframe(
                subs.head(6)[["Subcategory", "Avg_Charge", "Transactions", "Total_Spent"]].rename(
                    columns={"Subcategory": "Bill / Service", "Avg_Charge": "Est. Bill (INR)", "Transactions": "Cycles"}
                ),
                use_container_width=True,
                hide_index=True,
            )

    # TAB 2: AMOUNT LEFT
    with tab_left:
        st.markdown("**Remaining Budget Capacity by Category**")
        bva_period = bva_df[bva_df["YearMonth"].isin(df_view["YearMonth"].unique())]
        bva_cat = (
            bva_period.groupby(["Category", "Priority"], as_index=False)
            .agg({"Monthly_Budget": "sum", "Actual_Spend": "sum"})
            .sort_values("Actual_Spend", ascending=False)
        )
        bva_cat["Amount_Left"] = bva_cat["Monthly_Budget"] - bva_cat["Actual_Spend"]
        bva_cat["Status"] = bva_cat["Amount_Left"].apply(lambda x: "Over Budget" if x < 0 else "Available")
        st.dataframe(bva_cat, use_container_width=True, hide_index=True)

    # TAB 3: CASH FLOW
    with tab_cf:
        hdr_a, hdr_b = st.columns([3.5, 1])
        with hdr_a:
            st.markdown("**Monthly Income vs. Consumption Expense Trend**")
        with hdr_b:
            st.download_button(
                "Export Cashflow CSV",
                data=df_view.drop(columns=["Parsed_Date"]).to_csv(index=False).encode("utf-8"),
                file_name="budgetplanner_cashflow.csv",
                mime="text/csv",
                use_container_width=True,
            )

        cf_grouped = (
            df_view[df_view["Clean_Type"].isin(["Income", "Expense"])]
            .pivot_table(index="YearMonth", columns="Clean_Type", values="Amount", aggfunc="sum", fill_value=0)
            .reset_index()
            .sort_values("YearMonth")
        )
        for c in ["Income", "Expense"]:
            if c not in cf_grouped.columns:
                cf_grouped[c] = 0.0

        fig_cf = go.Figure()
        fig_cf.add_trace(
            go.Scatter(
                x=cf_grouped["YearMonth"],
                y=cf_grouped["Income"],
                name="Income",
                mode="lines+markers",
                line=dict(color="#10B981", width=2.5, shape="spline"),
            )
        )
        fig_cf.add_trace(
            go.Scatter(
                x=cf_grouped["YearMonth"],
                y=cf_grouped["Expense"],
                name="Expenses",
                mode="lines+markers",
                line=dict(color="#F43F5E", width=2.5, shape="spline"),
            )
        )
        fig_cf.update_layout(
            height=350,
            paper_bgcolor="#131824",
            plot_bgcolor="#131824",
            font=dict(color="#CBD5E1"),
            margin=dict(l=15, r=15, t=20, b=15),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            xaxis=dict(gridcolor="#1F2636"),
            yaxis=dict(gridcolor="#1F2636"),
        )
        st.plotly_chart(fig_cf, use_container_width=True)

    # TAB 4: ALLOCATION
    with tab_alloc:
        a_left, a_right = st.columns([1.2, 1])
        with a_left:
            st.markdown("**Expense Allocation by Category**")
            exp_df = df_view[df_view["Clean_Type"] == "Expense"]
            exp_pie = (
                exp_df.groupby("Category", as_index=False)["Amount"]
                .sum()
                .sort_values("Amount", ascending=False)
            )
            top5 = exp_pie.head(5).copy()
            other_sum = exp_pie.iloc[5:]["Amount"].sum()
            if other_sum > 0:
                top5 = pd.concat(
                    [top5, pd.DataFrame([{"Category": "Other", "Amount": other_sum}])],
                    ignore_index=True,
                )

            fig_donut = go.Figure(
                data=[
                    go.Pie(
                        labels=top5["Category"],
                        values=top5["Amount"],
                        hole=0.65,
                        marker=dict(
                            colors=["#3B82F6", "#10B981", "#F59E0B", "#8B5CF6", "#EC4899", "#64748B"],
                            line=dict(color="#131824", width=2),
                        ),
                        textinfo="percent",
                    )
                ]
            )
            fig_donut.update_layout(
                height=340,
                paper_bgcolor="#131824",
                font=dict(color="#CBD5E1"),
                margin=dict(l=10, r=10, t=20, b=10),
                annotations=[
                    dict(
                        text=f"<b>INR {tot_expense:,.0f}</b><br><span style='font-size:11px;color:#94A3B8'>Total Spent</span>",
                        x=0.5,
                        y=0.5,
                        font=dict(size=14, color="#F8FAFC"),
                        showarrow=False,
                    )
                ],
            )
            st.plotly_chart(fig_donut, use_container_width=True)

        with a_right:
            st.markdown("**50/30/20 Financial Analyst Allocation Check**")
            ess_spend = df_view[(df_view["Clean_Type"] == "Expense") & (df_view["Priority"] == "Essential")]["Amount"].sum()
            disc_spend = df_view[(df_view["Clean_Type"] == "Expense") & (df_view["Priority"] == "Discretionary")]["Amount"].sum()

            alloc_tbl = pd.DataFrame([
                {
                    "Bucket": "Needs (Essential Expenses)",
                    "Actual_INR": round(ess_spend, 2),
                    "Actual_Pct_of_Income": round((ess_spend / tot_income * 100) if tot_income else 0, 1),
                    "Benchmark_Rule": "50.0%",
                },
                {
                    "Bucket": "Wants (Discretionary Expenses)",
                    "Actual_INR": round(disc_spend, 2),
                    "Actual_Pct_of_Income": round((disc_spend / tot_income * 100) if tot_income else 0, 1),
                    "Benchmark_Rule": "30.0%",
                },
                {
                    "Bucket": "Savings & Investments",
                    "Actual_INR": round(net_savings, 2),
                    "Actual_Pct_of_Income": round(savings_rate, 1),
                    "Benchmark_Rule": "20.0%",
                },
            ])
            st.dataframe(alloc_tbl, use_container_width=True, hide_index=True)

# ==============================================================================
# PAGE 2: WALLET & ACCOUNTS
# ==============================================================================
elif nav_page == "Wallet & Accounts":
    st.markdown("**Account-by-Account Financial Breakdown**")
    acct_grp = df_view.groupby("Mode", as_index=False).agg(
        Transactions=("Amount", "count"),
        Total_Inflow=("Amount", lambda s: s[df_view.loc[s.index, "Clean_Type"] == "Income"].sum()),
        Consumption_Spent=("Amount", lambda s: s[df_view.loc[s.index, "Clean_Type"] == "Expense"].sum()),
        Invested_Transferred=(
            "Amount",
            lambda s: s[df_view.loc[s.index, "Clean_Type"].isin(["Investment/Transfer", "Transfer-Out"])].sum(),
        ),
    )
    st.dataframe(acct_grp.sort_values("Consumption_Spent", ascending=False), use_container_width=True, hide_index=True)

# ==============================================================================
# PAGE 3: TRANSACTIONS
# ==============================================================================
elif nav_page == "Transactions":
    st.markdown("**Complete Filtered Transaction Ledger**")
    st.dataframe(
        df_view.sort_values("Parsed_Date", ascending=False)[
            ["Date", "Clean_Type", "Category", "Subcategory", "Note", "Mode", "Amount"]
        ],
        use_container_width=True,
        hide_index=True,
    )

# ==============================================================================
# PAGE 4: ANALYTICS & ML FORECAST
# ==============================================================================
elif nav_page == "Analytics & ML Forecast":
    t1, t2 = st.tabs([
        "Unnecessary Expenses (Isolation Forest)",
        "ML Trend Forecast & Model Evaluation",
    ])

    with t1:
        c1, c2 = st.columns([1.4, 1])
        with c1:
            st.markdown("**Isolation Forest Flagged Outliers (100 Spikes)**")
            st.dataframe(anomalies, use_container_width=True, hide_index=True)
        with c2:
            st.markdown("**Recurring Subscriptions Audit**")
            st.dataframe(subs, use_container_width=True, hide_index=True)

    with t2:
        m1, m2 = st.columns([1, 1.6])
        with m1:
            st.markdown("**Model Evaluation (Test Set: Jan–Aug 2018)**")
            st.dataframe(eval_df, use_container_width=True, hide_index=True)
            st.markdown("**Next 3-Month Forecast (Ridge Regression)**")
            st.dataframe(
                forecast_df[forecast_df["Type"] == "Forecast"].drop(columns=["Type"]),
                use_container_width=True,
                hide_index=True,
            )
        with m2:
            fig_fc = go.Figure()
            hist = forecast_df[forecast_df["Type"] == "Historical"]
            fut = forecast_df[forecast_df["Type"] == "Forecast"]
            fig_fc.add_trace(go.Scatter(x=hist["YearMonth"], y=hist["Expense"], name="Historical Expense", line=dict(color="#F43F5E", width=2.5)))
            fig_fc.add_trace(go.Scatter(x=fut["YearMonth"], y=fut["Expense"], name="Forecast Expense", line=dict(color="#F59E0B", width=3, dash="dash")))
            fig_fc.add_trace(go.Scatter(x=hist["YearMonth"], y=hist["Net_Savings"], name="Historical Savings", line=dict(color="#10B981", width=2.5)))
            fig_fc.add_trace(go.Scatter(x=fut["YearMonth"], y=fut["Net_Savings"], name="Forecast Savings", line=dict(color="#3B82F6", width=3, dash="dash")))
            fig_fc.update_layout(
                height=390,
                paper_bgcolor="#131824",
                plot_bgcolor="#131824",
                font=dict(color="#CBD5E1"),
                margin=dict(l=15, r=15, t=25, b=15),
                xaxis=dict(gridcolor="#1F2636"),
                yaxis=dict(gridcolor="#1F2636"),
            )
            st.plotly_chart(fig_fc, use_container_width=True)

# ==============================================================================
# PAGE 5: BUDGET SETTINGS
# ==============================================================================
elif nav_page == "Budget Settings":
    st.markdown("**Simple Weekly & Monthly Budget Calculator**")
    c1, c2 = st.columns(2)
    with c1:
        months_horizon = st.slider("Planning Period (Months)", min_value=1, max_value=12, value=3)
    with c2:
        monthly_cap = st.number_input("Monthly Spending Budget (INR)", min_value=5000, max_value=200000, value=22000, step=1000)

    hist_avg_spend = monthly_cf.iloc[:-1]["Expense"].mean()
    hist_avg_inc = monthly_cf.iloc[:-1]["Income"].mean()
    weekly_budget = monthly_cap / 4.33
    total_budget = monthly_cap * months_horizon
    projected_savings = (hist_avg_inc - monthly_cap) * months_horizon

    b1, b2, b3, b4 = st.columns(4)
    b1.metric("Weekly Spend Limit", f"INR {weekly_budget:,.0f}", "Per Week")
    b2.metric(f"{months_horizon}-Month Budget", f"INR {total_budget:,.0f}", f"INR {monthly_cap:,.0f} / mo")
    b3.metric("Historical Monthly Avg", f"INR {hist_avg_spend:,.0f}", "Actual Past Avg")
    b4.metric(f"Projected {months_horizon}-Mo Savings", f"INR {projected_savings:,.0f}", "Based on Avg Income")
