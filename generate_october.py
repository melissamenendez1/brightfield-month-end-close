"""
Simulates Brightfield Community Solar's October 2026 activity as it would be exported from the
accounting system before the close, plus the source documents the close is checked against:

- brightfield_gl_2026-10.csv: every entry posted during October (before close adjustments)
- brightfield_bank_statements_2026-10.csv: the bank's record of each cash account
- brightfield_vendor_invoices_2026-10.csv: vendor invoices received in October
- brightfield_production_2026-10.csv: the utility's production report for October, by farm
- brightfield_billing_2026-10.csv: subscriber billing run on Oct 10 for September energy

Run build_opening_balances.py first.
"""
import pandas as pd

coa = pd.read_csv("brightfield_chart_of_accounts.csv").set_index("Account")["Account_Name"]
PRICE_PER_KWH = 0.1125                # Bill credit of $0.125 less the 10% subscriber discount
opening = pd.read_csv("brightfield_opening_balances_2026-09-30.csv").set_index("Account")["Balance_2026_09_30"]

gl_rows, bank_rows = [], []
je_number = 0


def je(date, source, description, lines, party="", reference="", user="ledgerwise.staff"):
    """Posts one journal entry. lines: [(account, debit, credit, line description or None)]."""
    global je_number
    je_number += 1
    debits = round(sum(d for _, d, _, _ in lines), 2)
    credits = round(sum(c for _, _, c, _ in lines), 2)
    assert abs(debits - credits) < 0.005, f"JE {je_number} doesn't balance"
    for account, debit, credit, line_description in lines:
        gl_rows.append({"JE_ID": f"JE-2610-{je_number:03d}", "Date": date, "Source": source,
                        "Account": account, "Account_Name": coa[account],
                        "Description": line_description or description, "Vendor_or_Customer": party,
                        "Reference": reference, "Debit": round(debit, 2), "Credit": round(credit, 2),
                        "Entered_By": user})


def bank(date, account, description, amount):
    bank_rows.append({"Date": date, "Bank_Account": account, "Description": description, "Amount": round(amount, 2)})


# ==============================================================================
# SOURCE DOCUMENTS
# ==============================================================================
production = pd.DataFrame([
    ("Meadow", 4.0, 576_800, 874), ("Ridge", 4.0, 592_200, 904), ("Prairie", 3.0, 443_000, 682)],
    columns=["Farm", "Capacity_MW", "October_kWh", "Subscribers"])
production["Report_Date"] = "2026-11-04"

september_kwh = 1_804_892
september_billed = round(september_kwh * PRICE_PER_KWH, 2)          # Billed Oct 10
billing = pd.DataFrame([{"Bill_Run_Date": "2026-10-10", "Energy_Month": "September 2026",
                         "kWh_Billed": september_kwh, "Price_per_kWh": PRICE_PER_KWH,
                         "Amount_Billed": september_billed, "Due_Date": "2026-10-30", "Bills_Sent": 2460}])

invoices = pd.DataFrame([
    ("SSS-0930", "Summit Solar Services", "2026-10-05", "September 2026", 19_000.00, "Operations and maintenance, monthly fee"),
    ("FRP-55180", "Front Range Power", "2026-10-08", "September 2026", 3_845.00, "Interconnection and metering charges"),
    ("VE-4471", "Volt Electric", "2026-10-16", "October 2026", 6_400.00, "Ridge inverter replacement and labor"),
    ("MB-2207", "Mesa Build Co.", "2026-10-20", "October 2026", 18_700.00, "Canyon transformer pad and perimeter fencing"),
    ("LW-0930", "Ledgerwise Accounting", "2026-10-06", "September 2026", 9_500.00, "Outsourced accounting: bookkeeping, close and reporting"),
    ("NP-1101", "Northgate Properties", "2026-10-25", "November 2026", 1_800.00, "Office rent"),
    ("GS-8820", "GridSoft Billing", "2026-10-12", "October 2026", 750.00, "Billing platform: autopay add-on module"),
    ("MB-2215", "Mesa Build Co.", "2026-10-26", "October 2026", 412_000.00, "Canyon progress billing #6"),
    ("CC-3391", "Clearwater CPA", "2026-10-28", "October 2026", 6_500.00, "Interim audit fieldwork"),
    ("CO-7716", "Cascade Office Supply", "2026-10-14", "October 2026", 640.00, "Office supplies"),
    ("TL-0412", "Trailhead Marketing", "2026-10-22", "October 2026", 2_400.00, "Subscriber referral campaign"),
], columns=["Invoice_Number", "Vendor", "Invoice_Date", "Service_Period", "Amount", "Description"])

# ==============================================================================
# OCTOBER ENTRIES, in date order
# ==============================================================================
# Oct 1: term loan payment (September interest + principal), construction loan interest, land leases
LOAN_PAYMENT = 52_266.44
september_interest = -opening[2200]
je("2026-10-01", "Bank", "Term loan payment #33", [
    (2200, september_interest, 0, "September interest"), (2500, round(LOAN_PAYMENT - september_interest, 2), 0, "Principal"),
    (1000, 0, LOAN_PAYMENT, None)], party="First Plains Bank", reference="ACH 1001")
bank("2026-10-01", "Operating", "First Plains Bank loan payment", -LOAN_PAYMENT)
je("2026-10-01", "Bank", "Construction loan interest, September", [(2210, 6_500.00, 0, None), (1000, 0, 6_500.00, None)],
   party="First Plains Bank", reference="ACH 1002")
bank("2026-10-01", "Operating", "First Plains Bank construction loan interest", -6_500.00)
je("2026-10-01", "Bank", "Land lease payments, October", [(5100, 8_600.00, 0, None), (1000, 0, 8_600.00, None)],
   party="Meadow, Ridge and Prairie landowners", reference="ACH 1003")
bank("2026-10-01", "Operating", "Land lease payments (3)", -8_600.00)

# Oct 5: September payroll (Sept 16-30), accrued at Sept 30, funded and paid
je("2026-10-02", "Bank", "Fund payroll account", [(1005, 8_612.00, 0, None), (1000, 0, 8_612.00, None)], reference="TRF 1004")
bank("2026-10-02", "Operating", "Transfer to payroll account", -8_612.00)
bank("2026-10-02", "Payroll", "Transfer from operating account", 8_612.00)
je("2026-10-05", "Payroll", "Payroll, Sept 16-30", [(2110, 8_612.00, 0, None), (1005, 0, 8_612.00, None)],
   party="PayStream Payroll", reference="PR-2619")
bank("2026-10-05", "Payroll", "PayStream payroll and taxes", -8_612.00)

# Oct 5-8: September invoices that were accrued at Sept 30
je("2026-10-05", "AP", "Summit Solar Services September O&M", [(2100, 19_000.00, 0, None), (2000, 0, 19_000.00, None)],
   party="Summit Solar Services", reference="SSS-0930")
je("2026-10-08", "AP", "Front Range Power September interconnection", [(2100, 3_845.00, 0, None), (2000, 0, 3_845.00, None)],
   party="Front Range Power", reference="FRP-55180")

# Oct 9: pay opening payables
for vendor, ref, amount, ach in [("Mesa Build Co.", "MB-2190", 30_000.00, "ACH 1005"),
                                 ("Clearwater CPA", "CC-3350", 5_500.00, "ACH 1006"),
                                 ("Alpine Office", "AO-0915", 3_000.00, "ACH 1007")]:
    je("2026-10-09", "AP", f"Payment to {vendor}", [(2000, amount, 0, None), (1000, 0, amount, None)], party=vendor, reference=ach)
    bank("2026-10-09", "Operating", f"ACH payment {vendor}", -amount)

# Oct 10: subscriber billing for September energy, clearing the September unbilled estimate
je("2026-10-10", "Billing", "Subscriber billing, September energy", [
    (1100, september_billed, 0, None), (1150, 0, opening[1150], "Reverse September unbilled estimate"),
    (4000, 0, round(september_billed - opening[1150], 2), "True-up to actual billing")],
   party="Subscribers", reference="BILL-2609", user="ledgerwise.senior")

# Oct 12-28: vendor invoices received in October
je("2026-10-12", "AP", "GridSoft autopay module", [(6100, 750.00, 0, None), (2000, 0, 750.00, None)],
   party="GridSoft Billing", reference="GS-8820")
je("2026-10-06", "AP", "Ledgerwise September accounting services", [(2100, 9_500.00, 0, None), (2000, 0, 9_500.00, None)],
   party="Ledgerwise Accounting", reference="LW-0930")
je("2026-10-14", "AP", "Office supplies", [(6410, 640.00, 0, None), (2000, 0, 640.00, None)],
   party="Cascade Office Supply", reference="CO-7716")
je("2026-10-16", "AP", "Ridge inverter replacement", [(5010, 6_400.00, 0, None), (2000, 0, 6_400.00, None)],
   party="Volt Electric", reference="VE-4471")
je("2026-10-20", "AP", "Mesa Build transformer pad and fencing", [(1600, 18_700.00, 0, None), (2000, 0, 18_700.00, None)],
   party="Mesa Build Co.", reference="MB-2207")
je("2026-10-22", "AP", "Subscriber referral campaign", [(6300, 2_400.00, 0, None), (2000, 0, 2_400.00, None)],
   party="Trailhead Marketing", reference="TL-0412")
je("2026-10-25", "AP", "November office rent, paid in advance", [(1220, 1_800.00, 0, None), (2000, 0, 1_800.00, None)],
   party="Northgate Properties", reference="NP-1101")
je("2026-10-26", "AP", "Canyon progress billing #6", [(1600, 412_000.00, 0, None), (2000, 0, 412_000.00, None)],
   party="Mesa Build Co.", reference="MB-2215")
je("2026-10-28", "AP", "Interim audit fieldwork", [(6200, 6_500.00, 0, None), (2000, 0, 6_500.00, None)],
   party="Clearwater CPA", reference="CC-3391")

# Utility pays third-quarter renewable energy certificates
je("2026-10-15", "Bank", "Q3 renewable energy certificate payment", [(1000, opening[1120], 0, None), (1120, 0, opening[1120], None)],
   party="Front Range Power", reference="DEP-1015")
bank("2026-10-15", "Operating", "Deposit Front Range Power REC Q3", opening[1120])

# Mid-month payroll (Oct 1-15), paid Oct 20, plus monthly benefits
je("2026-10-16", "Bank", "Fund payroll account", [(1005, 8_612.00, 0, None), (1000, 0, 8_612.00, None)], reference="TRF 1008")
bank("2026-10-16", "Operating", "Transfer to payroll account", -8_612.00)
bank("2026-10-16", "Payroll", "Transfer from operating account", 8_612.00)
je("2026-10-20", "Payroll", "Payroll, Oct 1-15", [
    (6000, 8_000.00, 0, None), (6010, 612.00, 0, None), (1005, 0, 8_612.00, None)],
   party="PayStream Payroll", reference="PR-2620")
bank("2026-10-20", "Payroll", "PayStream payroll and taxes", -8_612.00)
je("2026-10-20", "Bank", "Health insurance and 401(k) contributions", [(6020, 1_600.00, 0, None), (1000, 0, 1_600.00, None)],
   party="Benefits providers", reference="ACH 1009")
bank("2026-10-20", "Operating", "Benefits providers", -1_600.00)

# Late fees on August bills
je("2026-10-20", "Billing", "Late fees on overdue bills", [(1100, 620.00, 0, None), (4200, 0, 620.00, None)],
   party="Subscribers", reference="LATE-2610", user="ledgerwise.senior")

# Weekly subscriber collections from the billing platform, net of processing fees
collections = [("2026-10-16", 46_837.20), ("2026-10-23", 55_810.30), ("2026-10-30", 62_532.80), ("2026-10-31", 40_622.30)]
for date, gross in collections:
    fee = round(gross * 0.012, 2)
    je(date, "Bank", "Subscriber payments received", [
        (1000, round(gross - fee, 2), 0, None), (6120, fee, 0, "Payment processing fees"), (1100, 0, gross, None)],
       party="GridSoft Billing settlement", reference=f"DEP-{date[5:7]}{date[8:]}")
    bank_date = "2026-11-02" if date == "2026-10-31" else date          # Friday settlement arrives Monday
    bank(bank_date, "Operating", "GridSoft settlement", round(gross - fee, 2))

# Construction loan draw for Canyon
je("2026-10-28", "Bank", "Construction loan draw #7", [(1000, 400_000.00, 0, None), (2650, 0, 400_000.00, None)],
   party="First Plains Bank", reference="DRAW-07", user="ledgerwise.senior")
bank("2026-10-28", "Operating", "First Plains Bank construction draw", 400_000.00)

# Payments to vendors (some by check; check 1047 hasn't cleared by Oct 31)
for date, vendor, ref, amount, method in [
        ("2026-10-23", "Summit Solar Services", "SSS-0930", 19_000.00, "ACH 1010"),
        ("2026-10-23", "Front Range Power", "FRP-55180", 3_845.00, "ACH 1011"),
        ("2026-10-23", "Ledgerwise Accounting", "LW-0930", 9_500.00, "ACH 1013"),
        ("2026-10-27", "Volt Electric", "VE-4471", 6_400.00, "ACH 1012"),
        ("2026-10-30", "Clearwater CPA", "CC-3391", 6_500.00, "CHK 1047")]:
    je(date, "AP", f"Payment to {vendor}", [(2000, amount, 0, None), (1000, 0, amount, None)], party=vendor, reference=method)
    if method != "CHK 1047":
        bank(date, "Operating", f"ACH payment {vendor}", -amount)

# Items only the bank knows about until the statements arrive
bank("2026-10-27", "Operating", "Returned ACH payment, insufficient funds (subscriber #10482)", -145.00)
bank("2026-10-31", "Operating", "Monthly account fee", -85.00)
bank("2026-10-31", "Operating", "Interest earned", 42.18)
bank("2026-10-31", "Debt Service Reserve", "Interest earned", 1_312.50)

# ==============================================================================
# EXPORT
# ==============================================================================
gl = pd.DataFrame(gl_rows).sort_values(["Date", "JE_ID"], kind="stable")
gl.to_csv("brightfield_gl_2026-10.csv", index=False)
statements = pd.DataFrame(bank_rows).sort_values(["Bank_Account", "Date"], kind="stable")
statements.to_csv("brightfield_bank_statements_2026-10.csv", index=False)
invoices.to_csv("brightfield_vendor_invoices_2026-10.csv", index=False)
production.to_csv("brightfield_production_2026-10.csv", index=False)
billing.to_csv("brightfield_billing_2026-10.csv", index=False)

print(f"{gl['JE_ID'].nunique()} journal entries, {len(gl)} lines | debits ${gl['Debit'].sum():,.2f} = "
      f"credits ${gl['Credit'].sum():,.2f}")
print(f"{len(statements)} bank transactions | {len(invoices)} vendor invoices | "
      f"October production {production['October_kWh'].sum():,} kWh")
