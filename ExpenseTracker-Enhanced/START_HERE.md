# Enhanced Expense Tracker — local setup
Original source: https://github.com/kadenteh/expense-tracker-python (uploaded snapshot be9b82870fc5a69758da9548f4b7983f96d708db). Original README and source retained. Licence not found in uploaded snapshot; confirm permission before redistribution/public submission.

## Run in VS Code
Extract the ZIP, open ExpenseTracker-Enhanced as a folder, install Python 3.12 and the VS Code Python extension. Open Terminal > New Terminal.

macOS/Linux:
```
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python app.py
```
Windows PowerShell (activation not needed):
```
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe app.py
```
Open http://127.0.0.1:5000 and select Finance Tools. SQLite is created automatically. This is a local development server, not a production deployment.

## Demonstrate
1. In Finance Tools choose the current month, set Food budget to 100. In Expenses add a Food expense of 85 dated this month; return to Finance Tools to see Warning. Add another 20 to see Exceeded.
2. Add a monthly Bills rule for Internet, amount 25, starting today. Click Generate due expenses twice. First run creates one expense; second creates none. Check Expenses. Generation is user-triggered, not a background scheduler.
3. In a clean category, add five expenses of 10 on earlier dates, then one expense of 90 on a later date. Finance Tools flags the last expense. Detection is a heuristic, not fraud verification.

## Tests
With virtual environment active run `python -m pytest -q` (original tests and three new Flask integration tests), then `python -m unittest discover -s finance_checks -v` (seven core tests). On Windows without activation use the virtual environment executable instead of python.
Seven core tests passed against the original database schema in the authoring environment; all Python files compiled. Flask and segno were unavailable and pip could not access its package index, so browser execution and Flask regression tests were NOT verified there. CI workflow supplied but not executed. See finance-test-results.txt.

## Changes and limitations
New: expense_tracker/finance.py, routes/finance.py, templates/finance.html, finance_checks/, tests/test_finance_integration.py, CI and VS Code launch configuration. Modified: app factory and navigation template. The finance schema is added at startup without deleting original data. Budget amounts are stored as integer cents, existing expense amounts remain REAL. Recurrence uses a unique rule/date key. Removing a generated expense does not reset its occurrence record. Rules currently cannot be edited or disabled through the UI. No new authentication or background scheduler. Original development secret remains unchanged; use locally only. Back up the database before experimenting with real data.

## Coursework
AI-assisted prototype for formative review; verify, adapt and document genuine individual contributions. Suggested division: budgets, recurring expenses, anomaly detection. Do not claim full regression or CI success until actually run. Keep AI-use record and check module rules.
