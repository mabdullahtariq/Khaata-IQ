"""
Small shared utility helpers.
"""

import traceback
from pathlib import Path
from datetime import datetime

from config import BASE_DIR, EXPORT_DIR

LOG_PATH = BASE_DIR / "retailiq.log"


def get_company_info():
    """
    Pulls company details from Settings (if the user filled them in),
    so receipts and reports can carry real business info instead of
    being hardcoded to "Khaata IQ". Falls back to sensible
    defaults. Shared by receipt_service.py, excel_service.py, and
    pdf_service.py so this lookup lives in exactly one place.
    """

    try:
        from controllers.settings_controller import SettingsController

        settings = SettingsController()

        info = {
            "name": settings.get("company_name") or "Khaata IQ",
            "address": settings.get("company_address") or "",
            "phone": settings.get("company_phone") or "",
            "email": settings.get("company_email") or "",
        }

        settings.close()

        return info

    except Exception:
        return {"name": "Khaata IQ", "address": "", "phone": "", "email": ""}


def resolve_export_dir():
    """
    Returns the base export folder: a custom path saved in Settings
    if the user configured one, otherwise the default project-level
    Exports/ folder. Falls back to the default on any error (e.g. a
    saved path that no longer exists/isn't writable) so a stale
    setting can never block an export outright.
    """

    try:
        from controllers.settings_controller import SettingsController

        settings = SettingsController()
        custom_path = settings.get("export_folder")
        settings.close()

        if custom_path:
            path = Path(custom_path)
            path.mkdir(parents=True, exist_ok=True)
            return path

    except Exception:
        pass

    return EXPORT_DIR


def _resolve_subfolder(name):
    """Shared implementation for the three subfolder resolvers below -
    keeps the "base folder + fixed subfolder name, always created"
    logic in exactly one place."""

    path = resolve_export_dir() / name
    path.mkdir(parents=True, exist_ok=True)
    return path


def resolve_reports_dir():
    """Where Sales/Inventory/Low Stock reports (Excel/PDF/CSV) are saved."""
    return _resolve_subfolder("Reports")


def resolve_receipts_dir():
    """Where POS receipt PDFs are saved."""
    return _resolve_subfolder("Receipts")


def resolve_powerbi_dir():
    """Where the Power BI CSV data export is saved."""
    return _resolve_subfolder("PowerBI")


def open_file(path):
    """
    Opens a file with the OS's default application (PDF viewer, Excel,
    etc). Best-effort only - if the platform/environment doesn't
    support it, this silently does nothing rather than raising, since
    failing to auto-open a file should never be treated as an error
    when the file itself was generated successfully.
    """

    import sys
    import subprocess

    try:
        path = str(path)

        if sys.platform.startswith("win"):
            import os
            os.startfile(path)  # noqa: this attribute only exists on Windows
        elif sys.platform == "darwin":
            subprocess.Popen(["open", path])
        else:
            subprocess.Popen(["xdg-open", path])

    except Exception:
        pass


def center_on_parent(window, parent, width, height):
    """
    Positions a CTkToplevel dialog centered over its parent window,
    instead of leaving it wherever the OS/window manager happens to
    place a new top-level window (often the corner of the screen).
    """

    try:
        parent.update_idletasks()

        px = parent.winfo_rootx()
        py = parent.winfo_rooty()
        pw = parent.winfo_width()
        ph = parent.winfo_height()

        x = px + max(0, (pw - width) // 2)
        y = py + max(0, (ph - height) // 2)

        window.geometry(f"{width}x{height}+{x}+{y}")

    except Exception:
        # Falls back to just setting a size - a dialog that isn't
        # perfectly centered is far better than one that fails to open.
        window.geometry(f"{width}x{height}")


def log_error(context, error):
    """
    Appends an unexpected error to retailiq.log with a timestamp and
    full traceback, so issues that only show a friendly messagebox to
    the user can still be diagnosed later.

    context: short string describing where this happened, e.g.
             "ProductDialog.save" or "RFIDService.read_loop"
    """

    try:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        with open(LOG_PATH, "a", encoding="utf-8") as f:
            f.write(f"\n[{timestamp}] {context}\n")
            f.write(traceback.format_exc())
            f.write("\n")

    except Exception:
        # Logging must never itself crash the app - if we can't write
        # the log, there's nothing further to do about it.
        pass
