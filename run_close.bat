@echo off
rem Runs the Brightfield month-end close: all 8 scripts in order.
rem Stops at the first script that fails. Results are saved in close_log.txt.
cd /d "%~dp0"
set PY=python
echo ===== Close started %date% %time% ===== >> close_log.txt
for %%S in (build_opening_balances generate_october build_close_entries build_reconciliations review_ledger flux_analysis build_financial_statements build_close_checklist) do (
    echo --- %%S.py --- >> close_log.txt
    %PY% %%S.py >> close_log.txt 2>&1
    if errorlevel 1 (
        echo FAILED at %%S.py >> close_log.txt
        exit /b 1
    )
)
echo ===== Close finished %date% %time% ===== >> close_log.txt
