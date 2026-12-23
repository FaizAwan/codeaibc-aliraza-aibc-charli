"""Core-logic tests: hashing, RBAC, inventory, billing math, backup integrity. Run: pytest TESTS/test_suite.py -v"""
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.db_manager import make_engine, make_session, Product
from core.auth_manager import AuthManager, hash_password, verify_password
from core.inventory_manager import InventoryManager
from core.billing_manager import BillingManager
from core.backup_manager import backup_online, restore

def fresh():
    path = os.path.join(tempfile.mkdtemp(), "test.db")
    session = make_session(make_engine(path))
    auth = AuthManager(session)
    auth.create_user("boss", "secret123", "Admin")
    auth.login("boss", "secret123")
    return session, auth, path

def test_password_hash_roundtrip():
    h = hash_password("secret123")
    assert verify_password("secret123", h)
    assert not verify_password("wrong", h)
    assert "secret123" not in h  # never store plaintext

def test_login_and_rbac():
    session, auth, _ = fresh()
    assert auth.current_user.role == "Admin"
    auth.create_user("clerk", "pw12345", "Employee")
    assert auth.login("clerk", "pw12345")
    assert not auth.can("inventory")        # Employee cannot touch inventory
    assert auth.can("billing")
    assert not auth.login("clerk", "bad")   # wrong password fails

def test_inventory_and_low_stock():
    session, auth, _ = fresh()
    inv = InventoryManager(session, auth)
    p = inv.add_product("SKU-1", "Rice 5kg", 1800, 2200, tax=5, qty=20)
    inv.record_purchase(p.id, 10, 1750, "Supplier A")
    assert p.stock_qty == 30
    p.stock_qty = 3
    assert p.name in [x.name for x in inv.low_stock()]

def test_billing_totals_and_stock_deduction():
    session, auth, _ = fresh()
    inv = InventoryManager(session, auth)
    p = inv.add_product("SKU-2", "Milk 1L", 180, 220, tax=10, qty=50)
    billing = BillingManager(session, auth)
    billing.add_item(p.id, qty=2, discount_percent=10)   # gross 440, disc 44, tax 17.60
    t = billing.totals()
    assert t["subtotal"] == 440.0 and t["discount"] == 44.0 and t["tax"] == 17.6
    assert t["total"] == 413.6
    invoice = billing.checkout(paid=413.6)
    assert invoice.number.startswith("INV-")
    assert p.stock_qty == 48                              # stock deducted atomically
    assert not billing.cart                               # cart cleared

def test_insufficient_stock_rejected():
    session, auth, _ = fresh()
    inv = InventoryManager(session, auth)
    p = inv.add_product("SKU-3", "Eggs", 250, 320, qty=5)
    billing = BillingManager(session, auth)
    try:
        billing.add_item(p.id, qty=10)
        assert False, "should have raised"
    except ValueError as e:
        assert "Insufficient stock" in str(e)

def test_backup_and_restore():
    session, auth, path = fresh()
    backup = backup_online(path)
    assert os.path.exists(backup)
    restore(backup, path)   # must pass integrity check and replace live db