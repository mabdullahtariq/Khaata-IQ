import customtkinter as ctk

from utils.theme import Theme
from utils.icons import get_icon


PAGE_ICONS = {
    "Dashboard": "home",
    "Products": "box",
    "Categories": "tag",
    "Suppliers": "users",
    "Inventory": "layers",
    "RFID": "wifi",
    "POS": "cart",
    "Analytics": "chart",
    "Reports": "receipt",
    "Settings": "gear",
}


class Sidebar(ctk.CTkFrame):
    """
    Same public contract as before: Sidebar(master, callback) and
    .highlight(page). Visuals rebuilt: brand header, icon + label nav
    rows, a filled-pill active state with a left accent bar, and a
    hover state on inactive rows.
    """

    def __init__(
        self,
        master,
        callback
    ):

        super().__init__(
            master,
            width=Theme.SIDEBAR_WIDTH_NEW,
            fg_color=Theme.SURFACE,
            corner_radius=0,
            border_width=0
        )

        self.pack_propagate(False)

        # Hairline separator against the main content area
        border = ctk.CTkFrame(self, width=1, fg_color=Theme.HAIRLINE)
        border.place(relx=1.0, rely=0, relheight=1, anchor="ne")

        self.callback = callback
        self.buttons = {}
        self.accents = {}

        # ---- Brand header ----

        brand = ctk.CTkFrame(self, fg_color="transparent", height=76)
        brand.pack(fill="x", padx=Theme.SPACE_5, pady=(Theme.SPACE_5, Theme.SPACE_2))
        brand.pack_propagate(False)

        logo = ctk.CTkFrame(
            brand,
            width=36,
            height=36,
            corner_radius=Theme.RADIUS_MD,
            fg_color=Theme.PRIMARY
        )
        logo.pack(side="left")
        logo.pack_propagate(False)

        ctk.CTkLabel(
            logo,
            text="K",
            font=(Theme.FONT, 18, "bold"),
            text_color="#FFFFFF"
        ).place(relx=0.5, rely=0.5, anchor="center")

        name_box = ctk.CTkFrame(brand, fg_color="transparent")
        name_box.pack(side="left", padx=(Theme.SPACE_3, 0))

        ctk.CTkLabel(
            name_box,
            text="Khaata IQ",
            font=(Theme.FONT, 17, "bold"),
            text_color=Theme.TEXT,
            anchor="w"
        ).pack(anchor="w")

        ctk.CTkLabel(
            name_box,
            text="Inventory & POS",
            font=Theme.SMALL,
            text_color=Theme.MUTED,
            anchor="w"
        ).pack(anchor="w")

        ctk.CTkFrame(self, height=1, fg_color=Theme.HAIRLINE).pack(fill="x", padx=Theme.SPACE_5, pady=(0, Theme.SPACE_3))

        # ---- Navigation ----

        nav = ctk.CTkFrame(self, fg_color="transparent")
        nav.pack(fill="both", expand=True, padx=Theme.SPACE_3)

        eyebrow = ctk.CTkLabel(
            nav,
            text="MENU",
            font=Theme.EYEBROW,
            text_color=Theme.MUTED,
            anchor="w"
        )
        eyebrow.pack(fill="x", padx=Theme.SPACE_2, pady=(Theme.SPACE_2, Theme.SPACE_2))

        pages = [
            "Dashboard",
            "Products",
            "Categories",
            "Suppliers",
            "Inventory",
            "RFID",
            "POS",
            "Analytics",
            "Reports",
            "Settings",
        ]

        for page in pages:
            self._add_nav_item(nav, page)

        # ---- Footer ----

        footer = ctk.CTkFrame(self, fg_color="transparent")
        footer.pack(fill="x", side="bottom", padx=Theme.SPACE_5, pady=Theme.SPACE_5)

        ctk.CTkFrame(footer, height=1, fg_color=Theme.HAIRLINE).pack(fill="x", pady=(0, Theme.SPACE_3))

        ctk.CTkLabel(
            footer,
            text="Khaata IQ  ·  v2.0",
            font=Theme.SMALL,
            text_color=Theme.MUTED
        ).pack(anchor="w")

    # -------------------------------------------------

    def _add_nav_item(self, parent, page):

        row = ctk.CTkFrame(parent, fg_color="transparent", height=42)
        row.pack(fill="x", pady=2)
        row.pack_propagate(False)

        accent = ctk.CTkFrame(row, width=3, height=26, fg_color="transparent", corner_radius=2)
        accent.pack(side="left", fill="y", pady=8)

        button = ctk.CTkButton(
            row,
            text=f"  {page}",
            image=get_icon(PAGE_ICONS.get(page, "box"), color=Theme.SUBTEXT, size=17),
            compound="left",
            anchor="w",
            height=40,
            corner_radius=Theme.RADIUS_MD,
            fg_color="transparent",
            hover_color=Theme.CARD_HOVER,
            text_color=Theme.SUBTEXT,
            font=Theme.NAV_LABEL,
            command=lambda p=page: self.callback(p)
        )
        button.pack(side="left", fill="both", expand=True, padx=(6, 0))

        self.buttons[page] = button
        self.accents[page] = accent

    def highlight(self, page):

        for name, button in self.buttons.items():

            if name == page:

                button.configure(
                    fg_color=Theme.PRIMARY_SOFT,
                    text_color=Theme.TEXT,
                    image=get_icon(PAGE_ICONS.get(name, "box"), color=Theme.PRIMARY, size=17)
                )

                self.accents[name].configure(fg_color=Theme.PRIMARY)

            else:

                button.configure(
                    fg_color="transparent",
                    text_color=Theme.SUBTEXT,
                    image=get_icon(PAGE_ICONS.get(name, "box"), color=Theme.SUBTEXT, size=17)
                )

                self.accents[name].configure(fg_color="transparent")
