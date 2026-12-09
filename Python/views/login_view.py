import customtkinter as ctk
from tkinter import messagebox

from controllers.auth_controller import AuthController

from utils.theme import Theme


class LoginView(ctk.CTkFrame):

    def __init__(

        self,

        master,

        callback

    ):

        super().__init__(

            master,

            fg_color=Theme.BG

        )

        self.callback=callback

        self.auth=AuthController()

        self.pack(

            fill="both",

            expand=True

        )

        self.build()

    def build(self):

        card=ctk.CTkFrame(

            self,

            width=420,

            height=470,

            corner_radius=18

        )

        card.place(

            relx=.5,

            rely=.5,

            anchor="center"

        )

        card.pack_propagate(False)

        ctk.CTkLabel(

            card,

            text="Khaata IQ",

            font=Theme.TITLE

        ).pack(

            pady=(40,5)

        )

        ctk.CTkLabel(

            card,

            text="Smart Retail. Smarter Decisions.",

            text_color=Theme.SUBTEXT

        ).pack(

            pady=(0,10)

        )

        ctk.CTkLabel(

            card,

            text="Administrator Login",

            text_color=Theme.SUBTEXT

        ).pack()

        self.username=ctk.CTkEntry(

            card,

            width=300,

            placeholder_text="Username"

        )

        self.username.pack(

            pady=(40,15)

        )

        self.password=ctk.CTkEntry(

            card,

            width=300,

            placeholder_text="Password",

            show="*"

        )

        self.password.pack()

        self.status=ctk.CTkLabel(

            card,

            text="",

            text_color="red"

        )

        self.status.pack(

            pady=15

        )

        ctk.CTkButton(

            card,

            text="Login",

            width=300,

            command=self.login

        ).pack()

        self.password.bind(

            "<Return>",

            lambda e:self.login()

        )

    def destroy(self):

        self.auth.close()

        super().destroy()

    def login(self):

        ok,user=self.auth.login(

            self.username.get(),

            self.password.get()

        )

        if ok:

            messagebox.showinfo(

                "Success",

                f"Welcome {user['full_name']}"

            )

            self.callback(user)

        else:

            self.status.configure(

                text=user

            )

            self.password.delete(

                0,

                "end"

            )