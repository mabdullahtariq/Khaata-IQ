import customtkinter as ctk

from tkinter import messagebox

from models.category import Category
from utils.helpers import center_on_parent


class CategoryDialog(ctk.CTkToplevel):

    def __init__(

        self,

        master,

        controller,

        category=None,

        on_save=None

    ):

        super().__init__(master)

        self.controller = controller

        self.category = category

        self.on_save = on_save

        self.title("Category")

        center_on_parent(self, master, 450, 320)

        self.grab_set()

        ctk.CTkLabel(

            self,

            text="Category Name"

        ).pack(pady=(25,5))

        self.name = ctk.CTkEntry(

            self,

            width=320

        )

        self.name.pack()

        ctk.CTkLabel(

            self,

            text="Description"

        ).pack(pady=(15,5))

        self.description = ctk.CTkTextbox(

            self,

            width=320,

            height=100

        )

        self.description.pack()

        ctk.CTkButton(

            self,

            text="Save",

            command=self.save

        ).pack(

            pady=20

        )

        if self.category:

            self.name.insert(

                0,

                self.category.name

            )

            self.description.insert(

                "1.0",

                self.category.description

            )

    def save(self):

        name = self.name.get().strip()

        if not name:

            messagebox.showerror(
                "Missing Information",
                "Category name is required."
            )
            self.name.focus()
            return

        category = Category(

            id=self.category.id if self.category else None,

            name=name,

            description=self.description.get(

                "1.0",

                "end"

            ).strip()

        )

        try:

            if self.category:

                self.controller.update(category)

            else:

                self.controller.add(category)

        except Exception as e:

            messagebox.showerror(
                "Save Failed",
                self._friendly_db_error(e)
            )
            return

        if self.on_save:

            self.on_save()

        self.destroy()

    # -------------------------------------------------

    def _friendly_db_error(self, error):

        message = str(error).lower()

        if "unique" in message:
            return "A category with this name already exists."

        return "Could not save the category. Please try again."