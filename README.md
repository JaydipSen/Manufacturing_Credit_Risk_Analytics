
# Manufacturing Credit Risk & Loan Assessment Lab

## Overview

A Streamlit-based financial analytics application designed for
MBA students studying Financial Management, Banking, Corporate
Finance, Credit Risk and Generative AI for Managers.

### Case

A bank is considering a ₹50 lakh working capital loan to a
medium-sized manufacturing company.

The company has:

- Growing revenue
- Declining profitability
- Deteriorating liquidity
- Increasing debt
- Weakening operating cash flow

The credit manager must decide whether the loan should be:

- Approved
- Approved with conditions
- Deferred
- Rejected

---

## Features

### 1. Financial statement upload

Upload historical financial data in CSV or Excel format.

The application also provides editable sample financial data
for classroom demonstrations.

### 2. Financial ratio analysis

The application calculates:

- Current ratio
- Quick ratio
- Debt-equity ratio
- Return on Assets (ROA)
- Return on Equity (ROE)
- Gross profit margin
- EBIT margin
- Net profit margin
- Interest coverage ratio

### 3. Profitability analysis

Visualizations include:

- Revenue trend
- Gross profit trend
- EBIT trend
- Net income trend
- Gross margin trend
- EBIT margin trend
- Net profit margin trend

### 4. Liquidity analysis

Visualizations include:

- Current ratio
- Quick ratio
- Current assets versus current liabilities
- Net working capital trend
- Working capital composition

### 5. Working capital analysis

The application calculates:

- Receivable days
- Inventory days
- Payable days (proxied using current liabilities)
- Cash conversion cycle
- Working capital funding gap

### 6. Cash flow analysis

Visualizations include:

- Operating cash flow
- Net income versus operating cash flow
- Cash flow after capital expenditure
- Operating cash flow trend

### 7. Debt servicing analysis

The application estimates:

- Existing interest expense
- Interest on the proposed loan
- Annual debt service
- Indicative debt service coverage ratio (DSCR)

### 8. Credit risk scorecard

The application uses transparent illustrative rules to
highlight potential financial weaknesses.

The risk indicators consider:

- Current ratio
- Negative working capital
- Operating cash flow
- Profitability
- Debt-equity ratio
- Interest coverage

This is an educational scorecard and is not a validated
credit rating or probability of default model.

### 9. Stress testing

Students can explore:

- Revenue decline
- Raw material cost increase
- Interest rate increase
- Delayed receivable collection
- Combined stress scenarios

### 10. AI-assisted credit report

When an OpenAI API key is configured, the application can
generate a structured credit assessment containing:

1. Business and financial overview
2. Liquidity assessment
3. Profitability assessment
4. Leverage and debt servicing capacity
5. Working capital analysis
6. Cash flow analysis
7. Key financial risks
8. Stress-test interpretation
9. Recommended credit conditions
10. Final credit recommendation
11. Additional information required

AI interprets the calculated financial information.
It does not independently calculate ratios or determine
creditworthiness.

### 11. Downloadable outputs

The application supports downloading:

- Financial analysis data
- Stress-test results
- AI credit report

---

## Installation

### Step 1: Install Python

Install Python 3.10 or later.

### Step 2: Create a project folder

Create a folder named:

manufacturing_credit_risk

Place these files inside:

- app.py
- requirements.txt
- README.md

### Step 3: Install dependencies

Open a terminal in the project folder.

Run:

pip install -r requirements.txt

### Step 4: Launch Streamlit

Run:

streamlit run app.py

The application should open in your browser.

If it does not open automatically, navigate to:

http://localhost:8501

---

## Optional: Enable AI Credit Report Generation

### Linux / macOS

Set the environment variable:

export OPENAI_API_KEY="your_api_key"

Then run:

streamlit run app.py

### Windows PowerShell

Set the environment variable:

$env:OPENAI_API_KEY="your_api_key"

Then run:

streamlit run app.py

The application uses the model specified by the OPENAI_MODEL
environment variable.

By default, the code uses:

gpt-4.1-mini

If required, change the model name in your environment
configuration to a model available to your API account.

Do not hard-code API keys in app.py.

---

## Financial Data Upload Format

The application expects a table containing one row per
financial year.

Amounts are assumed to be in ₹ lakh.

Required columns:

| Column | Description |
|---|---|
| Year | Financial year |
| Revenue | Annual revenue |
| COGS | Cost of goods sold |
| OperatingExpenses | Operating expenses |
| EBIT | Earnings before interest and tax |
| InterestExpense | Interest expense |
| Tax | Tax expense |
| NetIncome | Net profit after tax |
| Cash | Cash and cash equivalents |
| Receivables | Trade receivables |
| Inventory | Inventory |
| OtherCurrentAssets | Other current assets |
| CurrentAssets | Total current assets |
| CurrentLiabilities | Total current liabilities |
| TotalAssets | Total assets |
| TotalDebt | Total interest-bearing debt |
| Equity | Shareholders' equity |
| OperatingCashFlow | Cash flow from operations |
| Capex | Capital expenditure |
| PrincipalRepayment | Annual principal repayment |

Example:

| Year | Revenue | COGS | EBIT | NetIncome |
|---|---:|---:|---:|---:|
| FY2024 | 400 | 280 | 55 | 33 |
| FY2025 | 460 | 340 | 45 | 21 |
| FY2026 | 520 | 405 | 30 | 5 |

Ensure all required financial columns are present when
uploading data.

---

## Sample Financial Case

### Loan Application

Proposed working capital loan: ₹50 lakh

### Financial Trend

| Financial Indicator | FY2024 | FY2025 | FY2026 |
|---|---:|---:|---:|
| Revenue | 400 | 460 | 520 |
| COGS | 280 | 340 | 405 |
| EBIT | 55 | 45 | 30 |
| Interest Expense | 12 | 17 | 23 |
| Net Income | 33 | 21 | 5 |
| Current Assets | 175 | 222 | 288 |
| Current Liabilities | 120 | 170 | 240 |
| Total Debt | 90 | 130 | 180 |
| Equity | 120 | 125 | 130 |
| Operating Cash Flow | 35 | 15 | -10 |

All financial figures are in ₹ lakh.

---

## MBA Classroom Exercise

Divide students into four groups.

### Group 1: Revenue Shock

Assume revenue declines by 10%.

Evaluate:

- Profitability
- Cash flow
- Liquidity
- Loan repayment capacity

### Group 2: Raw Material Cost Shock

Assume raw material costs increase by 15%.

Evaluate:

- Gross profit
- EBIT
- Net margin
- Interest coverage

### Group 3: Interest Rate Shock

Assume interest rates increase by 2 percentage points.

Evaluate:

- Interest burden
- Interest coverage
- Debt servicing
- Financial sustainability

### Group 4: Receivable Delay

Assume customers delay payments by 30 days.

Evaluate:

- Additional receivables
- Working capital requirement
- Current ratio
- Liquidity risk

---

## Suggested Classroom Questions

1. Should the bank approve the ₹50 lakh loan?
2. Which financial ratio is most concerning?
3. Why is revenue growth insufficient to justify lending?
4. What is the difference between accounting profit and operating cash flow?
5. How does delayed collection affect working capital?
6. Which stress scenario is most damaging?
7. What security or collateral should the bank consider?
8. Should the loan be approved with conditions?
9. What financial covenants should be imposed?
10. What additional information should the bank obtain?

---

## Suggested Credit Conditions

Possible conditions include:

- Monthly cash flow reporting
- Receivables ageing reports
- Inventory reporting
- Minimum liquidity covenant
- Restriction on additional borrowing
- Monitoring of gross profit margins
- Review of overdue receivables
- Collateral and security arrangements
- Promoter guarantee, subject to policy
- Quarterly financial statements
- Use-of-funds monitoring
- Periodic covenant review

---

## Important Limitations

This is an educational decision-support application.

It is not:

- A bank-approved credit scoring model
- A validated probability-of-default model
- A regulatory credit rating system
- A substitute for credit underwriting
- An automated lending decision system

The financial ratios and stress tests are simplified
illustrative calculations.

The application does not fully model:

- Tax changes under stress
- Detailed working capital dynamics
- Monthly cash flows
- Loan amortization schedules
- Collateral valuation
- Customer concentration
- Industry risk
- Management risk
- Credit bureau information
- Default probabilities
- Expected credit loss
- Regulatory capital requirements
- Covenants under actual loan documentation

All lending decisions require appropriate verification,
bank credit policy, human judgment and due diligence.

---

## Learning Outcomes

After using the application, MBA students should be able to:

1. Interpret company financial statements.
2. Calculate and interpret financial ratios.
3. Assess profitability and liquidity.
4. Understand working capital financing.
5. Evaluate cash flow and debt servicing capacity.
6. Identify financial risk indicators.
7. Conduct scenario analysis and stress testing.
8. Formulate conditional lending recommendations.
9. Interpret AI-generated financial reports critically.
10. Understand the role and limitations of Generative AI
    in financial decision-making.
