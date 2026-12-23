"""Dashboard summaries + Excel (OpenPyXL) and PDF (ReportLab) exports."""
from datetime import datetime
from core.db_manager import Product, Invoice, InvoiceItem, AuditLog

def dashboard_summary(session) -> dict:
    products = session.query(Product).filter_by(active=True).all()
    invoices = session.query(Invoice).all()
    revenue = sum(i.total for i in invoices)
    receivable = sum(max(0.0, i.total - i.paid) for i in invoices)
    return {
        "products": len(products),
        "invoices": len(invoices),
        "revenue_pkr": round(revenue, 2),
        "receivable_pkr": round(receivable, 2),
        "low_stock": [p.name for p in products if p.stock_qty <= p.reorder_level],
        "top_products": _top_products(session),
        "recent_audit": session.query(AuditLog).order_by(AuditLog.id.desc()).limit(10).all(),
    }

def _top_products(session, n=5):
    rows = (session.query(InvoiceItem.product_id, InvoiceItem.qty)
            .order_by(InvoiceItem.id.desc()).limit(500).all())
    totals: dict[int, float] = {}
    for pid, qty in rows:
        totals[pid] = totals.get(pid, 0) + qty
    out = []
    for pid, qty in sorted(totals.items(), key=lambda kv: -kv[1])[:n]:
        p = session.get(Product, pid)
        if p:
            out.append((p.name, qty))
    return out

def export_excel(session, path: str):
    from openpyxl import Workbook
    wb = Workbook()
    ws = wb.active
    ws.title = "Products"
    ws.append(["SKU", "Name", "Unit", "Cost", "Sale price", "Tax %", "Stock", "Reorder"])
    for p in session.query(Product).all():
        ws.append([p.sku, p.name, p.unit, p.cost_price, p.sale_price,
                   p.tax_percent, p.stock_qty, p.reorder_level])
    ws2 = wb.create_sheet("Invoices")
    ws2.append(["Number", "Date", "Subtotal", "Discount", "Tax", "Total", "Paid"])
    for i in session.query(Invoice).all():
        ws2.append([i.number, i.created_at.strftime("%Y-%m-%d"),
                    i.subtotal, i.discount, i.tax, i.total, i.paid])
    wb.save(path)
    return path

def export_pdf(session, path: str, title: str = "Business report"):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    from reportlab.lib import colors
    s = dashboard_summary(session)
    doc = SimpleDocTemplate(path, pagesize=A4, title=title)
    story = [Paragraph(title, style := __import__("reportlab.lib.styles", fromlist=["styles"]).getSampleStyleSheet()["Heading1"]),
             Spacer(1, 6 * mm),
             Paragraph(f"Generated {datetime.now():%d %b %Y %H:%M} — figures in PKR", style["Normal"]),
             Spacer(1, 6 * mm)]
    data = [["Metric", "Value"],
            ["Products", str(s["products"])],
            ["Invoices", str(s["invoices"])],
            ["Revenue (PKR)", f"{s['revenue_pkr']:,.2f}"],
            ["Receivable (PKR)", f"{s['receivable_pkr']:,.2f}"]]
    tbl = Table(data, colWidths=[60 * mm, 60 * mm])
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1b4332")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
    ]))
    story.append(tbl)
    if s["low_stock"]:
        story += [Spacer(1, 6 * mm), Paragraph("Low stock alerts", style["Heading2"]),
                  Paragraph(", ".join(s["low_stock"]), style["Normal"])]
    doc.build(story)
    return path