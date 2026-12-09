import customtkinter as ctk

from utils.theme import Theme
from utils.icons import get_icon


class ActivityFeed(ctk.CTkFrame):
    """
    Card listing recent inventory activity (stock in / stock out
    events). Purely a display widget - callers pass in rows already
    fetched from DashboardController.recent_activity().
    """

    def __init__(self, master, title="Recent Activity"):

        super().__init__(
            master,
            fg_color=Theme.CARD,
            corner_radius=Theme.RADIUS_LG,
            border_width=1,
            border_color=Theme.HAIRLINE
        )

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=Theme.SPACE_5, pady=(Theme.SPACE_5, Theme.SPACE_2))

        ctk.CTkLabel(
            header,
            text=title,
            font=Theme.SUBHEADING,
            text_color=Theme.TEXT,
            anchor="w"
        ).pack(side="left")

        self.list_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.list_frame.pack(fill="both", expand=True, padx=Theme.SPACE_3, pady=(0, Theme.SPACE_3))

        self.empty_state()

    # -------------------------------------------------

    def _clear(self):
        for widget in self.list_frame.winfo_children():
            widget.destroy()

    def empty_state(self):

        self._clear()

        box = ctk.CTkFrame(self.list_frame, fg_color="transparent", height=140)
        box.pack(fill="both", expand=True)
        box.pack_propagate(False)

        ctk.CTkLabel(
            box,
            image=get_icon("bell", color=Theme.MUTED, size=28),
            text=""
        ).place(relx=0.5, rely=0.4, anchor="center")

        ctk.CTkLabel(
            box,
            text="No activity yet",
            font=Theme.BODY,
            text_color=Theme.MUTED
        ).place(relx=0.5, rely=0.62, anchor="center")

    def load(self, rows):

        self._clear()

        if not rows:
            self.empty_state()
            return

        for row in rows:

            self._add_row(row)

    def _add_row(self, row):

        stock_in = (row["transaction_type"] or "").lower() == "in"

        item = ctk.CTkFrame(self.list_frame, fg_color="transparent", height=52)
        item.pack(fill="x", padx=Theme.SPACE_2, pady=2)
        item.pack_propagate(False)

        icon_color = Theme.SUCCESS if stock_in else Theme.DANGER
        icon_bg = Theme.SUCCESS_SOFT if stock_in else Theme.DANGER_SOFT

        chip = ctk.CTkFrame(
            item,
            width=34,
            height=34,
            corner_radius=Theme.RADIUS_MD,
            fg_color=icon_bg
        )
        chip.pack(side="left", pady=9)
        chip.pack_propagate(False)

        ctk.CTkLabel(
            chip,
            image=get_icon("cart" if stock_in else "warning", color=icon_color, size=15),
            text=""
        ).place(relx=0.5, rely=0.5, anchor="center")

        text_box = ctk.CTkFrame(item, fg_color="transparent")
        text_box.pack(side="left", fill="both", expand=True, padx=(Theme.SPACE_3, 0))

        product_name = row["product_name"] or "Unknown product"
        verb = "Stock In" if stock_in else "Stock Out"

        ctk.CTkLabel(
            text_box,
            text=f"{verb} · {product_name}",
            font=Theme.BODY,
            text_color=Theme.TEXT,
            anchor="w"
        ).pack(anchor="w", pady=(8, 0))

        ctk.CTkLabel(
            text_box,
            text=f"Qty {row['quantity']}  ·  {row['created_at']}",
            font=Theme.SMALL,
            text_color=Theme.MUTED,
            anchor="w"
        ).pack(anchor="w")
