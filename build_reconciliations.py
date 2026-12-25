"""
Step 4 of the October 2026 close: reconciliation support files.
- brightfield_bank_reconciliation_2026-10.csv: each cash account, bank vs. books
- brightfield_ap_open_invoices_2026-10-31.csv: unpaid vendor invoices at Oct 31
The AR aging (brightfield_ar_aging_2026-10-31.csv) comes from the billing platform; this script checks it ties to the ledger.
"""
import pandas as pd

gl = pd.read_csv("brightfield_gl_2026-10.csv")
opening = pd.read_csv("brightfield_opening_balances_2026-09-30.csv").set_index("Account")["Balance_2026_09_30"]
statements = pd.read_csv("brightfield_bank_statements_2026-10.csv")
invoices = pd.read_csv("brightfield_vendor_invoices_2026-10.csv")
aging = pd.read_csv("brightfield_ar_aging_2026-10-31.csv")


def book(account):
    lines = gl[gl["Account"] == account]
    return round(opening.get(account, 0) + lines["Debit"].sum() - lines["Credit"].sum(), 2)


def bank(name, account):
    return round(opening[account] + statements.loc[(statements["Bank_Account"] == name)
                                                    & (statements["Date"] <= "2026-10-31"), "Amount"].sum(), 2)


rows = []
def add(account, section, item, amount):
    rows.append({"Account": account, "Section": section, "Item": item, "Amount": round(amount, 2) + 0.0})


# Operating account
in_transit = statements.loc[(statements["Bank_Account"] == "Operating") & (statements["Date"] > "2026-10-31"), "Amount"].sum()
outstanding = gl.loc[(gl["Reference"] == "CHK 1047") & (gl["Account"] == 1000), "Credit"].sum()
op_bank, op_book = bank("Operating", 1000), book(1000)
adj_bank = op_bank + in_transit - outstanding
adj_book = op_book - 145.00 - 85.00 + 42.18
A = "Cash - Operating"
add(A, "Bank side", "Balance per bank statement Oct 31", op_bank)
add(A, "Bank side", "Add: deposit in transit (GridSoft settlement Oct 31; cleared Nov 2)", in_transit)
add(A, "Bank side", "Less: outstanding check 1047 (Clearwater CPA)", -outstanding)
add(A, "Bank side", "Adjusted bank balance", adj_bank)
add(A, "Book side", "Balance per general ledger Oct 31", op_book)
add(A, "Book side", "Less: returned ACH payment (subscriber #10482)", -145.00)
add(A, "Book side", "Less: monthly account fee", -85.00)
add(A, "Book side", "Add: interest earned", 42.18)
add(A, "Book side", "Adjusted book balance", adj_book)
add(A, "Check", "Difference (should be zero)", adj_bank - adj_book)

# Debt service reserve
R = "Cash - Debt Service Reserve"
add(R, "Bank side", "Balance per bank statement Oct 31", bank("Debt Service Reserve", 1010))
add(R, "Book side", "Balance per general ledger Oct 31", book(1010))
add(R, "Book side", "Add: interest earned", 1_312.50)
add(R, "Book side", "Adjusted book balance", book(1010) + 1_312.50)
add(R, "Check", "Difference (should be zero)", bank("Debt Service Reserve", 1010) - book(1010) - 1_312.50)

# Payroll account
P = "Cash - Payroll"
add(P, "Bank side", "Balance per bank statement Oct 31", bank("Payroll", 1005))
add(P, "Book side", "Balance per general ledger Oct 31", book(1005))
add(P, "Check", "Difference (should be zero)", bank("Payroll", 1005) - book(1005))

rec = pd.DataFrame(rows)
rec.to_csv("brightfield_bank_reconciliation_2026-10.csv", index=False)
assert (rec.loc[rec["Section"] == "Check", "Amount"].abs() < 0.005).all(), "A bank account doesn't reconcile"

# Open payables: vendor bills credited to AP less payments, by invoice
ap = gl[gl["Account"] == 2000]
billed = ap[ap["Credit"] > 0].groupby("Reference")["Credit"].sum()
paid = ap[ap["Debit"] > 0].groupby("Vendor_or_Customer")["Debit"].sum()
open_items = []
for _, inv in invoices.sort_values("Invoice_Date").iterrows():
    recorded = billed.get(inv["Invoice_Number"], 0)
    payments = gl[(gl["Account"] == 2000) & (gl["Debit"] > 0) & (gl["Vendor_or_Customer"] == inv["Vendor"])
                  & (gl["Date"] >= inv["Invoice_Date"])]["Debit"].sum()
    amount_open = round(inv["Amount"] - min(payments, recorded), 2)
    note = ""
    if inv["Service_Period"] == "November 2026":
        note = "November rent"
    elif inv["Invoice_Number"] == "MB-2215":
        note = "Canyon progress billing #6"
    if amount_open > 0.005:
        open_items.append({"Vendor": inv["Vendor"], "Invoice_Number": inv["Invoice_Number"],
                           "Invoice_Date": inv["Invoice_Date"], "Amount_Open": amount_open, "Note": note})
ap_list = pd.DataFrame(open_items)
ap_list.loc[len(ap_list)] = {"Vendor": "Total", "Invoice_Number": "", "Invoice_Date": "",
                             "Amount_Open": round(ap_list["Amount_Open"].sum(), 2), "Note": ""}
ap_list.to_csv("brightfield_ap_open_invoices_2026-10-31.csv", index=False)

close = pd.read_csv("brightfield_close_entries_2026-10.csv")
def closed(account):
    c = close[close["Account"] == account]
    return round(book(account) + c["Debit"].sum() - c["Credit"].sum(), 2)

print(rec.to_string(index=False))
print(f"\nAP: open invoices ${ap_list['Amount_Open'].iloc[-1]:,.2f} | ledger after close ${-closed(2000):,.2f}")
print(f"AR: aging ${aging['Amount_Due'].iloc[-1]:,.2f} | ledger after close ${closed(1100):,.2f}")
print(f"Allowance: aging ${aging['Allowance_Required'].iloc[-1]:,.2f} | ledger after close ${-closed(1110):,.2f}")
for a in [2100, 1600, 1120, 1150, 2500, 2600]:
    print(a, f"{closed(a):,.2f}")
