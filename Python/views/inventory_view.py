import customtkinter as ctk
from tkinter import ttk, messagebox

from controllers.inventory_controller import InventoryController
from controllers.product_controller import ProductController
from widgets.stock_dialog import StockDialog
from widgets.product_picker_dialog import ProductPickerDialog
from widgets.toast import show_toast
from utils.theme import Theme


class InventoryView(ctk.CTkFrame):

    def __init__(self, master):

        super().__init__(master)

        self.controller = InventoryController()

        self.pack(fill="both", expand=True)

        self.build_ui()

        self.load_transactions()

    # --------------------------------------------------

    def build_ui(self):

        self.grid_rowconfigure(2, weight=1)

        self.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(

            self,

            text="Inventory",

            font=Theme.PAGE_TITLE

        ).grid(

            row=0,

            column=0,

            sticky="w",

            padx=20,

            pady=20

        )

        toolbar = ctk.CTkFrame(self)

        toolbar.grid(

            row=1,

            column=0,

            sticky="ew",

            padx=20

        )

        ctk.CTkButton(

            toolbar,

            text="Stock In",

            command=self.stock_in

        ).pack(

            side="left",

            padx=5,

            pady=10

        )

        ctk.CTkButton(

            toolbar,

            text="Stock Out",

            command=self.stock_out

        ).pack(

            side="left",

            padx=5

        )

        ctk.CTkButton(

            toolbar,

            text="Low Stock",

            command=self.show_low_stock

        ).pack(

            side="left",

            padx=5

        )

        ctk.CTkButton(

            toolbar,

            text="Refresh",

            command=self.load_transactions

        ).pack(

            side="right",

            padx=10

        )

        self.table = ttk.Treeview(

            self,

            columns=(

                "ID",

                "Product",

                "SKU",

                "Type",

                "Qty",

                "Previous",

                "New",

                "Date"

            ),

            show="headings",

            height=20

        )

        for col in (

            "ID",

            "Product",

            "SKU",

            "Type",

            "Qty",

            "Previous",

            "New",

            "Date"

        ):

            self.table.heading(

                col,

                text=col

            )

            self.table.column(

                col,

                width=120,

                anchor="center"

            )

        self.table.grid(

            row=2,

            column=0,

            sticky="nsew",

            padx=20,

            pady=20

        )
        # --------------------------------------------------
    # LOAD TRANSACTIONS
    # --------------------------------------------------

    def load_transactions(self):

        for row in self.table.get_children():

            self.table.delete(row)

        transactions = self.controller.get_transactions()

        for tx in transactions:

            self.table.insert(

                "",

                "end",

                values=(

                    tx["id"],

                    tx["product_name"],

                    tx["sku"],

                    tx["transaction_type"],

                    tx["quantity"],

                    tx["previous_quantity"],

                    tx["new_quantity"],

                    tx["created_at"]

                )

            )

    # --------------------------------------------------
    # SELECT PRODUCT
    # --------------------------------------------------

    def pick_product(self, on_select):
        """
        Opens a searchable product picker and calls on_select(product)
        once the user actually chooses one. Replaces the old
        select_product(), which always silently used products[0].
        """

        controller = ProductController()

        products = controller.get_all_products()

        controller.close()

        if not products:

            messagebox.showwarning(

                "No Products",

                "Please add products first."

            )

            return

        ProductPickerDialog(
            self,
            products,
            on_select=on_select
        )

    # --------------------------------------------------
    # STOCK IN
    # --------------------------------------------------

    def stock_in(self):

        self.pick_product(self.open_stock_in_dialog)

    def open_stock_in_dialog(self, product):

        StockDialog(

            self,

            "Stock In",

            lambda qty, remarks: self.confirm_stock_in(

                product,

                qty,

                remarks

            ),

            product.name

        )

    def confirm_stock_in(

        self,

        product,

        quantity,

        remarks

    ):

        try:

            self.controller.stock_in(

                product.id,

                quantity,

                remarks

            )

            self.load_transactions()

            show_toast(
                self,
                f"Stock In: +{quantity} {product.name}",
                kind="success"
            )

        except Exception as e:

            messagebox.showerror(

                "Error",

                str(e)

            )

    # --------------------------------------------------
    # STOCK OUT
    # --------------------------------------------------

    def stock_out(self):

        self.pick_product(self.open_stock_out_dialog)

    def open_stock_out_dialog(self, product):

        StockDialog(

            self,

            "Stock Out",

            lambda qty, remarks: self.confirm_stock_out(

                product,

                qty,

                remarks

            ),

            product.name

        )

    def confirm_stock_out(

        self,

        product,

        quantity,

        remarks

    ):

        try:

            self.controller.stock_out(

                product.id,

                quantity,

                remarks

            )

            self.load_transactions()

            show_toast(
                self,
                f"Stock Out: -{quantity} {product.name}",
                kind="success"
            )

        except Exception as e:

            messagebox.showerror(

                "Error",

                str(e)

            )

    # --------------------------------------------------
    # LOW STOCK REPORT
    # --------------------------------------------------

    def show_low_stock(self):

        products = self.controller.low_stock_products()

        if not products:

            messagebox.showinfo(

                "Low Stock",

                "No low stock products."

            )

            return

        text = ""

        for product in products:

            text += (

                f"{product.name}"

                f" ({product.quantity})\n"

            )

        messagebox.showwarning(

            "Low Stock",

            text

        )

    # --------------------------------------------------
    # DESTROY
    # --------------------------------------------------

    def destroy(self):

        self.controller.close()

        super().destroy()    