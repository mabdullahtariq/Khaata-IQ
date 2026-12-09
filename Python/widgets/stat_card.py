import customtkinter as ctk

from utils.theme import Theme
from utils.icons import get_icon


class StatCard(ctk.CTkFrame):
    """
    Stripe/Fluent-style metric card: a soft-colored icon chip, a small
    uppercase label, a large value, and an optional trend/subtitle line.

    Backward compatible with the original signature
    (master, title, value, color) used elsewhere in the app - `icon`,
    `subtitle` and `trend` are optional additions.
    """

    def __init__(
        self,
        master,
        title,
        value="0",
        color=Theme.PRIMARY,
        width=220,
        height=132,
        icon="box",
        subtitle=None,
        trend=None,          # e.g. "+12.4%" or "-3.1%"
        trend_positive=True
    ):

        super().__init__(
            master,
            width=width,
            height=height,
            corner_radius=Theme.RADIUS_LG,
            fg_color=Theme.CARD,
            border_width=1,
            border_color=Theme.HAIRLINE
        )

        self.pack_propagate(False)

        self.color = color

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=Theme.SPACE_5, pady=(Theme.SPACE_5, 0))

        chip = ctk.CTkFrame(
            header,
            width=40,
            height=40,
            corner_radius=Theme.RADIUS_MD,
            fg_color=self._soft(color)
        )
        chip.pack(side="left")
        chip.pack_propagate(False)

        ctk.CTkLabel(
            chip,
            image=get_icon(icon, color=color, size=20),
            text=""
        ).place(relx=0.5, rely=0.5, anchor="center")

        if trend:
            trend_color = Theme.SUCCESS if trend_positive else Theme.DANGER
            ctk.CTkLabel(
                header,
                text=trend,
                font=Theme.EYEBROW,
                text_color=trend_color
            ).pack(side="right", anchor="n")

        ctk.CTkLabel(
            self,
            text=title.upper(),
            font=Theme.STAT_LABEL,
            text_color=Theme.SUBTEXT,
            anchor="w"
        ).pack(fill="x", padx=Theme.SPACE_5, pady=(Theme.SPACE_4, 0))

        self.value = ctk.CTkLabel(
            self,
            text=str(value),
            font=Theme.STAT_VALUE,
            text_color=Theme.TEXT,
            anchor="w"
        )
        self.value.pack(fill="x", padx=Theme.SPACE_5, pady=(2, 0))

        if subtitle:
            ctk.CTkLabel(
                self,
                text=subtitle,
                font=Theme.SMALL,
                text_color=Theme.MUTED,
                anchor="w"
            ).pack(fill="x", padx=Theme.SPACE_5, pady=(0, Theme.SPACE_4))

        self._bind_hover(self)
        for child in self.winfo_children():
            self._bind_hover(child)

    # -------------------------------------------------

    def _soft(self, hex_color):
        try:
            hex_color = hex_color.lstrip("#")
            r, g, b = (int(hex_color[i:i+2], 16) for i in (0, 2, 4))
            r = int(r * 0.22 + 17)
            g = int(g * 0.22 + 17)
            b = int(b * 0.22 + 30)
            return f"#{r:02x}{g:02x}{b:02x}"
        except Exception:
            return Theme.PRIMARY_SOFT

    def _bind_hover(self, widget):
        widget.bind("<Enter>", lambda e: self.configure(fg_color=Theme.CARD_HOVER))
        widget.bind("<Leave>", lambda e: self.configure(fg_color=Theme.CARD))

    # -------------------------------------------------

    def set(self, value):

        self.value.configure(
            text=str(value)
        )
