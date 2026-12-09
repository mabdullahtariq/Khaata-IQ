import customtkinter as ctk

from widgets.sidebar import Sidebar
from widgets.navbar import Navbar
from widgets.stat_card import StatCard
from widgets.sales_chart import SalesChartCard
from widgets.activity_feed import ActivityFeed
from widgets.top_products_list import TopProductsList

from controllers.dashboard_controller import DashboardController
from controllers.analytics_controller import AnalyticsController

from utils.theme import Theme
from utils import events


class DashboardView(ctk.CTkFrame):

    def __init__(

        self,

        master,

        user,

        on_logout=None

    ):

        super().__init__(

            master,

            fg_color=Theme.BG

        )

        self.user=user

        self.on_logout=on_logout

        self.controller=DashboardController()

        self.current_page = "Dashboard"

        self.pack(fill="both",expand=True)

        self.build()

        events.subscribe(events.DATA_CHANGED, self.on_data_changed)

    def on_data_changed(self, *args, **kwargs):
        """
        Fired whenever a product/stock/sale write happens anywhere in
        the app. Only actually rebuilds the page if Dashboard is the
        one currently on screen - otherwise this would yank the user
        back to Dashboard while they're on, say, Products.
        """

        if self.current_page == "Dashboard":
            self.dashboard()

    def destroy(self):

        events.unsubscribe(events.DATA_CHANGED, self.on_data_changed)

        self.controller.close()

        super().destroy()

    def build(self):

        self.sidebar=Sidebar(

            self,

            self.change_page

        )

        self.sidebar.pack(

            side="left",

            fill="y"

        )

        right=ctk.CTkFrame(

            self,

            fg_color="transparent"

        )

        right.pack(

            side="left",

            fill="both",

            expand=True

        )

        self.navbar=Navbar(

            right,

            "Dashboard",

            on_logout=self.on_logout

        )

        self.navbar.set_user(

            self.user["full_name"]

        )

        self.navbar.pack(fill="x")

        # Scrollable content area - keeps every page (not just the
        # dashboard) usable on smaller windows, with a themed scrollbar
        # instead of clipped/overflowing content.
        self.page=ctk.CTkScrollableFrame(

            right,

            fg_color="transparent",
            scrollbar_button_color=Theme.CARD_HOVER,
            scrollbar_button_hover_color=Theme.PRIMARY

        )

        self.page.pack(

            fill="both",

            expand=True,

            padx=Theme.SPACE_6,

            pady=(0, Theme.SPACE_6)

        )

        self.sidebar.highlight("Dashboard")

        self.dashboard()

    # =====================================================
    # DASHBOARD PAGE
    # =====================================================

    def dashboard(self):

        for w in self.page.winfo_children():

            w.destroy()

        self.navbar.set_title("Dashboard")

        analytics = AnalyticsController()

        try:
            revenue_today = self.controller.revenue_today()
            orders_today = self.controller.orders_today()
            total_products = self.controller.total_products()
            inventory_value = self.controller.inventory_value()
            low_stock = self.controller.low_stock()

            monthly_sales = analytics.monthly_sales()
            top_products = analytics.top_products()
            recent_activity = self.controller.recent_activity(6)
        finally:
            analytics.close()

        # ---- Hero stat row ----

        stats = ctk.CTkFrame(self.page, fg_color="transparent")
        stats.pack(fill="x", pady=(Theme.SPACE_2, 0))

        for i in range(5):
            stats.grid_columnconfigure(i, weight=1, uniform="stats")

        StatCard(
            stats, "Revenue Today", f"Rs {revenue_today:,.0f}",
            color=Theme.SUCCESS, icon="cash", width=1, height=132
        ).grid(row=0, column=0, sticky="nsew", padx=(0, Theme.SPACE_3))

        StatCard(
            stats, "Today's Orders", f"{orders_today}",
            color=Theme.PRIMARY, icon="cart", width=1, height=132
        ).grid(row=0, column=1, sticky="nsew", padx=Theme.SPACE_3)

        StatCard(
            stats, "Products", f"{total_products}",
            color="#A78BFA", icon="box", width=1, height=132
        ).grid(row=0, column=2, sticky="nsew", padx=Theme.SPACE_3)

        StatCard(
            stats, "Inventory Value", f"Rs {inventory_value:,.0f}",
            color="#38BDF8", icon="layers", width=1, height=132
        ).grid(row=0, column=3, sticky="nsew", padx=Theme.SPACE_3)

        StatCard(
            stats, "Low Stock", f"{low_stock}",
            color=Theme.DANGER if low_stock else Theme.SUCCESS,
            icon="warning", width=1, height=132
        ).grid(row=0, column=4, sticky="nsew", padx=(Theme.SPACE_3, 0))

        # ---- Monthly Sales + Recent Activity ----

        middle = ctk.CTkFrame(self.page, fg_color="transparent")
        middle.pack(fill="both", expand=True, pady=Theme.SPACE_5)

        middle.grid_columnconfigure(0, weight=2, uniform="mid")
        middle.grid_columnconfigure(1, weight=1, uniform="mid")
        middle.grid_rowconfigure(0, weight=1)

        chart_card = SalesChartCard(middle)
        chart_card.grid(row=0, column=0, sticky="nsew", padx=(0, Theme.SPACE_3))
        chart_card.load(monthly_sales)

        activity_card = ActivityFeed(middle)
        activity_card.grid(row=0, column=1, sticky="nsew", padx=(Theme.SPACE_3, 0))
        activity_card.load(recent_activity)

        # ---- Best Selling Products ----

        bottom = ctk.CTkFrame(self.page, fg_color="transparent")
        bottom.pack(fill="both", expand=True)

        top_products_card = TopProductsList(bottom)
        top_products_card.pack(fill="both", expand=True)
        top_products_card.load(top_products)

    def change_page(self, page):

       self.current_page = page

       self.sidebar.highlight(page)
       self.navbar.set_title(page)

       for widget in self.page.winfo_children():
        widget.destroy()

       if page == "Dashboard":
        self.dashboard()
        return

       # -----------------------------
       # Lazy imports
       # -----------------------------

       if page == "Products":

        from views.products_view import ProductsView

        ProductsView(self.page)

        return

       if page == "Categories":
        from views.categories_view import CategoriesView
        CategoriesView(self.page)
        return

       if page == "Suppliers":
        from views.suppliers_view import SuppliersView
        SuppliersView(self.page)
        return

       if page == "Inventory":
        from views.inventory_view import InventoryView
        InventoryView(self.page)
        return

       if page == "RFID":
        from views.rfid_view import RFIDView
        RFIDView(self.page)
        return

       if page == "POS":
        from views.pos_view import POSView
        POSView(self.page)
        return

       if page == "Analytics":
        from views.analytics_view import AnalyticsView
        AnalyticsView(self.page)
        return

       if page == "Reports":
        from views.reports_view import ReportsView
        ReportsView(self.page)
        return

       if page == "Settings":
        from views.settings_view import SettingsView
        SettingsView(self.page)
        return

       ctk.CTkLabel(
        self.page,
        text=f"{page}\nNot Implemented",
        font=Theme.TITLE
       ).pack(expand=True)
