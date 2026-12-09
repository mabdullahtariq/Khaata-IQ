import customtkinter as ctk
from tkinter import ttk, messagebox

from controllers.supplier_controller import SupplierController
from widgets.supplier_dialog import SupplierDialog
from widgets.toast import show_toast
from utils.theme import Theme


class SuppliersView(ctk.CTkFrame):

    def __init__(self, master):

        super().__init__(master)

        self.controller = SupplierController()

        self.pack(fill="both", expand=True)

        self.build_ui()

        self.load_suppliers()

    def build_ui(self):

        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(

            self,

            text="Suppliers",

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

        self.search = ctk.CTkEntry(

            toolbar,

            width=320,

            placeholder_text="Search Supplier..."

        )

        self.search.pack(

            side="left",

            padx=10,

            pady=10

        )

        self.search.bind(

            "<KeyRelease>",

            self.search_supplier

        )

        ctk.CTkButton(

            toolbar,

            text="Add",

            command=self.add_supplier

        ).pack(side="left")

        ctk.CTkButton(

            toolbar,

            text="Edit",

            command=self.edit_supplier

        ).pack(side="left", padx=5)

        ctk.CTkButton(

            toolbar,

            text="Delete",

            fg_color=Theme.DANGER,

            hover_color=Theme.DANGER_HOVER,

            command=self.delete_supplier

        ).pack(side="left")

        self.table = ttk.Treeview(

            self,

            columns=(

                "ID",

                "Company",

                "Contact",

                "Phone",

                "Email"

            ),

            show="headings",

            height=18

        )

        for col in (

            "ID",

            "Company",

            "Contact",

            "Phone",

            "Email"

        ):

            self.table.heading(

                col,

                text=col

            )

            self.table.column(

                col,

                width=160,

                anchor="center"

            )

        self.table.grid(

            row=2,

            column=0,

            sticky="nsew",

            padx=20,

            pady=20

        )

        self.table.bind(

            "<Double-1>",

            lambda e:self.edit_supplier()

        )
        # ----------------------------------------------------
    # LOAD
    # ----------------------------------------------------

    def load_suppliers(self):

        for row in self.table.get_children():

            self.table.delete(row)

        suppliers = self.controller.all()

        for supplier in suppliers:

            self.table.insert(

                "",

                "end",

                iid=str(supplier.id),

                values=(

                    supplier.id,

                    supplier.company,

                    supplier.contact_person,

                    supplier.phone,

                    supplier.email

                )

            )

    # ----------------------------------------------------
    # SEARCH
    # ----------------------------------------------------

    def search_supplier(self, event=None):

        keyword = self.search.get().strip()

        if keyword == "":

            self.load_suppliers()

            return

        for row in self.table.get_children():

            self.table.delete(row)

        suppliers = self.controller.search(keyword)

        for supplier in suppliers:

            self.table.insert(

                "",

                "end",

                iid=str(supplier.id),

                values=(

                    supplier.id,

                    supplier.company,

                    supplier.contact_person,

                    supplier.phone,

                    supplier.email

                )

            )

    # ----------------------------------------------------
    # SELECTED
    # ----------------------------------------------------

    def selected_supplier(self):

        selected = self.table.selection()

        if not selected:

            return None

        return self.controller.get(

            int(selected[0])

        )

    # ----------------------------------------------------
    # ADD
    # ----------------------------------------------------

    def add_supplier(self):

        SupplierDialog(

            self,

            self.controller,

            on_save=self.load_suppliers

        )

    # ----------------------------------------------------
    # EDIT
    # ----------------------------------------------------

    def edit_supplier(self):

        supplier = self.selected_supplier()

        if supplier is None:

            messagebox.showwarning(

                "Warning",

                "Select a supplier."

            )

            return

        SupplierDialog(

            self,

            self.controller,

            supplier=supplier,

            on_save=self.load_suppliers

        )

    # ----------------------------------------------------
    # DELETE
    # ----------------------------------------------------

    def delete_supplier(self):

        supplier = self.selected_supplier()

        if supplier is None:

            messagebox.showwarning(

                "Warning",

                "Select a supplier."

            )

            return

        confirm = messagebox.askyesno(

            "Delete Supplier",

            f"Delete '{supplier.company}'?\n\n"
            "This will permanently remove the supplier and cannot be undone.",

            icon="warning"

        )

        if not confirm:

            return

        try:
            self.controller.delete(
                supplier.id
            )

        except Exception as e:
            messagebox.showerror(
                "Delete Failed",
                str(e)
            )
            return

        self.load_suppliers()

        show_toast(self, f"'{supplier.company}' deleted.", kind="success")

    # ----------------------------------------------------
    # CLEANUP
    # ----------------------------------------------------

    def destroy(self):

        self.controller.close()

        super().destroy()    