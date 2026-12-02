"""Shared helpers for SVG templates."""

from types import SimpleNamespace

from .color import round_half_up
from .fonts import font_stack


def esc(s: object) -> str:
    """Escape text for XML (names, skills and copy come from users / AI)."""
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace('"', "&quot;").replace("'", "&apos;"))


def fmt(n: float) -> str:
    """Number with at most one decimal, no trailing '.0' (keeps SVG files small)."""
    v = round_half_up(n * 10) / 10
    return str(int(v)) if v == int(v) else str(v)


def pal(theme: dict, mode: str) -> SimpleNamespace:
    """Palette for a mode as attributes: pal(theme, 'dark').primary."""
    return SimpleNamespace(**theme["palette"][mode])


class Rng:
    """Deterministic random numbers seeded from text: same theme → same art."""

    def __init__(self, seed_text: str):
        h = 2166136261
        for ch in seed_text:
            h = ((h ^ ord(ch)) * 16777619) & 0xFFFFFFFF
        self.s = h % 2147483646 or 1

    def __call__(self) -> float:
        self.s = (self.s * 16807) % 2147483647
        return (self.s - 1) / 2147483646

    def range(self, a: float, b: float) -> float:
        return a + self() * (b - a)

    def int(self, a: int, b: int) -> int:
        return int(a + self() * (b - a + 1))

    def pick(self, items: list):
        return items[int(self() * len(items))]


# Animation speed multiplier from theme.effects.animation
SPEED = {"none": 1, "subtle": 1.6, "lively": 1, "intense": 0.7}


def dur(theme: dict, seconds: float) -> str:
    return f"{seconds * SPEED[theme['effects']['animation']]:.2f}s"


def anim_guard(theme: dict) -> str:
    """CSS added to every template: turns animation off when the theme says 'none'."""
    return "*{animation:none!important}" if theme["effects"]["animation"] == "none" else ""


def heading_text(theme: dict, text: str) -> str:
    return text.upper() if theme["typography"]["heading"]["uppercase"] else text


def font_attrs(theme: dict, role: str, size: float) -> str:
    """font-family/size (+ weight, spacing, italic for headings) as SVG attributes."""
    t = theme["typography"][role]
    a = f'font-family="{esc(font_stack(t["font"]))}" font-size="{fmt(size)}"'
    if role == "heading":
        a += f' font-weight="{t["weight"]}" letter-spacing="{t.get("letterSpacing", 0)}"'
        if t["style"] == "italic":
            a += ' font-style="italic"'
    return a


def slant(theme: dict, content: str, cx: float, cy: float) -> str:
    """Wrap content in a skew group when the heading style is 'slanted'."""
    if theme["typography"]["heading"]["style"] != "slanted":
        return content
    return f'<g transform="translate({fmt(cx)} {fmt(cy)}) skewX(-10) translate({fmt(-cx)} {fmt(-cy)})">{content}</g>'


# Approximate text width per character (SVG has no font metrics we can query)
WIDTH_FACTOR = {
    "impact": 0.5, "arial-black": 0.72, "verdana": 0.66, "courier": 0.6, "consolas": 0.56,
    "system-mono": 0.58, "georgia": 0.58, "trebuchet": 0.56, "segoe": 0.56, "comic": 0.6,
    "script": 0.5, "system-sans": 0.56, "system-serif": 0.56,
}


def text_width(theme: dict, role: str, text: str, size: float) -> float:
    return len(text) * size * WIDTH_FACTOR.get(theme["typography"][role]["font"], 0.6)


def glow_filter(fid: str, std: float = 3) -> str:
    return (f'<filter id="{fid}" x="-20%" y="-60%" width="140%" height="220%">'
            f'<feGaussianBlur in="SourceGraphic" stdDeviation="{std}" result="b"/>'
            '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')


def svg_doc(width: int, height: int, label: str, body: str, style: str = "", defs: str = "") -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" '
            f'height="{height}" role="img" aria-label="{esc(label)}">\n'
            f"<style>{style}</style>\n<defs>{defs}</defs>\n{body}\n</svg>\n")
