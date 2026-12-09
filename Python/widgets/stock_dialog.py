import customtkinter as ctk
from tkinter import messagebox

from utils.helpers import center_on_parent


class StockDialog(ctk.CTkToplevel):

    def __init__(

        self,

        master,

        title,

        callback,

        product_name

    ):

        super().__init__(master)

        self.callback = callback

        self.title(title)

        center_on_parent(self, master, 420, 330)

        self.resizable(False, False)

        self.grab_set()

        ctk.CTkLabel(

            self,

            text=product_name,

            font=("Segoe UI",22,"bold")

        ).pack(

            pady=(20,10)

        )

        ctk.CTkLabel(

            self,

            text="Quantity"

        ).pack()

        self.quantity = ctk.CTkEntry(

            self,

            width=220

        )

        self.quantity.pack(

            pady=8

        )

        ctk.CTkLabel(

            self,

            text="Remarks"

        ).pack()

        self.remarks = ctk.CTkTextbox(

            self,

            width=300,

            height=90

        )

        self.remarks.pack(

            pady=8

        )

        ctk.CTkButton(

            self,

            text="Confirm",

            width=180,

            command=self.confirm

        ).pack(

            pady=20

        )

    def confirm(self):

        try:

            qty = int(

                self.quantity.get()

            )

            if qty <= 0:

                raise ValueError

        except (ValueError, TypeError):

            messagebox.showerror(

                "Invalid",

                "Enter a valid quantity."

            )

            return

        self.callback(

            qty,

            self.remarks.get(

                "1.0",

                "end"

            ).strip()

        )

        self.destroy()