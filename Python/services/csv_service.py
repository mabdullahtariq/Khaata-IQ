"""
CSV export service - the third export format alongside Excel and PDF.

Deliberately stays plain, unstyled raw data (headers + rows, nothing
else) - no company header, no summary block, no formatting. This is
what makes it suitable for feeding into Power BI, a SQL import, or
Excel's own "Import Data" feature, none of which want a human-readable
report layout mixed into the data. For an actual formatted business
report, see excel_service.py instead.
"""

import csv
from datetime import datetime
from pathlib import Path


def export_treeview_to_csv(treeview, export_dir, filename=None):
    """
    Export the rows currently displayed in a ttk.Treeview to a .csv
    file inside export_dir. Returns the full path of the file written.
    """

    export_dir = Path(export_dir)
    export_dir.mkdir(exist_ok=True)

    columns = treeview["columns"]

    headers = [treeview.heading(col)["text"] or col for col in columns]

    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"KhaataIQ_Report_{timestamp}.csv"

    filepath = export_dir / filename

    with open(filepath, "w", newline="", encoding="utf-8") as f:

        writer = csv.writer(f)
        writer.writerow(headers)

        for item_id in treeview.get_children():
            writer.writerow(treeview.item(item_id)["values"])

    return str(filepath)
