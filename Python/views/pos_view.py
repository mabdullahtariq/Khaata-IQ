import customtkinter as ctk
from tkinter import ttk, messagebox

from controllers.sales_controller import SalesController
from controllers.product_controller import ProductController
from controllers.rfid_controller import RFIDController
from widgets.toast import show_toast
from utils.theme import Theme
from services.receipt_service import generate_receipt
from utils.helpers import open_file


class POSView(ctk.CTkFrame):

    def __init__(self, master):

        super().__init__(master)

        self.sales = SalesController()
        self.products = ProductController()
        self.rfid = RFIDController()

        self.cart = []

        self.pack(fill="both", expand=True)

        self.build_ui()

    # --------------------------------------------------

    def build_ui(self):

        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=3)
        self.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(

            self,

            text="Khaata IQ POS",

            font=Theme.PAGE_TITLE

        ).grid(

            row=0,

            column=0,

            sticky="w",

            padx=20,

            pady=20

        )

        left = ctk.CTkFrame(self)

        left.grid(

            row=1,

            column=0,

            sticky="nsew",

            padx=20,

            pady=10

        )

        right = ctk.CTkFrame(self)

        right.grid(

            row=1,

            column=1,

            sticky="nsew",

            padx=(0,20),

            pady=10

        )

        # ---------------- Product Search ----------------

        self.search = ctk.CTkEntry(

            left,

            placeholder_text="Search Product..."

        )

        self.search.pack(

            fill="x",

            padx=10,

            pady=10

        )

        self.search.bind(

            "<KeyRelease>",

            self.search_products

        )

        self.products_table = ttk.Treeview(

            left,

            columns=(

                "ID",

                "Name",

                "Price",

                "Qty"

            ),

            show="headings",

            height=15

        )

        for col in (

            "ID",

            "Name",

            "Price",

            "Qty"

        ):

            self.products_table.heading(

                col,

                text=col

            )

            self.products_table.column(

                col,

                anchor="center",

                width=120

            )

        self.products_table.pack(

            fill="both",

            expand=True,

            padx=10,

            pady=10

        )

        self.products_table.bind(

            "<Double-1>",

            lambda e:self.add_selected_product()

        )

        # ---------------- Cart ----------------

        ctk.CTkLabel(

            right,

            text="Shopping Cart",

            font=("Segoe UI",20,"bold")

        ).pack(

            pady=15

        )

        self.cart_table = ttk.Treeview(

            right,

            columns=(

                "Name",

                "Qty",

                "Price",

                "Total"

            ),

            show="headings",

            height=14

        )

        for col in (

            "Name",

            "Qty",

            "Price",

            "Total"

        ):

            self.cart_table.heading(

                col,

                text=col
            )

            self.cart_table.column(

                col,

                width=100,

                anchor="center"

            )

        self.cart_table.pack(

            padx=10,

            pady=10
        )

        self.total_label = ctk.CTkLabel(

            right,

            text="Total : Rs 0",

            font=("Segoe UI",22,"bold")

        )

        self.total_label.pack(

            pady=20

        )

        ctk.CTkButton(

            right,

            text="RFID Scan",

            command=self.rfid_scan

        ).pack(

            fill="x",

            padx=20,

            pady=5

        )

        ctk.CTkButton(

            right,

            text="Checkout",

            command=self.checkout

        ).pack(

            fill="x",

            padx=20,

            pady=5

        )

        self.load_products()
        # --------------------------------------------------
    # LOAD PRODUCTS
    # --------------------------------------------------

    def load_products(self):

        for row in self.products_table.get_children():

            self.products_table.delete(row)

        products = self.products.get_all_products()

        for product in products:

            self.products_table.insert(

                "",

                "end",

                iid=str(product.id),

                values=(

                    product.id,

                    product.name,

                    f"{product.selling_price:.2f}",

                    product.quantity

                )

            )

    # --------------------------------------------------
    # SEARCH
    # --------------------------------------------------

    def search_products(self, event=None):

        keyword = self.search.get().strip().lower()

        for row in self.products_table.get_children():

            self.products_table.delete(row)

        products = self.products.get_all_products()

        for product in products:

            if (

                keyword in (product.name or "").lower()

                or keyword in (product.sku or "").lower()

                or keyword in (product.barcode or "").lower()

                or keyword in (product.rfid_uid or "").lower()

            ):

                self.products_table.insert(

                    "",

                    "end",

                    iid=str(product.id),

                    values=(

                        product.id,

                        product.name,

                        f"{product.selling_price:.2f}",

                        product.quantity

                    )

                )

    # --------------------------------------------------
    # SELECT PRODUCT
    # --------------------------------------------------

    def add_selected_product(self):

        selected = self.products_table.selection()

        if not selected:

            return

        product = self.products.get_product(

            int(selected[0])

        )

        self.add_to_cart(product)

    # --------------------------------------------------
    # ADD TO CART
    # --------------------------------------------------

    def add_to_cart(self, product):

        for item in self.cart:

            if item["id"] == product.id:

                item["qty"] += 1

                self.refresh_cart()

                return

        self.cart.append({

            "id": product.id,

            "name": product.name,

            "price": product.selling_price,

            "qty": 1

        })

        self.refresh_cart()

    # --------------------------------------------------
    # REFRESH CART
    # --------------------------------------------------

    def refresh_cart(self):

        for row in self.cart_table.get_children():

            self.cart_table.delete(row)

        total = 0

        for item in self.cart:

            subtotal = item["qty"] * item["price"]

            total += subtotal

            self.cart_table.insert(

                "",

                "end",

                values=(

                    item["name"],

                    item["qty"],

                    f"{item['price']:.2f}",

                    f"{subtotal:.2f}"

                )

            )

        self.total_label.configure(

            text=f"Total : Rs {total:.2f}"

        )   
    # --------------------------------------------------
# RFID SCAN
# --------------------------------------------------

    def rfid_scan(self):

        self.rfid.start(self.rfid_detected)


    def rfid_detected(self, uid):

        self.after(
            0,
            lambda: self.process_rfid(uid)
        )


    def process_rfid(self, uid):

        product = self.rfid.get_product(uid)

        if product is None:

            messagebox.showerror(
                "Unknown Card",
                "RFID card is not assigned to any product."
            )

            return

        product_obj = self.products.get_product(product.id)

        self.add_to_cart(product_obj)

        self.rfid.stop()

    # --------------------------------------------------
    # REMOVE SELECTED ITEM
    # --------------------------------------------------

    def remove_item(self):

        selected = self.cart_table.selection()

        if not selected:

            return

        index = self.cart_table.index(selected[0])

        self.cart.pop(index)

        self.refresh_cart()

    # --------------------------------------------------
    # CLEAR CART
    # --------------------------------------------------

    def clear_cart(self):

        self.cart.clear()

        self.refresh_cart()

    # --------------------------------------------------
    # CHECKOUT
    # --------------------------------------------------

    def checkout(self):

        if not self.cart:

            messagebox.showwarning(

                "Empty Cart",

                "Cart is empty."

            )

            return

        invoice_no = self.sales.invoice_number()

        line_items = []

        grand_total = 0

        try:

            for item in self.cart:

                product = self.products.get_product(item["id"])

                if product is None:
                    raise ValueError(
                        f"Product '{item['name']}' no longer exists."
                    )

                self.sales.sell(
                    product=product,
                    quantity=item["qty"],
                    invoice_no=invoice_no
                )

                item_total = item["qty"] * item["price"]

                line_items.append({
                    "name": item["name"],
                    "sku": item.get("sku", ""),
                    "qty": item["qty"],
                    "price": item["price"],
                    "total": item_total,
                })

                grand_total += item_total

        except Exception as e:

            messagebox.showerror(
                "Sale Failed",
                str(e)
            )

            if line_items:
                # Some items in this checkout already succeeded before
                # the failure - refresh so the UI reflects the partial
                # sale instead of silently leaving stale data on screen.
                self.load_products()

            return

        self.clear_cart()

        self.load_products()

        try:
            receipt_path = generate_receipt(
                invoice_no,
                line_items,
                payment_method="Cash",
                cashier="Admin"
            )
            open_file(receipt_path)

        except Exception:
            # A receipt-generation hiccup should never make it look
            # like the sale itself failed - it already succeeded and
            # was committed above.
            receipt_path = None

        show_toast(
            self,
            f"Sale completed - Rs {grand_total:,.2f} (Invoice {invoice_no}).",
            kind="success"
        )

    # --------------------------------------------------
    # TODAY SALES
    # --------------------------------------------------

    def today_sales(self):

        return self.sales.today_sales()

    # --------------------------------------------------
    # TOTAL SALES
    # --------------------------------------------------

    def total_sales(self):

        return self.sales.total_sales()

    # --------------------------------------------------
    # DESTROY
    # --------------------------------------------------

    def destroy(self):

        self.rfid.stop()

        self.sales.close()

        self.products.close()

        self.rfid.close()

        super().destroy()     