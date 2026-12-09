import customtkinter as ctk

from utils.theme import Theme

from config import APP_NAME


class SplashView(ctk.CTkToplevel):

    def __init__(self, parent):

        super().__init__(parent)

        self.geometry("650x350")

        self.title(APP_NAME)

        self.configure(

            fg_color=Theme.BG

        )

        self.resizable(False, False)

        self.grab_set()

        ctk.CTkLabel(

            self,

            text="Khaata IQ",

            font=("Segoe UI",36,"bold")

        ).pack(

            pady=(70,10)

        )

        ctk.CTkLabel(

            self,

            text="Smart Retail. Smarter Decisions.",

            font=Theme.BODY,

            text_color=Theme.SUBTEXT

        ).pack()

        self.progress=ctk.CTkProgressBar(

            self,

            width=350

        )

        self.progress.pack(

            pady=60

        )

        self.progress.set(0)

        self.value=0

        self.animate()

    def animate(self):

        self.value+=0.02

        self.progress.set(self.value)

        if self.value>=1:

            self.destroy()

        else:

            self.after(

                30,

                self.animate

            )