# Automating the Month-End Close: Brightfield Community Solar

Brightfield Community Solar is a fictional company that owns three solar farms (11 MW in total) and is building a fourth, Canyon. About 2,460 households subscribe to the farms. They receive credits on their electric bills for the energy their share produces, and pay Brightfield 10% less than the credits are worth.

This project closes Brightfield's books for October 2026, from the general ledger to signed-off financial statements. Python scripts do the matching, calculations and checks at each step.

## The close, step by step

| Step | What it does | How Python automates it |
| --- | --- | --- |
| 1. Plan | Set the five-day calendar and collect the source files | Builds the checklist of every task, owner, due date and support file, and confirms each file exists |
| 2. Cutoff | Make sure each cost lands in the month it happened | Matches every vendor invoice to the ledger and to last month's accruals by invoice number, amount and service period |
| 3. Adjust | Record what belongs in October but isn't billed yet | Calculates unbilled revenue and renewable energy certificates from the utility's production report, plus accruals, depreciation, interest, prepaids and leases, directly from the account balances |
| 4. Reconcile | Prove each balance against an outside record | Ties cash to three bank statements, receivables to the aging, payables to the open invoice list, and the term loan to the lender's schedule, and stops if anything is off by a cent |
| 5. Review | Check every entry for recording mistakes | Tests all 77 ledger lines for duplicate invoices, amounts that differ from the invoice, costs in the wrong month, construction costs in expense, and unusual accounts |
| 6. Flux | Explain changes from last month | Flags every change over $2,500 and 10%, and any recurring cost that dropped to zero |
| 7. Statements | Prepare the financial statements | Builds the trial balance, income statement, balance sheet, statement of cash flows and statement of members' equity, and confirms they tie to each other |
| 8. Sign-off | Approve and lock the period | Builds the completed checklist; a close memo summarizes the results for the CEO |

## October results

| | October | September |
| --- | --- | --- |
| Energy produced | 1,612,000 kWh | 1,804,892 kWh |
| Revenue | $206,300.35 | $230,533.38 |
| Net income | $14,976.36 | $51,537.50 |

Profit fell mainly because fall days are shorter: production dropped 10.7%, while most of a solar farm's costs are fixed. The flux analysis also explains a one-time inverter repair and the auditors' interim visit.

## Accounting covered

- **Accruals and prepaids:** unbilled revenue, costs billed after month-end, payroll, interest and property taxes; insurance, software and rent paid in advance
- **Capitalization:** construction costs and construction loan interest added to the farm under construction (ASC 835-20)
- **Leases:** land under each farm as right-of-use assets and lease liabilities (ASC 842)
- **Asset retirement obligation:** the future cost of removing the farms, with monthly accretion (ASC 410)
- **Debt:** loan fees amortized over the loan (ASC 835-30), and the current portion of the term loan reclassified each month
- **Receivables:** allowance for doubtful accounts set from the aging
- **Cash flows:** indirect method, with noncash construction costs disclosed

## Files

| Script | Output |
| --- | --- |
| [`build_opening_balances.py`](build_opening_balances.py) | Chart of accounts, Sept 30 balances, September income statement |
| [`generate_october.py`](generate_october.py) | October general ledger, bank statements, vendor invoices, production and billing reports |
| [`build_close_entries.py`](build_close_entries.py) | Adjusting and reconciliation entries |
| [`build_reconciliations.py`](build_reconciliations.py) | Bank reconciliations and open payables list |
| [`review_ledger.py`](review_ledger.py) | Ledger review: every entry checked for recording mistakes |
| [`flux_analysis.py`](flux_analysis.py) | Flux analysis with explanations |
| [`build_financial_statements.py`](build_financial_statements.py) | Trial balance and financial statements (Excel) |
| [`build_close_checklist.py`](build_close_checklist.py) | Completed close checklist |

The scripts run in that order, because each one reads the files the earlier ones wrote. You don't start them one by one: a single file, `run_close.bat` (below), runs all eight, and the whole close reruns in seconds on next month's data.

## Running and scheduling the close

1. Install the two libraries once: `pip install pandas openpyxl`
2. Run [`run_close.bat`](run_close.bat). It runs all 8 scripts in order, stops at the first one that fails, and writes the results to `close_log.txt`.
3. To run the close on its own each month, schedule `run_close.bat` in Windows Task Scheduler: **Create Basic Task**, Monthly, day 2 of the month, action **Start a program**, with the project folder as **Start in**.

*All company names, people and figures are fictional.*
