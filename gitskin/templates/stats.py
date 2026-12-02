"""Stats card, 760x300. Styles: hud | terminal | card.

Numbers come from profile["stats"] (demo values until Phase 5 fills them from GitHub).
"""

import re

from ..lib.color import mix
from ..lib.fonts import font_stack
from ..lib.svg import SPEED, anim_guard, dur, esc, fmt, font_attrs, glow_filter, heading_text, pal, svg_doc

W, H = 760, 300


def _rows(stats: dict) -> list[tuple[str, int, str]]:
    return [
        ("COMMITS", stats["commits"], ""),
        ("PULL REQUESTS", stats["pullRequests"], ""),
        ("STARS EARNED", stats["stars"], ""),
        ("STREAK", stats["streakDays"], "d"),
    ]


def _hud(theme, mode, profile):
    # a HUD is a "device": always dark glass, tinted with the theme's dark accent
    g = theme["palette"]["dark"]["accent"]
    mono = esc(font_stack(theme["typography"]["mono"]["font"]))
    rows = _rows(profile["stats"])
    top = max(v for _, v, _ in rows) or 1
    corner = f"24,2 {W - 2},2 {W - 2},{H - 26} {W - 26},{H - 2} 2,{H - 2} 2,26"
    row_svg = ""
    for i, (label, v, unit) in enumerate(rows):
        y = 96 + i * 44
        row_svg += (f'<text x="300" y="{y}" class="lbl">{label}</text>'
                    f'<rect x="300" y="{y + 8}" width="230" height="8" fill="{g}" opacity=".12"/>'
                    f'<rect class="bar" style="animation-delay:{fmt(i * 0.15)}s" x="300" y="{y + 8}" width="{fmt(max(18, v / top * 230))}" height="8" fill="{g}"/>'
                    f'<text x="720" y="{y + 14}" text-anchor="end" class="val">{v:,}{unit}</text>')
    style = (f"text{{font-family:{mono}}}"
             f".lbl{{fill:{g};font-size:15px;letter-spacing:3px;opacity:.85}}.val{{fill:{mix(g, '#ffffff', 0.75)};font-size:26px;font-weight:700}}"
             f".bar{{transform-box:fill-box;transform-origin:left;animation:bar {dur(theme, 6)} ease-out infinite}}"
             "@keyframes bar{0%{transform:scaleX(0)}25%,100%{transform:scaleX(1)}}"
             f".scan{{animation:scan {dur(theme, 3)} linear infinite}}@keyframes scan{{from{{transform:translateY(0)}}to{{transform:translateY({H}px)}}}}"
             f".ring{{transform-origin:150px 160px;animation:spin {dur(theme, 6)} linear infinite}}"
             f".ring2{{transform-origin:150px 160px;animation:spin {dur(theme, 3.5)} linear infinite reverse}}"
             "@keyframes spin{to{transform:rotate(360deg)}}"
             ".lock{animation:lock 1s steps(1) infinite}@keyframes lock{50%{opacity:0}}")
    defs = (f'<pattern id="ln" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="{g}" opacity=".07"/></pattern>'
            f'<linearGradient id="gl" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{mix(g, "#000000", 0.78)}"/>'
            f'<stop offset="1" stop-color="{mix(g, "#000000", 0.92)}"/></linearGradient>'
            f'<clipPath id="cp"><polygon points="{corner}"/></clipPath>' + glow_filter("g", 2))
    body = (f'<polygon points="{corner}" fill="url(#gl)" stroke="{g}" stroke-width="2.5"/>'
            f'<g clip-path="url(#cp)"><rect width="{W}" height="{H}" fill="url(#ln)"/>'
            f'<rect class="scan" y="-6" width="{W}" height="6" fill="{g}" opacity=".18"/></g>'
            f'<text x="28" y="36" fill="{g}" font-size="16" letter-spacing="4" filter="url(#g)">◢ {esc(theme["copy"]["statsTitle"])}</text>'
            f'<text x="{W - 28}" y="36" text-anchor="end" fill="{g}" font-size="13" letter-spacing="2" opacity=".7">TGT: {esc(profile["name"].upper())}</text>'
            f'<line x1="28" y1="50" x2="{W - 28}" y2="50" stroke="{g}" opacity=".5"/>'
            f'<g stroke="{g}" fill="none" filter="url(#g)"><circle cx="150" cy="160" r="86" stroke-width="1" opacity=".4"/>'
            '<circle class="ring" cx="150" cy="160" r="76" stroke-width="3" stroke-dasharray="40 20 8 20"/>'
            '<circle class="ring2" cx="150" cy="160" r="58" stroke-width="2" stroke-dasharray="4 8" opacity=".8"/>'
            '<line x1="150" y1="64" x2="150" y2="104" stroke-width="1.5"/><line x1="150" y1="216" x2="150" y2="256" stroke-width="1.5"/>'
            '<line x1="54" y1="160" x2="94" y2="160" stroke-width="1.5"/><line x1="206" y1="160" x2="246" y2="160" stroke-width="1.5"/>'
            '<polygon points="150,140 168,170 132,170" stroke-width="2.5"/></g>'
            f'<text class="lock" x="150" y="276" text-anchor="middle" fill="{g}" font-size="13" letter-spacing="3">TARGET LOCKED</text>'
            + row_svg)
    return style, defs, body


def _terminal(theme, mode, profile):
    d = pal(theme, "dark")   # terminals stay dark in both modes
    c = pal(theme, mode)
    mono = esc(font_stack(theme["typography"]["mono"]["font"]))
    login = profile.get("login") or re.sub(r"[^a-z0-9-]", "", profile["name"].lower())
    lines = [
        f'<tspan fill="{d.secondary}">$</tspan> gitskin stats --user {esc(login)}',
        f'<tspan fill="{d.textMuted}"># {esc(theme["copy"]["statsTitle"])}</tspan>',
        *[f'<tspan fill="{d.primary}">{label.ljust(16, ".")}</tspan> <tspan fill="{d.text}" font-weight="700">{v:,}{unit}</tspan>'
          for label, v, unit in _rows(profile["stats"])],
        f'<tspan fill="{d.accent}">✔ all systems nominal</tspan>',
    ]
    style = (f"text{{font-family:{mono};font-size:19px;white-space:pre}}"
             f".ln{{opacity:0;animation:ln {dur(theme, 8)} steps(1) infinite}}@keyframes ln{{0%{{opacity:0}}2%,92%{{opacity:1}}100%{{opacity:0}}}}"
             ".cur{animation:cur 1s steps(1) infinite}@keyframes cur{50%{opacity:0}}")
    border = mix(d.primary, d.background, 0.6) if mode == "dark" else mix(c.text, "#ffffff", 0.7)
    body = (f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="12" fill="{d.background}" stroke="{border}" stroke-width="2"/>'
            f'<path d="M1,40 V13 a12,12 0 0 1 12,-12 H{W - 13} a12,12 0 0 1 12,12 V40 Z" fill="{d.surface}"/>'
            '<circle cx="26" cy="21" r="7" fill="#ff5f56"/><circle cx="48" cy="21" r="7" fill="#ffbd2e"/><circle cx="70" cy="21" r="7" fill="#27c93f"/>'
            f'<text x="{W // 2}" y="27" text-anchor="middle" fill="{d.textMuted}" style="font-size:14px">{esc(login)}@gitskin: ~</text>')
    step = 0.45 * SPEED[theme["effects"]["animation"]]
    for i, line in enumerate(lines):
        body += f'<text class="ln" style="animation-delay:{fmt(i * step)}s" x="28" y="{78 + i * 30}" fill="{d.text}">{line}</text>'
    body += f'<rect class="cur" x="28" y="{78 + len(lines) * 30 - 16}" width="11" height="20" fill="{d.text}"/>'
    return style, "", body


def _card(theme, mode, profile):
    c = pal(theme, mode)
    rows = _rows(profile["stats"])
    top = max(v for _, v, _ in rows) or 1
    colors = [c.primary, c.secondary, c.accent, c.highlight]
    shape = theme["effects"]["shapeLanguage"]
    rad = 4 if shape == "blocky" else 0 if shape == "angular" else 18
    style = (f".bar{{transform-box:fill-box;transform-origin:left;animation:bar {dur(theme, 6)} ease-out infinite}}"
             "@keyframes bar{0%{transform:scaleX(0)}25%,100%{transform:scaleX(1)}}"
             f".tile{{animation:tile {dur(theme, 3)} ease-in-out infinite alternate}}@keyframes tile{{to{{transform:translateY(-3px)}}}}")
    body = (f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="{rad}" fill="{c.surface}" stroke="{mix(c.primary, c.surface, 0.4)}" stroke-width="2"/>'
            f'<text x="32" y="50" {font_attrs(theme, "heading", 26)} fill="{c.primary}">{esc(heading_text(theme, theme["copy"]["statsTitle"]))}</text>'
            f'<text x="{W - 32}" y="50" text-anchor="end" {font_attrs(theme, "body", 14)} fill="{c.textMuted}">{esc(profile["name"])}</text>')
    for i, (label, v, unit) in enumerate(rows):
        x, y, col = 32 + (i % 2) * 356, 76 + (i // 2) * 104, colors[i]
        tile_bg = mix(col, c.surface, 0.85 if mode == "dark" else 0.9)
        body += (f'<g class="tile" style="animation-delay:-{fmt(i * 0.4)}s">'
                 f'<rect x="{x}" y="{y}" width="340" height="90" rx="{min(rad, 12)}" fill="{tile_bg}" stroke="{mix(col, c.surface, 0.5)}"/>'
                 f'<text x="{x + 18}" y="{y + 28}" {font_attrs(theme, "body", 13)} letter-spacing="2" fill="{c.textMuted}">{label}</text>'
                 f'<text x="{x + 18}" y="{y + 66}" {font_attrs(theme, "heading", 34)} fill="{col if mode == "dark" else c.text}">{v:,}{unit}</text>'
                 f'<rect x="{x + 170}" y="{y + 52}" width="150" height="10" rx="5" fill="{col}" opacity=".18"/>'
                 f'<rect class="bar" style="animation-delay:{fmt(i * 0.15)}s" x="{x + 170}" y="{y + 52}" width="{fmt(max(12, v / top * 150))}" height="10" rx="5" fill="{col}"/></g>')
    return style, "", body


STYLES = {"hud": _hud, "terminal": _terminal, "card": _card}


def render(theme: dict, mode: str, profile: dict, theme_dir=None) -> str:
    style, defs, body = STYLES[theme["assets"]["statsCard"]["style"]](theme, mode, profile)
    return svg_doc(W, H, f"{theme['copy']['statsTitle']}: GitHub stats", body, style + anim_guard(theme), defs)
