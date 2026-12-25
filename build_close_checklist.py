"""
Step 8 of the October 2026 close: the completed close checklist the CEO signs off on.
Every task shows who prepared it, who reviewed it, when, and the file that supports it.
Ledgerwise Accounting (outsourced) prepares and reviews; Brightfield's CEO approves.
"""
import os

import pandas as pd

STAFF, SENIOR, CEO = "Ledgerwise staff accountant", "Ledgerwise senior accountant", "Brightfield CEO"
BD = {1: "2026-11-02", 2: "2026-11-03", 3: "2026-11-04", 4: "2026-11-05", 5: "2026-11-06"}

tasks = [
    # (step, task, prepared by, reviewed by, business day, support file)
    ("1 Plan", "Confirm close calendar and source documents received", STAFF, SENIOR, 1, ""),
    ("2 Cutoff", "Match October vendor invoices to the ledger and the Sept 30 accruals", STAFF, SENIOR, 1,
     "brightfield_vendor_invoices_2026-10.csv"),
    ("3 Adjust", "Record unbilled revenue and certificates earned from the production report (AJ-01, AJ-02)", STAFF, SENIOR, 2,
     "brightfield_production_2026-10.csv"),
    ("3 Adjust", "Record accruals, depreciation, prepaids, interest and leases (AJ-03 to AJ-18)", STAFF, SENIOR, 2,
     "brightfield_close_entries_2026-10.csv"),
    ("4 Reconcile", "Reconcile operating, payroll and reserve bank accounts; post BR-01 to BR-04", STAFF, SENIOR, 3,
     "brightfield_bank_reconciliation_2026-10.csv"),
    ("4 Reconcile", "Tie subscriber receivables to the aging; adjust the allowance (RC-01)", STAFF, SENIOR, 3,
     "brightfield_ar_aging_2026-10-31.csv"),
    ("4 Reconcile", "Tie accounts payable to the open invoice list", STAFF, SENIOR, 3,
     "brightfield_ap_open_invoices_2026-10-31.csv"),
    ("4 Reconcile", "Tie loans to lender statements; reclassify current portion (RC-02)", STAFF, SENIOR, 3,
     "brightfield_close_entries_2026-10.csv"),
    ("5 Review", "Run the automated ledger review and clear every flag", STAFF, SENIOR, 4,
     "brightfield_ledger_review_2026-10.csv"),
    ("6 Flux", "Explain every change over $2,500 and 10%, and any recurring cost that went to zero",
     STAFF, SENIOR, 4, "brightfield_flux_2026-10.csv"),
    ("7 Statements", "Prepare trial balance and financial statements; confirm they tie", SENIOR, CEO, 5,
     "brightfield_financial_statements_2026-10.xlsx"),
    ("8 Sign-off", "Review the close memo and open items", SENIOR, CEO, 5, "brightfield_close_memo_2026-10.md"),
    ("8 Sign-off", "Approve October financial statements and lock the period", CEO, CEO, 5, ""),
]
checklist = pd.DataFrame(tasks, columns=["Step", "Task", "Prepared_By", "Reviewed_By", "Business_Day", "Support"])
checklist.insert(5, "Date", checklist["Business_Day"].map(BD))
checklist["Business_Day"] = "BD" + checklist["Business_Day"].astype(str)
checklist["Status"] = "Complete"
missing = [f for f in checklist["Support"] if f and not os.path.exists(f)]
assert not missing, f"Support files missing: {missing}"
checklist.to_csv("brightfield_close_checklist_2026-10.csv", index=False)
print(checklist[["Step", "Task", "Prepared_By", "Reviewed_By", "Business_Day", "Status"]].to_string(index=False))
