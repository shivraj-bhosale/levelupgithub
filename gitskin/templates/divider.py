"""Section divider, 1200x32. Styles: beam | wave | pixel | dots | line."""

from ..lib.color import mix
from ..lib.svg import anim_guard, dur, fmt, glow_filter, pal, svg_doc

W, H, Y = 1200, 32, 16


def _beam(theme, mode, c, fx):
    t = dur(theme, 3.2)
    tip = "#ffffff" if mode == "dark" else c.primary
    defs = (f'<linearGradient id="bg" x1="0" x2="1"><stop offset="0" stop-color="{c.accent}"/>'
            f'<stop offset=".7" stop-color="{mix(c.accent, tip, 0.6)}"/><stop offset="1" stop-color="{tip}"/></linearGradient>')
    style = (f".beam{{transform-origin:14px {Y}px;animation:beam {t} cubic-bezier(.6,0,.9,1) infinite}}"
             "@keyframes beam{0%{transform:scaleX(0);opacity:1}55%{transform:scaleX(1);opacity:1}80%,100%{transform:scaleX(1);opacity:0}}"
             f".head{{animation:head {t} cubic-bezier(.6,0,.9,1) infinite}}"
             f"@keyframes head{{0%{{transform:translateX(0);opacity:1}}55%{{transform:translateX({W - 28}px);opacity:1}}"
             f"56%,100%{{transform:translateX({W - 28}px);opacity:0}}}}"
             f".charge{{transform-origin:14px {Y}px;animation:charge {dur(theme, 0.25)} ease-in-out infinite alternate}}"
             "@keyframes charge{to{transform:scale(1.35)}}")
    body = (f'<line x1="14" y1="{Y}" x2="{W - 14}" y2="{Y}" stroke="{c.secondary}" stroke-width="2" stroke-dasharray="2 6" opacity=".5"/>'
            f'<g{fx}><rect class="beam" x="14" y="{Y - 4}" width="{W - 28}" height="8" rx="4" fill="url(#bg)"/>'
            f'<circle class="head" cx="14" cy="{Y}" r="8" fill="{tip}"/><circle class="charge" cx="14" cy="{Y}" r="9" fill="{c.accent}"/>'
            f'<circle cx="14" cy="{Y}" r="4" fill="{tip}"/></g>')
    return style, defs, body


def _wave(theme, mode, c, fx):
    d = f"M-60,{Y}" + " q15,-9 30,0 t30,0" * ((W + 120) // 60)
    defs = (f'<linearGradient id="wg" x1="0" x2="1"><stop offset="0" stop-color="{c.primary}"/>'
            f'<stop offset=".5" stop-color="{c.secondary}"/><stop offset="1" stop-color="{c.accent}"/></linearGradient>'
            f'<clipPath id="c"><rect width="{W}" height="{H}"/></clipPath>')
    style = f".w{{animation:w {dur(theme, 2)} linear infinite}}@keyframes w{{to{{transform:translateX(60px)}}}}"
    body = f'<g clip-path="url(#c)"><path class="w" d="{d}" fill="none" stroke="url(#wg)" stroke-width="3.5" stroke-linecap="round"{fx}/></g>'
    return style, defs, body


def _pixel(theme, mode, c, fx):
    n, period = 75, 2.4
    colors = [c.primary, c.secondary, c.accent, c.highlight]
    style = f".px{{animation:px {dur(theme, period)} steps(1) infinite}}@keyframes px{{0%,100%{{opacity:.25}}50%{{opacity:1}}}}"
    cells = "".join(
        f'<rect class="px" style="animation-delay:-{fmt(((n - i) * period) / 25 % period)}s" x="{i * 16}" y="{Y - 4}" '
        f'width="8" height="8" fill="{colors[i % 4]}"/>' for i in range(n))
    return style, "", f'<g shape-rendering="crispEdges"{fx}>{cells}</g>'


def _dots(theme, mode, c, fx):
    n = 25
    colors = [c.primary, c.secondary, c.accent, c.highlight]
    style = (f".dt{{animation:dt {dur(theme, 1.4)} ease-in-out infinite}}"
             "@keyframes dt{0%,100%{transform:translateY(3px)}50%{transform:translateY(-5px)}}")
    dots = "".join(
        f'<circle class="dt" style="animation-delay:-{fmt(((n - i) * 0.08) % 1.4)}s" cx="{24 + i * 48}" cy="{Y}" r="6" fill="{colors[i % 4]}"/>'
        for i in range(n))
    return style, "", f"<g{fx}>{dots}</g>"


def _line(theme, mode, c, fx):
    defs = (f'<linearGradient id="lg" x1="0" x2="1"><stop offset="0" stop-color="{c.primary}" stop-opacity="0"/>'
            f'<stop offset=".2" stop-color="{c.primary}"/><stop offset=".8" stop-color="{c.secondary}"/>'
            f'<stop offset="1" stop-color="{c.secondary}" stop-opacity="0"/></linearGradient>'
            f'<linearGradient id="hl" x1="0" x2="1"><stop offset="0" stop-color="{c.highlight}" stop-opacity="0"/>'
            f'<stop offset=".5" stop-color="{c.highlight}"/><stop offset="1" stop-color="{c.highlight}" stop-opacity="0"/></linearGradient>')
    style = (f".run{{animation:run {dur(theme, 3)} ease-in-out infinite}}"
             f"@keyframes run{{from{{transform:translateX(-160px)}}to{{transform:translateX({W}px)}}}}")
    body = (f'<rect x="0" y="{Y - 1}" width="{W}" height="2" fill="url(#lg)"/>'
            f'<rect class="run" x="0" y="{Y - 2}" width="160" height="4" rx="2" fill="url(#hl)"{fx}/>')
    return style, defs, body


STYLES = {"beam": _beam, "wave": _wave, "pixel": _pixel, "dots": _dots, "line": _line}


def render(theme: dict, mode: str, profile: dict | None = None, theme_dir=None) -> str:
    c = pal(theme, mode)
    glow = theme["effects"]["glow"]
    fx = ' filter="url(#g)"' if glow else ""
    style, defs, body = STYLES[theme["assets"]["divider"]["style"]](theme, mode, c, fx)
    defs = (glow_filter("g", 3) if glow else "") + defs
    return svg_doc(W, H, "Section divider", body, style + anim_guard(theme), defs)
