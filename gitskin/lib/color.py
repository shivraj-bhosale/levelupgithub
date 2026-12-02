"""Small colour helpers (no dependencies)."""

import math


def round_half_up(x: float) -> int:
    """Round .5 upward (Python's round() uses banker's rounding: round(2.5) == 2)."""
    return math.floor(x + 0.5)


def hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    h = hex_color.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    n = int(h[:6], 16)
    return (n >> 16) & 255, (n >> 8) & 255, n & 255


def luminance(hex_color: str) -> float:
    """WCAG relative luminance (0 = black, 1 = white)."""
    def channel(v: int) -> float:
        c = v / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = (channel(v) for v in hex_to_rgb(hex_color))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a: str, b: str) -> float:
    """WCAG contrast ratio: 1 = no contrast, 21 = black on white."""
    l1, l2 = sorted((luminance(a), luminance(b)), reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)


def mix(a: str, b: str, t: float) -> str:
    """Blend colour a toward colour b; t = 0 gives a, t = 1 gives b."""
    ra, rb = hex_to_rgb(a), hex_to_rgb(b)
    return "#" + "".join(f"{round_half_up(x + (y - x) * t):02x}" for x, y in zip(ra, rb))
