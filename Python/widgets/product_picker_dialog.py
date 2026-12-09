import customtkinter as ctk
from tkinter import ttk, messagebox

from utils.helpers import center_on_parent


class ProductPickerDialog(ctk.CTkToplevel):
    """
    Lets the user search and pick a single product from a list.

    Used by InventoryView for Stock In / Stock Out so the operation is
    applied to the product the user actually selects, instead of always
    defaulting to the first product returned by the database.
    """

    def __init__(self, master, products, on_select):

        super().__init__(master)

        self.all_products = products
        self.on_select = on_select

        self.title("Select Product")
        center_on_parent(self, master, 650, 500)
        self.resizable(False, False)
        self.grab_set()

        ctk.CTkLabel(
            self,
            text="Select a Product",
            font=("Segoe UI", 20, "bold")
        ).pack(pady=(20, 10))

        self.search = ctk.CTkEntry(
            self,
            width=500,
            placeholder_text="Search by name / SKU / RFID..."
        )

        self.search.pack(pady=5)

        self.search.bind("<KeyRelease>", self.filter_products)

        self.table = ttk.Treeview(
            self,
            columns=("SKU", "Name", "Qty"),
            show="headings",
            height=15
        )

        for col in ("SKU", "Name", "Qty"):
            self.table.heading(col, text=col)
            self.table.column(col, width=180, anchor="center")

        self.table.pack(fill="both", expand=True, padx=20, pady=10)

        self.table.bind("<Double-1>", lambda e: self.confirm())

        buttons = ctk.CTkFrame(self, fg_color="transparent")
        buttons.pack(pady=15)

        ctk.CTkButton(
            buttons,
            text="Select",
            width=150,
            command=self.confirm
        ).pack(side="left", padx=10)

        ctk.CTkButton(
            buttons,
            text="Cancel",
            width=150,
            fg_color="gray30",
            command=self.destroy
        ).pack(side="left")

        self.load_rows(self.all_products)

    # -------------------------------------------------

    def load_rows(self, products):

        for row in self.table.get_children():
            self.table.delete(row)

        for product in products:

            self.table.insert(
                "",
                "end",
                iid=str(product.id),
                values=(
                    product.sku,
                    product.name,
                    product.quantity
                )
            )

    # -------------------------------------------------

    def filter_products(self, event=None):

        keyword = self.search.get().strip().lower()

        if keyword == "":
            self.load_rows(self.all_products)
            return

        filtered = [
            p for p in self.all_products
            if keyword in (p.name or "").lower()
            or keyword in (p.sku or "").lower()
            or keyword in (p.rfid_uid or "").lower()
        ]

        self.load_rows(filtered)

    # -------------------------------------------------

    def confirm(self):

        selected = self.table.selection()

        if not selected:
            messagebox.showwarning(
                "No Selection",
                "Please select a product first."
            )
            return

        product_id = int(selected[0])

        product = next(
            (p for p in self.all_products if p.id == product_id),
            None
        )

        self.destroy()

        if product is not None and self.on_select:
            self.on_select(product)
