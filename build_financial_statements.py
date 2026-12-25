"""
Step 7 of the October 2026 close: trial balance and financial statements.

- brightfield_trial_balance_2026-10-31.csv: every account before the close entries, the close
  entries, and the adjusted balance (the accountant's worksheet)
- brightfield_financial_statements_2026-10.xlsx: income statement, balance sheet, statement of
  cash flows and statement of members' equity, built from the adjusted trial balance
"""
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

coa = pd.read_csv("brightfield_chart_of_accounts.csv").set_index("Account")
opening = pd.read_csv("brightfield_opening_balances_2026-09-30.csv").set_index("Account")["Balance_2026_09_30"]
gl = pd.read_csv("brightfield_gl_2026-10.csv")
close = pd.read_csv("brightfield_close_entries_2026-10.csv")
september_is = pd.read_csv("brightfield_income_statement_2026-09.csv").set_index("Account")["September_2026"]


def net(lines):
    return lines.groupby("Account").apply(lambda g: g["Debit"].sum() - g["Credit"].sum(), include_groups=False)


# ==============================================================================
# TRIAL BALANCE (debits positive, credits negative)
# ==============================================================================
tb = pd.DataFrame(index=coa.index)
tb["Account_Name"] = coa["Account_Name"]
tb["Opening_Sept_30"] = opening.reindex(tb.index).fillna(0)
tb["October_Activity"] = net(gl).reindex(tb.index).fillna(0)
tb["Unadjusted"] = tb["Opening_Sept_30"] + tb["October_Activity"]
tb["Close_Entries"] = net(close).reindex(tb.index).fillna(0)
tb["Adjusted"] = tb["Unadjusted"] + tb["Close_Entries"]
tb = tb.round(2)
for column in ["Unadjusted", "Adjusted"]:
    assert abs(tb[column].sum()) < 0.005, f"{column} trial balance doesn't balance"
out = tb.copy()
out["Adjusted_Debit"] = out["Adjusted"].clip(lower=0)
out["Adjusted_Credit"] = (-out["Adjusted"]).clip(lower=0)
out.to_csv("brightfield_trial_balance_2026-10-31.csv")

bal = tb["Adjusted"]             # Oct 31, debits positive
prior = tb["Opening_Sept_30"]    # Sept 30


def amount(accounts, balances=bal, sign=1):
    return round(sign * balances.reindex(accounts).fillna(0).sum(), 2)


# ==============================================================================
# INCOME STATEMENT: October vs. September
# ==============================================================================
october_is = -bal[bal.index >= 4000]                                 # Revenue positive, expenses negative
sept_signed = september_is.where(coa.loc[september_is.index, "Type"] == "Revenue", -september_is)


def section(line):
    return coa.index[(coa["Statement_Line"] == line) & (coa.index >= 4000)]


income_rows = []          # (label, October, September, style)
def is_line(label, accounts, style="", sign=1):
    """sign=-1 shows expenses as positive amounts within the expense sections."""
    income_rows.append((label, round(sign * october_is.reindex(accounts).sum(), 2) + 0.0,
                        round(sign * sept_signed.reindex(accounts).sum(), 2) + 0.0, style))


income_rows.append(("Revenue", None, None, "header"))
for a in section("Revenue"):
    is_line(f"  {coa.loc[a, 'Account_Name']}", [a])
is_line("Total revenue", section("Revenue"), "total")
income_rows.append(("Cost of revenue", None, None, "header"))
for a in section("Cost of revenue"):
    is_line(f"  {coa.loc[a, 'Account_Name']}", [a], sign=-1)
is_line("Total cost of revenue", section("Cost of revenue"), "total", sign=-1)
is_line("Gross profit", list(section("Revenue")) + list(section("Cost of revenue")), "subtotal")
income_rows.append(("General and administrative", None, None, "header"))
for a in section("General and administrative"):
    if october_is.get(a, 0) or sept_signed.get(a, 0):
        is_line(f"  {coa.loc[a, 'Account_Name']}", [a], sign=-1)
is_line("Total general and administrative", section("General and administrative"), "total", sign=-1)
operating = list(section("Revenue")) + list(section("Cost of revenue")) + list(section("General and administrative"))
is_line("Operating income", operating, "subtotal")
income_rows.append(("Other income (expense)", None, None, "header"))
for a in list(section("Interest expense")) + list(section("Other income")):
    is_line(f"  {coa.loc[a, 'Account_Name']}", [a])
is_line("Net income", coa.index[coa.index >= 4000], "grand")
net_income = round(october_is.sum(), 2)

# ==============================================================================
# BALANCE SHEET: Oct 31 vs. Sept 30
# ==============================================================================
CURRENT_ASSETS = [("Cash and cash equivalents", [1000, 1005]), ("Accounts receivable, net", [1100, 1110, 1120]),
                  ("Unbilled revenue", [1150]), ("Prepaid expenses", [1200, 1210, 1220])]
NONCURRENT_ASSETS = [("Restricted cash (debt service reserve)", [1010]),
                     ("Solar farms, net", [1500, 1510, 1520, 1530, 1550, 1560, 1570, 1580]),
                     ("Construction in progress (Canyon)", [1600]),
                     ("Operating lease right-of-use assets", [1700]), ("Security deposits", [1800])]
CURRENT_LIABILITIES = [("Accounts payable", [2000]), ("Accrued liabilities", [2100, 2110, 2150, 2200, 2210]),
                       ("Subscriber credits and prepayments", [2300]),
                       ("Operating lease liabilities, current", [2400]), ("Current portion of term loan", [2500])]
NONCURRENT_LIABILITIES = [("Term loan, net of debt issuance costs", [2600, 2610]), ("Construction loan", [2650]),
                          ("Operating lease liabilities, long-term", [2700]), ("Asset retirement obligation", [2800])]

balance_rows = []
def bs_group(title, groups, sign, total_label):
    balance_rows.append((title, None, None, "header"))
    accounts = []
    for label, accts in groups:
        balance_rows.append((f"  {label}", amount(accts, bal, sign), amount(accts, prior, sign), ""))
        accounts += accts
    balance_rows.append((total_label, amount(accounts, bal, sign), amount(accounts, prior, sign), "total"))
    return accounts


ca = bs_group("Current assets", CURRENT_ASSETS, 1, "Total current assets")
nca = bs_group("Noncurrent assets", NONCURRENT_ASSETS, 1, "Total noncurrent assets")
balance_rows.append(("Total assets", amount(ca + nca), amount(ca + nca, prior), "grand"))
cl = bs_group("Current liabilities", CURRENT_LIABILITIES, -1, "Total current liabilities")
ncl = bs_group("Noncurrent liabilities", NONCURRENT_LIABILITIES, -1, "Total noncurrent liabilities")
balance_rows.append(("Total liabilities", amount(cl + ncl, sign=-1), amount(cl + ncl, prior, -1), "subtotal"))

# Equity: income accounts are closed into retained earnings
retained_prior = amount([3100], prior, -1)
equity_lines = [("  Members' capital", amount([3000], sign=-1), amount([3000], prior, -1)),
                ("  Retained earnings", round(retained_prior + net_income, 2), retained_prior),
                ("  Member distributions", amount([3200], sign=-1), amount([3200], prior, -1))]
balance_rows.append(("Members' equity", None, None, "header"))
for label, now, before in equity_lines:
    balance_rows.append((label, now, before, ""))
equity_now = round(sum(e[1] for e in equity_lines), 2)
equity_before = round(sum(e[2] for e in equity_lines), 2)
balance_rows.append(("Total members' equity", equity_now, equity_before, "total"))
total_le = round(amount(cl + ncl, sign=-1) + equity_now, 2)
balance_rows.append(("Total liabilities and members' equity", total_le,
                     round(amount(cl + ncl, prior, -1) + equity_before, 2), "grand"))
assert abs(total_le - amount(ca + nca)) < 0.005, "Balance sheet doesn't balance"

# ==============================================================================
# STATEMENT OF CASH FLOWS, October (indirect method)
# ==============================================================================
change = (bal - prior).round(2)       # Increase in a debit balance uses cash
CASH = [1000, 1005, 1010]
mesa_ap = lambda lines: lines.loc[(lines["Account"] == 2000) & (lines["Vendor_or_Customer"] == "Mesa Build Co."), ["Debit", "Credit"]]
mesa_gl = mesa_ap(gl)
mesa_ap_change = round(mesa_gl["Credit"].sum() - mesa_gl["Debit"].sum(), 2)      # Change in unpaid construction bills
# Mesa Build's $30,000 opening invoice (MB-2190) was Canyon work, paid Oct 9
construction_interest_unpaid = round(-change[2210], 2)
capex = round(-change[1600] + mesa_ap_change + construction_interest_unpaid, 2)

cash_rows = [("Operating activities", None, "header"), ("  Net income", net_income, "")]
cash_rows += [("  Depreciation", round(-change[[1550, 1560, 1570, 1580]].sum(), 2), ""),
              ("  Accretion of asset retirement obligation", round(-change[2800], 2), ""),
              ("  Amortization of debt issuance costs", round(-change[2610], 2), ""),
              ("  Bad debt expense", round(-change[1110], 2), "")]
working_capital = [("Subscriber receivables", [1100]), ("Renewable energy certificates receivable", [1120]),
                   ("Unbilled revenue", [1150]), ("Prepaid expenses", [1200, 1210, 1220])]
for label, accts in working_capital:
    cash_rows.append((f"  (Increase) decrease in {label.lower()}", round(-change[accts].sum(), 2), ""))
operating_ap = round(-change[2000] - mesa_ap_change, 2)
cash_rows.append(("  Increase (decrease) in accounts payable", operating_ap, ""))
cash_rows.append(("  Increase (decrease) in accrued liabilities",
                  round(-change[[2100, 2110, 2150, 2200]].sum(), 2), ""))
lease_net = round(-change[[1700, 2400, 2700]].sum(), 2) + 0.0
if lease_net:
    cash_rows.append(("  Lease right-of-use assets and liabilities, net", lease_net, ""))
operating_total = round(sum(r[1] for r in cash_rows if r[1] is not None), 2)
cash_rows.append(("Net cash from operating activities", operating_total, "total"))
cash_rows += [("Investing activities", None, "header"),
              ("  Canyon construction, including capitalized interest", capex, ""),
              ("Net cash used in investing activities", capex, "total")]
loan_principal = round(-change[[2500, 2600]].sum(), 2)
draws = round(-change[2650], 2)
distributions = round(-change[3200], 2)
financing = round(loan_principal + draws + distributions, 2)
cash_rows += [("Financing activities", None, "header"),
              ("  Construction loan draws", draws, ""),
              ("  Term loan principal payments", loan_principal, "")]
if distributions:
    cash_rows.append(("  Member distributions", distributions, ""))
cash_rows.append(("Net cash from financing activities", financing, "total"))
net_change = round(operating_total + capex + financing, 2)
cash_rows += [("Net increase in cash and restricted cash", net_change, "subtotal"),
              ("Cash and restricted cash, Sept 30", amount(CASH, prior), ""),
              ("Cash and restricted cash, Oct 31", amount(CASH), "grand")]
assert abs(net_change - round(change[CASH].sum(), 2)) < 0.005, "Cash flow doesn't tie to the balance sheet"
cash_rows += [("", None, ""), ("Noncash investing activity", None, "header"),
              ("  Canyon construction costs in accounts payable at Oct 31", round(30_000 + mesa_ap_change, 2), ""),
              ("  Capitalized construction loan interest accrued at Oct 31", round(-bal[2210], 2), "")]

# ==============================================================================
# STATEMENT OF MEMBERS' EQUITY, October
# ==============================================================================
equity_rows = [("Balance, Sept 30, 2026", amount([3000], prior, -1), retained_prior, amount([3200], prior, -1), equity_before),
               ("Net income", 0.0, net_income, 0.0, net_income),
               ("Member distributions", 0.0, 0.0, distributions, distributions),
               ("Balance, Oct 31, 2026", equity_lines[0][1], equity_lines[1][1], equity_lines[2][1], equity_now)]

# ==============================================================================
# EXCEL OUTPUT
# ==============================================================================
NAVY, LIGHT = "1F3A5F", "E8EEF5"
MONEY = '#,##0.00;(#,##0.00);"–"'
thin, double = Side(style="thin"), Side(style="double")
wb = Workbook()
wb.remove(wb.active)


def sheet(name, title, period, headers, rows, widths):
    ws = wb.create_sheet(name)
    ws["A1"], ws["A2"], ws["A3"] = "Brightfield Community Solar", title, period
    ws["A1"].font = Font(bold=True, size=14, color=NAVY)
    ws["A2"].font = Font(bold=True, size=12)
    ws["A3"].font = Font(italic=True, color="666666")
    for i, h in enumerate(headers, 1):
        c = ws.cell(row=5, column=i, value=h)
        c.font, c.fill = Font(bold=True, color="FFFFFF"), PatternFill("solid", fgColor=NAVY)
        c.alignment = Alignment(horizontal="left" if i == 1 else "right")
    for r, row in enumerate(rows, 6):
        *values, style = row
        for i, v in enumerate(values, 1):
            c = ws.cell(row=r, column=i, value=v)
            if i > 1:
                c.number_format = MONEY
            if style in ("header", "total", "subtotal", "grand"):
                c.font = Font(bold=True)
            if style == "total" and i > 1:
                c.border = Border(top=thin)
            if style == "subtotal":
                c.fill = PatternFill("solid", fgColor=LIGHT)
            if style == "grand":
                c.fill = PatternFill("solid", fgColor=LIGHT)
                if i > 1:
                    c.border = Border(top=thin, bottom=double)
    for i, w in enumerate(widths):
        ws.column_dimensions[chr(65 + i)].width = w
    ws.freeze_panes = "A6"
    ws.sheet_view.showGridLines = False


sheet("Income Statement", "Income Statement", "Month ended October 31, 2026 (unaudited)",
      ["", "October 2026", "September 2026"], income_rows, [46, 16, 16])
sheet("Balance Sheet", "Balance Sheet", "As of October 31, 2026 (unaudited)",
      ["", "Oct 31, 2026", "Sept 30, 2026"], balance_rows, [46, 16, 16])
sheet("Cash Flows", "Statement of Cash Flows", "Month ended October 31, 2026 (unaudited)",
      ["", "October 2026"], cash_rows, [60, 16])
sheet("Members' Equity", "Statement of Members' Equity", "Month ended October 31, 2026 (unaudited)",
      ["", "Members' capital", "Retained earnings", "Distributions", "Total"],
      [(*row, "grand" if row[0].startswith("Balance, Oct") else "") for row in equity_rows], [28, 18, 18, 16, 16])
tb_sheet = [(f"{a} {r.Account_Name}", r.Opening_Sept_30, r.October_Activity, r.Unadjusted, r.Close_Entries, r.Adjusted, "")
            for a, r in tb.iterrows()]
tb_sheet.append(("Total (must be zero)", *[round(tb[c].sum(), 2) for c in
                 ["Opening_Sept_30", "October_Activity", "Unadjusted", "Close_Entries", "Adjusted"]], "grand"))
sheet("Trial Balance", "Trial Balance (debits positive, credits negative)", "October 31, 2026",
      ["Account", "Sept 30", "October activity", "Unadjusted", "Close entries", "Adjusted"], tb_sheet,
      [44, 16, 16, 16, 16, 16])
wb.save("brightfield_financial_statements_2026-10.xlsx")

print(f"Trial balance: unadjusted and adjusted both sum to zero | {len(tb)} accounts")
print(f"Net income ${net_income:,.2f} | total assets ${amount(ca + nca):,.2f} | "
      f"liabilities ${amount(cl + ncl, sign=-1):,.2f} | equity ${equity_now:,.2f}")
print(f"Cash flows: operating ${operating_total:,.2f} | investing ${capex:,.2f} | financing ${financing:,.2f} | "
      f"net change ${net_change:,.2f}")
for label, value, _ in cash_rows:
    if value is not None:
        print(f"  {label:<62}{value:>14,.2f}")
