import customtkinter as ctk
from tkinter import ttk, messagebox

from controllers.category_controller import CategoryController
from widgets.category_dialog import CategoryDialog
from widgets.toast import show_toast
from utils.theme import Theme


class CategoriesView(ctk.CTkFrame):

    def __init__(self, master):

        super().__init__(master)

        self.controller = CategoryController()

        self.pack(fill="both", expand=True)

        self.build_ui()

        self.load_categories()

    # ----------------------------------------------------

    def build_ui(self):

        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure(0, weight=1)

        title = ctk.CTkLabel(

            self,

            text="Categories",

            font=Theme.PAGE_TITLE

        )

        title.grid(

            row=0,

            column=0,

            sticky="w",

            padx=20,

            pady=(20,10)

        )

        toolbar = ctk.CTkFrame(self)

        toolbar.grid(

            row=1,

            column=0,

            sticky="ew",

            padx=20,

            pady=10

        )

        self.search = ctk.CTkEntry(

            toolbar,

            width=300,

            placeholder_text="Search Category..."

        )

        self.search.pack(

            side="left",

            padx=10,

            pady=10

        )

        self.search.bind(

            "<KeyRelease>",

            self.search_category

        )

        ctk.CTkButton(

            toolbar,

            text="Add",

            command=self.add_category

        ).pack(

            side="left",

            padx=5

        )

        ctk.CTkButton(

            toolbar,

            text="Edit",

            command=self.edit_category

        ).pack(

            side="left",

            padx=5

        )

        ctk.CTkButton(

            toolbar,

            text="Delete",

            fg_color=Theme.DANGER,

            hover_color=Theme.DANGER_HOVER,

            command=self.delete_category

        ).pack(

            side="left",

            padx=5

        )

        ctk.CTkButton(

            toolbar,

            text="Refresh",

            command=self.load_categories

        ).pack(

            side="right",

            padx=10

        )

        self.total = ctk.CTkLabel(

            self,

            text="Categories : 0",

            font=("Segoe UI",16,"bold")

        )

        self.total.grid(

            row=2,

            column=0,

            sticky="w",

            padx=25

        )

        frame = ctk.CTkFrame(self)

        frame.grid(

            row=3,

            column=0,

            sticky="nsew",

            padx=20,

            pady=15

        )

        self.table = ttk.Treeview(

            frame,

            columns=(

                "ID",

                "Name",

                "Description"

            ),

            show="headings",

            height=18

        )

        self.table.heading("ID", text="ID")
        self.table.heading("Name", text="Category")
        self.table.heading("Description", text="Description")

        self.table.column("ID", width=80, anchor="center")
        self.table.column("Name", width=250)
        self.table.column("Description", width=650)

        scroll = ttk.Scrollbar(

            frame,

            orient="vertical",

            command=self.table.yview

        )

        self.table.configure(

            yscrollcommand=scroll.set

        )

        self.table.pack(

            side="left",

            fill="both",

            expand=True

        )

        scroll.pack(

            side="right",

            fill="y"

        )

        self.table.bind(

            "<Double-1>",

            lambda e: self.edit_category()

        )
        # ----------------------------------------------------

    def load_categories(self):

        for row in self.table.get_children():

            self.table.delete(row)

        categories = self.controller.all()

        for category in categories:

            self.table.insert(

                "",

                "end",

                iid=str(category.id),

                values=(

                    category.id,

                    category.name,

                    category.description

                )

            )

        self.total.configure(

            text=f"Categories : {len(categories)}"

        )

    # ----------------------------------------------------

    def search_category(self, event=None):

        keyword = self.search.get().strip()

        if keyword == "":

            self.load_categories()

            return

        for row in self.table.get_children():

            self.table.delete(row)

        for category in self.controller.search(keyword):

            self.table.insert(

                "",

                "end",

                iid=str(category.id),

                values=(

                    category.id,

                    category.name,

                    category.description

                )

            )

    # ----------------------------------------------------

    def selected(self):

        item = self.table.selection()

        if not item:

            return None

        return self.controller.get(

            int(item[0])

        )

    # ----------------------------------------------------

    def add_category(self):

        CategoryDialog(

            self,

            self.controller,

            on_save=self.load_categories

        )

    # ----------------------------------------------------

    def edit_category(self):

        category = self.selected()

        if category is None:

            messagebox.showwarning(

                "Warning",

                "Select a category."

            )

            return

        CategoryDialog(

            self,

            self.controller,

            category=category,

            on_save=self.load_categories

        )

    # ----------------------------------------------------

    def delete_category(self):

        category = self.selected()

        if category is None:

            messagebox.showwarning(

                "Warning",

                "Select a category."

            )

            return

        confirm = messagebox.askyesno(

            "Delete Category",

            f"Delete '{category.name}'?\n\n"
            "This will permanently remove the category and cannot be undone.",

            icon="warning"

        )

        if not confirm:

            return

        try:
            self.controller.delete(
                category.id
            )

        except Exception as e:
            messagebox.showerror(
                "Delete Failed",
                str(e)
            )
            return

        self.load_categories()

        show_toast(self, f"'{category.name}' deleted.", kind="success")

    # ----------------------------------------------------

    def destroy(self):

        self.controller.close()

        super().destroy()    