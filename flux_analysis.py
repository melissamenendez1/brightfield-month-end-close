"""
Step 6 of the October 2026 close: flux analysis. Compares October's adjusted income statement
with September's and flags every account whose change is both over $2,500 and over 10%,
so each one can be explained before the financial statements are issued. It also flags any account
that had activity in September and none in October: a recurring cost that's missing is easy to miss
because it's below the dollar threshold.
"""
import sys

import pandas as pd

THRESHOLD_DOLLARS, THRESHOLD_PERCENT = 2_500, 0.10

coa = pd.read_csv("brightfield_chart_of_accounts.csv").set_index("Account")
gl = pd.read_csv("brightfield_gl_2026-10.csv")
close = pd.read_csv(sys.argv[1] if len(sys.argv) > 1 else "brightfield_close_entries_2026-10.csv")
september = pd.read_csv("brightfield_income_statement_2026-09.csv").set_index("Account")["September_2026"]

lines = pd.concat([gl[["Account", "Debit", "Credit"]], close[["Account", "Debit", "Credit"]]])
lines = lines[lines["Account"] >= 4000]
net = lines.groupby("Account").apply(lambda g: g["Debit"].sum() - g["Credit"].sum(), include_groups=False)
revenue_accounts = coa.index[coa["Type"] == "Revenue"]
october = net.where(~net.index.isin(revenue_accounts), -net)          # Show revenue and expenses as positives

flux = pd.DataFrame({"Account_Name": coa.loc[coa.index >= 4000, "Account_Name"]})
flux["September"] = september.reindex(flux.index).fillna(0)
flux["October"] = october.reindex(flux.index).fillna(0).round(2)
flux["Change"] = (flux["October"] - flux["September"]).round(2)
flux["Change_Pct"] = (flux["Change"] / flux["September"].where(flux["September"] != 0)).round(4)
flux["Explain"] = (flux["Change"].abs() > THRESHOLD_DOLLARS) & (
    flux["Change_Pct"].abs().fillna(1) > THRESHOLD_PERCENT) | ((flux["September"] != 0) & (flux["October"] == 0))
flux.index.name = "Account"
EXPLANATIONS = {
    4000: "October produced 1,612,000 kWh vs. 1,804,892 in September (-10.7%): shorter, lower-sun fall days. "
          "Partly offset by a $150.35 true-up of September's billing.",
    4100: "Certificates are earned per kWh ($0.015), so they fell with production.",
    5010: "Ridge inverter replacement (Volt Electric VE-4471, $6,400) vs. a $2,655 Meadow fence repair in September. "
          "One-time repair.",
    6200: "Clearwater CPA interim audit fieldwork ($6,500, CC-3391), billed once a year in October, "
          "on top of the usual $888.89 monthly accrual for the year-end audit.",
}
flux["Explanation"] = flux.index.map(lambda a: EXPLANATIONS.get(a, "") if flux.loc[a, "Explain"] else "")
flux.to_csv("brightfield_flux_2026-10.csv")

is_rev = flux.index.isin(revenue_accounts)
for label, mask in [("Revenue", is_rev), ("Expenses", ~is_rev)]:
    print(f"{label}: September ${flux.loc[mask, 'September'].sum():,.2f} | October ${flux.loc[mask, 'October'].sum():,.2f}")
print(flux[flux["Explain"]][["Account_Name", "September", "October", "Change", "Change_Pct"]].to_string())
