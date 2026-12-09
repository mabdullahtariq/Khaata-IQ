import customtkinter as ctk
from tkinter import messagebox

from models.supplier import Supplier
from utils.helpers import center_on_parent


class SupplierDialog(ctk.CTkToplevel):

    def __init__(

        self,

        master,

        controller,

        supplier=None,

        on_save=None

    ):

        super().__init__(master)

        self.controller = controller
        self.supplier = supplier
        self.on_save = on_save

        self.title("Supplier")

        center_on_parent(self, master, 500, 520)

        self.resizable(False, False)

        self.grab_set()

        self.build_ui()

        if supplier:
            self.load_supplier()

    # ---------------------------------------

    def build_ui(self):

        labels = [

            "Company",

            "Contact Person",

            "Phone",

            "Email",

            "Address"

        ]

        self.entries = {}

        for i, label in enumerate(labels):

            ctk.CTkLabel(

                self,

                text=label

            ).pack(

                pady=(15 if i == 0 else 8, 4)

            )

            if label == "Address":

                widget = ctk.CTkTextbox(

                    self,

                    width=350,

                    height=90

                )

            else:

                widget = ctk.CTkEntry(

                    self,

                    width=350

                )

            widget.pack()

            self.entries[label] = widget

        ctk.CTkButton(

            self,

            text="Save Supplier",

            width=220,

            command=self.save

        ).pack(

            pady=25

        )

    # ---------------------------------------

    def load_supplier(self):

        s = self.supplier

        self.entries["Company"].insert(

            0,

            s.company

        )

        self.entries["Contact Person"].insert(

            0,

            s.contact_person

        )

        self.entries["Phone"].insert(

            0,

            s.phone

        )

        self.entries["Email"].insert(

            0,

            s.email

        )

        self.entries["Address"].insert(

            "1.0",

            s.address

        )

    # ---------------------------------------

    def save(self):

        company = self.entries["Company"].get().strip()

        if company == "":

            messagebox.showerror(

                "Missing Information",

                "Company name is required."

            )

            self.entries["Company"].focus()

            return

        email = self.entries["Email"].get().strip()

        if email and "@" not in email:

            messagebox.showerror(

                "Invalid Email",

                "Please enter a valid email address."

            )

            self.entries["Email"].focus()

            return

        supplier = Supplier(

            id=self.supplier.id if self.supplier else None,

            company=company,

            contact_person=self.entries["Contact Person"].get().strip(),

            phone=self.entries["Phone"].get().strip(),

            email=email,

            address=self.entries["Address"].get(

                "1.0",

                "end"

            ).strip()

        )

        try:

            if self.supplier:

                self.controller.update(supplier)

            else:

                self.controller.add(supplier)

        except Exception as e:

            messagebox.showerror(
                "Save Failed",
                self._friendly_db_error(e)
            )
            return

        if self.on_save:

            self.on_save()

        self.destroy()

    # ---------------------------------------

    def _friendly_db_error(self, error):

        return "Could not save the supplier. Please try again."