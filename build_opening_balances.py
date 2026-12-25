"""
Brightfield Community Solar (fictional): chart of accounts and opening balances at
Sept 30, 2026, the starting point for the October 2026 month-end close.

The chart of accounts follows the structure of a small solar operator's accounting system:
numbered ranges by account type, sub-accounts by solar farm where costs are tracked per farm,
and each account's normal balance and financial statement line.
"""
import pandas as pd

CLOSE_START = pd.Timestamp("2026-09-30")

# ==============================================================================
# CHART OF ACCOUNTS: (number, name, type, statement line, description)
# Normal balance follows from the type: assets and expenses are debits; liabilities,
# equity and revenue are credits; contra accounts are the opposite of their group.
# ==============================================================================
CHART_OF_ACCOUNTS = [
    # Current assets
    (1000, "Cash - Operating", "Asset", "Cash and cash equivalents", "Main bank account for receipts and payments"),
    (1005, "Cash - Payroll", "Asset", "Cash and cash equivalents", "Funded each pay period for payroll"),
    (1010, "Cash - Debt Service Reserve", "Asset", "Restricted cash", "Required by the term loan; about six months of payments"),
    (1100, "Accounts Receivable - Subscribers", "Asset", "Accounts receivable, net", "Subscriber bills sent, not yet collected"),
    (1110, "Allowance for Doubtful Accounts", "Contra-asset", "Accounts receivable, net", "Estimated subscriber bills that won't be collected"),
    (1120, "Accounts Receivable - Utility", "Asset", "Accounts receivable, net", "Renewable energy certificate payments due from Front Range Power"),
    (1150, "Unbilled Revenue", "Asset", "Unbilled revenue", "Energy produced but not yet billed to subscribers"),
    (1200, "Prepaid Insurance", "Asset", "Prepaid expenses", "Annual insurance paid in January, expensed monthly"),
    (1210, "Prepaid Software", "Asset", "Prepaid expenses", "Annual billing platform subscription, expensed monthly"),
    (1220, "Prepaid Other", "Asset", "Prepaid expenses", "Other expenses paid in advance"),
    # Property, plant and equipment
    (1500, "Solar Farm - Meadow", "Asset", "Property, plant and equipment, net", "4.0 MW, in service January 2021"),
    (1510, "Solar Farm - Ridge", "Asset", "Property, plant and equipment, net", "4.0 MW, in service January 2023"),
    (1520, "Solar Farm - Prairie", "Asset", "Property, plant and equipment, net", "3.0 MW, in service January 2024"),
    (1530, "Asset Retirement Costs", "Asset", "Property, plant and equipment, net", "Capitalized cost of removing the farms at the end of their lives"),
    (1550, "Accumulated Depreciation - Meadow", "Contra-asset", "Property, plant and equipment, net", "Straight-line over 25 years"),
    (1560, "Accumulated Depreciation - Ridge", "Contra-asset", "Property, plant and equipment, net", "Straight-line over 25 years"),
    (1570, "Accumulated Depreciation - Prairie", "Contra-asset", "Property, plant and equipment, net", "Straight-line over 25 years"),
    (1580, "Accumulated Depreciation - Asset Retirement Costs", "Contra-asset", "Property, plant and equipment, net", "Straight-line over the farms' remaining lives"),
    (1600, "Construction in Progress - Canyon", "Asset", "Construction in progress", "Costs of the 2.0 MW farm under construction; not depreciated until in service"),
    # Other assets
    (1700, "Right-of-Use Assets - Land Leases", "Asset", "Operating lease right-of-use assets", "Land leases under each farm (ASC 842)"),
    (1800, "Security Deposits", "Asset", "Other assets", "Deposits held by landowners and the utility"),
    # Current liabilities
    (2000, "Accounts Payable", "Liability", "Accounts payable", "Vendor bills received, not yet paid"),
    (2100, "Accrued Expenses", "Liability", "Accrued liabilities", "Costs incurred, bills not yet received"),
    (2110, "Accrued Payroll", "Liability", "Accrued liabilities", "Wages earned by employees, not yet paid"),
    (2150, "Accrued Property Taxes", "Liability", "Accrued liabilities", "Built up monthly, paid once a year in April"),
    (2200, "Accrued Interest - Term Loan", "Liability", "Accrued liabilities", "Interest owed, paid on the 1st of the following month"),
    (2210, "Accrued Interest - Construction Loan", "Liability", "Accrued liabilities", "Construction loan interest owed, not yet paid"),
    (2300, "Subscriber Credits and Prepayments", "Liability", "Deferred revenue", "Subscriber payments received before the energy is delivered"),
    (2400, "Operating Lease Liability - Current", "Liability", "Operating lease liabilities, current", "Lease payments due in the next 12 months"),
    (2500, "Term Loan - Current Portion", "Liability", "Current portion of long-term debt", "Principal due in the next 12 months"),
    # Long-term liabilities
    (2600, "Term Loan - Long-Term Portion", "Liability", "Long-term debt, net", "Principal due after 12 months"),
    (2610, "Unamortized Debt Issuance Costs", "Contra-liability", "Long-term debt, net", "Loan fees, amortized to interest expense over the loan's life"),
    (2650, "Construction Loan - Canyon", "Liability", "Construction loan", "Funds Canyon's construction; converts to a term loan when the farm starts operating"),
    (2700, "Operating Lease Liability - Long-Term", "Liability", "Operating lease liabilities, long-term", "Lease payments due after 12 months"),
    (2800, "Asset Retirement Obligation", "Liability", "Asset retirement obligation", "Present value of the cost to remove the farms and restore the land"),
    # Equity
    (3000, "Members' Capital", "Equity", "Members' equity", "Cash contributed by the owners"),
    (3100, "Retained Earnings", "Equity", "Members' equity", "Profits kept in the business"),
    (3200, "Member Distributions", "Contra-equity", "Members' equity", "Cash paid out to the owners this year"),
    # Revenue
    (4000, "Subscriber Revenue", "Revenue", "Revenue", "Energy sold to subscribers"),
    (4100, "Renewable Energy Certificate Revenue", "Revenue", "Revenue", "Certificates sold to Front Range Power"),
    (4200, "Late Fees", "Revenue", "Revenue", "Fees on overdue subscriber bills"),
    # Cost of revenue
    (5000, "Operations and Maintenance", "Expense", "Cost of revenue", "Contractor's fixed monthly fee for maintaining the farms"),
    (5010, "Repairs", "Expense", "Cost of revenue", "Unscheduled repairs, such as inverters and fencing"),
    (5100, "Land Lease Expense", "Expense", "Cost of revenue", "Operating lease cost for the land under each farm"),
    (5200, "Insurance Expense", "Expense", "Cost of revenue", "Property and liability insurance for the farms"),
    (5300, "Property Tax Expense", "Expense", "Cost of revenue", "Property taxes on the farms"),
    (5400, "Utility Interconnection and Metering", "Expense", "Cost of revenue", "Monthly utility charges for connecting to the grid"),
    (5500, "Depreciation Expense", "Expense", "Cost of revenue", "Depreciation of the solar farms"),
    (5510, "Accretion Expense", "Expense", "Cost of revenue", "Monthly increase in the asset retirement obligation"),
    # Operating expenses
    (6000, "Salaries and Wages", "Expense", "General and administrative", "Employee pay"),
    (6010, "Payroll Taxes", "Expense", "General and administrative", "Employer payroll taxes"),
    (6020, "Employee Benefits", "Expense", "General and administrative", "Health insurance and retirement contributions"),
    (6100, "Billing Platform", "Expense", "General and administrative", "Subscriber billing and customer portal software"),
    (6110, "Software and Subscriptions", "Expense", "General and administrative", "Accounting, office and other software"),
    (6120, "Payment Processing Fees", "Expense", "General and administrative", "Card and bank transfer fees on subscriber payments"),
    (6200, "Professional Fees", "Expense", "General and administrative", "Audit, tax and legal fees"),
    (6210, "Outsourced Accounting", "Expense", "General and administrative", "Monthly fee to the outside accounting firm (bookkeeping, close and reporting)"),
    (6300, "Subscriber Acquisition", "Expense", "General and administrative", "Marketing and referral bonuses for new subscribers"),
    (6400, "Office Rent", "Expense", "General and administrative", "Office space"),
    (6410, "Office and Administrative", "Expense", "General and administrative", "Supplies, phones and other office costs"),
    (6420, "Travel", "Expense", "General and administrative", "Site visits and business travel"),
    (6500, "Bad Debt Expense", "Expense", "General and administrative", "Change in the allowance for doubtful accounts"),
    (6600, "Bank Fees", "Expense", "General and administrative", "Account and wire fees"),
    # Other income and expense
    (7000, "Interest Expense - Term Loan", "Expense", "Interest expense", "Interest on the term loan"),
    (7010, "Amortization of Debt Issuance Costs", "Expense", "Interest expense", "Loan fees spread over the loan's life"),
    (7100, "Interest Income", "Revenue", "Other income", "Interest earned on the debt service reserve"),
]

NORMAL_BALANCE = {"Asset": "Debit", "Expense": "Debit", "Contra-liability": "Debit", "Contra-equity": "Debit",
                  "Liability": "Credit", "Equity": "Credit", "Revenue": "Credit", "Contra-asset": "Credit"}

# ==============================================================================
# FIXED ASSETS: solar farms depreciated straight-line over 25 years from their first month
# ==============================================================================
FARMS = {1500: ("Meadow", 6_400_000, "2021-01", 1550),       # 4.0 MW at $1.6M per MW
         1510: ("Ridge", 6_400_000, "2023-01", 1560),        # 4.0 MW
         1520: ("Prairie", 4_800_000, "2024-01", 1570)}      # 3.0 MW
USEFUL_LIFE_MONTHS = 25 * 12
ASSET_RETIREMENT_COST = 210_000             # Capitalized when the obligation was recorded (January 2024)
ARC_REMAINING_LIFE_MONTHS = 276             # Depreciated over the farms' average remaining life


def months_in_service(start):
    return (CLOSE_START.to_period("M") - pd.Period(start, "M")).n + 1


# ==============================================================================
# TERM LOAN: $6.0M at 6.5%, 15 years from January 2024, paid on the 1st for the prior month
# ==============================================================================
LOAN_AMOUNT, LOAN_RATE, LOAN_MONTHS, PAYMENTS_MADE = 6_000_000, 0.065, 180, 32
DEBT_ISSUANCE_COSTS = 70_000                # Lender and legal fees, amortized over 180 months
monthly_rate = LOAN_RATE / 12
payment = LOAN_AMOUNT * monthly_rate / (1 - (1 + monthly_rate) ** -LOAN_MONTHS)


def amortize(balance, payments):
    principal = 0.0
    for _ in range(payments):
        interest = balance * monthly_rate
        principal += payment - interest
        balance -= payment - interest
    return balance, principal


loan_balance, _ = amortize(LOAN_AMOUNT, PAYMENTS_MADE)
_, current_portion = amortize(loan_balance, 12)
months_of_loan = months_in_service("2024-01")

# ==============================================================================
# OPENING BALANCES, Sept 30, 2026 (debits positive, credits negative)
# ==============================================================================
balances = {
    1000: 285_000.00, 1005: 6_000.00, 1010: 315_000.00,       # Reserve: about six months of loan payments
    1100: 28_400.00, 1110: -2_800.00,
    1120: 96_433.38,                                           # Q3 certificates: 6,428,892 kWh x $0.015, paid in October
    1150: 202_900.00,                                          # September energy (estimate), billed Oct 10
    1200: 12_000.00,                                           # $48,000 annual policy, 3 months left
    1210: 7_500.00,                                            # $30,000 annual platform fee, 3 months left
    1220: 4_100.00,                                            # October office rent $1,800 (paid in September) + other $2,300
    1530: float(ASSET_RETIREMENT_COST),
    1580: -round(ASSET_RETIREMENT_COST / ARC_REMAINING_LIFE_MONTHS * months_of_loan, 2),
    1600: 2_350_000.00,
    1700: 1_220_000.00, 1800: 15_000.00,
    2000: -38_500.00,     # Mesa Build $30,000, Clearwater CPA $5,500, Alpine Office $3,000
    2100: -43_000.00,     # Sept O&M $19,000, Sept interconnection $3,845, Ledgerwise $9,500, audit $8,000, Sept repairs $2,655
    2110: -8_612.00,      # Payroll for Sept 16-30, paid Oct 5
    2150: -126_000.00,                                         # $14,000 a month, January-September
    2200: -round(loan_balance * monthly_rate, 2),              # September's interest, paid Oct 1
    2210: -6_500.00,                                           # September construction loan interest ($1.2M x 6.5% / 12)
    2300: -3_200.00,
    2400: -83_000.00, 2700: -1_168_000.00,
    2500: -round(current_portion, 2),
    2600: -round(loan_balance - current_portion, 2),
    2610: round(DEBT_ISSUANCE_COSTS - DEBT_ISSUANCE_COSTS / LOAN_MONTHS * months_of_loan, 2),
    2650: -1_200_000.00,
    2800: -242_800.00,
    3000: -9_500_000.00,                                       # The owners funded most of the farms' cost
    3200: 300_000.00,                                          # Distributions paid this year
}
for account, (_, cost, start, accumulated) in FARMS.items():
    balances[account] = float(cost)
    balances[accumulated] = -round(cost / USEFUL_LIFE_MONTHS * months_in_service(start), 2)
balances[3100] = -round(sum(balances.values()), 2)              # Retained earnings balance the books

coa = pd.DataFrame(CHART_OF_ACCOUNTS, columns=["Account", "Account_Name", "Type", "Statement_Line", "Description"])
coa.insert(3, "Normal_Balance", coa["Type"].map(NORMAL_BALANCE))
coa.insert(4, "Statement", coa["Account"].apply(lambda a: "Balance sheet" if a < 4000 else "Income statement"))
coa.to_csv("brightfield_chart_of_accounts.csv", index=False)

opening = coa[coa["Statement"] == "Balance sheet"][["Account", "Account_Name", "Type", "Statement_Line"]].copy()
opening["Balance_2026_09_30"] = opening["Account"].map(balances).fillna(0).round(2)
opening.to_csv("brightfield_opening_balances_2026-09-30.csv", index=False)

assert abs(opening["Balance_2026_09_30"].sum()) < 0.005, "Opening balances don't balance"
assets = opening.loc[opening["Account"] < 2000, "Balance_2026_09_30"].sum()
liabilities = -opening.loc[opening["Account"].between(2000, 2999), "Balance_2026_09_30"].sum()
print(f"{len(coa)} accounts | assets ${assets:,.2f} | liabilities ${liabilities:,.2f} | "
      f"equity ${assets - liabilities:,.2f} | loan payment ${payment:,.2f}")

# ==============================================================================
# SEPTEMBER 2026 INCOME STATEMENT (closed last month; the starting point for October's flux analysis)
# ==============================================================================
september = {
    4000: 202_900.00,     # 1,803,556 kWh estimate x $0.1125
    4100: 27_073.38,      # 1,804,892 kWh x $0.015
    4200: 560.00, 5000: 19_000.00, 5010: 2_655.00, 5100: 8_600.00, 5200: 4_000.00, 5300: 14_000.00,
    5400: 3_845.00, 5500: 59_427.53, 5510: 1_007.47, 6000: 16_000.00, 6010: 1_224.00, 6020: 1_600.00,
    6100: 2_500.00, 6110: 0.00, 6120: 2_436.00, 6200: 888.89, 6210: 9_500.00, 6300: 1_200.00,
    6400: 1_800.00, 6410: 820.00, 6420: 0.00, 6500: 600.00, 6600: 85.00,
    7000: round(-balances[2200], 2), 7010: round(DEBT_ISSUANCE_COSTS / LOAN_MONTHS, 2), 7100: 1_351.85,
}
income = coa[coa["Statement"] == "Income statement"][["Account", "Account_Name"]].copy()
income["September_2026"] = income["Account"].map(september).fillna(0).round(2)
income.to_csv("brightfield_income_statement_2026-09.csv", index=False)
is_revenue = income["Account"].map(coa.set_index("Account")["Type"]).eq("Revenue")
net_income = income.loc[is_revenue, "September_2026"].sum() - income.loc[~is_revenue, "September_2026"].sum()
print(f"September net income ${net_income:,.2f}")
