"""
October 2026 close entries for Brightfield Community Solar (fictional):
- adjusting entries for what happened in October but wasn't recorded yet (Step 3)
- entries from the bank and other reconciliations (Step 4)
"""
import pandas as pd

coa = pd.read_csv("brightfield_chart_of_accounts.csv").set_index("Account")["Account_Name"]
rows = []


def entry(je_id, step, description, basis, lines):
    assert abs(sum(d for _, d, _ in lines) - sum(c for _, _, c in lines)) < 0.005, je_id
    for account, debit, credit in lines:
        rows.append({"JE_ID": je_id, "Date": "2026-10-31", "Step": step, "Description": description,
                     "Account": account, "Account_Name": coa[account], "Debit": debit, "Credit": credit,
                     "Basis": basis})


gl = pd.read_csv("brightfield_gl_2026-10.csv")
opening = pd.read_csv("brightfield_opening_balances_2026-09-30.csv").set_index("Account")["Balance_2026_09_30"]
production = pd.read_csv("brightfield_production_2026-10.csv")
aging = pd.read_csv("brightfield_ar_aging_2026-10-31.csv")
PRICE_PER_KWH, REC_PER_KWH = 0.1125, 0.015
LOAN_RATE, LOAN_PAYMENT = 0.065, 52_266.44
FARMS = {1550: ("Meadow", 6_400_000), 1560: ("Ridge", 6_400_000), 1570: ("Prairie", 4_800_000)}


def gl_balance(account):
    lines = gl[gl["Account"] == account]
    return round(opening.get(account, 0) + lines["Debit"].sum() - lines["Credit"].sum(), 2)


# Step 3: adjusting entries
A = "3 Adjusting"
aj_count = 0


def aj(*args):
    global aj_count
    aj_count += 1
    entry(f"AJ-{aj_count:02d}", A, *args)


kwh = int(production["October_kWh"].sum())
aj("Unbilled revenue: October energy", f"{kwh:,} kWh x ${PRICE_PER_KWH} (production report)",
      [(1150, round(kwh * PRICE_PER_KWH, 2), 0), (4000, 0, round(kwh * PRICE_PER_KWH, 2))])
aj("Renewable energy certificates earned in October (utility pays quarterly)", f"{kwh:,} kWh x ${REC_PER_KWH}",
      [(1120, round(kwh * REC_PER_KWH, 2), 0), (4100, 0, round(kwh * REC_PER_KWH, 2))])
aj("Accrue October O&M (Summit Solar invoice arrives in November)", "Fixed monthly fee per contract",
      [(5000, 19_000.00, 0), (2100, 0, 19_000.00)])
aj("Accrue October interconnection and metering", "Estimate based on September's $3,845 bill",
      [(5400, 3_845.00, 0), (2100, 0, 3_845.00)])
aj("Accrue October outsourced accounting (Ledgerwise bills after month-end)", "Fixed monthly fee per engagement letter",
      [(6210, 9_500.00, 0), (2100, 0, 9_500.00)])
aj("Accrue one month of the year-end audit fee (billed after year-end)", "$10,667 annual estimate / 12",
      [(6200, 888.89, 0), (2100, 0, 888.89)])
aj("Accrue payroll for Oct 16-31 (paid Nov 5)", "Half of monthly salaries ($192,000 a year) plus 7.65% payroll taxes",
      [(6000, 8_000.00, 0), (6010, 612.00, 0), (2110, 0, 8_612.00)])
term_loan = -(gl_balance(2500) + gl_balance(2600))
interest = round(term_loan * LOAN_RATE / 12, 2)
aj("Accrue October term loan interest (paid Nov 1)", f"${term_loan:,.2f} x 6.5% / 12",
      [(7000, interest, 0), (2200, 0, interest)])
draw_interest = round(400_000 * LOAN_RATE * 4 / 365, 2)
construction_interest = round(-opening[2650] * LOAN_RATE / 12 + draw_interest, 2)
aj("Accrue October construction loan interest, capitalized to Canyon",
      f"${-opening[2650]:,.0f} x 6.5% / 12 + $400,000 x 6.5% x 4/365",
      [(1600, construction_interest, 0), (2210, 0, construction_interest)])
depreciation = {account: round(cost / 300, 2) for account, (_, cost) in FARMS.items()}
aj("Depreciation of the solar farms", "Cost / 300 months, straight-line",
      [(5500, round(sum(depreciation.values()), 2), 0)] + [(a, 0, d) for a, d in depreciation.items()])
aj("Depreciation of asset retirement costs", "$210,000 / 276 months",
      [(5500, round(210_000 / 276, 2), 0), (1580, 0, round(210_000 / 276, 2))])
accretion = round(-opening[2800] * 0.05 / 12, 2)
aj("Accretion of the asset retirement obligation", f"${-opening[2800]:,.0f} x 5% / 12",
      [(5510, accretion, 0), (2800, 0, accretion)])
aj("Amortize debt issuance costs", "$70,000 / 180 months",
      [(7010, round(70_000 / 180, 2), 0), (2610, 0, round(70_000 / 180, 2))])
aj("Expense one month of prepaid insurance", "$48,000 / 12",
      [(5200, 4_000.00, 0), (1200, 0, 4_000.00)])
aj("Expense one month of the billing platform subscription", "$30,000 / 12",
      [(6100, 2_500.00, 0), (1210, 0, 2_500.00)])
aj("Expense October office rent, paid in September", "Northgate bills a month ahead; $1,800 a month",
   [(6400, 1_800.00, 0), (1220, 0, 1_800.00)])
aj("Accrue October property taxes", "$168,000 annual estimate / 12",
      [(5300, 14_000.00, 0), (2150, 0, 14_000.00)])
lease_liability = -(opening[2400] + opening[2700])
lease_reduction = round(8_600 - lease_liability * 0.06 / 12, 2)
aj("Land leases: reduce lease liability and right-of-use asset (ASC 842)",
      f"$8,600 paid less 6% interest on ${lease_liability:,.0f}",
      [(2700, lease_reduction, 0), (1700, 0, lease_reduction)])

# Step 4: entries from the bank reconciliations
B = "4 Bank reconciliation"
entry("BR-01", B, "Returned subscriber payment (insufficient funds), subscriber #10482", "Operating bank statement, Oct 27",
      [(1100, 145.00, 0), (1000, 0, 145.00)])
entry("BR-02", B, "Monthly bank account fee", "Operating bank statement, Oct 31",
      [(6600, 85.00, 0), (1000, 0, 85.00)])
entry("BR-03", B, "Interest earned on the operating account", "Operating bank statement, Oct 31",
      [(1000, 42.18, 0), (7100, 0, 42.18)])
entry("BR-04", B, "Interest earned on the debt service reserve", "Reserve bank statement, Oct 31",
      [(1010, 1_312.50, 0), (7100, 0, 1_312.50)])

# Step 4: entries from the other reconciliations
R = "4 Other reconciliations"
required = aging.loc[aging["Age_Bucket"] == "Total", "Allowance_Required"].iloc[0]
on_books = -gl_balance(1110)
change = round(required - on_books, 2)
entry("RC-01", R, "Adjust allowance for doubtful accounts to the aging-based estimate",
      f"AR aging: required ${required:,.2f} vs. ${on_books:,.2f} on the books",
      [(6500, change, 0), (1110, 0, change)] if change > 0 else [(1110, -change, 0), (6500, 0, -change)])
monthly_rate, balance, due_next_year = LOAN_RATE / 12, term_loan, 0.0
for _ in range(12):                                   # Payments Nov 1, 2026 through Oct 1, 2027
    principal = LOAN_PAYMENT - balance * monthly_rate
    due_next_year += principal
    balance -= principal
reclass = round(due_next_year + gl_balance(2500), 2)
entry("RC-02", R, "Reclassify term loan principal due in the next 12 months to current",
      f"Lender amortization schedule: ${due_next_year:,.2f} due by Oct 1, 2027",
      [(2600, reclass, 0), (2500, 0, reclass)])

pd.DataFrame(rows).to_csv("brightfield_close_entries_2026-10.csv", index=False)
df = pd.DataFrame(rows)
print(df.groupby("Step")[["Debit", "Credit"]].sum())
