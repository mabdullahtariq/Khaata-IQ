import customtkinter as ctk


class SearchBar(ctk.CTkFrame):

    def __init__(self, master, callback):

        super().__init__(master, fg_color="transparent")

        self.callback = callback

        self.search = ctk.CTkEntry(
            self,
            width=320,
            placeholder_text="Search products..."
        )

        self.search.pack(
            side="left",
            padx=10,
            pady=10
        )

        self.search.bind(
            "<KeyRelease>",
            lambda e: self.callback(
                self.search.get()
            )
        )

        ctk.CTkButton(
            self,
            text="Clear",
            width=90,
            command=self.clear
        ).pack(
            side="left",
            padx=5
        )

    def clear(self):

        self.search.delete(
            0,
            "end"
        )

        self.callback("")