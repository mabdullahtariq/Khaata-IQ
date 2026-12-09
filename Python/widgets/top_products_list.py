import customtkinter as ctk

from utils.theme import Theme
from utils.icons import get_icon


class TopProductsList(ctk.CTkFrame):
    """
    Card showing a ranked "Best Selling Products" list with
    proportional bars. Takes rows shaped like
    AnalyticsController.top_products() ({"name": ..., "sold": ...}).
    """

    def __init__(self, master, title="Best Selling Products"):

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
        self.list_frame.pack(fill="both", expand=True, padx=Theme.SPACE_5, pady=(0, Theme.SPACE_5))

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
            image=get_icon("trend_up", color=Theme.MUTED, size=28),
            text=""
        ).place(relx=0.5, rely=0.4, anchor="center")

        ctk.CTkLabel(
            box,
            text="No sales yet",
            font=Theme.BODY,
            text_color=Theme.MUTED
        ).place(relx=0.5, rely=0.62, anchor="center")

    def load(self, rows):

        self._clear()

        if not rows:
            self.empty_state()
            return

        max_sold = max((r["sold"] or 0) for r in rows) or 1

        medal_colors = [Theme.WARNING, Theme.SUBTEXT, "#B87333"]

        for index, row in enumerate(rows):

            self._add_row(index, row, max_sold, medal_colors)

    def _add_row(self, index, row, max_sold, medal_colors):

        sold = row["sold"] or 0
        name = row["name"]

        item = ctk.CTkFrame(self.list_frame, fg_color="transparent")
        item.pack(fill="x", pady=6)

        top = ctk.CTkFrame(item, fg_color="transparent")
        top.pack(fill="x")

        rank_color = medal_colors[index] if index < 3 else Theme.MUTED

        ctk.CTkLabel(
            top,
            text=f"#{index + 1}",
            font=Theme.EYEBROW,
            text_color=rank_color,
            width=28,
            anchor="w"
        ).pack(side="left")

        ctk.CTkLabel(
            top,
            text=name,
            font=Theme.BODY,
            text_color=Theme.TEXT,
            anchor="w"
        ).pack(side="left", fill="x", expand=True)

        ctk.CTkLabel(
            top,
            text=f"{sold} sold",
            font=Theme.SMALL,
            text_color=Theme.MUTED,
            anchor="e"
        ).pack(side="right")

        track = ctk.CTkFrame(item, height=6, corner_radius=3, fg_color=Theme.SURFACE)
        track.pack(fill="x", pady=(6, 0))

        fraction = max(0.04, sold / max_sold)

        fill = ctk.CTkFrame(track, height=6, corner_radius=3, fg_color=Theme.PRIMARY)
        fill.place(relx=0, rely=0, relwidth=fraction, relheight=1)
