import customtkinter as ctk

from utils.theme import Theme
from utils.icons import get_icon

# Tracks how many toasts are currently stacked per toplevel window, so
# several toasts fired in quick succession stack instead of overlapping.
_active_toasts = {}

_KIND_STYLES = {
    "success": (Theme.SUCCESS, "trend_up"),
    "error": (Theme.DANGER, "warning"),
    "warning": (Theme.WARNING, "warning"),
    "info": (Theme.PRIMARY, "bell"),
}


def show_toast(widget, message, kind="success", duration_ms=2600):
    """
    Shows a small, non-blocking notification anchored to the
    bottom-right of the window that `widget` belongs to.

    widget: any widget already on screen (used to find the toplevel)
    message: text to display
    kind: "success" | "error" | "warning" | "info"
    """

    try:
        root = widget.winfo_toplevel()
    except Exception:
        return

    color, icon_name = _KIND_STYLES.get(kind, _KIND_STYLES["info"])

    stack_index = _active_toasts.get(root, 0)
    _active_toasts[root] = stack_index + 1

    toast = ctk.CTkFrame(
        root,
        fg_color=Theme.CARD,
        corner_radius=Theme.RADIUS_MD,
        border_width=1,
        border_color=color
    )

    inner = ctk.CTkFrame(toast, fg_color="transparent")
    inner.pack(padx=Theme.SPACE_4, pady=Theme.SPACE_3)

    ctk.CTkLabel(
        inner,
        image=get_icon(icon_name, color=color, size=16),
        text=""
    ).pack(side="left", padx=(0, Theme.SPACE_2))

    ctk.CTkLabel(
        inner,
        text=message,
        font=Theme.BODY,
        text_color=Theme.TEXT
    ).pack(side="left")

    y_offset = 20 + stack_index * 56

    toast.place(relx=0.99, rely=1.0, x=0, y=-y_offset, anchor="se")

    def dismiss():
        try:
            toast.destroy()
        except Exception:
            pass
        _active_toasts[root] = max(0, _active_toasts.get(root, 1) - 1)

    root.after(duration_ms, dismiss)

    return toast
