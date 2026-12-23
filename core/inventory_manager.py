"""Product + stock management with low-stock alerts and purchase intake."""
from core.db_manager import Product, Purchase, AuditLog
from core.auth_manager import AuthManager

class InventoryManager:
    def __init__(self, session, auth: AuthManager):
        self.session = session
        self.auth = auth

    def add_product(self, sku: str, name: str, cost: float, price: float,
                    tax: float = 0.0, unit: str = "pcs", qty: float = 0.0):
        if not self.auth.can("inventory"):
            raise PermissionError("Inventory changes need Manager or Admin role")
        if self.session.query(Product).filter_by(sku=sku).first():
            raise ValueError(f"SKU {sku} already exists")
        p = Product(sku=sku, name=name, cost_price=cost, sale_price=price,
                    tax_percent=tax, unit=unit, stock_qty=qty)
        self.session.add(p)
        self.auth.log("product_add", f"{sku} {name}")
        self.session.commit()
        return p

    def update_price(self, product_id: int, sale_price: float):
        if not self.auth.can("inventory"):
            raise PermissionError("Inventory changes need Manager or Admin role")
        p = self.session.get(Product, product_id)
        if not p:
            raise ValueError("Product not found")
        p.sale_price = max(0.0, sale_price)
        self.auth.log("price_update", f"{p.sku} -> {sale_price}")
        self.session.commit()

    def record_purchase(self, product_id: int, qty: float, unit_cost: float, supplier: str):
        if not self.auth.can("inventory"):
            raise PermissionError("Inventory changes need Manager or Admin role")
        p = self.session.get(Product, product_id)
        if not p or qty <= 0:
            raise ValueError("Invalid product or quantity")
        self.session.add(Purchase(supplier=supplier, product_id=product_id, qty=qty, unit_cost=unit_cost))
        p.stock_qty += qty
        p.cost_price = unit_cost  # latest cost
        self.auth.log("purchase", f"{p.sku} +{qty} from {supplier}")
        self.session.commit()

    def low_stock(self):
        return self.session.query(Product).filter(
            Product.stock_qty <= Product.reorder_level, Product.active == True).all()

    def all_products(self):
        return self.session.query(Product).filter_by(active=True).order_by(Product.name).all()

    def search(self, term: str):
        t = f"%{term}%"
        return self.session.query(Product).filter(
            (Product.name.ilike(t)) | (Product.sku.ilike(t)), Product.active == True).all()