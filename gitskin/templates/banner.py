"""Fallback hero banner, 1200x400. Used when there's no freeform art in themes/<name>/art/.

If theme.assets.banner.heroArt is "user-image", the user's picture becomes the background.
"""

import base64
from pathlib import Path

from ..lib.color import mix
from ..lib.svg import anim_guard, esc, font_attrs, glow_filter, heading_text, pal, slant, svg_doc, text_width
from .decor import shapes, texture

W, H = 1200, 400
MIME = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".gif": "image/gif",
        ".webp": "image/webp", ".svg": "image/svg+xml"}


def _user_image(theme: dict, theme_dir: Path) -> str:
    file = Path(theme_dir) / theme["assets"]["banner"]["userImage"]
    if not file.exists():
        raise FileNotFoundError(f"hero image not found: {file}")
    data = base64.b64encode(file.read_bytes()).decode("ascii")
    # embedded as a data: URI, the only way an SVG on GitHub can show a picture
    return (f'<image href="data:{MIME[file.suffix.lower()]};base64,{data}" x="0" y="0" width="{W}" height="{H}" '
            'preserveAspectRatio="xMidYMid slice"/>')


def render(theme: dict, mode: str, profile: dict, theme_dir=None) -> str:
    c = pal(theme, mode)
    is_image = theme["assets"]["banner"]["heroArt"] == "user-image"
    deco_css, deco_svg = shapes(theme, mode, W, H, 46, "banner", clear=(150, 100, 1050, 320))
    tex_defs, tex_svg = texture(theme, mode, W, H)

    title = heading_text(theme, f"Hi, I'm {profile['name']}")
    size = 92
    while text_width(theme, "heading", title, size) > W - 160 and size > 40:
        size -= 4

    glow = theme["effects"]["glow"]
    defs = (f'<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c.background}"/>'
            f'<stop offset=".65" stop-color="{c.surface}"/><stop offset="1" stop-color="{mix(c.primary, c.background, 0.7)}"/></linearGradient>'
            f'<linearGradient id="shade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c.background}" stop-opacity=".15"/>'
            f'<stop offset=".5" stop-color="{c.background}" stop-opacity=".55"/><stop offset="1" stop-color="{c.background}" stop-opacity=".85"/></linearGradient>'
            f'<linearGradient id="tg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{mix(c.primary, "#ffffff", 0.35)}"/>'
            f'<stop offset="1" stop-color="{c.primary}"/></linearGradient>'
            + (glow_filter("g", 6) if glow else "") + tex_defs)
    style = (deco_css + ".ttl{animation:pop 4s ease-in-out infinite}"
             "@keyframes pop{0%,100%{transform:translateY(0)}50%{transform:translateY(-4px)}}" + anim_guard(theme))

    ty = 250 if is_image else 190
    outline = "#000000" if mode == "dark" else c.background
    glow_attr = ' filter="url(#g)"' if glow else ""
    title_svg = (f'<text class="ttl" x="{W // 2}" y="{ty}" text-anchor="middle" {font_attrs(theme, "heading", size)} fill="url(#tg)" '
                 f'stroke="{outline}" stroke-width="8" paint-order="stroke" stroke-linejoin="round"{glow_attr}>{esc(title)}</text>')
    sub = (f'<text x="{W // 2}" y="{ty + 50 if is_image else 250}" text-anchor="middle" {font_attrs(theme, "heading", 32)} fill="{c.secondary}" '
           f'stroke="{c.background}" stroke-width="6" paint-order="stroke">{esc(heading_text(theme, profile["role"]))}</text>'
           f'<text x="{W // 2}" y="{ty + 90 if is_image else 300}" text-anchor="middle" {font_attrs(theme, "body", 20)} fill="{c.text}" '
           f'stroke="{c.background}" stroke-width="4" paint-order="stroke">{esc(theme["copy"]["tagline"])}</text>')

    if is_image:
        body = _user_image(theme, theme_dir) + f'<rect width="{W}" height="{H}" fill="url(#shade)"/>' + tex_svg
    else:
        body = f'<rect width="{W}" height="{H}" fill="url(#sky)"/>' + deco_svg + tex_svg
    body += slant(theme, title_svg, W / 2, ty) + sub
    return svg_doc(W, H, f"{title} — {profile['role']}", body, style, defs)
