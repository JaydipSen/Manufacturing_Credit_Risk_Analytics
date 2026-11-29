# ============================================================
# MANUFACTURING CREDIT RISK ANALYSIS
# Streamlit Application for MBA Classroom Demonstration
# ============================================================

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from io import BytesIO

# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Manufacturing Credit Risk Analysis",
    page_icon="🏭",
    layout="wide"
)

st.title("🏭 Manufacturing Credit Risk Analysis")
st.caption(
    "Interactive financial analysis, working capital assessment, "
    "stress testing and AI-assisted credit decision support"
)

# ============================================================
# SAMPLE FINANCIAL DATA
# All financial values are in ₹ lakh
# ============================================================

SAMPLE_DATA = pd.DataFrame({
    "Year": ["FY2024", "FY2025", "FY2026"],
    "Revenue": [400, 460, 520],
    "COGS": [280, 340, 405],
    "OperatingExpenses": [65, 75, 85],
    "InterestExpense": [12, 17, 23],
    "Tax": [10, 7, 2],
    "Cash": [30, 25, 18],
    "Receivables": [65, 90, 125],
    "Inventory": [70, 95, 130],
    "OtherCurrentAssets": [10, 12, 15],
    "CurrentLiabilities": [120, 170, 240],
    "TotalAssets": [300, 350, 420],
    "TotalDebt": [90, 130, 180],
    "Equity": [120, 125, 130],
    "OperatingCashFlow": [35, 15, -10],
    "Capex": [20, 25, 30],
    "PrincipalRepayment": [15, 20, 25],
    "AccountsPayable": [55, 70, 90]
})

# ============================================================
# FINANCIAL DATA PREPARATION
# ============================================================

REQUIRED_COLUMNS = list(SAMPLE_DATA.columns)


def prepare_data(df):

    df = df.copy()

    # Normalize column names
    df.columns = [
        str(c).strip().replace(" ", "").replace("_", "")
        for c in df.columns
    ]

    # Match uploaded columns with application columns
    aliases = {
        "year": "Year",
        "revenue": "Revenue",
        "sales": "Revenue",
        "cogs": "COGS",
        "costofgoods sold": "COGS",
        "costofgoods": "COGS",
        "operatingexpenses": "OperatingExpenses",
        "opex": "OperatingExpenses",
        "interestexpense": "InterestExpense",
        "interest": "InterestExpense",
        "tax": "Tax",
        "cash": "Cash",
        "receivables": "Receivables",
        "accountsreceivable": "Receivables",
        "inventory": "Inventory",
        "othercurrentassets": "OtherCurrentAssets",
        "currentassets": "CurrentAssets",
        "currentliabilities": "CurrentLiabilities",
        "totalassets": "TotalAssets",
        "totaldebt": "TotalDebt",
        "debt": "TotalDebt",
        "equity": "Equity",
        "operatingcashflow": "OperatingCashFlow",
        "cashflowfromoperations": "OperatingCashFlow",
        "ocf": "OperatingCashFlow",
        "capex": "Capex",
        "capitalexpenditure": "Capex",
        "principalrepayment": "PrincipalRepayment",
        "accounts payable": "AccountsPayable",
        "accountspayable": "AccountsPayable",
        "payables": "AccountsPayable"
    }

    rename_dict = {}

    for col in df.columns:
        key = col.lower().replace(" ", "")
        if key in aliases:
            rename_dict[col] = aliases[key]

    df = df.rename(columns=rename_dict)

    # Remove duplicate columns created by alias mapping
    df = df.loc[:, ~df.columns.duplicated()]

    # Ensure Year exists
    if "Year" not in df.columns:
        df["Year"] = [f"Year {i+1}" for i in range(len(df))]

    # Ensure all financial fields exist
    for col in REQUIRED_COLUMNS:

        if col not in df.columns:
            if col == "Year":
                continue
            df[col] = 0.0

    # Convert financial columns to numeric
    for col in REQUIRED_COLUMNS:

        if col != "Year":
            df[col] = pd.to_numeric(
                df[col],
                errors="coerce"
            ).fillna(0)

    # Derive current assets if not supplied or zero
    calculated_ca = (
        df["Cash"]
        + df["Receivables"]
        + df["Inventory"]
        + df["OtherCurrentAssets"]
    )

    if "CurrentAssets" not in df.columns:
        df["CurrentAssets"] = calculated_ca
    else:
        df["CurrentAssets"] = pd.to_numeric(
            df["CurrentAssets"],
            errors="coerce"
        ).fillna(calculated_ca)

        df.loc[
            df["CurrentAssets"] == 0,
            "CurrentAssets"
        ] = calculated_ca

    # Reorder fields
    ordered_columns = (
        ["Year"]
        + [c for c in REQUIRED_COLUMNS if c != "Year"]
        + ["CurrentAssets"]
    )

    df = df[ordered_columns]

    return df


# ============================================================
# FINANCIAL CALCULATIONS
# ============================================================

def calculate_financial_metrics(df):

    df = df.copy()

    # Profitability
    df["GrossProfit"] = df["Revenue"] - df["COGS"]

    df["GrossMargin"] = np.where(
        df["Revenue"] != 0,
        df["GrossProfit"] / df["Revenue"] * 100,
        0
    )

    df["EBIT"] = (
        df["GrossProfit"] - df["OperatingExpenses"]
    )

    df["EBITMargin"] = np.where(
        df["Revenue"] != 0,
        df["EBIT"] / df["Revenue"] * 100,
        0
    )

    df["NetIncome"] = (
        df["EBIT"]
        - df["InterestExpense"]
        - df["Tax"]
    )

    df["NetMargin"] = np.where(
        df["Revenue"] != 0,
        df["NetIncome"] / df["Revenue"] * 100,
        0
    )

    # Liquidity
    df["Working Capital"] = (
        df["CurrentAssets"] - df["CurrentLiabilities"]
    )

    df["CurrentRatio"] = np.where(
        df["CurrentLiabilities"] != 0,
        df["CurrentAssets"] / df["CurrentLiabilities"],
        0
    )

    quick_assets = df["Cash"] + df["Receivables"]

    df["QuickRatio"] = np.where(
        df["CurrentLiabilities"] != 0,
        quick_assets / df["CurrentLiabilities"],
        0
    )

    # Leverage
    df["DebtEquity"] = np.where(
        df["Equity"] != 0,
        df["TotalDebt"] / df["Equity"],
        0
    )

    df["DebtAssets"] = np.where(
        df["TotalAssets"] != 0,
        df["TotalDebt"] / df["TotalAssets"] * 100,
        0
    )

    # Return ratios
    df["ROA"] = np.where(
        df["TotalAssets"] != 0,
        df["NetIncome"] / df["TotalAssets"] * 100,
        0
    )

    df["ROE"] = np.where(
        df["Equity"] != 0,
        df["NetIncome"] / df["Equity"] * 100,
        0
    )

    # Interest coverage
    df["InterestCoverage"] = np.where(
        df["InterestExpense"] > 0,
        df["EBIT"] / df["InterestExpense"],
        np.nan
    )

    # Cash flow
    df["OCFRevenue"] = np.where(
        df["Revenue"] != 0,
        df["OperatingCashFlow"] / df["Revenue"] * 100,
        0
    )

    df["FreeCashFlow"] = (
        df["OperatingCashFlow"] - df["Capex"]
    )

    df["CashAfterDebtService"] = (
        df["OperatingCashFlow"]
        - df["Capex"]
        - df["PrincipalRepayment"]
        - df["InterestExpense"]
    )

    # Efficiency indicators
    df["ReceivableDays"] = np.where(
        df["Revenue"] != 0,
        df["Receivables"] / df["Revenue"] * 365,
        0
    )

    df["InventoryDays"] = np.where(
        df["COGS"] != 0,
        df["Inventory"] / df["COGS"] * 365,
        0
    )

    df["PayableDays"] = np.where(
        df["COGS"] != 0,
        df["AccountsPayable"] / df["COGS"] * 365,
        0
    )

    df["CashConversionCycle"] = (
        df["ReceivableDays"]
        + df["InventoryDays"]
        - df["PayableDays"]
    )

    # Simplified Debt Service Coverage Ratio
    total_debt_service = (
        df["InterestExpense"] + df["PrincipalRepayment"]
    )

    df["DSCR"] = np.where(
        total_debt_service > 0,
        df["OperatingCashFlow"] / total_debt_service,
        np.nan
    )

    return df


# ============================================================
# CREDIT RISK SCORE
# Transparent educational scoring model
# ============================================================

def calculate_risk_score(row):

    score = 0
    flags = []

    # Liquidity
    if row["CurrentRatio"] < 1:
        score += 25
        flags.append("Current ratio below 1.0")
    elif row["CurrentRatio"] < 1.25:
        score += 18
        flags.append("Weak current ratio")
    elif row["CurrentRatio"] < 1.5:
        score += 10
        flags.append("Current ratio below benchmark")
    else:
        score += 0

    # Quick ratio
    if row["QuickRatio"] < 0.5:
        score += 15
        flags.append("Weak quick ratio")
    elif row["QuickRatio"] < 0.8:
        score += 10
        flags.append("Quick ratio requires attention")

    # Debt equity
    if row["DebtEquity"] > 3:
        score += 20
        flags.append("High debt-to-equity")
    elif row["DebtEquity"] > 2:
        score += 15
        flags.append("Elevated debt-to-equity")
    elif row["DebtEquity"] > 1:
        score += 8

    # Profitability
    if row["NetMargin"] < 0:
        score += 15
        flags.append("Negative net profit margin")
    elif row["NetMargin"] < 2:
        score += 10
        flags.append("Very thin net margin")
    elif row["NetMargin"] < 5:
        score += 5
        flags.append("Low net margin")

    # Interest coverage
    if row["InterestCoverage"] < 1:
        score += 15
        flags.append("EBIT insufficient to cover interest")
    elif row["InterestCoverage"] < 1.5:
        score += 10
        flags.append("Weak interest coverage")
    elif row["InterestCoverage"] < 2:
        score += 5

    # Operating cash flow
    if row["OperatingCashFlow"] < 0:
        score += 15
        flags.append("Negative operating cash flow")
    elif row["OperatingCashFlow"] < row["InterestExpense"]:
        score += 10
        flags.append("Operating cash flow below interest")

    # Cap the score
    score = min(score, 100)

    if score <= 20:
        category = "Low Risk"
    elif score <= 40:
        category = "Moderate Risk"
    elif score <= 60:
        category = "Elevated Risk"
    elif score <= 80:
        category = "High Risk"
    else:
        category = "Very High Risk"

    return score, category, flags


# ============================================================
# STRESS TEST CALCULATIONS
# ============================================================

def run_stress_test(
    base,
    revenue_decline_pct=0,
    cogs_increase_pct=0,
    interest_rate_increase_pct=0,
    receivable_delay_days=0,
    proposed_loan=0,
    loan_interest_rate=0,
    proposed_loan_tenure=1,
    proposed_principal=0
):

    revenue = base["Revenue"]
    cogs = base["COGS"]
    opex = base["OperatingExpenses"]
    interest = base["InterestExpense"]
    tax = base["Tax"]

    # Revenue shock
    stressed_revenue = revenue * (
        1 - revenue_decline_pct / 100
    )

    # COGS shock
    stressed_cogs = cogs * (
        1 + cogs_increase_pct / 100
    )

    # Operating profit
    stressed_gross_profit = (
        stressed_revenue - stressed_cogs
    )

    stressed_ebit = (
        stressed_gross_profit - opex
    )

    # Interest shock on existing debt
    stressed_interest = (
        interest
        + base["TotalDebt"] * interest_rate_increase_pct / 100
    )

    # Interest for proposed loan
    proposed_loan_interest = (
        proposed_loan * loan_interest_rate / 100
    )

    total_stressed_interest = (
        stressed_interest + proposed_loan_interest
    )

    stressed_net_income = (
        stressed_ebit
        - total_stressed_interest
        - tax
    )

    stressed_net_margin = (
        stressed_net_income / stressed_revenue * 100
        if stressed_revenue != 0 else 0
    )

    stressed_interest_coverage = (
        stressed_ebit / total_stressed_interest
        if total_stressed_interest > 0 else np.nan
    )

    # Additional receivables funding requirement
    incremental_receivables = (
        stressed_revenue * receivable_delay_days / 365
    )

    # Operating cash flow proxy:
    # Base OCF + change in EBIT - additional receivable funding
    stressed_ocf = (
        base["OperatingCashFlow"]
        + (stressed_ebit - base["EBIT"])
        - incremental_receivables
    )

    stressed_wc = (
        base["Working Capital"] - incremental_receivables
    )

    stressed_current_ratio = (
        (base["CurrentAssets"] - incremental_receivables)
        / base["CurrentLiabilities"]
        if base["CurrentLiabilities"] != 0 else np.nan
    )

    # Debt service after proposed loan
    proposed_principal_payment = proposed_principal

    total_debt_service = (
        base["InterestExpense"]
        + base["PrincipalRepayment"]
        + proposed_loan_interest
        + proposed_principal_payment
    )

    stressed_dscr = (
        stressed_ocf / total_debt_service
        if total_debt_service > 0 else np.nan
    )

    return {
        "Stressed Revenue": stressed_revenue,
        "Stressed COGS": stressed_cogs,
        "Stressed Gross Profit": stressed_gross_profit,
        "Stressed EBIT": stressed_ebit,
        "Stressed Interest": total_stressed_interest,
        "Stressed Net Income": stressed_net_income,
        "Stressed Net Margin (%)": stressed_net_margin,
        "Stressed Interest Coverage": stressed_interest_coverage,
        "Additional Receivables Funding": incremental_receivables,
        "Stressed OCF": stressed_ocf,
        "Stressed Working Capital": stressed_wc,
        "Stressed Current Ratio": stressed_current_ratio,
        "Stressed DSCR": stressed_dscr
    }


# ============================================================
# SIDEBAR
# ============================================================

st.sidebar.header("⚙️ Credit Assessment Settings")

st.sidebar.subheader("Proposed Loan")

proposed_loan = st.sidebar.number_input(
    "Proposed loan amount (₹ lakh)",
    min_value=0.0,
    value=50.0,
    step=5.0
)

loan_interest_rate = st.sidebar.number_input(
    "Proposed loan interest rate (%)",
    min_value=0.0,
    value=12.0,
    step=0.5
)

loan_tenure = st.sidebar.number_input(
    "Loan tenure (years)",
    min_value=1,
    max_value=20,
    value=1
)

proposed_principal = st.sidebar.number_input(
    "Proposed principal repayment in assessment period (₹ lakh)",
    min_value=0.0,
    value=50.0,
    step=5.0
)

st.sidebar.subheader("Assessment Benchmarks")

current_ratio_benchmark = st.sidebar.number_input(
    "Target current ratio",
    min_value=0.1,
    value=1.5,
    step=0.1
)

debt_equity_benchmark = st.sidebar.number_input(
    "Debt-to-equity benchmark",
    min_value=0.1,
    value=2.0,
    step=0.1
)

# ============================================================
# DATA UPLOAD
# ============================================================

st.sidebar.header("📂 Financial Statement Data")

uploaded_file = st.sidebar.file_uploader(
    "Upload financial data (CSV or Excel)",
    type=["csv", "xlsx", "xls"]
)

if uploaded_file is not None:

    try:
        if uploaded_file.name.lower().endswith(".csv"):
            uploaded_data = pd.read_csv(uploaded_file)
        else:
            uploaded_data = pd.read_excel(uploaded_file)

        data = prepare_data(uploaded_data)

        st.sidebar.success("Financial data uploaded successfully.")

    except Exception as e:

        st.sidebar.error(
            f"Unable to read uploaded file: {e}"
        )

        data = SAMPLE_DATA.copy()

else:

    data = SAMPLE_DATA.copy()

    st.sidebar.info(
        "Using illustrative sample data."
    )

# ============================================================
# DATA EDITOR
# ============================================================

st.subheader("📋 Financial Data")

st.caption(
    "All figures are in ₹ lakh. You may edit the financial figures "
    "directly in the table."
)

edited_data = st.data_editor(
    data,
    use_container_width=True,
    num_rows="dynamic",
    key="financial_data_editor"
)

data = prepare_data(edited_data)

# ============================================================
# VALIDATION
# ============================================================

if len(data) == 0:

    st.error("Please provide at least one year of financial data.")
    st.stop()

if (data["Revenue"] < 0).any():

    st.warning(
        "Negative revenue values detected. Please check the data."
    )

if (data["TotalAssets"] <= 0).any():

    st.warning(
        "Total Assets must be positive for meaningful ratio calculations."
    )

# ============================================================
# COMPUTE METRICS
# ============================================================

financial_df = calculate_financial_metrics(data)

latest = financial_df.iloc[-1]

previous = (
    financial_df.iloc[-2]
    if len(financial_df) > 1
    else latest
)

risk_score, risk_category, risk_flags = (
    calculate_risk_score(latest)
)

# ============================================================
# TOP-LEVEL OVERVIEW
# ============================================================

st.header("📊 Credit Risk Overview")

k1, k2, k3, k4, k5 = st.columns(5)

k1.metric(
    "Latest Revenue",
    f"₹{latest['Revenue']:,.1f} lakh",
    f"{latest['Revenue'] - previous['Revenue']:,.1f} vs previous year"
)

k2.metric(
    "Net Profit",
    f"₹{latest['NetIncome']:,.1f} lakh",
    f"{latest['NetIncome'] - previous['NetIncome']:,.1f} vs previous year"
)

k3.metric(
    "Current Ratio",
    f"{latest['CurrentRatio']:.2f}",
    f"Benchmark {current_ratio_benchmark:.2f}"
)

k4.metric(
    "Debt-to-Equity",
    f"{latest['DebtEquity']:.2f}",
    f"Benchmark {debt_equity_benchmark:.2f}"
)

k5.metric(
    "Risk Score",
    f"{risk_score}/100",
    risk_category
)

# Risk category display
if risk_category in ["Low Risk", "Moderate Risk"]:

    st.success(
        f"Credit risk classification: {risk_category}"
    )

elif risk_category == "Elevated Risk":

    st.warning(
        f"Credit risk classification: {risk_category}"
    )

else:

    st.error(
        f"Credit risk classification: {risk_category}"
    )

# ============================================================
# TABS
# ============================================================

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "📈 Financial Trend Analysis",
    "💰 Profitability",
    "💧 Liquidity & Working Capital",
    "🏦 Leverage & Cash Flow",
    "⚠️ Stress Testing",
    "🤖 AI Credit Report"
])

# ============================================================
# TAB 1: FINANCIAL TREND ANALYSIS
# ============================================================

with tab1:

    st.subheader("Financial Trend Analysis")

    # Revenue, EBIT, Net Income
    trend_fig = go.Figure()

    trend_fig.add_trace(
        go.Scatter(
            x=financial_df["Year"],
            y=financial_df["Revenue"],
            mode="lines+markers",
            name="Revenue"
        )
    )

    trend_fig.add_trace(
        go.Scatter(
            x=financial_df["Year"],
            y=financial_df["EBIT"],
            mode="lines+markers",
            name="EBIT"
        )
    )

    trend_fig.add_trace(
        go.Scatter(
            x=financial_df["Year"],
            y=financial_df["NetIncome"],
            mode="lines+markers",
            name="Net Income"
        )
    )

    trend_fig.update_layout(
        title="Revenue and Profitability Trends",
        xaxis_title="Financial Year",
        yaxis_title="₹ lakh",
        hovermode="x unified"
    )

    st.plotly_chart(
        trend_fig,
        use_container_width=True
    )

    # Profit margin trends
    margin_fig = px.line(
        financial_df,
        x="Year",
        y=["GrossMargin", "EBITMargin", "NetMargin"],
        markers=True,
        title="Profit Margin Trends"
    )

    margin_fig.update_layout(
        yaxis_title="Margin (%)",
        xaxis_title="Financial Year"
    )

    st.plotly_chart(
        margin_fig,
        use_container_width=True
    )

    # Leverage and liquidity trends
    leverage_fig = go.Figure()

    leverage_fig.add_trace(
        go.Scatter(
            x=financial_df["Year"],
            y=financial_df["DebtEquity"],
            mode="lines+markers",
            name="Debt-to-Equity"
        )
    )

    leverage_fig.add_trace(
        go.Scatter(
            x=financial_df["Year"],
            y=financial_df["CurrentRatio"],
            mode="lines+markers",
            name="Current Ratio"
        )
    )

    leverage_fig.update_layout(
        title="Leverage and Liquidity Trends",
        xaxis_title="Financial Year",
        yaxis_title="Ratio",
        hovermode="x unified"
    )

    st.plotly_chart(
        leverage_fig,
        use_container_width=True
    )

    # Financial data table
    st.subheader("Financial Performance Table")

    display_cols = [
        "Year",
        "Revenue",
        "GrossProfit",
        "EBIT",
        "NetIncome",
        "CurrentRatio",
        "DebtEquity",
        "OperatingCashFlow"
    ]

    st.dataframe(
        financial_df[display_cols].round(2),
        use_container_width=True
    )

# ============================================================
# TAB 2: PROFITABILITY ANALYSIS
# ============================================================

with tab2:

    st.subheader("Profitability Analysis")

    p1, p2, p3, p4 = st.columns(4)

    p1.metric(
        "Gross Margin",
        f"{latest['GrossMargin']:.2f}%"
    )

    p2.metric(
        "EBIT Margin",
        f"{latest['EBITMargin']:.2f}%"
    )

    p3.metric(
        "Net Profit Margin",
        f"{latest['NetMargin']:.2f}%"
    )

    p4.metric(
        "ROA",
        f"{latest['ROA']:.2f}%"
    )

    # Gross profit and operating profit
    profit_fig = px.bar(
        financial_df,
        x="Year",
        y=["GrossProfit", "EBIT", "NetIncome"],
        barmode="group",
        title="Profit Components Across Years"
    )

    profit_fig.update_layout(
        yaxis_title="₹ lakh"
    )

    st.plotly_chart(
        profit_fig,
        use_container_width=True
    )

    # Margin comparison
    margin_bar = px.bar(
        financial_df,
        x="Year",
        y=["GrossMargin", "EBITMargin", "NetMargin"],
        barmode="group",
        title="Margin Comparison"
    )

    margin_bar.update_layout(
        yaxis_title="Percentage (%)"
    )

    st.plotly_chart(
        margin_bar,
        use_container_width=True
    )

    # Return ratios
    return_fig = px.line(
        financial_df,
        x="Year",
        y=["ROA", "ROE"],
        markers=True,
        title="Return on Assets and Equity"
    )

    return_fig.update_layout(
        yaxis_title="Percentage (%)"
    )

    st.plotly_chart(
        return_fig,
        use_container_width=True
    )

    # Profitability observations
    st.subheader("Profitability Observations")

    if latest["GrossMargin"] < previous["GrossMargin"]:

        st.warning(
            "Gross margin has declined compared with the previous year. "
            "This may indicate higher input costs or weaker pricing power."
        )

    if latest["NetMargin"] < previous["NetMargin"]:

        st.warning(
            "Net profit margin has deteriorated. "
            "The company is retaining less profit from each rupee of revenue."
        )

    if latest["NetIncome"] < 0:

        st.error(
            "The company is reporting a net loss in the latest period."
        )

# ============================================================
# TAB 3: LIQUIDITY AND WORKING CAPITAL
# ============================================================

with tab3:

    st.subheader("Liquidity and Working Capital Analysis")

    l1, l2, l3, l4 = st.columns(4)

    l1.metric(
        "Working Capital",
        f"₹{latest['Working Capital']:,.1f} lakh"
    )

    l2.metric(
        "Current Ratio",
        f"{latest['CurrentRatio']:.2f}"
    )

    l3.metric(
        "Quick Ratio",
        f"{latest['QuickRatio']:.2f}"
    )

    l4.metric(
        "Receivable Days",
        f"{latest['ReceivableDays']:.1f} days"
    )

    # Current ratio and quick ratio
    liquidity_fig = px.line(
        financial_df,
        x="Year",
        y=["CurrentRatio", "QuickRatio"],
        markers=True,
        title="Liquidity Ratio Trends"
    )

    liquidity_fig.add_hline(
        y=current_ratio_benchmark,
        line_dash="dash",
        annotation_text="Current Ratio Benchmark"
    )

    liquidity_fig.update_layout(
        yaxis_title="Ratio"
    )

    st.plotly_chart(
        liquidity_fig,
        use_container_width=True
    )

    # Current assets versus liabilities
    ca_fig = go.Figure()

    ca_fig.add_trace(
        go.Bar(
            x=financial_df["Year"],
            y=financial_df["CurrentAssets"],
            name="Current Assets"
        )
    )

    ca_fig.add_trace(
        go.Bar(
            x=financial_df["Year"],
            y=financial_df["CurrentLiabilities"],
            name="Current Liabilities"
        )
    )

    ca_fig.update_layout(
        title="Current Assets vs Current Liabilities",
        barmode="group",
        yaxis_title="₹ lakh"
    )

    st.plotly_chart(
        ca_fig,
        use_container_width=True
    )

    # Working capital trend
    wc_fig = px.bar(
        financial_df,
        x="Year",
        y="Working Capital",
        title="Working Capital Trend"
    )

    wc_fig.update_layout(
        yaxis_title="₹ lakh"
    )

    st.plotly_chart(
        wc_fig,
        use_container_width=True
    )

    # Current assets composition
    asset_fig = px.bar(
        financial_df,
        x="Year",
        y=[
            "Cash",
            "Receivables",
            "Inventory",
            "OtherCurrentAssets"
        ],
        title="Composition of Current Assets",
        barmode="stack"
    )

    asset_fig.update_layout(
        yaxis_title="₹ lakh"
    )

    st.plotly_chart(
        asset_fig,
        use_container_width=True
    )

    # Working capital efficiency
    efficiency_fig = px.line(
        financial_df,
        x="Year",
        y=[
            "ReceivableDays",
            "InventoryDays",
            "PayableDays"
        ],
        markers=True,
        title="Working Capital Efficiency Indicators"
    )

    efficiency_fig.update_layout(
        yaxis_title="Days"
    )

    st.plotly_chart(
        efficiency_fig,
        use_container_width=True
    )

    # Cash conversion cycle
    ccc_fig = px.bar(
        financial_df,
        x="Year",
        y="CashConversionCycle",
        title="Cash Conversion Cycle"
    )

    ccc_fig.update_layout(
        yaxis_title="Days"
    )

    st.plotly_chart(
        ccc_fig,
        use_container_width=True
    )

    # Liquidity warning
    if latest["CurrentRatio"] < current_ratio_benchmark:

        st.warning(
            f"Current ratio is below the selected benchmark of "
            f"{current_ratio_benchmark:.2f}."
        )

    if latest["Working Capital"] < 0:

        st.error(
            "Negative working capital indicates that current liabilities "
            "exceed current assets."
        )

# ============================================================
# TAB 4: LEVERAGE AND CASH FLOW
# ============================================================

with tab4:

    st.subheader("Leverage and Cash Flow Analysis")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Debt-to-Equity",
        f"{latest['DebtEquity']:.2f}"
    )

    c2.metric(
        "Debt-to-Assets",
        f"{latest['DebtAssets']:.1f}%"
    )

    c3.metric(
        "Interest Coverage",
        f"{latest['InterestCoverage']:.2f}x"
        if pd.notna(latest["InterestCoverage"])
        else "N/A"
    )

    c4.metric(
        "Operating Cash Flow",
        f"₹{latest['OperatingCashFlow']:,.1f} lakh"
    )

    # Debt and equity
    debt_fig = px.bar(
        financial_df,
        x="Year",
        y=["TotalDebt", "Equity"],
        barmode="group",
        title="Debt and Equity Trend"
    )

    debt_fig.update_layout(
        yaxis_title="₹ lakh"
    )

    st.plotly_chart(
        debt_fig,
        use_container_width=True
    )

    # Debt-equity trend
    de_fig = px.line(
        financial_df,
        x="Year",
        y="DebtEquity",
        markers=True,
        title="Debt-to-Equity Trend"
    )

    de_fig.add_hline(
        y=debt_equity_benchmark,
        line_dash="dash",
        annotation_text="Benchmark"
    )

    st.plotly_chart(
        de_fig,
        use_container_width=True
    )

    # OCF and net profit
    cash_profit_fig = px.bar(
        financial_df,
        x="Year",
        y=["OperatingCashFlow", "NetIncome"],
        barmode="group",
        title="Operating Cash Flow vs Net Profit"
    )

    cash_profit_fig.update_layout(
        yaxis_title="₹ lakh"
    )

    st.plotly_chart(
        cash_profit_fig,
        use_container_width=True
    )

    # Cash flow components
    cash_fig = px.bar(
        financial_df,
        x="Year",
        y=[
            "OperatingCashFlow",
            "Capex",
            "PrincipalRepayment",
            "InterestExpense"
        ],
        barmode="group",
        title="Cash Flow and Debt Obligations"
    )

    cash_fig.update_layout(
        yaxis_title="₹ lakh"
    )

    st.plotly_chart(
        cash_fig,
        use_container_width=True
    )

    # Free cash flow
    fcf_fig = px.line(
        financial_df,
        x="Year",
        y="FreeCashFlow",
        markers=True,
        title="Free Cash Flow Trend"
    )

    fcf_fig.update_layout(
        yaxis_title="₹ lakh"
    )

    st.plotly_chart(
        fcf_fig,
        use_container_width=True
    )

    # Cash after debt service
    debt_service_fig = px.bar(
        financial_df,
        x="Year",
        y="CashAfterDebtService",
        title="Cash Remaining After Capex and Debt Service"
    )

    debt_service_fig.update_layout(
        yaxis_title="₹ lakh"
    )

    st.plotly_chart(
        debt_service_fig,
        use_container_width=True
    )

    # DSCR
    dscr_fig = px.line(
        financial_df,
        x="Year",
        y="DSCR",
        markers=True,
        title="Simplified Debt Service Coverage Ratio"
    )

    dscr_fig.add_hline(
        y=1,
        line_dash="dash",
        annotation_text="1.0x reference"
    )

    st.plotly_chart(
        dscr_fig,
        use_container_width=True
    )

    # Cash flow warnings
    if latest["OperatingCashFlow"] < 0:

        st.error(
            "Negative operating cash flow is a significant credit concern."
        )

    if latest["InterestCoverage"] < 1:

        st.error(
            "EBIT is insufficient to cover interest expense."
        )

    if latest["DebtEquity"] > debt_equity_benchmark:

        st.warning(
            "Debt-to-equity exceeds the selected benchmark."
        )

# ============================================================
# TAB 5: STRESS TESTING
# ============================================================

with tab5:

    st.subheader("⚠️ Credit Stress Testing")

    st.write(
        "Evaluate how the borrower's financial position may change "
        "under adverse operating and financial scenarios."
    )

    base = latest

    # --------------------------------------------------------
    # Scenario 1: Revenue Decline
    # --------------------------------------------------------

    st.markdown("### Scenario 1: Revenue Decline")

    revenue_shock = st.slider(
        "Revenue decline (%)",
        min_value=0,
        max_value=50,
        value=10,
        step=5,
        key="revenue_shock"
    )

    rev_stress = run_stress_test(
        base,
        revenue_decline_pct=revenue_shock,
        proposed_loan=proposed_loan,
        loan_interest_rate=loan_interest_rate,
        proposed_loan_tenure=loan_tenure,
        proposed_principal=proposed_principal
    )

    rev_stress_df = pd.DataFrame({
        "Metric": [
            "Revenue",
            "EBIT",
            "Net Income",
            "Operating Cash Flow",
            "Current Ratio",
            "Interest Coverage"
        ],
        "Base Case": [
            base["Revenue"],
            base["EBIT"],
            base["NetIncome"],
            base["OperatingCashFlow"],
            base["CurrentRatio"],
            base["InterestCoverage"]
        ],
        "Stressed Case": [
            rev_stress["Stressed Revenue"],
            rev_stress["Stressed EBIT"],
            rev_stress["Stressed Net Income"],
            rev_stress["Stressed OCF"],
            rev_stress["Stressed Current Ratio"],
            rev_stress["Stressed Interest Coverage"]
        ]
    })

    st.dataframe(
        rev_stress_df.round(2),
        use_container_width=True
    )

    # --------------------------------------------------------
    # Scenario 2: Raw Material Cost Increase
    # --------------------------------------------------------

    st.markdown("### Scenario 2: Raw Material Cost Increase")

    cost_shock = st.slider(
        "Increase in COGS (%)",
        min_value=0,
        max_value=50,
        value=15,
        step=5,
        key="cost_shock"
    )

    cost_stress = run_stress_test(
        base,
        cogs_increase_pct=cost_shock,
        proposed_loan=proposed_loan,
        loan_interest_rate=loan_interest_rate,
        proposed_loan_tenure=loan_tenure,
        proposed_principal=proposed_principal
    )

    cost_stress_df = pd.DataFrame({
        "Metric": [
            "Revenue",
            "COGS",
            "Gross Profit",
            "EBIT",
            "Net Income",
            "Operating Cash Flow"
        ],
        "Base Case": [
            base["Revenue"],
            base["COGS"],
            base["GrossProfit"],
            base["EBIT"],
            base["NetIncome"],
            base["OperatingCashFlow"]
        ],
        "Stressed Case": [
            cost_stress["Stressed Revenue"],
            cost_stress["Stressed COGS"],
            cost_stress["Stressed Gross Profit"],
            cost_stress["Stressed EBIT"],
            cost_stress["Stressed Net Income"],
            cost_stress["Stressed OCF"]
        ]
    })

    st.dataframe(
        cost_stress_df.round(2),
        use_container_width=True
    )

    # --------------------------------------------------------
    # Scenario 3: Interest Rate Shock
    # --------------------------------------------------------

    st.markdown("### Scenario 3: Interest Rate Shock")

    interest_shock = st.slider(
        "Interest rate increase (percentage points)",
        min_value=0.0,
        max_value=5.0,
        value=2.0,
        step=0.5,
        key="interest_shock"
    )

    interest_stress = run_stress_test(
        base,
        interest_rate_increase_pct=interest_shock,
        proposed_loan=proposed_loan,
        loan_interest_rate=loan_interest_rate,
        proposed_loan_tenure=loan_tenure,
        proposed_principal=proposed_principal
    )

    interest_stress_df = pd.DataFrame({
        "Metric": [
            "Existing Interest",
            "Stressed Interest",
            "EBIT",
            "Net Income",
            "Interest Coverage",
            "Operating Cash Flow"
        ],
        "Base Case": [
            base["InterestExpense"],
            base["InterestExpense"],
            base["EBIT"],
            base["NetIncome"],
            base["InterestCoverage"],
            base["OperatingCashFlow"]
        ],
        "Stressed Case": [
            base["InterestExpense"],
            interest_stress["Stressed Interest"],
            base["EBIT"],
            interest_stress["Stressed Net Income"],
            interest_stress["Stressed Interest Coverage"],
            interest_stress["Stressed OCF"]
        ]
    })

    st.dataframe(
        interest_stress_df.round(2),
        use_container_width=True
    )

    # --------------------------------------------------------
    # Scenario 4: Receivables Delay
    # --------------------------------------------------------

    st.markdown("### Scenario 4: Receivables Delay")

    delay_shock = st.slider(
        "Additional receivables delay (days)",
        min_value=0,
        max_value=90,
        value=30,
        step=15,
        key="delay_shock"
    )

    delay_stress = run_stress_test(
        base,
        receivable_delay_days=delay_shock,
        proposed_loan=proposed_loan,
        loan_interest_rate=loan_interest_rate,
        proposed_loan_tenure=loan_tenure,
        proposed_principal=proposed_principal
    )

    delay_stress_df = pd.DataFrame({
        "Metric": [
            "Working Capital",
            "Additional Receivables Funding",
            "Stressed Working Capital",
            "Current Ratio",
            "Stressed Current Ratio",
            "Operating Cash Flow",
            "Stressed OCF"
        ],
        "Base Case": [
            base["Working Capital"],
            0,
            base["Working Capital"],
            base["CurrentRatio"],
            base["CurrentRatio"],
            base["OperatingCashFlow"],
            base["OperatingCashFlow"]
        ],
        "Stressed Case": [
            base["Working Capital"],
            delay_stress["Additional Receivables Funding"],
            delay_stress["Stressed Working Capital"],
            base["CurrentRatio"],
            delay_stress["Stressed Current Ratio"],
            base["OperatingCashFlow"],
            delay_stress["Stressed OCF"]
        ]
    })

    st.dataframe(
        delay_stress_df.round(2),
        use_container_width=True
    )

    # --------------------------------------------------------
    # Combined Stress Scenario
    # --------------------------------------------------------

    st.markdown("### Scenario 5: Combined Stress Scenario")

    st.info(
        "Apply all four shocks simultaneously to assess the "
        "combined effect of operating and financial pressures."
    )

    combined_stress = run_stress_test(
        base,
        revenue_decline_pct=revenue_shock,
        cogs_increase_pct=cost_shock,
        interest_rate_increase_pct=interest_shock,
        receivable_delay_days=delay_shock,
        proposed_loan=proposed_loan,
        loan_interest_rate=loan_interest_rate,
        proposed_loan_tenure=loan_tenure,
        proposed_principal=proposed_principal
    )

    combined_df = pd.DataFrame({
        "Metric": [
            "Revenue",
            "COGS",
            "Gross Profit",
            "EBIT",
            "Net Income",
            "Net Margin (%)",
            "Interest Coverage",
            "Operating Cash Flow",
            "Working Capital",
            "Current Ratio",
            "DSCR"
        ],
        "Base Case": [
            base["Revenue"],
            base["COGS"],
            base["GrossProfit"],
            base["EBIT"],
            base["NetIncome"],
            base["NetMargin"],
            base["InterestCoverage"],
            base["OperatingCashFlow"],
            base["Working Capital"],
            base["CurrentRatio"],
            base["DSCR"]
        ],
        "Combined Stress": [
            combined_stress["Stressed Revenue"],
            combined_stress["Stressed COGS"],
            combined_stress["Stressed Gross Profit"],
            combined_stress["Stressed EBIT"],
            combined_stress["Stressed Net Income"],
            combined_stress["Stressed Net Margin (%)"],
            combined_stress["Stressed Interest Coverage"],
            combined_stress["Stressed OCF"],
            combined_stress["Stressed Working Capital"],
            combined_stress["Stressed Current Ratio"],
            combined_stress["Stressed DSCR"]
        ]
    })

    st.dataframe(
        combined_df.round(2),
        use_container_width=True
    )

    # Combined scenario chart
    chart_metrics = [
        "Stressed Revenue",
        "Stressed EBIT",
        "Stressed Net Income",
        "Stressed OCF"
    ]

    chart_values = [
        combined_stress[m] for m in chart_metrics
    ]

    combined_chart = go.Figure()

    combined_chart.add_trace(
        go.Bar(
            x=["Revenue", "EBIT", "Net Income", "OCF"],
            y=[
                base["Revenue"],
                base["EBIT"],
                base["NetIncome"],
                base["OperatingCashFlow"]
            ],
            name="Base Case"
        )
    )

    combined_chart.add_trace(
        go.Bar(
            x=["Revenue", "EBIT", "Net Income", "OCF"],
            y=chart_values,
            name="Combined Stress"
        )
    )

    combined_chart.update_layout(
        title="Base Case vs Combined Stress",
        barmode="group",
        yaxis_title="₹ lakh"
    )

    st.plotly_chart(
        combined_chart,
        use_container_width=True
    )

# ============================================================
# CREDIT DECISION SUPPORT
# ============================================================

st.header("🏦 Credit Decision Support")

# Decision logic
if risk_score >= 70:

    decision = "Reject / Defer"

    recommendation = (
        "The borrower currently presents substantial credit risk. "
        "The bank should consider deferring the decision or declining "
        "the proposal unless the borrower demonstrates a material "
        "improvement in financial position."
    )

elif risk_score >= 50:

    decision = "Conditional / High Risk"

    recommendation = (
        "The proposal should only be considered with stringent "
        "risk-mitigation measures, enhanced monitoring, collateral, "
        "and demonstrated cash-flow improvement."
    )

elif risk_score >= 30:

    decision = "Conditional Approval"

    recommendation = (
        "The proposal may be considered subject to financial "
        "covenants, monitoring, and appropriate security."
    )

else:

    decision = "Potential Approval"

    recommendation = (
        "The borrower appears relatively stronger under the "
        "educational risk score. Approval should still be subject "
        "to complete due diligence and bank policy."
    )

st.subheader(f"Preliminary Recommendation: {decision}")

st.write(recommendation)

# Suggested loan conditions
st.subheader("Suggested Credit Conditions")

conditions = []

if latest["CurrentRatio"] < current_ratio_benchmark:

    conditions.append(
        "Maintain a minimum current ratio of "
        f"{current_ratio_benchmark:.2f}."
    )

if latest["DebtEquity"] > debt_equity_benchmark:

    conditions.append(
        "Restrict additional borrowing until leverage improves."
    )

if latest["OperatingCashFlow"] < 0:

    conditions.append(
        "Require evidence of positive operating cash flow "
        "or a credible cash flow turnaround plan."
    )

if latest["InterestCoverage"] < 1.5:

    conditions.append(
        "Require improvement in interest coverage and "
        "periodic monitoring of debt servicing capacity."
    )

conditions.extend([
    "Obtain updated financial statements periodically.",
    "Monitor receivables ageing and inventory levels.",
    "Monitor utilisation of working capital facilities.",
    "Review major customer and supplier concentration.",
    "Require timely disclosure of material adverse developments."
])

for i, condition in enumerate(conditions, start=1):

    st.write(f"{i}. {condition}")

# ============================================================
# CREDIT RISK FLAGS
# ============================================================

st.subheader("⚠️ Identified Risk Flags")

if risk_flags:

    for flag in risk_flags:

        st.warning(flag)

else:

    st.success(
        "No major risk flags identified by the simplified "
        "educational scoring system."
    )

# ============================================================
# AI-ASSISTED CREDIT REPORT
# ============================================================

with tab6:

    st.subheader("🤖 AI-Assisted Credit Assessment Report")

    st.write(
        "AI is used to interpret the calculated financial metrics "
        "and produce a managerial report. Financial calculations "
        "are performed by Python and are not delegated to AI."
    )

    st.markdown(
        """
        **AI report sections:**
        - Executive summary
        - Liquidity assessment
        - Profitability assessment
        - Leverage and financial risk
        - Cash flow and debt servicing
        - Stress test interpretation
        - Major credit concerns
        - Suggested loan conditions
        - Preliminary recommendation
        """
    )

    api_key = st.text_input(
        "OpenAI API Key (optional)",
        type="password",
        help="Required only if you want to generate the AI report."
    )

    model_name = st.text_input(
        "AI Model",
        value="gpt-4.1-mini"
    )

    generate_report = st.button(
        "Generate AI Credit Report",
        type="primary"
    )

    if generate_report:

        if not api_key:

            st.error(
                "Please enter your OpenAI API key to generate the report."
            )

        else:

            try:

                from openai import OpenAI

                client = OpenAI(
                    api_key=api_key
                )

                # Create structured financial context
                financial_summary = {
                    "Latest Financial Year": str(latest["Year"]),
                    "Revenue": round(float(latest["Revenue"]), 2),
                    "COGS": round(float(latest["COGS"]), 2),
                    "Gross Profit": round(float(latest["GrossProfit"]), 2),
                    "Gross Margin (%)": round(float(latest["GrossMargin"]), 2),
                    "EBIT": round(float(latest["EBIT"]), 2),
                    "EBIT Margin (%)": round(float(latest["EBITMargin"]), 2),
                    "Net Income": round(float(latest["NetIncome"]), 2),
                    "Net Margin (%)": round(float(latest["NetMargin"]), 2),
                    "Current Assets": round(float(latest["CurrentAssets"]), 2),
                    "Current Liabilities": round(float(latest["CurrentLiabilities"]), 2),
                    "Working Capital": round(float(latest["Working Capital"]), 2),
                    "Current Ratio": round(float(latest["CurrentRatio"]), 2),
                    "Quick Ratio": round(float(latest["QuickRatio"]), 2),
                    "Debt": round(float(latest["TotalDebt"]), 2),
                    "Equity": round(float(latest["Equity"]), 2),
                    "Debt-to-Equity": round(float(latest["DebtEquity"]), 2),
                    "ROA (%)": round(float(latest["ROA"]), 2),
                    "ROE (%)": round(float(latest["ROE"]), 2),
                    "Interest Expense": round(float(latest["InterestExpense"]), 2),
                    "Interest Coverage": (
                        round(float(latest["InterestCoverage"]), 2)
                        if pd.notna(latest["InterestCoverage"])
                        else None
                    ),
                    "Operating Cash Flow": round(float(latest["OperatingCashFlow"]), 2),
                    "Free Cash Flow": round(float(latest["FreeCashFlow"]), 2),
                    "Receivable Days": round(float(latest["ReceivableDays"]), 2),
                    "Inventory Days": round(float(latest["InventoryDays"]), 2),
                    "Payable Days": round(float(latest["PayableDays"]), 2),
                    "Cash Conversion Cycle": round(float(latest["CashConversionCycle"]), 2),
                    "DSCR": (
                        round(float(latest["DSCR"]), 2)
                        if pd.notna(latest["DSCR"])
                        else None
                    ),
                    "Risk Score": risk_score,
                    "Risk Category": risk_category,
                    "Risk Flags": risk_flags,
                    "Proposed Loan": proposed_loan,
                    "Proposed Loan Interest Rate": loan_interest_rate,
                    "Loan Tenure": loan_tenure,
                    "Proposed Principal Repayment": proposed_principal,
                    "Preliminary Recommendation": decision,
                    "Suggested Loan Conditions": conditions,
                    "Combined Stress Scenario": {
                        k: round(float(v), 2)
                        if isinstance(v, (float, int, np.number))
                        and pd.notna(v)
                        else None
                        for k, v in combined_stress.items()
                    }
                }

                prompt = f"""
You are an experienced commercial banking credit analyst.

Prepare a comprehensive credit assessment report for a manufacturing
company seeking a working capital loan.

Use ONLY the financial figures and calculated metrics provided below.
Do not invent missing financial information.
Do not change the calculated ratios or risk score.
Do not claim that the loan must be approved or rejected as a definitive
banking decision.

Financial data and calculated metrics:

{financial_summary}

Write the report in clear professional language with these sections:

1. Executive Summary
2. Financial Performance and Revenue Trends
3. Profitability Analysis
4. Liquidity and Working Capital Analysis
5. Leverage and Financial Risk
6. Cash Flow and Debt Servicing Capacity
7. Stress Testing Analysis
8. Key Credit Risks
9. Recommended Credit Conditions
10. Preliminary Credit Recommendation

Discuss the contradiction between revenue growth and financial
deterioration if it is visible in the supplied figures.

Distinguish clearly between calculated facts and your interpretation.

Identify weaknesses in the data or simplified metrics.

Conclude with a cautious preliminary recommendation.
"""

                with st.spinner(
                    "Generating AI credit report..."
                ):

                    response = client.chat.completions.create(
                        model=model_name,
                        messages=[
                            {
                                "role": "system",
                                "content": (
                                    "You are a professional banking credit analyst. "
                                    "Provide careful, evidence-based analysis. "
                                    "Never fabricate financial data."
                                )
                            },
                            {
                                "role": "user",
                                "content": prompt
                            }
                        ],
                        temperature=0.2
                    )

                report = response.choices[0].message.content

                st.markdown(report)

                st.download_button(
                    label="Download AI Credit Report",
                    data=report,
                    file_name="manufacturing_credit_report.txt",
                    mime="text/plain"
                )

            except Exception as e:

                st.error(
                    f"AI report generation failed: {e}"
                )

# ============================================================
# DOWNLOAD ANALYSIS
# ============================================================

st.header("📥 Download Financial Analysis")

csv_data = financial_df.to_csv(
    index=False
).encode("utf-8")

st.download_button(
    label="Download Financial Analysis CSV",
    data=csv_data,
    file_name="manufacturing_credit_analysis.csv",
    mime="text/csv"
)

# ============================================================
# CREDIT CASE FOR CLASSROOM DISCUSSION
# ============================================================

st.header("🎓 Classroom Discussion")

st.markdown(
    """
### Case Question

A manufacturing company is seeking a **₹50 lakh working capital loan**.

The company's revenue has increased over the last three years, but
its profitability, liquidity and operating cash flow have deteriorated.

Students must decide:

1. Should the bank approve the proposed loan?
2. Is revenue growth sufficient to justify lending?
3. What do the current ratio and quick ratio reveal?
4. Is the company generating sufficient operating cash flow?
5. How concerning is the increase in debt?
6. What happens under a 10% revenue decline?
7. What happens if raw material costs increase by 15%?
8. What happens if interest rates increase by 2 percentage points?
9. What happens if receivables are delayed by 30 days?
10. What loan conditions should the bank impose?

### Group Activity

| Group | Assigned Perspective |
|---|---|
| Group 1 | Profitability and business performance |
| Group 2 | Liquidity and working capital |
| Group 3 | Leverage, cash flow and debt servicing |
| Group 4 | Stress testing and credit decision |

Each group should provide a short recommendation to the bank's
credit committee.

### Important Learning Point

**Increasing revenue does not automatically imply improving creditworthiness.**

A company may experience revenue growth while simultaneously
suffering from margin erosion, rising debt, delayed receivables,
weak liquidity and deteriorating operating cash flow.
"""
)

# ============================================================
# DISCLAIMER
# ============================================================

st.divider()

st.caption(
    "Educational application for MBA classroom use. "
    "The credit risk score, stress test assumptions, DSCR and "
    "cash flow projections are simplified analytical models. "
    "They are not a substitute for professional credit underwriting, "
    "bank-specific policies, audited financial statements, "
    "credit bureau information, collateral valuation or due diligence."
)