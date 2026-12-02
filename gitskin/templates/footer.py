"""Fallback footer, 1200x160. Used when there's no freeform art in themes/<name>/art/."""

from ..lib.svg import anim_guard, esc, fmt, font_attrs, glow_filter, heading_text, pal, slant, svg_doc, text_width
from .decor import shapes

W, H = 1200, 160


def render(theme: dict, mode: str, profile: dict | None = None, theme_dir=None) -> str:
    c = pal(theme, mode)
    deco_css, deco_svg = shapes(theme, mode, W, H, 30, "footer", clear=(120, 40, 1080, 125))
    text = heading_text(theme, theme["copy"]["footerText"])
    size = 38
    while text_width(theme, "heading", text, size) > W - 120 and size > 20:
        size -= 2
    glow = theme["effects"]["glow"]
    outline = "#000000" if mode == "dark" else c.background
    glow_attr = ' filter="url(#g)"' if glow else ""
    t = (f'<text x="{W // 2}" y="{fmt(H / 2 + size / 3)}" text-anchor="middle" {font_attrs(theme, "heading", size)} fill="{c.primary}" '
         f'stroke="{outline}" stroke-width="6" paint-order="stroke" stroke-linejoin="round"{glow_attr}>{esc(text)}</text>')
    body = f'<g opacity=".8">{deco_svg}</g>' + slant(theme, t, W / 2, H / 2)
    return svg_doc(W, H, theme["copy"]["footerText"], body, deco_css + anim_guard(theme), glow_filter("g", 4) if glow else "")
