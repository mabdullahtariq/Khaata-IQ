import customtkinter as ctk

from utils.theme import Theme
from utils.icons import get_icon


class Navbar(ctk.CTkFrame):
    """
    Same public contract as before: Navbar(master, title),
    .set_title(title), .set_user(name). Visuals rebuilt: page title +
    small live clock/subtitle on the left, notification bell + user
    chip (avatar initial, name) on the right, hairline bottom border.
    """

    def __init__(

        self,

        master,

        title,

        on_logout=None

    ):

        super().__init__(

            master,

            fg_color="transparent",

            height=Theme.NAVBAR_HEIGHT

        )

        self.pack_propagate(False)

        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=Theme.SPACE_6)

        left = ctk.CTkFrame(content, fg_color="transparent")
        left.pack(side="left", fill="y")

        self.title = ctk.CTkLabel(

            left,

            text=title,

            font=Theme.TITLE,
            text_color=Theme.TEXT,
            anchor="w"

        )

        self.title.pack(anchor="w", pady=(Theme.SPACE_4, 0))

        self.subtitle = ctk.CTkLabel(
            left,
            text="Welcome back — here's what's happening today.",
            font=Theme.SMALL,
            text_color=Theme.MUTED,
            anchor="w"
        )
        self.subtitle.pack(anchor="w")

        right = ctk.CTkFrame(content, fg_color="transparent")
        right.pack(side="right", fill="y")

        bell = ctk.CTkButton(
            right,
            text="",
            image=get_icon("bell", color=Theme.SUBTEXT, size=17),
            width=38,
            height=38,
            corner_radius=Theme.RADIUS_MD,
            fg_color=Theme.CARD,
            hover_color=Theme.CARD_HOVER,
            border_width=1,
            border_color=Theme.HAIRLINE,
            command=self.show_notifications
        )
        bell.pack(side="right", pady=Theme.SPACE_4)

        if on_logout is not None:

            logout_button = ctk.CTkButton(
                right,
                text="Logout",
                font=Theme.BODY,
                text_color=Theme.SUBTEXT,
                width=78,
                height=38,
                corner_radius=Theme.RADIUS_MD,
                fg_color=Theme.CARD,
                hover_color=Theme.CARD_HOVER,
                border_width=1,
                border_color=Theme.HAIRLINE,
                command=on_logout
            )
            logout_button.pack(side="right", padx=(0, Theme.SPACE_3), pady=Theme.SPACE_4)

        user_chip = ctk.CTkFrame(
            right,
            fg_color=Theme.CARD,
            corner_radius=Theme.RADIUS_MD,
            border_width=1,
            border_color=Theme.HAIRLINE,
            height=38
        )
        user_chip.pack(side="right", padx=(0, Theme.SPACE_3), pady=Theme.SPACE_4)
        user_chip.pack_propagate(False)

        inner = ctk.CTkFrame(user_chip, fg_color="transparent")
        inner.pack(padx=Theme.SPACE_2, pady=4, fill="both", expand=True)

        self.avatar = ctk.CTkFrame(
            inner,
            width=28,
            height=28,
            corner_radius=Theme.RADIUS_PILL,
            fg_color=Theme.PRIMARY
        )
        self.avatar.pack(side="left")
        self.avatar.pack_propagate(False)

        self.avatar_label = ctk.CTkLabel(
            self.avatar,
            text="?",
            font=(Theme.FONT, 12, "bold"),
            text_color="#FFFFFF"
        )
        self.avatar_label.place(relx=0.5, rely=0.5, anchor="center")

        self.user = ctk.CTkLabel(

            inner,

            text="",

            font=Theme.BODY,
            text_color=Theme.TEXT,
            anchor="w"

        )

        self.user.pack(side="left", padx=(Theme.SPACE_2, Theme.SPACE_2))

        ctk.CTkFrame(self, height=1, fg_color=Theme.HAIRLINE).pack(fill="x", side="bottom")

    def show_notifications(self):

        from widgets.toast import show_toast

        try:
            from controllers.dashboard_controller import DashboardController

            controller = DashboardController()
            low_stock_count = controller.low_stock()
            controller.close()

        except Exception:
            low_stock_count = 0

        if low_stock_count:
            show_toast(
                self,
                f"{low_stock_count} product{'s' if low_stock_count != 1 else ''} "
                f"running low on stock.",
                kind="warning"
            )
        else:
            show_toast(
                self,
                "No alerts - everything looks good.",
                kind="info"
            )

    def set_title(self, title):

        self.title.configure(text=title)

    def set_user(self, name):

        self.user.configure(text=name)

        initial = (name or "?").strip()[:1].upper() or "?"

        self.avatar_label.configure(text=initial)
