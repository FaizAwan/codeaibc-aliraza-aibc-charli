# Category 01 — Food & Agriculture apps

Reference implementation for the Enterprise Suite. `main.py` here is the template for
**all 78 apps**: copy this folder to another category, change `DB_PATH` (each app gets its
own `database/<business>.db`) and the module slots in `run()`.

## What this app does
- Login (RBAC: Admin / Manager / Employee) with audit logging
- Product search + stock table + Matplotlib stock-value chart
- POS cart with per-line discounts, tax, checkout → invoice, stock deduction
- A4 PDF invoice + 80mm thermal text receipt
- Online SQLite backup after every successful bill

## Run
```
python MAIN_LAUNCHER/launcher.py     # pick Category 01, then an app
```
Default login: **admin / admin123** (change it after first run).