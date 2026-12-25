"""
Step 5 of the October 2026 close: an automated review of every entry in the general ledger.

Each check looks for a kind of mistake people make when recording transactions. A flag isn't
automatically an error: it's a line someone should look at. The output lists every flag with
the reason, so the reviewer can clear it or correct it.

The output has two columns for the reviewer: Resolution (what they found) and Reviewed_By.
Rerunning the script keeps any notes already written, so a rerun after a correction doesn't
erase the review.
"""
import os

import pandas as pd

OUTPUT = "brightfield_ledger_review_2026-10.csv"

gl = pd.read_csv("brightfield_gl_2026-10.csv", parse_dates=["Date"])
invoices = pd.read_csv("brightfield_vendor_invoices_2026-10.csv", parse_dates=["Invoice_Date"])
accruals = pd.read_csv("brightfield_accrued_expenses_2026-09-30.csv")
coa = pd.read_csv("brightfield_chart_of_accounts.csv").set_index("Account")
CLOSE_MONTH = pd.Period("2026-10", "M")
CAPITAL_WORDS = ["canyon", "construction", "transformer", "fencing", "pad"]

gl["Ref_Clean"] = gl["Reference"].fillna("").str.upper().str.replace(r"[^A-Z0-9]", "", regex=True)
gl["Type"] = gl["Account"].map(coa["Type"])
invoices["Ref_Clean"] = invoices["Invoice_Number"].str.upper().str.replace(r"[^A-Z0-9]", "", regex=True)
debits = gl[gl["Debit"] > 0]
flags = []


def flag(check, severity, rows, detail):
    for _, r in rows.iterrows():
        flags.append({"Check": check, "Severity": severity, "JE_ID": r["JE_ID"], "Date": r["Date"].date(),
                      "Account": f'{r["Account"]} {r["Account_Name"]}', "Reference": r["Reference"],
                      "Amount": r["Debit"] or r["Credit"], "Detail": detail(r)})


# 1. Every journal entry must balance
totals = gl.groupby("JE_ID")[["Debit", "Credit"]].sum()
unbalanced = totals[(totals["Debit"] - totals["Credit"]).abs() > 0.005].index
flag("Unbalanced entry", "Error", gl[gl["JE_ID"].isin(unbalanced)].drop_duplicates("JE_ID"),
     lambda r: "Debits don't equal credits")

# 2. The same invoice recorded in more than one entry (references compared without dashes or spaces)
vendor_bills = gl[(gl["Source"] == "AP") & (gl["Credit"] > 0) & (gl["Account"] == 2000)]
dupes = vendor_bills[vendor_bills.duplicated("Ref_Clean", keep="first")]
flag("Duplicate invoice", "Error", dupes, lambda r: "Same invoice number as an earlier entry")

# 3. Same vendor and amount within 7 days, under different references (catches mistyped numbers)
for _, group in vendor_bills.groupby(["Vendor_or_Customer", "Credit"]):
    if group["Ref_Clean"].nunique() > 1 and (group["Date"].max() - group["Date"].min()).days <= 7:
        flag("Possible duplicate (vendor and amount)", "Review", group.iloc[1:],
             lambda r: "Same vendor and amount within 7 days")

# 4. Amount recorded differs from the vendor's invoice
bills = vendor_bills.merge(invoices[["Ref_Clean", "Amount"]], on="Ref_Clean", how="left")
mismatch = bills[bills["Amount"].notna() & ((bills["Credit"] - bills["Amount"]).abs() > 0.005)]
flag("Amount differs from invoice", "Error", mismatch,
     lambda r: f'Invoice is ${r["Amount"]:,.2f}; difference ${r["Amount"] - r["Credit"]:,.2f}')

# 5. Cutoff: the service period isn't October
expense_lines = debits.merge(invoices[["Ref_Clean", "Service_Period", "Vendor"]], on="Ref_Clean")
expense_lines["Period"] = pd.to_datetime(expense_lines["Service_Period"], format="%B %Y").dt.to_period("M")
later = expense_lines[(expense_lines["Period"] > CLOSE_MONTH) & (expense_lines["Type"] == "Expense")]
flag("Expense for a later month", "Error", later, lambda r: f'Service period {r["Service_Period"]}: should be prepaid')
earlier = expense_lines[(expense_lines["Period"] < CLOSE_MONTH) & (expense_lines["Type"] == "Expense")
                        & expense_lines["Vendor"].isin(accruals["Vendor"])]
flag("Accrued cost expensed again", "Error", earlier,
     lambda r: f'Service period {r["Service_Period"]} was accrued at Sept 30: should clear Accrued Expenses')

# 6. Construction costs posted to expense accounts
text = (gl["Description"].fillna("") + " " + gl["Vendor_or_Customer"].fillna("")).str.lower()
capital = gl[(gl["Debit"] > 0) & (gl["Type"] == "Expense") & text.apply(lambda t: any(w in t for w in CAPITAL_WORDS))]
flag("Construction cost expensed", "Error", capital, lambda r: "Description points to Canyon construction")

# 7. Vendor posted to an account it doesn't usually use
usual = {"GridSoft Billing": 6100, "Summit Solar Services": 5000, "Front Range Power": 5400}
for vendor, account in usual.items():
    odd = debits[(debits["Vendor_or_Customer"] == vendor) & (debits["Type"] == "Expense") & (debits["Account"] != account)]
    flag("Unusual account for vendor", "Review", odd, lambda r: f"This vendor's costs usually go to account {usual[r['Vendor_or_Customer']]}")

# 8. Entries without a reference to a source document
flag("Missing reference", "Review", gl[gl["Reference"].isna()].drop_duplicates("JE_ID"), lambda r: "No source document")

# 9. Weekend postings and large round amounts: unusual, worth a look
flag("Weekend posting", "Review", gl[gl["Date"].dt.dayofweek >= 5].drop_duplicates("JE_ID"),
     lambda r: r["Date"].strftime("Posted on a %A"))
big_round = gl[(gl["Debit"] >= 100_000) & (gl["Debit"] % 1_000 == 0)]
flag("Large round amount", "Review", big_round, lambda r: "Over $100,000 and a round number")

result = pd.DataFrame(flags).drop_duplicates(["Check", "JE_ID"])

# Reviewer columns: carry over notes from an earlier run of the same month
result["Resolution"], result["Reviewed_By"] = "", ""
if os.path.exists(OUTPUT):
    earlier = pd.read_csv(OUTPUT, dtype=str).fillna("")
    if {"Resolution", "Reviewed_By"} <= set(earlier.columns):
        notes = earlier.set_index(["Check", "JE_ID"])[["Resolution", "Reviewed_By"]]
        for i, r in result.iterrows():
            if (r["Check"], r["JE_ID"]) in notes.index:
                result.loc[i, ["Resolution", "Reviewed_By"]] = notes.loc[(r["Check"], r["JE_ID"])].values
result.to_csv(OUTPUT, index=False)
print(f"{len(gl)} ledger lines in {gl['JE_ID'].nunique()} entries checked | "
      f"{(result['Severity'] == 'Error').sum()} errors, {(result['Severity'] == 'Review').sum()} items to review")
print(result[["Check", "Severity", "JE_ID", "Reference", "Amount", "Detail"]].to_string(index=False))
open_items = (result["Resolution"] == "").sum()
print(f"{open_items} flag(s) still need a resolution" if open_items else "All flags resolved")
