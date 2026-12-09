import customtkinter as ctk
from tkinter import ttk

from controllers.analytics_controller import AnalyticsController
from widgets.sales_chart import SalesChartCard
from utils import events
from utils.theme import Theme


class AnalyticsView(ctk.CTkFrame):

    def __init__(self, master):

        super().__init__(master)

        self.controller = AnalyticsController()

        self.pack(fill="both", expand=True)

        self.build_ui()

        self.load_dashboard()

        self._refresh_job = self.after(
            60000,
            self.auto_refresh
        )

        events.subscribe(events.DATA_CHANGED, self.on_data_changed)

    def on_data_changed(self, *args, **kwargs):
        self.refresh()


    # -----------------------------------

    def build_ui(self):

        ctk.CTkLabel(

            self,

            text="Analytics Dashboard",

            font=Theme.PAGE_TITLE

        ).pack(

            pady=20

        )

        ctk.CTkButton(
            self,
            text="Refresh Dashboard",
            command=self.refresh
        ).pack(
            pady=10
        )

        cards = ctk.CTkFrame(self)

        cards.pack(

            fill="x",

            padx=20

        )

        self.products = ctk.CTkLabel(

            cards,

            text="Products : 0",

            font=("Segoe UI",18,"bold")

        )

        self.products.pack(

            side="left",

            padx=20,

            pady=20

        )

        self.sales = ctk.CTkLabel(

            cards,

            text="Sales : 0",

            font=("Segoe UI",18,"bold")

        )

        self.sales.pack(

            side="left",

            padx=20

        )

        self.inventory = ctk.CTkLabel(

            cards,

            text="Inventory : 0",

            font=("Segoe UI",18,"bold")

        )

        self.inventory.pack(

            side="left",

            padx=20

        )

        self.low_stock = ctk.CTkLabel(
           cards,
           text="Low Stock : 0",
           font=("Segoe UI",18,"bold")
        )

        self.low_stock.pack(
        side="left",
        padx=20
        )

        self.best_seller = ctk.CTkLabel(
           cards,
           text="Best Seller : -",
           font=("Segoe UI",18,"bold")
        )

        self.best_seller.pack(
        side="left",
        padx=20
        )

        # ---- Sales Trend chart ----

        self.sales_chart = SalesChartCard(self, title="Sales Trend", height=320)

        self.sales_chart.pack(
            fill="x",
            padx=20,
            pady=(10, 0)
        )

        self.table = ttk.Treeview(

            self,

            columns=(

                "Product",

                "Sold"

            ),

            show="headings",

            height=15

        )

        self.table.heading(

            "Product",

            text="Top Product"

        )

        self.table.heading(

            "Sold",

            text="Units Sold"

        )

        self.table.pack(

            fill="both",

            expand=True,

            padx=20,

            pady=20

        )
        style = ttk.Style()

        style.configure(
            "Treeview",
            rowheight=28
        )

        # ------------------------------------------------
    # LOAD DASHBOARD
    # ------------------------------------------------

    def load_dashboard(self):

        stats = self.controller.dashboard_stats()

        self.products.configure(
            text=f"Products : {stats['products']}"
        )

        self.sales.configure(
            text=f"Sales : Rs {stats['sales']:,.2f}"
        )

        self.inventory.configure(
            text=f"Inventory : Rs {stats['inventory_value']:,.2f}"
        )

        self.low_stock.configure(
            text=f"Low Stock : {stats['low_stock']}"
        )

        self.sales_chart.load(self.controller.monthly_sales())

        self.load_top_products()

    # ------------------------------------------------
    # TOP PRODUCTS
    # ------------------------------------------------

    def load_top_products(self):

        for row in self.table.get_children():

            self.table.delete(row)

        products = self.controller.top_products()

        if products:
            self.best_seller.configure(
                text=f"Best Seller : {products[0]['name']}"
            )
        else:
            self.best_seller.configure(text="Best Seller : -")

        for product in products:

            self.table.insert(

                "",

                "end",

                values=(

                    product["name"],

                    product["sold"]

                )

            )

    # ------------------------------------------------
    # REFRESH
    # ------------------------------------------------

    def refresh(self):

        self.load_dashboard()
        

    # ------------------------------------------------
    # AUTO REFRESH
    # ------------------------------------------------

    def auto_refresh(self):

        self.refresh()

        self._refresh_job = self.after(

            60000,

            self.auto_refresh

        )

    # ------------------------------------------------
    # DESTROY
    # ------------------------------------------------

    def destroy(self):

        events.unsubscribe(events.DATA_CHANGED, self.on_data_changed)

        if getattr(self, "_refresh_job", None) is not None:
            try:
                self.after_cancel(self._refresh_job)
            except Exception:
                pass

        self.controller.close()

        super().destroy()    