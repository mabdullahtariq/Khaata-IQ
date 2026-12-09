import threading
from tkinter import messagebox

import customtkinter as ctk

from config import (
    APP_NAME,
    VERSION,
    MIN_WIDTH,
    MIN_HEIGHT,
    WINDOW_WIDTH,
    WINDOW_HEIGHT
)

from utils.theme import Theme
from utils import events
from utils.helpers import log_error

from services.powerbi_export_service import on_data_changed as export_powerbi_csvs

from views.splash_view import SplashView

from views.login_view import LoginView

from views.dashboard_view import DashboardView


class RetailIQ(ctk.CTk):

    def __init__(self):

     super().__init__()

     # Tkinter normally just prints exceptions raised inside a button
     # click / event callback to stderr and carries on - which means
     # on a packaged desktop app, the user never sees them and they're
     # lost the moment the console closes. Log them and show a
     # friendly dialog instead, so an unexpected bug becomes a
     # recoverable message rather than a silent no-op or, worse, a
     # console-only traceback nobody will ever see.
     self.report_callback_exception = self._handle_callback_exception

     Theme.initialize()

     self._apply_saved_appearance()

     events.subscribe(events.DATA_CHANGED, export_powerbi_csvs)

     threading.Thread(target=export_powerbi_csvs, daemon=True).start()

     self.title(f"{APP_NAME} v{VERSION}")

     self._apply_maximized_state()

     self.minsize(MIN_WIDTH, MIN_HEIGHT)

     self.configure(fg_color=Theme.BG)

     self.current_view = None

     # DON'T withdraw

     self.attributes("-alpha", 0)

     splash = SplashView(self)

     self.wait_window(splash)

     self.attributes("-alpha", 1)

     self.after(50, self._apply_maximized_state)

     self.lift()

     self.focus_force()

     self.show_login()

    def _apply_maximized_state(self):
        """
        Maximizes the window (title bar, min/max/close buttons, and
        taskbar all remain visible - this is NOT the same as
        attributes("-fullscreen", True), which hides all of that for
        a kiosk-style UX instead).

        Called twice: once early during startup, and again shortly
        after the window actually becomes visible (post-splash) since
        "zoomed" can fail to stick if applied before the window is
        fully realized/mapped by the window manager.
        """

        try:
            self.state("zoomed")          # Windows
        except Exception:
            try:
                self.attributes("-zoomed", True)   # Linux
            except Exception:
                # Neither approach is supported - fall back to the
                # configured default geometry rather than leaving the
                # window at Tk's arbitrary initial size.
                self.center()

    def _handle_callback_exception(self, exc_type, exc_value, exc_traceback):

        log_error("Tkinter callback", exc_value)

        try:
            messagebox.showerror(
                "Unexpected Error",
                "Something went wrong, but Khaata IQ is still running.\n\n"
                f"{exc_value}"
            )
        except Exception:
            pass

    def _apply_saved_appearance(self):

        try:
            from controllers.settings_controller import SettingsController

            settings = SettingsController()
            mode = settings.get("appearance_mode")
            settings.close()

            if mode:
                ctk.set_appearance_mode(mode)

        except Exception:
            # Falls back to the default theme from config.py - a
            # missing/unreadable preference should never block startup.
            pass

    def center(self):

        self.update_idletasks()

        x = (self.winfo_screenwidth() - WINDOW_WIDTH) // 2
        y = (self.winfo_screenheight() - WINDOW_HEIGHT) // 2

        self.geometry(
            f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}+{x}+{y}"
        )

    # -----------------------------

    def clear_view(self):

        if self.current_view is not None:

            self.current_view.destroy()

            self.current_view = None

    # -----------------------------

    def show_login(self):

        self.clear_view()

        self.current_view = LoginView(

            self,

            self.login_success

        )

    # -----------------------------

    def login_success(self, user):

        self.clear_view()

        self.current_view = DashboardView(

            self,

            user,

            on_logout=self.logout

        )

    # -----------------------------

    def logout(self):

        self.show_login()