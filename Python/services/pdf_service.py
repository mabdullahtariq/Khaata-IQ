"""
PDF export service.

Produces a proper business report: company header (from Settings),
report title/period, a summary block, page numbers, then the data
table. Report logic itself is untouched - this only changes how the
already-computed table/summary data is laid out on the page.
"""

from datetime import datetime
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape, A4
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

from utils.helpers import get_company_info


def _draw_page_number(canvas, doc):
    """Adds "Page N" to the bottom-right of every page - registered
    as a reportlab page callback, so it runs once per page
    automatically regardless of how many pages the report spans."""

    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#6B7280"))
    canvas.drawRightString(
        doc.pagesize[0] - 1 * cm,
        0.6 * cm,
        f"Page {doc.page}"
    )
    canvas.restoreState()


def export_treeview_to_pdf(
    treeview,
    export_dir,
    filename=None,
    title="Khaata IQ Report",
    period=None,
    summary=None
):
    """
    Export the rows currently displayed in a ttk.Treeview to a
    formatted, business-ready .pdf file. Returns the full path of the
    file written.

    period: e.g. "2026-08-01 to 2026-08-07" - omitted if None
    summary: optional dict of {label: display value}, e.g.
             {"Revenue": "Rs 44,800.00", "Invoices": "12"}
    """

    export_dir = Path(export_dir)
    export_dir.mkdir(exist_ok=True)

    columns = treeview["columns"]

    headers = [treeview.heading(col)["text"] or col for col in columns]

    rows = [
        treeview.item(item_id)["values"]
        for item_id in treeview.get_children()
    ]

    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"KhaataIQ_Report_{timestamp}.pdf"

    filepath = export_dir / filename

    company = get_company_info()

    doc = SimpleDocTemplate(
        str(filepath),
        pagesize=landscape(A4),
        leftMargin=1.2 * cm,
        rightMargin=1.2 * cm,
        topMargin=1 * cm,
        bottomMargin=1.2 * cm
    )

    styles = getSampleStyleSheet()

    company_style = ParagraphStyle(
        "Company", parent=styles["Title"], fontSize=18, spaceAfter=2
    )
    contact_style = ParagraphStyle(
        "Contact", parent=styles["Normal"], fontSize=9,
        textColor=colors.HexColor("#6B7280")
    )
    title_style = ParagraphStyle(
        "ReportTitle", parent=styles["Normal"], fontSize=14,
        textColor=colors.HexColor("#2563EB"), spaceBefore=10, spaceAfter=4,
        leading=18, fontName="Helvetica-Bold"
    )
    meta_style = ParagraphStyle(
        "Meta", parent=styles["Normal"], fontSize=9,
        textColor=colors.HexColor("#6B7280")
    )

    elements = []

    # ---- Business header ----

    elements.append(Paragraph(company["name"], company_style))

    contact = "  |  ".join(filter(None, [company["address"], company["phone"]]))
    if contact:
        elements.append(Paragraph(contact, contact_style))

    elements.append(Paragraph(title, title_style))
    elements.append(Paragraph(
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}", meta_style
    ))

    if period:
        elements.append(Paragraph(f"Period: {period}", meta_style))

    elements.append(Spacer(1, 10))

    # ---- Summary block ----

    if summary:

        summary_data = [
            [f"{label}", str(value)] for label, value in summary.items()
        ]

        summary_table = Table(summary_data, colWidths=[3.2 * cm, 4 * cm])

        summary_table.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (0, -1), "Helvetica"),
            ("FONTNAME", (1, 0), (1, -1), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 10),
            ("TEXTCOLOR", (0, 0), (0, -1), colors.HexColor("#374151")),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
        ]))

        elements.append(summary_table)
        elements.append(Spacer(1, 14))

    # ---- Data table ----

    table_data = [headers] + [[str(v) for v in row] for row in rows]

    table = Table(table_data, repeatRows=1)

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2563EB")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D1D5DB")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F3F4F6")]),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))

    elements.append(table)

    doc.build(
        elements,
        onFirstPage=_draw_page_number,
        onLaterPages=_draw_page_number
    )

    return str(filepath)
