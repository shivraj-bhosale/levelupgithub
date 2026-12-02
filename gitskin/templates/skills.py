"""Skills strip, width 1200. Styles: orbs | badges | blocks."""

import math
import re

from ..lib.color import mix
from ..lib.svg import Rng, anim_guard, dur, esc, fmt, font_attrs, glow_filter, pal, svg_doc, text_width

W, PER_ROW = 1200, 7
CELL = W / PER_ROW

STAR_LAYOUT = {
    1: [(0, 0)], 2: [(-12, -8), (12, 8)], 3: [(0, -14), (-13, 9), (13, 9)],
    4: [(-12, -12), (12, -12), (-12, 12), (12, 12)],
    5: [(0, 0), (-15, -15), (15, -15), (-15, 15), (15, 15)],
    6: [(-12, -18), (12, -18), (-20, 0), (20, 0), (-12, 18), (12, 18)],
    7: [(0, 0), (-12, -18), (12, -18), (-21, 0), (21, 0), (-12, 18), (12, 18)],
}


def _star(cx: float, cy: float, r_outer: float, fill: str) -> str:
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        r = r_outer * 0.45 if i % 2 else r_outer
        pts.append(f"{fmt(cx + r * math.cos(a))},{fmt(cy + r * math.sin(a))}")
    return f'<polygon points="{" ".join(pts)}" fill="{fill}"/>'


def _grid(n: int, row_h: float, top: float) -> list[tuple[float, float]]:
    """Centres of n items laid out in centred rows of up to 7."""
    out = []
    for i in range(n):
        row = i // PER_ROW
        in_row = min(PER_ROW, n - row * PER_ROW)
        start = (W - in_row * CELL) / 2
        out.append((start + CELL * (i % PER_ROW) + CELL / 2, top + row * row_h))
    return out


def _label(theme, c, text, x, y):
    return (f'<text x="{fmt(x)}" y="{fmt(y)}" text-anchor="middle" {font_attrs(theme, "heading", 22)} fill="{c.primary}" '
            f'stroke="{c.background}" stroke-width="5" paint-order="stroke" stroke-linejoin="round">{esc(text)}</text>')


def _orbs(theme, mode, c, items, rng):
    height = math.ceil(len(items) / PER_ROW) * 190 + 10
    starred = any(re.search("star", m["name"] + m["description"], re.I) for m in theme["motifs"])
    defs = (f'<radialGradient id="og" cx=".38" cy=".35" r=".75"><stop offset="0" stop-color="{mix(c.primary, "#ffffff", 0.7)}"/>'
            f'<stop offset=".45" stop-color="{c.primary}"/><stop offset="1" stop-color="{mix(c.primary, "#000000", 0.4)}"/></radialGradient>')
    style = f".orb{{animation:bob {dur(theme, 2.8)} ease-in-out infinite alternate}}@keyframes bob{{to{{transform:translateY(-8px)}}}}"
    body = ""
    for i, (cx, cy) in enumerate(_grid(len(items), 190, 80)):
        n = i % 7 + 1
        size = 14 if n == 1 else 10 if n <= 3 else 8
        stars = "".join(_star(cx + dx, cy + dy + 2, size, c.highlight) for dx, dy in STAR_LAYOUT[n]) if starred else ""
        body += (f'<g class="orb" style="animation-delay:-{fmt(i * 0.35)}s">'
                 f'<circle cx="{fmt(cx)}" cy="{cy}" r="60" fill="{c.primary}" opacity=".2"/>'
                 f'<circle cx="{fmt(cx)}" cy="{cy}" r="50" fill="url(#og)" stroke="{mix(c.primary, "#000000", 0.65)}" stroke-width="4"/>{stars}'
                 f'<ellipse cx="{fmt(cx - 18)}" cy="{cy - 22}" rx="14" ry="8" fill="#fff" opacity=".7" transform="rotate(-30 {fmt(cx - 18)} {cy - 22})"/></g>'
                 + _label(theme, c, items[i], cx, cy + 92))
    return height, style, defs, body


def _blocks(theme, mode, c, items, rng):
    height = math.ceil(len(items) / PER_ROW) * 170 + 10
    style = f".blk{{animation:hop {dur(theme, 1.6)} steps(2) infinite}}@keyframes hop{{50%{{transform:translateY(-6px)}}}}"
    top, front = c.primary, c.secondary
    side, speck = mix(c.secondary, "#000000", 0.35), mix(c.secondary, "#000000", 0.2)
    body = ""
    for i, (cx, cy) in enumerate(_grid(len(items), 170, 40)):
        x, y = cx - 37, cy
        tex = "".join(f'<rect x="{fmt(x + rng.int(1, 6) * 8)}" y="{fmt(y + rng.int(2, 6) * 8)}" width="8" height="8" fill="{speck}"/>'
                      for _ in range(7))
        fringe = ""
        for k in range(8):
            if rng() < 0.6:
                fringe += f'<rect x="{fmt(x + k * 7.5)}" y="{y}" width="7.5" height="{rng.int(1, 2) * 6}" fill="{top}"/>'
        body += (f'<g class="blk" style="animation-delay:-{fmt(i * 0.23)}s" shape-rendering="crispEdges">'
                 f'<polygon points="{fmt(x)},{y} {fmt(x + 14)},{y - 14} {fmt(x + 74)},{y - 14} {fmt(x + 60)},{y}" fill="{top}" stroke="#000" stroke-width="2"/>'
                 f'<polygon points="{fmt(x + 60)},{y} {fmt(x + 74)},{y - 14} {fmt(x + 74)},{y + 46} {fmt(x + 60)},{y + 60}" fill="{side}" stroke="#000" stroke-width="2"/>'
                 f'<rect x="{fmt(x)}" y="{y}" width="60" height="60" fill="{front}"/>{tex}{fringe}'
                 f'<rect x="{fmt(x)}" y="{y}" width="60" height="60" fill="none" stroke="#000" stroke-width="2"/></g>'
                 + _label(theme, c, items[i], cx, cy + 100))
    return height, style, "", body


def _badges(theme, mode, c, items, rng):
    size, pad_x, h, gap = 18, 22, 44, 14
    widths = [(s, text_width(theme, "body", s, size) + pad_x * 2 + 18) for s in items]
    rows: list[list[tuple[str, float]]] = [[]]
    used = 0.0
    for s, w in widths:
        if used + w > W - 40 and rows[-1]:
            rows.append([])
            used = 0.0
        rows[-1].append((s, w))
        used += w + gap
    height = len(rows) * (h + gap) + 20
    style = (f".bd{{animation:pulse {dur(theme, 2.4)} ease-in-out infinite}}"
             "@keyframes pulse{0%,100%{stroke-opacity:.45}50%{stroke-opacity:1}}")
    colors = [c.primary, c.secondary, c.accent, c.highlight]
    radius = 4 if theme["effects"]["shapeLanguage"] == "blocky" else h / 2
    glow = ' filter="url(#g)"' if theme["effects"]["glow"] else ""
    body, k = "", 0
    for ri, row in enumerate(rows):
        total = sum(w for _, w in row) + gap * (len(row) - 1)
        x, y = (W - total) / 2, 10 + ri * (h + gap)
        for s, w in row:
            col = colors[k % 4]
            body += (f'<g><rect class="bd" style="animation-delay:-{fmt(k * 0.3)}s" x="{fmt(x)}" y="{y}" width="{fmt(w)}" height="{h}" '
                     f'rx="{fmt(radius)}" fill="{c.surface}" stroke="{col}" stroke-width="2.5"{glow}/>'
                     f'<circle cx="{fmt(x + pad_x)}" cy="{fmt(y + h / 2)}" r="6" fill="{col}"/>'
                     f'<text x="{fmt(x + pad_x + 16)}" y="{fmt(y + h / 2 + 6)}" {font_attrs(theme, "body", size)} fill="{c.text}">{esc(s)}</text></g>')
            x += w + gap
            k += 1
    return height, style, "", body


STYLES = {"orbs": _orbs, "blocks": _blocks, "badges": _badges}


def render(theme: dict, mode: str, profile: dict, theme_dir=None) -> str:
    c = pal(theme, mode)
    items = profile["skills"][:14]
    rng = Rng(theme["name"] + mode)
    height, style, defs, body = STYLES[theme["assets"]["skills"]["style"]](theme, mode, c, items, rng)
    defs = (glow_filter("g", 3) if theme["effects"]["glow"] else "") + defs
    return svg_doc(W, height, f"Skills: {', '.join(items)}", body, style + anim_guard(theme), defs)
