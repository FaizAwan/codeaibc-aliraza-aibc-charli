"""A4 tax invoices (ReportLab) and 80mm thermal receipts (ESC/POS text)."""
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet

def print_invoice_pdf(path: str, business: str, invoice, lines):
    """lines: [(product_name, qty, unit_price, line_total)]"""
    doc = SimpleDocTemplate(path, pagesize=A4, title=invoice.number)
    styles = getSampleStyleSheet()
    story = [
        Paragraph(business, styles["Title"]),
        Paragraph(f"Tax Invoice — {invoice.number}", styles["Heading2"]),
        Spacer(1, 4 * mm),
    ]
    rows = [["#", "Item", "Qty", "Unit price", "Total"]]
    for n, (name, qty, price, total) in enumerate(lines, 1):
        rows.append([str(n), name, f"{qty:g}", f"{price:,.2f}", f"{total:,.2f}"])
    rows += [["", "", "", "Subtotal", f"{invoice.subtotal:,.2f}"],
             ["", "", "", "Discount", f"-{invoice.discount:,.2f}"],
             ["", "", "", "Tax", f"{invoice.tax:,.2f}"],
             ["", "", "", "TOTAL (PKR)", f"{invoice.total:,.2f}"]]
    tbl = Table(rows, colWidths=[10 * mm, 70 * mm, 20 * mm, 35 * mm, 35 * mm])
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1b4332")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (3, -4), (-1, -1), "Helvetica-Bold"),
        ("BACKGROUND", (3, -1), (-1, -1), colors.HexColor("#d8f3dc")),
        ("GRID", (0, 0), (-1, -4), 0.5, colors.grey),
        ("ALIGN", (2, 0), (-1, -1), "RIGHT"),
    ]))
    story.append(tbl)
    doc.build(story)
    return path

def thermal_receipt(business: str, invoice, lines, width_chars: int = 42) -> str:
    """Plain-text 80mm receipt (send to an ESC/POS printer or print via notepad)."""
    def row(l, r):
        gap = max(1, width_chars - len(l) - len(r))
        return l + " " * gap + r
    sep = "-" * width_chars
    out = [business.center(width_chars), f"Receipt {invoice.number}".center(width_chars),
           sep, row("Item  Qty  Price", "Total"), sep]
    for name, qty, price, total in lines:
        out.append(row(f"{name[:18]} {qty:g}x{price:,.0f}", f"{total:,.0f}"))
    out += [sep, row("Subtotal", f"{invoice.subtotal:,.0f}"),
            row("Discount", f"-{invoice.discount:,.0f}"),
            row("Tax", f"{invoice.tax:,.0f}"),
            row("TOTAL PKR", f"{invoice.total:,.0f}"),
            sep, "Thank you!".center(width_chars), ""]
    return "\n".join(out)