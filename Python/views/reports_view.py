import customtkinter as ctk
from tkinter import ttk, messagebox
from datetime import datetime, date

from controllers.report_controller import ReportController
from services.excel_service import export_treeview_to_excel
from services.pdf_service import export_treeview_to_pdf
from utils.theme import Theme
from widgets.stat_card import StatCard
from services.csv_service import export_treeview_to_csv
from widgets.toast import show_toast
from utils.helpers import resolve_reports_dir

# Maps the currently displayed report to the filename prefix requested
# for exports (e.g. Sales_Report_2026-08-04.xlsx).
REPORT_FILE_PREFIX = {
    "sales": "Sales_Report",
    "inventory": "Inventory_Report",
    "low_stock": "Low_Stock_Report",
}

# Export Excel/CSV/PDF buttons previously had no explicit width, so
# they auto-sized to their own text length ("Export Excel" ended up
# visibly wider than "Export CSV"/"Export PDF"). One shared width
# keeps all three visually identical.
EXPORT_BUTTON_WIDTH = 120


class ReportsView(ctk.CTkFrame):

    def __init__(self, master):

        super().__init__(master)

        self.controller = ReportController()

        self.current_report_type = "sales"

        self.current_report_dates = None

        self.current_summary = None

        self.pack(fill="both", expand=True)

        self.build_ui()


    def clear_table(self):

        for item in self.table.get_children():
            self.table.delete(item)


    def setup_columns(self, columns):

        self.table["columns"] = columns
        self.table["show"] = "headings"

        for col in columns:

            self.table.heading(col, text=col)

            self.table.column(
                col,
                width=120,
                 anchor="center"
            )        

    def build_ui(self):

        ctk.CTkLabel(

            self,

            text="Reports",

            font=Theme.PAGE_TITLE

        ).pack(

            anchor="w",
            padx=20,
            pady=(15, 10)

        )

        filters_row = ctk.CTkFrame(self)

        filters_row.pack(

            fill="x",

            padx=20,
            pady=(0, 10)

        )

        self.start = ctk.CTkEntry(

            filters_row,

            placeholder_text="YYYY-MM-DD"

        )

        self.start.pack(

            side="left",

            padx=(10, 10),
            pady=10

        )

        self.end = ctk.CTkEntry(

            filters_row,

            placeholder_text="YYYY-MM-DD"

        )

        self.end.pack(

            side="left"

        )

        ctk.CTkButton(
            filters_row,
            text="Today",
            width=70,
            fg_color="gray30",
            command=self.filter_today
        ).pack(side="left", padx=(10, 2))

        ctk.CTkButton(
            filters_row,
            text="This Month",
            width=90,
            fg_color="gray30",
            command=self.filter_this_month
        ).pack(side="left", padx=2)

        # ---- Second row: report-generation buttons (left) and
        # export buttons (right). Kept on their own row, separate
        # from the date filters above, since all ten controls in one
        # row structurally cannot fit inside the app's own minimum
        # window width (1200px) no matter how the individual button
        # widths are tuned - confirmed by reproducing the clipping at
        # exactly MIN_WIDTH before this fix.

        actions_row = ctk.CTkFrame(self)

        actions_row.pack(

            fill="x",

            padx=20,
            pady=(0, 10)

        )

        ctk.CTkButton(

            actions_row,

            text="Sales Report",

            width=140,

            command=self.sales_report

        ).pack(

            side="left",

            padx=(10, 8),
            pady=10

        )

        ctk.CTkButton(

            actions_row,

            text="Inventory Report",

            width=150,

            command=self.inventory_report

        ).pack(

            side="left",

            padx=8

        )

        ctk.CTkButton(

            actions_row,

            text="Low Stock",

            width=110,

            command=self.low_stock

        ).pack(

            side="left",

            padx=8

        )

        ctk.CTkButton(
            actions_row,
            text="Export PDF",
            width=EXPORT_BUTTON_WIDTH,
            command=self.export_pdf
        ).pack(side="right", padx=(0, 10))

        ctk.CTkButton(
            actions_row,
            text="Export CSV",
            width=EXPORT_BUTTON_WIDTH,
            command=self.export_csv
        ).pack(side="right", padx=8)

        ctk.CTkButton(
            actions_row,
            text="Export Excel",
            width=EXPORT_BUTTON_WIDTH,
            command=self.export_excel
        ).pack(side="right", padx=8)

        self.table = ttk.Treeview(

            self,

            show="headings"

        )

        # =====================================================
        # SUMMARY CARDS
        # =====================================================

        summary_row = ctk.CTkFrame(self, fg_color="transparent")

        summary_row.pack(fill="x", padx=20, pady=(12, 4))

        for i in range(4):
            summary_row.grid_columnconfigure(i, weight=1, uniform="reports_summary")

        self.revenue_card = StatCard(
            summary_row, "Revenue", "Rs 0.00",
            color=Theme.SUCCESS, icon="cash", width=1, height=132
        )
        self.revenue_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        self.invoices_card = StatCard(
            summary_row, "Invoices", "0",
            color=Theme.PRIMARY, icon="receipt", width=1, height=132
        )
        self.invoices_card.grid(row=0, column=1, sticky="nsew", padx=8)

        self.items_sold_card = StatCard(
            summary_row, "Items Sold", "0",
            color="#A78BFA", icon="box", width=1, height=132
        )
        self.items_sold_card.grid(row=0, column=2, sticky="nsew", padx=8)

        self.average_sale_card = StatCard(
            summary_row, "Average Sale", "Rs 0.00",
            color="#38BDF8", icon="trend_up", width=1, height=132
        )
        self.average_sale_card.grid(row=0, column=3, sticky="nsew", padx=(8, 0))

        self.table.pack(

            fill="both",

            expand=True,

            padx=20,

            pady=(0, 15)

        )

    # ---------------------------------------------------
    # QUICK DATE FILTERS
    # ---------------------------------------------------

    def filter_today(self):

        today = date.today().isoformat()

        self.start.delete(0, "end")
        self.start.insert(0, today)

        self.end.delete(0, "end")
        self.end.insert(0, today)

        self.sales_report()

    def filter_this_month(self):

        today = date.today()

        first_of_month = today.replace(day=1).isoformat()

        self.start.delete(0, "end")
        self.start.insert(0, first_of_month)

        self.end.delete(0, "end")
        self.end.insert(0, today.isoformat())

        self.sales_report()

    # ---------------------------------------------------
    # SALES REPORT
    # ---------------------------------------------------

    def sales_report(self):

        self.current_report_type = "sales"

        start = self.start.get().strip()
        end = self.end.get().strip()

        try:

            data = self.controller.sales_report(
                start,
                end
            )

            summary = self.controller.sales_summary(start, end)

        except ValueError as e:

            messagebox.showerror(
                "Invalid Dates",
                str(e)
            )
            return

        self.load_sales(data)

        self.current_report_dates = (start, end)

        self.current_summary = {
            "Revenue": f"Rs {summary['revenue']:,.2f}",
            "Invoices": summary["invoices"],
            "Items Sold": summary["items"],
        }

        average_sale = (
            summary["revenue"] / summary["invoices"]
            if summary["invoices"] else 0
        )

        self.revenue_card.set(f"Rs {summary['revenue']:,.2f}")
        self.invoices_card.set(summary["invoices"])
        self.items_sold_card.set(summary["items"])
        self.average_sale_card.set(f"Rs {average_sale:,.2f}")

    # ---------------------------------------------------
    # LOAD SALES TABLE
    # ---------------------------------------------------

    def load_sales(self, data):

        columns = (

            "Invoice",
            "Product",
            "Qty",
            "Price",
            "Total",
            "Payment",
            "Cashier",
            "Date"

        )

        self.clear_table()
        self.setup_columns(columns)

        for row in data:

            self.table.insert(

                "",

                "end",

                values=(

                    row["invoice_no"],
                    row["name"],
                    row["quantity"],
                    row["unit_price"],
                    row["total_price"],
                    row["payment_method"],
                    row["cashier"],
                    row["created_at"]

                )

            )
    # ---------------------------------------------------
    # INVENTORY REPORT
    # ---------------------------------------------------

    def inventory_report(self):

        self.current_report_type = "inventory"

        data = self.controller.inventory_report()

        total_quantity = sum((row["quantity"] or 0) for row in data)
        total_value = sum((row["value"] or 0) for row in data)

        self.current_summary = {
            "Total Products": len(data),
            "Total Quantity": total_quantity,
            "Total Value": f"Rs {total_value:,.2f}",
        }

        columns = (

            "SKU",
            "Name",
            "Brand",
            "Category",
            "Qty",
            "Purchase",
            "Selling",
            "Value"

        )

        self.clear_table()
        self.setup_columns(columns)

        for row in data:

            self.table.insert(

                "",

                "end",

                values=(

                    row["sku"],
                    row["name"],
                    row["brand"],
                    row["category"],
                    row["quantity"],
                    row["purchase_price"],
                    row["selling_price"],
                    row["value"]

                )

            )

    # ---------------------------------------------------
    # LOW STOCK REPORT
    # ---------------------------------------------------

    def low_stock(self):

        self.current_report_type = "low_stock"

        data = self.controller.low_stock()

        self.current_summary = {
            "Items Below Threshold": len(data),
        }

        columns = (

            "SKU",
            "Name",
            "Supplier",
            "Quantity",
            "Minimum"

        )

        self.clear_table()
        self.setup_columns(columns)

        for row in data:

            self.table.insert(

               "",

               "end",

                values=(

                    row["sku"],
                    row["name"],
                    row["company"],
                    row["quantity"],
                    row["minimum_stock"]

                )

            )

    # ---------------------------------------------------
    # EXPORT FILENAME
    # ---------------------------------------------------

    def _export_filename(self, extension):

        prefix = REPORT_FILE_PREFIX.get(self.current_report_type, "Report")

        if self.current_report_type == "sales" and self.current_report_dates:

            start, end = self.current_report_dates

            date_part = f"{start}_to_{end}" if start != end else start

        else:

            date_part = datetime.now().strftime("%Y-%m-%d")

        return f"{prefix}_{date_part}.{extension}"

    def _report_title(self):

        return {
            "sales": "Sales Report",
            "inventory": "Inventory Report",
            "low_stock": "Low Stock Report",
        }.get(self.current_report_type, "Report")

    def _report_period(self):

        if self.current_report_type == "sales" and self.current_report_dates:
            start, end = self.current_report_dates
            return f"{start} to {end}" if start != end else start

        return None

    def export_excel(self):

        if not self.table.get_children():

            messagebox.showwarning(
                "Nothing to Export",
                "Run a report first, then export it."
            )
            return

        try:

            export_treeview_to_excel(
                self.table,
                resolve_reports_dir(),
                filename=self._export_filename("xlsx"),
                report_title=self._report_title(),
                period=self._report_period(),
                summary=self.current_summary
            )

            show_toast(self, "Export successful.", kind="success")

        except Exception as e:

            messagebox.showerror(
                "Export Failed",
                str(e)
            )

    def export_csv(self):

        if not self.table.get_children():

            messagebox.showwarning(
                "Nothing to Export",
                "Run a report first, then export it."
            )
            return

        try:

            export_treeview_to_csv(
                self.table,
                resolve_reports_dir(),
                filename=self._export_filename("csv")
            )

            show_toast(self, "Export successful.", kind="success")

        except Exception as e:

            messagebox.showerror(
                "Export Failed",
                str(e)
            )

    def export_pdf(self):

        if not self.table.get_children():

            messagebox.showwarning(
                "Nothing to Export",
                "Run a report first, then export it."
            )
            return

        try:

            export_treeview_to_pdf(
                self.table,
                resolve_reports_dir(),
                filename=self._export_filename("pdf"),
                title=self._report_title(),
                period=self._report_period(),
                summary=self.current_summary
            )

            show_toast(self, "Export successful.", kind="success")

        except Exception as e:

            messagebox.showerror(
                "Export Failed",
                str(e)
            )

    def destroy(self):

        self.controller.close()

        super().destroy()