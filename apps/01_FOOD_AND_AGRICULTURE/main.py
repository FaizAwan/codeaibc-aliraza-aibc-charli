"""Reference business app (Category 01). Every other category copies this file and edits APP_DB + modules."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "database", "food_agriculture.db")

def run(app_name: str = "Grocery Store"):
    from PySide6.QtWidgets import QApplication, QMessageBox
    from ui.app_bootstrap import bootstrap
    from ui.specialized_widget import CartWidget, SearchBar
    from core.billing_manager import BillingManager
    from core.inventory_manager import InventoryManager
    from core.db_manager import AuditLog
    from core.auth_manager import AuthManager
    from core import print_manager, backup_manager

    qt = QApplication.instance() or QApplication(sys.argv)
    window, auth, session = bootstrap(DB_PATH, app_name)

    # Login gate
    from PySide6.QtWidgets import QInputDialog
    while not auth.current_user:
        user, ok = QInputDialog.getText(window, "Login", "Username:")
        if not ok:
            sys.exit(0)
        pwd, ok = QInputDialog.getText(window, "Login", "Password:", echo=QInputDialog.Password)
        if not ok or not auth.login(user.strip(), pwd):
            QMessageBox.warning(window, "Login", "Invalid credentials — try admin / admin123")

    billing = BillingManager(session, auth)
    inventory = InventoryManager(session, auth)

    search = SearchBar("Search products…", lambda: refresh_products())
    window.centralWidget().layout().insertWidget(1, search)

    cart = CartWidget()
    window.centralWidget().layout().insertWidget(2, cart)

    def refresh_products(term: str = ""):
        rows = inventory.search(term) if term else inventory.all_products()
        cart.set_products(rows)
        window.fill_table(
            ["SKU", "Name", "Sale price", "Stock", "Reorder"],
            [(p.sku, p.name, f"Rs {p.sale_price:,.2f}", f"{p.stock_qty:g}", f"{p.reorder_level:g}") for p in rows])
        window.draw_chart([p.name[:12] for p in rows[:6]],
                          [p.sale_price * max(p.stock_qty, 0) for p in rows[:6]],
                          "Stock value per product (PKR)")
    search.edit.textChanged.connect(refresh_products)
    refresh_products()

    def checkout():
        try:
            for line in cart.lines():
                billing.add_item(line["product_id"], line["qty"], line["discount_percent"])
            inv = billing.checkout()
            lines = [(n.Product.name, n.InvoiceItem.qty, n.InvoiceItem.unit_price, n.InvoiceItem.line_total)
                     for n in billing.invoice_lines(inv)]
            pdf = print_manager.print_invoice_pdf(os.path.join("backups", f"{inv.number}.pdf"), app_name, inv, lines)
            receipt = print_manager.thermal_receipt(app_name, inv, lines)
            print(receipt)  # 80mm text receipt — pipe to thermal printer
            backup = backup_manager.backup_online(DB_PATH)
            cart.clear()
            window.statusBar().showMessage(f"{inv.number} billed · PDF {pdf} · backup {os.path.basename(backup)}")
            refresh_products(search.edit.text())
        except (ValueError, PermissionError) as e:
            QMessageBox.warning(window, "Checkout", str(e))

    pay = __import__("PySide6.QtWidgets", fromlist=["QPushButton"]).QPushButton("Checkout & print")
    pay.clicked.connect(checkout)
    window.centralWidget().layout().insertWidget(3, pay)

    window.show()
    qt.exec()

if __name__ == "__main__":
    run()