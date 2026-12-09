import customtkinter as ctk
from tkinter import ttk, messagebox

from controllers.product_controller import ProductController
from widgets.product_dialog import ProductDialog
from widgets.toast import show_toast
from utils.theme import Theme


class ProductsView(ctk.CTkFrame):

    def __init__(self, master):

        super().__init__(master)

        self.controller = ProductController()

        self.pack(fill="both", expand=True)

        self.build_ui()

        self.load_products()

    # -------------------------------------------------

    def build_ui(self):

        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # =====================================================
        # TITLE
        # =====================================================

        title = ctk.CTkLabel(

            self,

            text="Products",

            font=Theme.PAGE_TITLE

        )

        title.grid(

            row=0,

            column=0,

            sticky="w",

            padx=20,

            pady=(20, 10)

        )

        # =====================================================
        # TOOLBAR
        # =====================================================

        toolbar = ctk.CTkFrame(self)

        toolbar.grid(

            row=1,

            column=0,

            sticky="ew",

            padx=20,

            pady=10

        )

        self.search_entry = ctk.CTkEntry(

            toolbar,

            width=300,

            placeholder_text="Search Name / SKU / RFID / Barcode..."

        )

        self.search_entry.pack(

            side="left",

            padx=10,

            pady=10

        )

        self.search_entry.bind(

            "<KeyRelease>",

            self.search_products

        )

        ctk.CTkButton(

            toolbar,

            text="Add Product",

            command=self.add_product

        ).pack(

            side="left",

            padx=5

        )

        ctk.CTkButton(
            toolbar,
            text="Refresh",
            command=self.refresh
        ).pack(side="right", padx=10)


        ctk.CTkButton(

            toolbar,

            text="Edit",

            command=self.edit_product

        ).pack(

            side="left",

            padx=5

        )

        ctk.CTkButton(

            toolbar,

            text="Delete",

            fg_color=Theme.DANGER,

            hover_color=Theme.DANGER_HOVER,

            command=self.delete_product

        ).pack(

            side="left",

            padx=5

        )


        # =====================================================
        # STATS
        # =====================================================

        stats = ctk.CTkFrame(self)

        stats.grid(

            row=2,

            column=0,

            sticky="ew",

            padx=20,

            pady=(5, 10)

        )

        self.total_products = ctk.CTkLabel(

            stats,

            text="Products : 0",

            font=("Segoe UI", 16, "bold")

        )

        self.total_products.pack(

            side="left",

            padx=20,

            pady=15

        )

        self.inventory_value = ctk.CTkLabel(

            stats,

            text="Inventory Value : 0"

        )

        self.inventory_value.pack(

            side="left",

            padx=20

        )

        self.expected_profit = ctk.CTkLabel(

            stats,

            text="Expected Profit : 0"

        )

        self.expected_profit.pack(

            side="left",

            padx=20

        )

        # =====================================================
        # TABLE
        # =====================================================

        table_frame = ctk.CTkFrame(self)

        table_frame.grid(

            row=3,

            column=0,

            sticky="nsew",

            padx=20,

            pady=10

        )

        columns = (
            "Name",
            "SKU",
            "Category",
            "Qty",
            "Purchase",
            "Selling",
            "Supplier",
            "RFID",
            "Location",
            "Brand"
        )

        self.table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=18
        )

        for col in (
            "Name",
            "SKU",
            "Category",
            "Qty",
            "Purchase",
            "Selling",
            "Supplier",
            "RFID",
            "Location",
            "Brand"
        ):

            self.table.heading(col, text=col)
            self.table.column(col, width=120, anchor="center")

        # Product Name should always be the first, most prominent
        # column - give it more room than the rest.
        self.table.column("Name", width=180, anchor="w")




        scrollbar = ttk.Scrollbar(

            table_frame,

            orient="vertical",

            command=self.table.yview

        )

        self.table.configure(

            yscrollcommand=scrollbar.set

        )

        self.table.pack(

            side="left",

            fill="both",

            expand=True

        )

        scrollbar.pack(

            side="right",

            fill="y"

        )

        self.empty_label = ctk.CTkLabel(
            table_frame,
            text="No Products Found\nAdd your first product to get started.",
            font=Theme.SUBHEADING,
            text_color=Theme.MUTED,
            justify="center"
        )

        self.table.bind(

            "<Double-1>",

            lambda e: self.edit_product()

        )
    # -------------------------------------------------
    # LOAD PRODUCTS
    # -------------------------------------------------

    def load_products(self):

        for row in self.table.get_children():
            self.table.delete(row)

        products = self.controller.get_all_products()

        if not products:
            self.empty_label.place(relx=0.5, rely=0.5, anchor="center")
        else:
            self.empty_label.place_forget()

        for product in products:

            tag = ""

            if product.quantity <= product.minimum_stock:
                tag = "low"

            self.table.insert(
                "",
                "end",
                iid=str(product.id),
                values=(
                    product.name,
                    product.sku,
                    product.category_name or "-",
                    product.quantity,
                    f"Rs {product.purchase_price:,.2f}",
                    f"Rs {product.selling_price:,.2f}",
                    product.supplier_name or "-",
                    product.rfid_uid,
                    product.location,
                    product.brand
                ),
                tags=(tag,)
            )

        self.table.tag_configure(
            "low",
            background=Theme.DANGER_SOFT
        )

        self.update_stats(products)

    # -------------------------------------------------
    # STATS
    # -------------------------------------------------

    def update_stats(self, products):

        total_products = len(products)

        inventory_value = sum(
            (p.purchase_price or 0) * (p.quantity or 0)
            for p in products
        )

        expected_revenue = sum(
            (p.selling_price or 0) * (p.quantity or 0)
            for p in products
        )

        expected_profit = round(expected_revenue - inventory_value, 2)

        self.total_products.configure(
            text=f"Products : {total_products}"
        )

        self.inventory_value.configure(
            text=f"Inventory Value : Rs {inventory_value:,.2f}"
        )

        self.expected_profit.configure(
            text=f"Expected Profit : Rs {expected_profit:,.2f}"
        )
            

    # -------------------------------------------------
    # SEARCH
    # -------------------------------------------------

    def search_products(self, event=None):

        keyword = self.search_entry.get().strip()

        if keyword == "":
            self.load_products()
            return

        for row in self.table.get_children():
            self.table.delete(row)

        products = self.controller.search(keyword)

        if not products:
            self.empty_label.place(relx=0.5, rely=0.5, anchor="center")
        else:
            self.empty_label.place_forget()

        for product in products:

            qty = product.quantity

            tag = ""

            if qty <= product.minimum_stock:
                tag = "low"

            self.table.insert(
                "",
                "end",
                iid=str(product.id),
                values=(
                    product.name,
                    product.sku,
                    product.category_name or "-",
                    product.quantity,
                    f"Rs {product.purchase_price:,.2f}",
                    f"Rs {product.selling_price:,.2f}",
                    product.supplier_name or "-",
                    product.rfid_uid,
                    product.location,
                    product.brand,
                ),
                tags=(tag,)
            )
    # -------------------------------------------------
    # GET SELECTED PRODUCT
    # -------------------------------------------------

    def selected_product(self):

        selected = self.table.selection()

        if not selected:

            return None

        return self.controller.get_product(

            int(selected[0])

        )

    # -------------------------------------------------
    # ADD
    # -------------------------------------------------

    def add_product(self):

        ProductDialog(

            self,

            self.controller,

            on_save=self.load_products

        )


    def refresh(self):

        self.search_entry.delete(0, "end")

        self.load_products()

    # -------------------------------------------------
    # EDIT
    # -------------------------------------------------

    def edit_product(self):

        product = self.selected_product()

        if product is None:

            messagebox.showwarning(

                "Warning",

                "Select a product first."

            )

            return

        ProductDialog(

            self,

            self.controller,

            product=product,

            on_save=self.load_products

        )

    # -------------------------------------------------
    # DELETE
    # -------------------------------------------------

    def delete_product(self):

        product = self.selected_product()

        if product is None:

            messagebox.showwarning(
                "Warning",
                "Select a product."
            )

            return

        confirm = messagebox.askyesno(
            "Delete Product",
            f"Delete '{product.name}' (SKU: {product.sku})?\n\n"
            "This will permanently remove the product and cannot be undone.",
            icon="warning"
        )

        if not confirm:
            return

        try:
            self.controller.delete_product(product.id)

        except Exception as e:
            messagebox.showerror(
                "Delete Failed",
                str(e)
            )
            return

        self.load_products()

        show_toast(self, f"'{product.name}' deleted.", kind="success")



    # -------------------------------------------------
    # CLEANUP
    # -------------------------------------------------

    def destroy(self):

        self.controller.close()

        super().destroy()    