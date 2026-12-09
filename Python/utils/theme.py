import customtkinter as ctk
from tkinter import ttk

from config import (
    THEME,
    PRIMARY,
    PRIMARY_HOVER,
    PRIMARY_SOFT,
    SUCCESS,
    SUCCESS_SOFT,
    WARNING,
    WARNING_SOFT,
    DANGER,
    DANGER_HOVER,
    DANGER_SOFT,
    BACKGROUND,
    SURFACE,
    CARD,
    CARD_HOVER,
    BORDER,
    HAIRLINE,
    TEXT,
    SUBTEXT,
    MUTED,
    FONT,
    CHART_LINE,
    CHART_FILL,
    CHART_GRID
)


class Theme:

    @staticmethod
    def initialize():
        """
        Must be called AFTER the CTk root window has been created
        (ctk.CTk() / app.py's RetailIQ.__init__ already does this via
        super().__init__() first). apply_treeview_style() configures
        ttk.Style(), which needs an existing Tk interpreter - calling
        this before any root exists causes tkinter to spin up a stray
        hidden default root, which can lead to a
        '_tkinter.TclError: image "pyimageN" doesn't exist' further
        down the line once icon-bearing widgets are created.
        """

        ctk.set_appearance_mode(THEME)

        ctk.set_default_color_theme("blue")

        Theme.apply_treeview_style()

    @staticmethod
    def apply_treeview_style():
        """
        Every table in the app (Products, Categories, Suppliers,
        Inventory, POS, Reports, Analytics) uses a plain ttk.Treeview,
        which otherwise renders in the OS's default light theme - a
        jarring inconsistency against the rest of the dark UI. "clam"
        is used as the base because, unlike the native themes, it
        actually honors custom colors.
        """

        style = ttk.Style()

        style.theme_use("clam")

        style.configure(
            "Treeview",
            background=CARD,
            foreground=TEXT,
            fieldbackground=CARD,
            bordercolor=HAIRLINE,
            borderwidth=0,
            rowheight=34,
            font=(FONT, 12),
        )

        style.map(
            "Treeview",
            background=[("selected", PRIMARY_SOFT)],
            foreground=[("selected", TEXT)],
        )

        style.configure(
            "Treeview.Heading",
            background=SURFACE,
            foreground=SUBTEXT,
            borderwidth=0,
            relief="flat",
            font=(FONT, 11, "bold"),
        )

        style.map(
            "Treeview.Heading",
            background=[("active", CARD_HOVER)],
            foreground=[("active", TEXT)],
        )

        # Removes the default sunken border box ttk draws around the
        # whole table so it sits flush inside our own card frames.
        style.layout(
            "Treeview",
            [("Treeview.treearea", {"sticky": "nswe"})]
        )

        style.configure(
            "Vertical.TScrollbar",
            background=CARD_HOVER,
            troughcolor=SURFACE,
            bordercolor=SURFACE,
            arrowcolor=SUBTEXT,
            relief="flat",
        )

        style.map(
            "Vertical.TScrollbar",
            background=[("active", PRIMARY)],
        )

    # ---- existing tokens (unchanged names, kept for backward compat) ----

    BG = BACKGROUND

    CARD = CARD

    PRIMARY = PRIMARY

    PRIMARY_HOVER = PRIMARY_HOVER

    BORDER = BORDER

    TEXT = TEXT

    SUBTEXT = SUBTEXT

    FONT = FONT

    TITLE = (FONT, 32, "bold")

    PAGE_TITLE = (FONT, 28, "bold")

    HEADING = (FONT, 24, "bold")

    SUBHEADING = (FONT, 18, "bold")

    BODY = (FONT, 14)

    SMALL = (FONT, 12)

    BUTTON = (FONT, 14, "bold")

    SIDEBAR_WIDTH = 230

    CARD_RADIUS = 18

    BUTTON_HEIGHT = 42

    ENTRY_HEIGHT = 42

    # ---- new tokens added for the visual redesign ----

    SURFACE = SURFACE
    CARD_HOVER = CARD_HOVER
    HAIRLINE = HAIRLINE

    PRIMARY_SOFT = PRIMARY_SOFT
    SUCCESS = SUCCESS
    SUCCESS_SOFT = SUCCESS_SOFT
    WARNING = WARNING
    WARNING_SOFT = WARNING_SOFT
    DANGER = DANGER
    DANGER_HOVER = DANGER_HOVER
    DANGER_SOFT = DANGER_SOFT
    MUTED = MUTED

    CHART_LINE = CHART_LINE
    CHART_FILL = CHART_FILL
    CHART_GRID = CHART_GRID

    # Type scale additions
    EYEBROW = (FONT, 12, "bold")
    STAT_VALUE = (FONT, 30, "bold")
    STAT_LABEL = (FONT, 13)
    NAV_LABEL = (FONT, 14)

    # Spacing scale (4/8pt grid)
    SPACE_1 = 4
    SPACE_2 = 8
    SPACE_3 = 12
    SPACE_4 = 16
    SPACE_5 = 20
    SPACE_6 = 24
    SPACE_8 = 32

    # Radius scale
    RADIUS_SM = 8
    RADIUS_MD = 12
    RADIUS_LG = 16
    RADIUS_XL = 20
    RADIUS_PILL = 999

    SIDEBAR_WIDTH_NEW = 250
    NAVBAR_HEIGHT = 76