"""POS billing: cart, discounts, tax, stock deduction — all inside one transaction."""
from decimal import Decimal, ROUND_HALF_UP
from core.db_manager import Product, Invoice, InvoiceItem, AuditLog
from core.auth_manager import AuthManager

TWO = Decimal("0.01")

def _money(v) -> float:
    return float(Decimal(str(v)).quantize(TWO, rounding=ROUND_HALF_UP))

class BillingManager:
    def __init__(self, session, auth: AuthManager):
        self.session = session
        self.auth = auth
        self.cart = []          # [{product, qty, discount_percent}]

    def add_item(self, product_id: int, qty: float, discount_percent: float = 0.0):
        p = self.session.get(Product, product_id)
        if not p:
            raise ValueError("Product not found")
        if qty <= 0:
            raise ValueError("Quantity must be positive")
        if p.stock_qty < qty:
            raise ValueError(f"Insufficient stock for {p.name} (available {p.stock_qty:g} {p.unit})")
        if not 0 <= discount_percent <= 100:
            raise ValueError("Discount must be 0-100%")
        self.cart.append({"product": p, "qty": qty, "discount_percent": discount_percent})

    def clear(self):
        self.cart = []

    def totals(self, invoice_discount: float = 0.0):
        subtotal = discount = tax = 0.0
        for line in self.cart:
            gross = line["product"].sale_price * line["qty"]
            line_disc = gross * line["discount_percent"] / 100
            net = gross - line_disc
            subtotal += gross
            discount += line_disc
            tax += net * line["product"].tax_percent / 100
        discount += subtotal * invoice_discount / 100
        total = subtotal - discount + tax
        return {"subtotal": _money(subtotal), "discount": _money(discount),
                "tax": _money(tax), "total": _money(total)}

    def checkout(self, invoice_discount: float = 0.0, customer_id: int | None = None,
                 paid: float = 0.0) -> Invoice:
        if not self.auth.can("billing"):
            raise PermissionError("Billing needs an active login")
        if not self.cart:
            raise ValueError("Cart is empty")
        t = self.totals(invoice_discount)
        number = f"INV-{self.session.query(Invoice).count() + 1:06d}"
        inv = Invoice(number=number, customer_id=customer_id,
                      subtotal=t["subtotal"], discount=t["discount"],
                      tax=t["tax"], total=t["total"], paid=_money(paid))
        self.session.add(inv)
        self.session.flush()  # get inv.id before items
        for line in self.cart:
            self.session.add(InvoiceItem(
                invoice_id=inv.id, product_id=line["product"].id,
                qty=line["qty"], unit_price=line["product"].sale_price,
                line_total=_money(line["product"].sale_price * line["qty"] *
                                  (1 - line["discount_percent"] / 100))))
            line["product"].stock_qty -= line["qty"]   # deduct stock atomically with the invoice
        self.auth.log("invoice", f"{number} total {t['total']}")
        self.session.commit()
        self.cart = []
        return inv

    def invoice_lines(self, invoice: Invoice):
        return (self.session.query(InvoiceItem, Product)
                .join(Product, InvoiceItem.product_id == Product.id)
                .filter(InvoiceItem.invoice_id == invoice.id).all())