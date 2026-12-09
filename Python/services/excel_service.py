"""
Excel export service.

Produces an actual business report, not just a raw data dump -
company header, report title/period, a summary block, then the
formatted data table. For a plain, unstyled data dump suitable for
importing elsewhere, see csv_service.py instead; the two are
intentionally different now (see csv_service.py's docstring).
"""

import re
from datetime import datetime
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

from utils.helpers import get_company_info

# Column headers containing any of these words get real numeric
# currency formatting in Excel (not just a "Rs " prefixed string),
# so a business owner can actually sum/analyze them in the sheet.
_MONEY_HEADER_HINTS = (
    "price", "total", "revenue", "value", "cost", "amount", "profit"
)

_MONEY_PATTERN = re.compile(r"^\s*(?:Rs\.?\s*)?(-?[\d,]+\.?\d*)\s*$", re.IGNORECASE)


def _parse_money(value):
    """Converts a displayed money value - "Rs 1,234.56", "1234.56",
    or a plain "1234" - into a float for proper Excel currency
    formatting. Returns None if the value doesn't look numeric at all
    (e.g. it's actually text), so non-money cells in a "money" column
    are left untouched rather than mangled."""

    match = _MONEY_PATTERN.match(str(value))

    if not match:
        return None

    try:
        return float(match.group(1).replace(",", ""))
    except ValueError:
        return None


def export_treeview_to_excel(
    treeview,
    export_dir,
    filename=None,
    report_title="Khaata IQ Report",
    period=None,
    summary=None
):
    """
    Export the rows currently displayed in a ttk.Treeview to a
    formatted, business-ready .xlsx workbook. Returns the full path
    of the file written.

    report_title: e.g. "Sales Report", "Inventory Report"
    period: e.g. "2026-08-01 to 2026-08-07" - omitted if None
    summary: optional dict of {label: display value}, e.g.
             {"Revenue": "Rs 44,800.00", "Invoices": "12"}
    """

    export_dir = Path(export_dir)
    export_dir.mkdir(exist_ok=True)

    columns = treeview["columns"]
    headers = [treeview.heading(col)["text"] or col for col in columns]

    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"KhaataIQ_Report_{timestamp}.xlsx"

    filepath = export_dir / filename

    company = get_company_info()

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = report_title[:31] or "Report"  # Excel sheet-name length limit

    primary_fill = PatternFill(start_color="2563EB", end_color="2563EB", fill_type="solid")
    white_bold = Font(bold=True, color="FFFFFF")
    title_font = Font(bold=True, size=16, color="111827")
    subtitle_font = Font(size=10, color="6B7280")
    summary_label_font = Font(bold=True, size=10, color="374151")

    row = 1

    def write_line(text, font=None, merge_across=None):
        nonlocal row
        cell = sheet.cell(row=row, column=1, value=text)
        if font:
            cell.font = font
        if merge_across:
            sheet.merge_cells(
                start_row=row, start_column=1, end_row=row, end_column=merge_across
            )
        row += 1

    # ---- Business header ----

    last_col = max(len(headers), 4)

    write_line(company["name"], font=title_font, merge_across=last_col)

    if company["address"] or company["phone"]:
        contact = "  |  ".join(filter(None, [company["address"], company["phone"]]))
        write_line(contact, font=subtitle_font, merge_across=last_col)

    write_line(report_title, font=Font(bold=True, size=13, color="2563EB"), merge_across=last_col)

    write_line(
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        font=subtitle_font, merge_across=last_col
    )

    if period:
        write_line(f"Period: {period}", font=subtitle_font, merge_across=last_col)

    row += 1  # blank spacer row

    # ---- Summary block ----

    if summary:
        for label, value in summary.items():
            cell_label = sheet.cell(row=row, column=1, value=f"{label}:")
            cell_label.font = summary_label_font

            cell_value = sheet.cell(row=row, column=2, value=value)
            cell_value.font = Font(bold=True, size=11)

            row += 1

        row += 1  # blank spacer row

    # ---- Data table ----

    header_row = row

    for col_index, header in enumerate(headers, start=1):
        cell = sheet.cell(row=header_row, column=col_index, value=header)
        cell.font = white_bold
        cell.fill = primary_fill
        cell.alignment = Alignment(horizontal="center")

    money_columns = {
        i for i, h in enumerate(headers, start=1)
        if any(hint in h.lower() for hint in _MONEY_HEADER_HINTS)
    }

    data_row = header_row + 1

    for item_id in treeview.get_children():
        values = treeview.item(item_id)["values"]

        for col_index, value in enumerate(values, start=1):

            money_value = (
                _parse_money(value) if col_index in money_columns else None
            )

            if money_value is not None:
                cell = sheet.cell(row=data_row, column=col_index, value=money_value)
                cell.number_format = '"Rs"#,##0.00'
            else:
                sheet.cell(row=data_row, column=col_index, value=value)

        data_row += 1

    last_data_row = max(data_row - 1, header_row)

    # Freeze everything above and including the table header row, so
    # column names stay visible while scrolling a long report.
    sheet.freeze_panes = sheet.cell(row=header_row + 1, column=1).coordinate

    # Enables Excel's built-in filter dropdowns on the table header.
    last_col_letter = get_column_letter(len(headers))
    sheet.auto_filter.ref = f"A{header_row}:{last_col_letter}{last_data_row}"

    for col_index, header in enumerate(headers, start=1):
        letter = get_column_letter(col_index)
        sheet.column_dimensions[letter].width = max(14, len(str(header)) + 4)

    workbook.save(filepath)

    return str(filepath)
