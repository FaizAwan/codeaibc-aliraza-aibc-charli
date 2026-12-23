# Enterprise Suite — User Manual

## 1. Overview
A PySide6 desktop suite: one shared engine (`core/` + `ui/`) powering **78 independent
business applications** across 9 categories, each with its own SQLite database.

## 2. Install (Windows, Python 3.12+)
```
pip install -r requirements.txt
```

## 3. Start
```
python MAIN_LAUNCHER/launcher.py
```
Pick a category → pick an app → Launch. Default login: **admin / admin123**.
Create more users from code via `auth.create_user(user, pass, role)` (Admin only).

## 4. Roles
| Role | Can do |
|---|---|
| Admin | everything, incl. users, deletes, backups |
| Manager | billing, inventory, reports, backups |
| Employee | POS billing only |

## 5. Daily workflow
1. Manager adds products and records purchases (stock rises, cost updated).
2. Employee bills customers: search → add to cart → discounts → Checkout.
3. Checkout prints an A4 PDF invoice and a 42-column thermal receipt, deducts stock,
   and takes an automatic online backup.
4. Export PDF/Excel reports from any app window; switch Light/Dark theme; switch
   English/Urdu labels.

## 6. Backup & restore
Backups land in `backups/`. Restore is integrity-checked before replacing the live DB
(`core/backup_manager.restore`).

## 7. Data location
Each app: `apps/<category>/database/<business>.db` (SQLite, WAL mode, foreign keys ON).

## 8. Tests
```
pytest TESTS/test_suite.py -v
```

## 9. Adding the remaining 77 apps
Copy `apps/01_FOOD_AND_AGRICULTURE/` into the target category folder, change `DB_PATH`
to `database/<business>.db`, and adjust the module slots in `run()`. The engine, UI,
billing, printing and backup layers are shared — no duplication.