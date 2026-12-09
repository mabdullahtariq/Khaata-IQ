"""
Procedural icon set for Khaata IQ.

CustomTkinter has no built-in icon set, and the project ships no icon
assets. Rather than pulling in an external icon font/package, this
module draws a small, consistent set of flat glyph icons at runtime
with PIL and exposes them as CTkImage, so every page in the app can
reference the same icon in the same style.

Usage:
    from utils.icons import get_icon
    img = get_icon("box", color="#F9FAFB", size=22)
    ctk.CTkLabel(parent, image=img, text="")
"""

import customtkinter as ctk
from PIL import Image, ImageDraw

_CACHE = {}

_SCALE = 4  # supersampling factor for smooth (antialiased) edges


def _canvas(size):
    dim = size * _SCALE
    return Image.new("RGBA", (dim, dim), (0, 0, 0, 0)), dim


def _finish(img, size):
    return img.resize((size, size), Image.LANCZOS)


def _draw_box(size, color, weight):
    img, d = _canvas(size)
    draw = ImageDraw.Draw(img)
    pad = d * 0.12
    top = d * 0.32
    draw.line([(pad, top), (d / 2, pad), (d - pad, top)], fill=color, width=weight, joint="curve")
    draw.polygon(
        [(pad, top), (d / 2, top + (d / 2 - top) * 0.55), (d - pad, top)],
        outline=color, width=weight
    )
    draw.line([(pad, top), (pad, d - pad)], fill=color, width=weight)
    draw.line([(d - pad, top), (d - pad, d - pad)], fill=color, width=weight)
    draw.line([(pad, d - pad), (d / 2, d - pad - (d - pad - top) * 0.15), (d - pad, d - pad)],
              fill=color, width=weight, joint="curve")
    draw.line([(d / 2, top + (d / 2 - top) * 0.55), (d / 2, d - pad - (d - pad - top) * 0.15)],
              fill=color, width=weight)
    return _finish(img, size)


def _draw_cash(size, color, weight):
    img, d = _canvas(size)
    draw = ImageDraw.Draw(img)
    pad = d * 0.12
    draw.rounded_rectangle([pad, d * 0.28, d - pad, d * 0.72], radius=d * 0.08,
                            outline=color, width=weight)
    r = d * 0.13
    draw.ellipse([d / 2 - r, d / 2 - r, d / 2 + r, d / 2 + r], outline=color, width=weight)
    return _finish(img, size)


def _draw_cart(size, color, weight):
    img, d = _canvas(size)
    draw = ImageDraw.Draw(img)
    draw.line([(d * 0.1, d * 0.15), (d * 0.22, d * 0.15), (d * 0.32, d * 0.62), (d * 0.82, d * 0.62)],
               fill=color, width=weight, joint="curve")
    draw.line([(d * 0.32, d * 0.62), (d * 0.4, d * 0.3), (d * 0.9, d * 0.3), (d * 0.82, d * 0.62)],
               fill=color, width=weight, joint="curve")
    r = d * 0.06
    for cx in (d * 0.4, d * 0.72):
        cy = d * 0.85
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=color, width=weight)
    return _finish(img, size)


def _draw_warning(size, color, weight):
    img, d = _canvas(size)
    draw = ImageDraw.Draw(img)
    pad = d * 0.08
    draw.polygon(
        [(d / 2, pad), (d - pad, d - pad), (pad, d - pad)],
        outline=color, width=weight
    )
    draw.line([(d / 2, d * 0.4), (d / 2, d * 0.68)], fill=color, width=weight)
    r = d * 0.035
    draw.ellipse([d / 2 - r, d * 0.78 - r, d / 2 + r, d * 0.78 + r], fill=color)
    return _finish(img, size)


def _draw_chart(size, color, weight):
    img, d = _canvas(size)
    draw = ImageDraw.Draw(img)
    pad = d * 0.12
    draw.line([(pad, pad), (pad, d - pad), (d - pad, d - pad)], fill=color, width=weight, joint="curve")
    bars = [(0.25, 0.55), (0.45, 0.35), (0.65, 0.68), (0.85, 0.25)]
    for x, h in bars:
        bx = pad + x * (d - 2 * pad)
        draw.line([(bx, d - pad), (bx, d - pad - h * (d - 2 * pad))], fill=color, width=weight)
    return _finish(img, size)


def _draw_tag(size, color, weight):
    img, d = _canvas(size)
    draw = ImageDraw.Draw(img)
    draw.polygon(
        [(d * 0.15, d * 0.15), (d * 0.6, d * 0.15), (d * 0.88, d * 0.43),
         (d * 0.55, d * 0.85), (d * 0.15, d * 0.45)],
        outline=color, width=weight
    )
    r = d * 0.05
    cx, cy = d * 0.32, d * 0.32
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)
    return _finish(img, size)


def _draw_users(size, color, weight):
    img, d = _canvas(size)
    draw = ImageDraw.Draw(img)
    for cx, r, cy in [(d * 0.35, d * 0.14, d * 0.32), (d * 0.68, d * 0.11, d * 0.36)]:
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=color, width=weight)
    draw.arc([d * 0.12, d * 0.5, d * 0.58, d * 0.95], 200, 340, fill=color, width=weight)
    draw.arc([d * 0.48, d * 0.55, d * 0.92, d * 0.92], 200, 340, fill=color, width=weight)
    return _finish(img, size)


def _draw_bell(size, color, weight):
    img, d = _canvas(size)
    draw = ImageDraw.Draw(img)
    draw.arc([d * 0.22, d * 0.15, d * 0.78, d * 0.75], 180, 360, fill=color, width=weight)
    draw.line([(d * 0.22, d * 0.55), (d * 0.15, d * 0.78)], fill=color, width=weight)
    draw.line([(d * 0.78, d * 0.55), (d * 0.85, d * 0.78)], fill=color, width=weight)
    draw.line([(d * 0.15, d * 0.78), (d * 0.85, d * 0.78)], fill=color, width=weight)
    r = d * 0.06
    draw.ellipse([d / 2 - r, d * 0.82 - r, d / 2 + r, d * 0.82 + r], outline=color, width=weight)
    return _finish(img, size)


def _draw_trend_up(size, color, weight):
    img, d = _canvas(size)
    draw = ImageDraw.Draw(img)
    pts = [(d * 0.12, d * 0.75), (d * 0.38, d * 0.45), (d * 0.55, d * 0.6), (d * 0.88, d * 0.2)]
    draw.line(pts, fill=color, width=weight, joint="curve")
    draw.line([(d * 0.7, d * 0.2), (d * 0.88, d * 0.2), (d * 0.88, d * 0.38)], fill=color, width=weight, joint="curve")
    return _finish(img, size)


def _draw_search(size, color, weight):
    img, d = _canvas(size)
    draw = ImageDraw.Draw(img)
    r = d * 0.28
    cx, cy = d * 0.42, d * 0.42
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=color, width=weight)
    draw.line([(cx + r * 0.75, cy + r * 0.75), (d * 0.88, d * 0.88)], fill=color, width=weight)
    return _finish(img, size)


def _draw_user_circle(size, color, weight):
    img, d = _canvas(size)
    draw = ImageDraw.Draw(img)
    pad = d * 0.08
    draw.ellipse([pad, pad, d - pad, d - pad], outline=color, width=weight)
    r = d * 0.13
    draw.ellipse([d / 2 - r, d * 0.3 - r, d / 2 + r, d * 0.3 + r], outline=color, width=weight)
    draw.arc([d * 0.24, d * 0.48, d * 0.76, d * 0.95], 200, 340, fill=color, width=weight)
    return _finish(img, size)


def _draw_wifi(size, color, weight):
    img, d = _canvas(size)
    draw = ImageDraw.Draw(img)
    cx, cy = d / 2, d * 0.78
    for i, r in enumerate([0.2, 0.4, 0.62]):
        rad = d * r
        draw.arc([cx - rad, cy - rad, cx + rad, cy + rad], 225, 315, fill=color, width=weight)
    dot_r = d * 0.045
    draw.ellipse([cx - dot_r, cy - dot_r, cx + dot_r, cy + dot_r], fill=color)
    return _finish(img, size)


def _draw_layers(size, color, weight):
    img, d = _canvas(size)
    draw = ImageDraw.Draw(img)
    for offset in (0, 0.22):
        y = d * (0.3 + offset)
        draw.polygon(
            [(d / 2, y - d * 0.15), (d * 0.85, y), (d / 2, y + d * 0.15), (d * 0.15, y)],
            outline=color, width=weight
        )
    return _finish(img, size)


def _draw_home(size, color, weight):
    img, d = _canvas(size)
    draw = ImageDraw.Draw(img)
    draw.line(
        [(d * 0.12, d * 0.5), (d / 2, d * 0.15), (d * 0.88, d * 0.5)],
        fill=color, width=weight, joint="curve"
    )
    draw.line([(d * 0.22, d * 0.42), (d * 0.22, d * 0.85), (d * 0.78, d * 0.85), (d * 0.78, d * 0.42)],
              fill=color, width=weight, joint="curve")
    draw.line([(d * 0.42, d * 0.85), (d * 0.42, d * 0.6), (d * 0.58, d * 0.6), (d * 0.58, d * 0.85)],
              fill=color, width=weight, joint="curve")
    return _finish(img, size)


def _draw_gear(size, color, weight):
    img, d = _canvas(size)
    draw = ImageDraw.Draw(img)
    cx, cy = d / 2, d / 2
    r_outer = d * 0.36
    r_inner = d * 0.16
    import math
    teeth = 8
    for i in range(teeth):
        angle = (2 * math.pi / teeth) * i
        x1 = cx + r_outer * 0.82 * math.cos(angle)
        y1 = cy + r_outer * 0.82 * math.sin(angle)
        x2 = cx + r_outer * 1.05 * math.cos(angle)
        y2 = cy + r_outer * 1.05 * math.sin(angle)
        draw.line([(x1, y1), (x2, y2)], fill=color, width=weight)
    draw.ellipse([cx - r_outer * 0.82, cy - r_outer * 0.82, cx + r_outer * 0.82, cy + r_outer * 0.82],
                 outline=color, width=weight)
    draw.ellipse([cx - r_inner, cy - r_inner, cx + r_inner, cy + r_inner], outline=color, width=weight)
    return _finish(img, size)


def _draw_receipt(size, color, weight):
    img, d = _canvas(size)
    draw = ImageDraw.Draw(img)
    pad = d * 0.18
    top = d * 0.1
    bottom = d * 0.92
    draw.line([(pad, top), (d - pad, top), (d - pad, bottom)], fill=color, width=weight, joint="curve")
    n = 4
    step = (bottom - top) * 0.12
    x = d - pad
    y = bottom
    zig = [(x, y)]
    for i in range(n):
        y2 = bottom - step * (i + 1)
        x2 = pad if i % 2 == 0 else pad + (x - pad) * 0.15
        zig.append((x2 if i % 2 == 0 else x, y2))
    draw.line([(pad, top), (pad, bottom)], fill=color, width=weight)
    for i, yy in enumerate([d * 0.32, d * 0.48, d * 0.64]):
        draw.line([(pad + d * 0.1, yy), (d - pad - d * 0.1, yy)], fill=color, width=max(2, weight - 1))
    return _finish(img, size)


_DRAWERS = {
    "box": _draw_box,
    "cash": _draw_cash,
    "cart": _draw_cart,
    "warning": _draw_warning,
    "chart": _draw_chart,
    "tag": _draw_tag,
    "users": _draw_users,
    "bell": _draw_bell,
    "trend_up": _draw_trend_up,
    "search": _draw_search,
    "user_circle": _draw_user_circle,
    "wifi": _draw_wifi,
    "layers": _draw_layers,
    "home": _draw_home,
    "gear": _draw_gear,
    "receipt": _draw_receipt,
}


def get_icon(name, color="#F9FAFB", size=22, weight=None):
    """
    Returns a cached CTkImage for the given icon name/color/size.
    Safe to call repeatedly (e.g. inside a rebuilt page) - identical
    calls reuse the same rendered image instead of redrawing.
    """

    if weight is None:
        weight = max(2, size // 11) * _SCALE

    key = (name, color, size, weight)

    if key in _CACHE:
        return _CACHE[key]

    drawer = _DRAWERS.get(name, _draw_box)

    pil_image = drawer(size, color, weight)

    image = ctk.CTkImage(
        light_image=pil_image,
        dark_image=pil_image,
        size=(size, size)
    )

    _CACHE[key] = image

    return image
