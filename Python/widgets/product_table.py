from tkinter import ttk


class ProductTable(ttk.Treeview):

    def __init__(self, master):

        columns=(

            "ID",

            "RFID",

            "SKU",

            "Name",

            "Brand",

            "Purchase",

            "Selling",

            "Qty",

            "Location"

        )

        super().__init__(

            master,

            columns=columns,

            show="headings",

            height=18

        )

        for col in columns:

            self.heading(

                col,

                text=col

            )

            self.column(

                col,

                width=120,

                anchor="center"

            )

        self.tag_configure(

            "low",

            background="#ffcccc"

        )

    def clear(self):

        for item in self.get_children():

            self.delete(item)