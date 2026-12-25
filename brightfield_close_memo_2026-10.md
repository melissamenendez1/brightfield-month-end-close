# October 2026 close memo

**To:** CEO, Brightfield Community Solar\
**From:** Ledgerwise Accounting\
**Date:** November 6, 2026 (business day 5)\
**Status:** October is closed and ready for your approval.

## Results

| | October | September |
| --- | --- | --- |
| Energy produced | 1,612,000 kWh | 1,804,892 kWh |
| Revenue | $206,300.35 | $230,533.38 |
| Operating income | $42,653.25 | $79,344.49 |
| **Net income** | **$14,976.36** | **$51,537.50** |

October's profit was lower mainly because fall days are shorter: production fell 10.7%, while most costs are fixed. Cash, including the debt service reserve, is $1,136,955.59.

## How the close was done

The close took five business days, November 2–6. Python scripts handle each step. They read the files exported from the accounting system, the bank and the utility, do the matching and calculations, and write the results to files a reviewer can check.

| Step | What it does | How Python automates it |
| --- | --- | --- |
| 1. Plan | Set the calendar and collect the source files | A checklist lists every task, owner, due date and support file, and confirms each file exists |
| 2. Cutoff | Make sure each cost is recorded in the month it happened | Matches every vendor invoice to the ledger and to last month's accruals by invoice number, amount and service period |
| 3. Adjust | Record what belongs in October but isn't billed yet | Calculates unbilled revenue and certificates from the production report, plus accruals, depreciation, interest, prepaids and leases, directly from the balances |
| 4. Reconcile | Prove each balance against an outside record | Ties cash to the bank statements, receivables to the aging, payables to the open invoice list, and loans to the lender's schedule, and stops if anything is off by a cent |
| 5. Review | Look for recording mistakes | Checks all 77 ledger lines for duplicate invoices, amounts that differ from the invoice, wrong-month costs, construction costs in expense, and unusual accounts. October passed every check |
| 6. Flux | Explain changes from last month | Flags every change over $2,500 and 10%, and any recurring cost that went to zero |
| 7. Statements | Prepare the financial statements | Builds the trial balance, income statement, balance sheet, cash flows and equity statement, and confirms they tie to each other |
| 8. Sign-off | Approve and lock the period | This memo and the completed checklist |

**What this changes:**

- **Speed:** each step runs in seconds.
- **Accuracy:** every line is checked, not just a sample.
- **Repeatability:** next month, the same scripts run on November's files. The team's time goes to reviewing flags and explaining results instead of matching and retyping.

## Open items for November

| Item | Amount | Action |
| --- | --- | --- |
| Mesa Build: Canyon construction bills | $430,700.00 | Pay from the construction loan draw; approve payment |
| Volt Electric: September fence repair | $2,655.00 | Not invoiced yet; ask Volt for the bill |
| Past-due subscriber bills | $26,412.75 | Reserve set at $3,805.38; follow up on accounts over 60 days |
| Check 1047 to Clearwater CPA | $6,500.00 | Confirm it clears in November |

## Your approval

Approving confirms that you reviewed the October statements and this memo, and that the period can be locked. After that, no more entries can be posted to October.

Approved: ______________________ Date: __________
