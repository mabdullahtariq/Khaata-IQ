"""
Desktop shortcut creation (Windows only).

Uses PowerShell's built-in WScript.Shell COM object to create a .lnk
file - no extra Python package (e.g. pywin32/winshell) required.
"""

import subprocess
import sys
from pathlib import Path

from config import BASE_DIR

SHORTCUT_NAME = "Khaata IQ.lnk"


def _get_desktop_path():
    """
    Resolves the current user's actual Desktop folder via the Windows
    API, rather than assuming it's always ~/Desktop - many modern
    Windows setups redirect Desktop into OneDrive, which would make a
    hardcoded ~/Desktop path wrong.
    """

    try:
        import ctypes
        from ctypes import wintypes

        CSIDL_DESKTOPDIRECTORY = 0x0010
        SHGFP_TYPE_CURRENT = 0

        buf = ctypes.create_unicode_buffer(wintypes.MAX_PATH)

        ctypes.windll.shell32.SHGetFolderPathW(
            None, CSIDL_DESKTOPDIRECTORY, None, SHGFP_TYPE_CURRENT, buf
        )

        if buf.value:
            return Path(buf.value)

    except Exception:
        pass

    # Fallback if the WinAPI call is unavailable for some reason.
    return Path.home() / "Desktop"


def _resolve_target():
    """
    Returns (target_path, arguments, working_directory) for the
    shortcut, supporting both:
      - running from source: python main.py
      - a future packaged build: KhaataIQ.exe (PyInstaller-style
        frozen executable, detected via sys.frozen)
    """

    if getattr(sys, "frozen", False):

        target = Path(sys.executable)
        arguments = ""
        working_dir = target.parent

    else:

        main_py = BASE_DIR / "main.py"
        target = Path(sys.executable)
        arguments = f'"{main_py}"'
        working_dir = BASE_DIR

    return str(target), arguments, str(working_dir)


def create_desktop_shortcut():
    """
    Creates a "Khaata IQ" shortcut on the current user's Desktop.

    Returns a (status, message) tuple:
      status "exists"  - shortcut was already there, nothing created
      status "created" - shortcut created successfully
      status "error"   - something went wrong; message has details
    """

    if sys.platform != "win32":
        return "error", "Desktop shortcuts are only supported on Windows."

    desktop = _get_desktop_path()
    shortcut_path = desktop / SHORTCUT_NAME

    if shortcut_path.exists():
        return "exists", "Khaata IQ is already on your Desktop."

    target, arguments, working_dir = _resolve_target()

    # WScript.Shell is a built-in Windows COM object, accessible from
    # PowerShell with no extra Python dependency, used only to write
    # this one .lnk file to a path we control.
    ps_script = (
        '$WshShell = New-Object -ComObject WScript.Shell\n'
        f'$Shortcut = $WshShell.CreateShortcut("{shortcut_path}")\n'
        f'$Shortcut.TargetPath = "{target}"\n'
        f"$Shortcut.Arguments = '{arguments}'\n"
        f'$Shortcut.WorkingDirectory = "{working_dir}"\n'
        '$Shortcut.WindowStyle = 1\n'
        '$Shortcut.Description = "Khaata IQ"\n'
        '$Shortcut.Save()\n'
    )

    try:
        result = subprocess.run(
            ["powershell", "-NoProfile", "-NonInteractive", "-Command", ps_script],
            capture_output=True,
            text=True,
            timeout=15
        )

        if result.returncode != 0 or not shortcut_path.exists():
            detail = result.stderr.strip() or "Unknown error."
            return "error", f"Could not create the shortcut: {detail}"

        return "created", "Khaata IQ shortcut added to your Desktop."

    except Exception as e:
        return "error", f"Could not create the shortcut: {e}"
