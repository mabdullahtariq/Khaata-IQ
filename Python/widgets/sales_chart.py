import customtkinter as ctk

import matplotlib
matplotlib.use("Agg")

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from utils.theme import Theme


class SalesChartCard(ctk.CTkFrame):
    """
    Card containing a small embedded line/area chart of monthly sales.
    Purely presentational - takes rows shaped like
    AnalyticsController.monthly_sales() ({"month": "YYYY-MM", "total": n}).
    """

    def __init__(self, master, title="Monthly Sales", height=None):

        kwargs = {}
        if height is not None:
            kwargs["height"] = height

        super().__init__(
            master,
            fg_color=Theme.CARD,
            corner_radius=Theme.RADIUS_LG,
            border_width=1,
            border_color=Theme.HAIRLINE,
            **kwargs
        )

        if height is not None:
            self.pack_propagate(False)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=Theme.SPACE_5, pady=(Theme.SPACE_5, 0))

        ctk.CTkLabel(
            header,
            text=title,
            font=Theme.SUBHEADING,
            text_color=Theme.TEXT,
            anchor="w"
        ).pack(side="left")

        self.subtitle = ctk.CTkLabel(
            header,
            text="",
            font=Theme.SMALL,
            text_color=Theme.MUTED,
            anchor="e"
        )
        self.subtitle.pack(side="right")

        self.chart_area = ctk.CTkFrame(self, fg_color="transparent")
        self.chart_area.pack(fill="both", expand=True, padx=Theme.SPACE_4, pady=Theme.SPACE_3)

        self.canvas_widget = None

        self.empty_state()

    # -------------------------------------------------

    def _clear(self):
        if self.canvas_widget is not None:
            self.canvas_widget.get_tk_widget().destroy()
            self.canvas_widget = None
        for w in self.chart_area.winfo_children():
            w.destroy()

    def empty_state(self):

        self._clear()

        ctk.CTkLabel(
            self.chart_area,
            text="No sales recorded yet",
            font=Theme.BODY,
            text_color=Theme.MUTED
        ).pack(expand=True)

    def load(self, rows):

        self._clear()

        if not rows:
            self.empty_state()
            return

        months = [r["month"] for r in rows]
        totals = [float(r["total"] or 0) for r in rows]

        self.subtitle.configure(text=f"{months[0]} → {months[-1]}")

        fig = Figure(figsize=(5, 2.4), dpi=100)
        fig.patch.set_facecolor(Theme.CARD)

        ax = fig.add_subplot(111)
        ax.set_facecolor(Theme.CARD)

        x = range(len(months))

        ax.plot(x, totals, color=Theme.CHART_LINE, linewidth=2.4, solid_capstyle="round", zorder=3)
        ax.fill_between(x, totals, color=Theme.CHART_LINE, alpha=0.15, zorder=2)
        ax.scatter([x[-1]], [totals[-1]], color=Theme.CHART_LINE, s=28, zorder=4)

        ax.set_xticks(list(x))
        ax.set_xticklabels(months, fontsize=8, color=Theme.SUBTEXT)
        ax.tick_params(axis="y", labelsize=8, colors=Theme.SUBTEXT)

        for spine in ("top", "right", "left"):
            ax.spines[spine].set_visible(False)
        ax.spines["bottom"].set_color(Theme.CHART_GRID)

        ax.yaxis.grid(True, color=Theme.CHART_GRID, linewidth=0.7, alpha=0.6)
        ax.set_axisbelow(True)

        fig.tight_layout(pad=0.6)

        self.canvas_widget = FigureCanvasTkAgg(fig, master=self.chart_area)
        self.canvas_widget.draw()
        self.canvas_widget.get_tk_widget().configure(
            bg=Theme.CARD,
            highlightthickness=0
        )
        self.canvas_widget.get_tk_widget().pack(fill="both", expand=True)
