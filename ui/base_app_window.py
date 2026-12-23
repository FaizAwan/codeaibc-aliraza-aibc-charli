"""PySide6 app shell: light/dark mode, PKR formatting, English/Urdu labels, Matplotlib chart slot."""
import os
import matplotlib
matplotlib.use("QtAgg")
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QComboBox, QLabel,
    QTableWidget, QTableWidgetItem, QStatusBar, QPushButton, QFileDialog, QMessageBox,
)

DARK = """
QWidget { background:#0f172a; color:#e2e8f0; }
QTableWidget { gridline-color:#334155; }
QPushButton { background:#1b4332; color:white; border-radius:6px; padding:6px 14px; }
QComboBox, QTableWidget { background:#1e293b; }
"""
LIGHT = """
QWidget { background:#f8f9fa; color:#1e293b; }
QPushButton { background:#1b4332; color:white; border-radius:6px; padding:6px 14px; }
"""

LABELS = {   # bilingual labels: key -> (English, Urdu)
    "theme": ("Theme", "تھیم"), "export_pdf": ("Export PDF", "پی ڈی ایف محفوظ کریں"),
    "export_xlsx": ("Export Excel", "ایکسل محفوظ کریں"), "chart": ("Sales chart", "فروخت چارٹ"),
}

def pkr(amount: float) -> str:
    return f"Rs {amount:,.2f}"

class BaseAppWindow(QMainWindow):
    """Every business app inherits this: theme switch, bilingual labels, table, chart, exports."""

    def __init__(self, title: str, session, auth, language: str = "English"):
        super().__init__()
        self.session, self.auth, self.language = session, auth, language
        self.setWindowTitle(f"{title} — Enterprise Suite")
        self.resize(1100, 700)
        self.setFont(QFont("Segoe UI", 10))
        self._dark = False

        central = QWidget()
        root = QVBoxLayout(central)
        bar = QHBoxLayout()
        self.theme_btn = QPushButton(self.tr_l("theme"))
        self.theme_btn.clicked.connect(self.toggle_theme)
        bar.addWidget(self.theme_btn)
        bar.addStretch(1)
        root.addLayout(bar)

        self.table = QTableWidget(0, 4)
        root.addWidget(self.table, 2)

        self.figure = Figure(figsize=(5, 2.4))
        self.canvas = FigureCanvasQTAgg(self.figure)
        root.addWidget(self.canvas, 1)

        actions = QHBoxLayout()
        self.pdf_btn = QPushButton(self.tr_l("export_pdf"))
        self.xlsx_btn = QPushButton(self.tr_l("export_xlsx"))
        self.pdf_btn.clicked.connect(self.export_pdf)
        self.xlsx_btn.clicked.connect(self.export_excel)
        actions.addWidget(self.pdf_btn)
        actions.addWidget(self.xlsx_btn)
        actions.addStretch(1)
        root.addLayout(actions)

        self.setCentralWidget(central)
        self.setStatusBar(QStatusBar())
        self.apply_theme(False)

    def tr_l(self, key: str) -> str:
        en, ur = LABELS[key]
        return ur if self.language == "Urdu" else en

    def set_language(self, language: str):
        self.language = language
        self.theme_btn.setText(self.tr_l("theme"))
        self.pdf_btn.setText(self.tr_l("export_pdf"))
        self.xlsx_btn.setText(self.tr_l("export_xlsx"))

    def apply_theme(self, dark: bool):
        self._dark = dark
        self.setStyleSheet(DARK if dark else LIGHT)

    def toggle_theme(self):
        self.apply_theme(not self._dark)

    def fill_table(self, headers, rows):
        self.table.setRowCount(len(rows))
        self.table.setColumnCount(len(headers))
        self.table.setHorizontalHeaderLabels(headers)
        for r, row in enumerate(rows):
            for c, value in enumerate(row):
                self.table.setItem(r, c, QTableWidgetItem(str(value)))
        self.table.resizeColumnsToContents()

    def draw_chart(self, labels, values, title: str = "Sales"):
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        ax.bar(labels, values, color="#2d6a4f")
        ax.set_title(title)
        ax.tick_params(axis="x", rotation=30)
        self.figure.tight_layout()
        self.canvas.draw_idle()

    def export_pdf(self):
        from core import report_manager
        path, _ = QFileDialog.getSaveFileName(self, "Save PDF", "report.pdf", "PDF (*.pdf)")
        if path:
            report_manager.export_pdf(self.session, path, self.windowTitle())
            self.statusBar().showMessage(f"PDF saved: {path}")

    def export_excel(self):
        from core import report_manager
        path, _ = QFileDialog.getSaveFileName(self, "Save Excel", "report.xlsx", "Excel (*.xlsx)")
        if path:
            report_manager.export_excel(self.session, path)
            self.statusBar().showMessage(f"Excel saved: {path}")

    def confirm(self, title: str, message: str) -> bool:
        return QMessageBox.question(self, title, message) == QMessageBox.Yes