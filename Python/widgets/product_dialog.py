import customtkinter as ctk
from tkinter import messagebox

from models.product import Product

from controllers.category_controller import CategoryController
from controllers.supplier_controller import SupplierController
from widgets.toast import show_toast
from utils.helpers import center_on_parent


class ProductDialog(ctk.CTkToplevel):

    def __init__(
        self,
        master,
        controller,
        product=None,
        on_save=None
    ):

        super().__init__(master)

        self.controller = controller
        self.category_controller = CategoryController()
        self.supplier_controller = SupplierController()
        self.product = product
        self.on_save = on_save

        self.title("Product")

        center_on_parent(self, master, 760, 500)

        self.resizable(False, False)

        self.grab_set()

        self.build_ui()

        if self.product:
            self.load_product()

    # -------------------------------------------------

    def build_ui(self):

        form = ctk.CTkFrame(self, fg_color="transparent")
        form.pack(fill="both", expand=True, padx=20, pady=(20, 5))

        form.grid_columnconfigure(1, weight=1)
        form.grid_columnconfigure(3, weight=1)

        self._row = 0

        def label(text, col):
            ctk.CTkLabel(form, text=text).grid(
                row=self._row, column=col, padx=(0, 10), pady=8, sticky="w"
            )

        def next_row():
            self._row += 1

        # ---- Row: RFID UID | SKU ----

        label("RFID UID", 0)

        rfid_box = ctk.CTkFrame(form, fg_color="transparent")
        rfid_box.grid(row=self._row, column=1, sticky="ew", padx=(0, 15))

        self.rfid = ctk.CTkEntry(rfid_box, state="disabled")
        self.rfid.pack(side="left", fill="x", expand=True)

        ctk.CTkButton(
            rfid_box, text="Scan", width=70,
            command=self.scan_rfid
        ).pack(side="left", padx=(6, 0))

        label("SKU", 2)

        sku_box = ctk.CTkFrame(form, fg_color="transparent")
        sku_box.grid(row=self._row, column=3, sticky="ew")

        self.sku = ctk.CTkEntry(sku_box)
        self.sku.pack(side="left", fill="x", expand=True)

        ctk.CTkButton(
            sku_box, text="Generate", width=80,
            command=self.generate_sku
        ).pack(side="left", padx=(6, 0))

        next_row()

        # ---- Row: Barcode | Product Name ----

        label("Barcode", 0)
        self.barcode = ctk.CTkEntry(form)
        self.barcode.grid(row=self._row, column=1, sticky="ew", padx=(0, 15))

        label("Product Name", 2)
        self.name = ctk.CTkEntry(form)
        self.name.grid(row=self._row, column=3, sticky="ew")

        next_row()

        # ---- Row: Category | Supplier ----

        label("Category", 0)

        categories = self.category_controller.all()
        self.category_map = {c.name: c.id for c in categories}

        self.category = ctk.CTkComboBox(form, values=list(self.category_map.keys()))
        self.category.grid(row=self._row, column=1, sticky="ew", padx=(0, 15))

        label("Supplier", 2)

        suppliers = self.supplier_controller.all()
        self.supplier_map = {s.company: s.id for s in suppliers}

        self.supplier = ctk.CTkComboBox(form, values=list(self.supplier_map.keys()))
        self.supplier.grid(row=self._row, column=3, sticky="ew")

        next_row()

        # ---- Row: Brand | Location ----

        label("Brand", 0)
        self.brand = ctk.CTkEntry(form)
        self.brand.grid(row=self._row, column=1, sticky="ew", padx=(0, 15))

        label("Location", 2)
        self.location = ctk.CTkEntry(form)
        self.location.grid(row=self._row, column=3, sticky="ew")

        next_row()

        # ---- Row: Purchase | Selling ----

        label("Purchase Price", 0)
        self.purchase = ctk.CTkEntry(form)
        self.purchase.grid(row=self._row, column=1, sticky="ew", padx=(0, 15))

        label("Selling Price", 2)
        self.selling = ctk.CTkEntry(form)
        self.selling.grid(row=self._row, column=3, sticky="ew")

        next_row()

        # ---- Row: Quantity | Unit ----

        label("Quantity", 0)
        self.quantity = ctk.CTkEntry(form)
        self.quantity.grid(row=self._row, column=1, sticky="ew", padx=(0, 15))

        label("Unit", 2)
        self.unit = ctk.CTkComboBox(
            form, values=["pcs", "box", "kg", "litre", "pack"]
        )
        self.unit.set("pcs")
        self.unit.grid(row=self._row, column=3, sticky="ew")

        next_row()

        # ---- Row: Minimum Stock ----

        label("Minimum Stock", 0)
        self.minimum = ctk.CTkEntry(form)
        self.minimum.insert(0, self._default_minimum_stock())
        self.minimum.grid(row=self._row, column=1, sticky="ew", padx=(0, 15))

        next_row()

        # ---- Row: Description (full width) ----

        label("Description", 0)

        self.description = ctk.CTkTextbox(form, height=60)
        self.description.grid(
            row=self._row, column=1, columnspan=3, sticky="ew"
        )

        next_row()

        # ---- Buttons ----

        bottom = ctk.CTkFrame(self, fg_color="transparent")
        bottom.pack(pady=(10, 20))

        ctk.CTkButton(
            bottom,
            text="Save",
            width=150,
            command=self.save
        ).pack(side="left", padx=10)

        ctk.CTkButton(
            bottom,
            text="Cancel",
            width=150,
            fg_color="gray30",
            command=self.destroy
        ).pack(side="left")

    # -------------------------------------------------

    def _set_rfid_value(self, value):
        """Programmatically updates the read-only RFID field - used
        both when loading an existing product and when a scan comes
        back from the Scan button, since the field itself no longer
        accepts direct typing (see Task 6: RFID should be scanned,
        not hand-typed)."""

        self.rfid.configure(state="normal")
        self.rfid.delete(0, "end")
        self.rfid.insert(0, value or "")
        self.rfid.configure(state="disabled")

    def scan_rfid(self):

        from services.rfid_service import RFIDService
        from widgets.rfid_scan_dialog import RFIDScanDialog

        RFIDScanDialog(self, RFIDService(), self._set_rfid_value)

    def generate_sku(self):

        sku = self.controller.generate_sku()

        self.sku.delete(0, "end")
        self.sku.insert(0, sku)

    def load_product(self):

        p = self.product

        self._set_rfid_value(p.rfid_uid)
        self.sku.insert(0, p.sku)
        self.barcode.insert(0, p.barcode)
        self.name.insert(0, p.name)
        self.brand.insert(0, p.brand)
        for name, cid in self.category_map.items():

            if cid == p.category_id:

                self.category.set(name)

                break

        for name, sid in self.supplier_map.items():

            if sid == p.supplier_id:

                self.supplier.set(name)

                break
        self.description.insert("1.0", p.description)

        self.purchase.insert(0, str(p.purchase_price))
        self.selling.insert(0, str(p.selling_price))
        self.quantity.insert(0, str(p.quantity))
        self.minimum.insert(0, str(p.minimum_stock))

        self.unit.set(p.unit)

        self.location.insert(0, p.location)

    # -------------------------------------------------

    def _default_minimum_stock(self):

        try:
            from controllers.settings_controller import SettingsController

            settings = SettingsController()
            value = settings.get("default_minimum_stock", "5")
            settings.close()

            return value

        except Exception:
            return "5"

    def save(self):

        name = self.name.get().strip()
        sku = self.sku.get().strip()

        if not name:

            messagebox.showerror(
                "Missing Information",
                "Product name is required."
            )
            self.name.focus()
            return

        if not sku:

            sku = self.controller.generate_sku()

            self.sku.delete(0, "end")
            self.sku.insert(0, sku)

        if self.category.get() == "":

            messagebox.showerror(
                "Missing Information",
                "Please select a category."
            )
            return

        if self.category.get() not in self.category_map:

            messagebox.showerror(
                "Invalid Category",
                "Please select a category from the list."
            )
            return

        if self.supplier.get() == "":

            messagebox.showerror(
                "Missing Information",
                "Please select a supplier."
            )
            return

        if self.supplier.get() not in self.supplier_map:

            messagebox.showerror(
                "Invalid Supplier",
                "Please select a supplier from the list."
            )
            return

        try:

            purchase_price = float(self.purchase.get() or 0)
            selling_price = float(self.selling.get() or 0)
            quantity = int(self.quantity.get() or 0)
            minimum_stock = int(self.minimum.get() or 5)

        except ValueError:

            messagebox.showerror(
                "Invalid Price or Quantity",
                "Purchase Price, Selling Price, Quantity and "
                "Minimum Stock must be valid numbers."
            )

            return

        if purchase_price < 0 or selling_price < 0:

            messagebox.showerror(
                "Invalid Price",
                "Purchase Price and Selling Price cannot be negative."
            )
            return

        if quantity < 0:

            messagebox.showerror(
                "Invalid Quantity",
                "Quantity cannot be negative."
            )
            return

        if minimum_stock < 0:

            messagebox.showerror(
                "Invalid Quantity",
                "Minimum Stock cannot be negative."
            )
            return

        product = Product(

            id=self.product.id if self.product else None,

            rfid_uid=self.rfid.get().strip(),

            sku=sku,

            barcode=self.barcode.get().strip(),

            name=name,

            brand=self.brand.get().strip(),

            description=self.description.get(
                "1.0",
                "end"
            ).strip(),

            category_id=self.category_map.get(
                self.category.get(),
                None
            ),

            supplier_id=self.supplier_map.get(
                self.supplier.get(),
                None
            ),            

            purchase_price=purchase_price,

            selling_price=selling_price,

            quantity=quantity,

            minimum_stock=minimum_stock,

            unit=self.unit.get(),


            location=self.location.get().strip()

        )

        try:

            if self.product:

                self.controller.update_product(product)

            else:

                self.controller.add_product(product)

        except ValueError as e:

            # Raised by our own controller-level validation (duplicate
            # SKU/barcode/RFID) - already a clean, specific message.
            messagebox.showerror(
                "Save Failed",
                str(e)
            )
            return

        except Exception as e:

            messagebox.showerror(
                "Save Failed",
                self._friendly_db_error(e)
            )
            return

        if self.on_save:

            self.on_save()

        parent = self.master

        action = "updated" if self.product else "added"

        self.destroy()

        show_toast(parent, f"Product {action} successfully.", kind="success")

    # -------------------------------------------------

    def _friendly_db_error(self, error):
        """
        Translates a raw sqlite3 error into a message a store employee
        can actually act on, instead of showing internal column/table
        names straight from the database.
        """

        message = str(error).lower()

        if "sku" in message:
            return "A product with this SKU already exists."

        if "rfid_uid" in message:
            return "This RFID card is already linked to another product."

        if "unique" in message:
            return "A product with this value already exists."

        return "Could not save the product. Please try again."