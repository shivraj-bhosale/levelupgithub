"""Theme-aware background decoration shared by the fallback banner and footer.

Shapes follow effects.shapeLanguage; the texture overlay follows effects.texture.
"""

from ..lib.color import mix
from ..lib.svg import Rng, dur, fmt, pal


def shapes(theme: dict, mode: str, w: int, h: int, count: int, seed: str,
           clear: tuple[float, float, float, float] | None = None) -> tuple[str, str]:
    """Return (css, svg). `clear` = (x1, y1, x2, y2) area kept free so text stays readable."""
    c = pal(theme, mode)
    r = Rng(theme["name"] + seed + mode)
    cols = [c.primary, c.secondary, c.accent, c.highlight]

    def in_clear(x: float, y: float) -> bool:
        return bool(clear) and clear[0] < x < clear[2] and clear[1] < y < clear[3]

    def place(x0: float, x1: float, y0: float, y1: float) -> tuple[float, float]:
        """Random point in the box, re-rolled while it lands in the clear area."""
        for _ in range(40):
            x, y = r.range(x0, x1), r.range(y0, y1)
            if not in_clear(x, y):
                break
        return x, y

    def delay() -> str:
        return f"animation-delay:-{fmt(r.range(0, 7))}s"

    css = (f".fl{{animation:fl {dur(theme, 6)} ease-in-out infinite alternate}}@keyframes fl{{to{{transform:translateY(-14px)}}}}"
           f".up{{animation:up {dur(theme, 7)} linear infinite}}"
           f"@keyframes up{{0%{{transform:translateY(0);opacity:0}}15%{{opacity:.9}}100%{{transform:translateY(-{h}px);opacity:0}}}}"
           f".tw{{animation:tw {dur(theme, 2.4)} steps(2) infinite}}@keyframes tw{{50%{{opacity:.25}}}}"
           f".wv{{animation:wv {dur(theme, 8)} linear infinite}}@keyframes wv{{to{{transform:translateX(-200px)}}}}"
           f".sp{{animation:sp {dur(theme, 18)} linear infinite;transform-origin:center;transform-box:fill-box}}"
           "@keyframes sp{to{transform:rotate(360deg)}}")
    out = ""
    shape = theme["effects"]["shapeLanguage"]

    if shape == "blocky":
        for _ in range(count):
            s = r.pick([8, 12, 16, 24])
            x, y = place(0, w, h * 0.3, h)
            cls = "up" if r() < 0.5 else "tw"
            out += (f'<rect class="{cls}" style="{delay()}" x="{round(x / 8) * 8}" y="{round(y / 8) * 8}" width="{s}" height="{s}" '
                    f'fill="{r.pick(cols)}" opacity=".55" shape-rendering="crispEdges"/>')
    elif shape == "rounded":
        for _ in range(count):
            cx, cy = place(0, w, h * 0.1, h)
            rad, col = r.range(6, 26), r.pick(cols)
            out += (f'<g class="fl" style="{delay()}"><circle cx="{fmt(cx)}" cy="{fmt(cy)}" r="{fmt(rad)}" fill="{col}" opacity=".6"/>'
                    f'<circle cx="{fmt(cx - rad * 0.35)}" cy="{fmt(cy - rad * 0.35)}" r="{fmt(rad * 0.28)}" fill="#fff" opacity=".6"/></g>')
    elif shape == "angular":
        for _ in range(count):
            x, y = place(0, w, 0, h)
            s = r.range(8, 22)
            cls = "up" if r() < 0.5 else "fl"
            out += (f'<polygon class="{cls}" style="{delay()}" points="{fmt(x)},{fmt(y - s)} {fmt(x + s * 0.8)},{fmt(y + s * 0.6)} '
                    f'{fmt(x - s * 0.8)},{fmt(y + s * 0.6)}" fill="{r.pick(cols)}" opacity=".5"/>')
        for _ in range(14):
            y = r.range(0, h)
            out += (f'<line x1="{fmt(r.range(0, w))}" y1="{fmt(y)}" x2="{fmt(r.range(0, w))}" y2="{fmt(y + r.range(-20, 20))}" '
                    f'stroke="{c.text}" stroke-width="1.5" opacity=".08"/>')
    elif shape == "organic":
        for i, t in enumerate((0.55, 0.7, 0.85)):
            bump = 18 if i % 2 else -18
            d = f"M0,{fmt(h * t)}" + f" q50,{bump} 100,0" * ((w + 300) // 100) + f" V{h} H0 Z"
            out += f'<path class="wv" style="animation-duration:{dur(theme, 8 + i * 3)}" d="{d}" fill="{cols[i]}" opacity="{fmt(0.18 + i * 0.08)}"/>'
        for _ in range(count // 2):
            out += (f'<circle class="up" style="{delay()}" cx="{fmt(r.range(0, w))}" cy="{h}" r="{fmt(r.range(2, 5))}" '
                    f'fill="{c.highlight}" opacity=".7"/>')
    else:  # geometric
        out += "".join(f'<line x1="{x}" y1="0" x2="{x}" y2="{h}" stroke="{c.primary}" stroke-width="1" opacity=".08"/>' for x in range(0, w + 1, 60))
        out += "".join(f'<line x1="0" y1="{y}" x2="{w}" y2="{y}" stroke="{c.primary}" stroke-width="1" opacity=".08"/>' for y in range(0, h + 1, 60))
        for _ in range(-(-count // 6)):
            cx, cy = place(0, w, 0, h)
            col = r.pick(cols)
            out += (f'<g class="sp" style="{delay()}"><circle cx="{fmt(cx)}" cy="{fmt(cy)}" r="40" fill="none" stroke="{col}" stroke-width="2" '
                    f'stroke-dasharray="20 10" opacity=".5"/><circle cx="{fmt(cx)}" cy="{fmt(cy)}" r="22" fill="none" stroke="{col}" '
                    'stroke-width="1.5" opacity=".4"/></g>')
        for _ in range(count // 2):
            x, y = place(0, w, 0, h)
            out += f'<rect class="tw" style="{delay()}" x="{fmt(x)}" y="{fmt(y)}" width="3" height="3" fill="{c.text}" opacity=".7"/>'
    return css, out


def texture(theme: dict, mode: str, w: int, h: int) -> tuple[str, str]:
    """Return (defs, svg) for the texture overlay."""
    c = pal(theme, mode)
    ink = "#ffffff" if mode == "dark" else "#000000"
    full = f'<rect width="{w}" height="{h}" fill="url(#tx)"/>'
    kind = theme["effects"]["texture"]
    if kind == "scanlines":
        return (f'<pattern id="tx" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="{ink}" opacity=".06"/></pattern>', full)
    if kind == "pixel":
        return (f'<pattern id="tx" width="8" height="8" patternUnits="userSpaceOnUse"><rect width="8" height="8" fill="none" stroke="{ink}" '
                'stroke-width=".5" opacity=".06"/></pattern>', full)
    if kind == "halftone":
        return (f'<pattern id="tx" width="10" height="10" patternUnits="userSpaceOnUse"><circle cx="5" cy="5" r="1.6" fill="{c.primary}" '
                'opacity=".18"/></pattern>', full)
    if kind in ("grain", "paper"):
        r = Rng(theme["name"] + "grain")
        dot = mix(c.text, c.background, 0.3)
        return "", "".join(f'<rect x="{fmt(r.range(0, w))}" y="{fmt(r.range(0, h))}" width="1.5" height="1.5" fill="{dot}" opacity=".12"/>'
                           for _ in range(260))
    return "", ""
