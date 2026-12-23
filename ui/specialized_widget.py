"""Reusable specialised widgets shared by all 78 business apps."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QPushButton, QTableWidget,
    QTableWidgetItem, QLabel, QDoubleSpinBox, QComboBox, QHeaderView,
)

class SearchBar(QWidget):
    """Search box + callback; filters any table live."""

    def __init__(self, placeholder: str, on_search):
        super().__init__()
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        self.edit = QLineEdit()
        self.edit.setPlaceholderText(placeholder)
        self.edit.setClearButtonEnabled(True)
        self.edit.textChanged.connect(on_search)
        lay.addWidget(self.edit)

class CartWidget(QWidget):
    """POS cart: product picker, quantity, per-line discount, running total label."""

    def __init__(self, on_totals_changed=None):
        super().__init__()
        self.on_totals_changed = on_totals_changed
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)

        pick = QHBoxLayout()
        self.product = QComboBox()
        self.qty = QDoubleSpinBox()
        self.qty.setRange(0.01, 1_000_000)
        self.qty.setDecimals(2)
        self.disc = QDoubleSpinBox()
        self.disc.setRange(0, 100)
        self.disc.setSuffix(" %")
        add = QPushButton("Add to cart")
        add.clicked.connect(self._add_clicked)
        pick.addWidget(self.product, 2)
        pick.addWidget(self.qty, 1)
        pick.addWidget(self.disc, 1)
        pick.addWidget(add)
        lay.addLayout(pick)

        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["Product", "Qty", "Discount %", "Line total"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        lay.addWidget(self.table)

        self.total_label = QLabel("Rs 0.00")
        self.total_label.setStyleSheet("font-size:16px; font-weight:bold;")
        self.total_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        lay.addWidget(self.total_label)

    def set_products(self, products):
        self.product.clear()
        for p in products:
            self.product.addItem(f"{p.sku} — {p.name} (stock {p.stock_qty:g} {p.unit})", p.id)

    def _add_clicked(self):
        pid = self.product.currentData()
        if pid is None:
            return
        r = self.table.rowCount()
        self.table.insertRow(r)
        self.table.setItem(r, 0, QTableWidgetItem(self.product.currentText()))
        self.table.setItem(r, 1, QTableWidgetItem(f"{self.qty.value():g}"))
        self.table.setItem(r, 2, QTableWidgetItem(f"{self.disc.value():g}"))
        self.table.setItem(r, 3, QTableWidgetItem("—"))
        if self.on_totals_changed:
            self.on_totals_changed()

    def lines(self):
        out = []
        for r in range(self.table.rowCount()):
            out.append({
                "product_id": self.product.itemData(self.product.currentIndex()) if r == 0 else None,
                "qty": float(self.table.item(r, 1).text() or 1),
                "discount_percent": float(self.table.item(r, 2).text() or 0),
            })
        return out

    def clear(self):
        self.table.setRowCount(0)
        self.total_label.setText("Rs 0.00")