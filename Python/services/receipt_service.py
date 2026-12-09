"""
POS receipt/invoice generation.

Produces a compact, itemized PDF receipt for a completed sale -
business header (from Settings, if configured), invoice number, date,
one line per product, and totals. Saved to the project-level Exports/Receipts/ folder.
"""

from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import A5
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_RIGHT

from utils.helpers import resolve_receipts_dir, get_company_info


def generate_receipt(invoice_no, items, payment_method="Cash", cashier="Admin"):
    """
    items: list of dicts with keys name, sku, qty, price, total
    Returns the path of the generated PDF.
    """

    receipts_dir = resolve_receipts_dir()

    filepath = receipts_dir / f"Receipt_{invoice_no}.pdf"

    company = get_company_info()

    styles = getSampleStyleSheet()

    center_style = ParagraphStyle(
        "Center", parent=styles["Normal"], alignment=TA_CENTER
    )
    right_style = ParagraphStyle(
        "Right", parent=styles["Normal"], alignment=TA_RIGHT
    )

    doc = SimpleDocTemplate(
        str(filepath),
        pagesize=A5,
        leftMargin=1.2 * cm,
        rightMargin=1.2 * cm,
        topMargin=1 * cm,
        bottomMargin=1 * cm
    )

    elements = []

    elements.append(Paragraph(f"<b>{company['name']}</b>", styles["Title"]))

    for line in (company["address"], company["phone"], company["email"]):
        if line:
            elements.append(Paragraph(line, center_style))

    elements.append(Spacer(1, 10))

    now = datetime.now().strftime("%Y-%m-%d %H:%M")

    elements.append(Paragraph(f"Invoice: <b>{invoice_no}</b>", styles["Normal"]))
    elements.append(Paragraph(f"Date: {now}", styles["Normal"]))
    elements.append(Paragraph(f"Cashier: {cashier}", styles["Normal"]))
    elements.append(Spacer(1, 10))

    table_data = [["Item", "Qty", "Price", "Total"]]

    grand_total = 0

    for item in items:
        table_data.append([
            item["name"],
            str(item["qty"]),
            f"{item['price']:,.2f}",
            f"{item['total']:,.2f}",
        ])
        grand_total += item["total"]

    table = Table(table_data, colWidths=[6 * cm, 1.5 * cm, 2.2 * cm, 2.3 * cm])

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2563EB")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F3F4F6")]),
    ]))

    elements.append(table)
    elements.append(Spacer(1, 8))

    elements.append(Paragraph(
        f"<b>Grand Total: Rs {grand_total:,.2f}</b>", right_style
    ))
    elements.append(Paragraph(f"Payment: {payment_method}", right_style))

    elements.append(Spacer(1, 16))
    elements.append(Paragraph("Thank you for shopping with us!", center_style))

    doc.build(elements)

    return filepath
