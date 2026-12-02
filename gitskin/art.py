"""Placeholders for freeform art, filled in from profile.json at render time.

Freeform art (themes/<name>/art/*.svg) must not hard-code a person's name or role,
otherwise the banner shows the wrong person. Write placeholders instead:

    {{name}} {{first}} {{role}} {{login}} {{tagline}} {{learning}}     as given
    {{NAME}} {{FIRST}} {{ROLE}} {{TAGLINE}}                            UPPERCASE

    {{fit:640}}   put inside a <text …> start tag: if the filled-in text would be wider
                  than 640 px, it is squeezed to fit (textLength); short text is untouched.

Example:  <text x="510" y="170" font-size="104" {{fit:640}}>HI, I'M {{FIRST}}</text>
"""

import html
import re

from .lib.svg import WIDTH_FACTOR, esc

PLACEHOLDER = re.compile(r"\{\{\s*([A-Za-z_]+)\s*\}\}")
FIT_TEXT = re.compile(r"<text\b([^>]*?)\{\{\s*fit:(\d+)\s*\}\}([^>]*)>(.*?)</text>", re.S)
NAME_KEYS = {"name", "first", "NAME", "FIRST"}


def values(theme: dict, profile: dict) -> dict[str, str]:
    first = profile["name"].split()[0] if profile["name"].split() else profile["name"]
    v = {
        "name": profile["name"], "first": first, "role": profile["role"],
        "login": profile.get("login", ""), "tagline": theme["copy"]["tagline"],
        "learning": profile.get("learning", ""),
    }
    v.update({"NAME": v["name"].upper(), "FIRST": first.upper(), "ROLE": v["role"].upper(),
              "TAGLINE": v["tagline"].upper()})
    return v


def _estimate_width(attrs: str, content: str, theme: dict) -> float:
    text = html.unescape(re.sub(r"<[^>]+>", "", content))
    size = float(m.group(1)) if (m := re.search(r'font-size="([\d.]+)', attrs)) else 16.0
    spacing = float(m.group(1)) if (m := re.search(r'letter-spacing="([\d.]+)', attrs)) else 0.0
    family = m.group(1).lower() if (m := re.search(r'font-family="([^"]*)"', attrs)) else ""
    key = next((k for needle, k in FAMILY_KEYS if needle in family.split(",")[0]), theme["typography"]["heading"]["font"])
    return len(text) * (size * WIDTH_FACTOR.get(key, 0.6) + spacing)


# first font in a font-family list → width factor key
FAMILY_KEYS = [("impact", "impact"), ("arial black", "arial-black"), ("trebuchet", "trebuchet"), ("verdana", "verdana"),
               ("georgia", "georgia"), ("consolas", "consolas"), ("courier", "courier"), ("segoe script", "script"),
               ("brush script", "script"), ("segoe ui", "segoe"), ("comic", "comic")]


def fill_art(svg: str, theme: dict, profile: dict, check_name: bool = False) -> tuple[str, list[str], list[str]]:
    """Return (svg, errors, warnings) with placeholders replaced (values XML-escaped)."""
    errors: list[str] = []
    warnings: list[str] = []
    vals = values(theme, profile)
    has_name = bool(NAME_KEYS & set(PLACEHOLDER.findall(svg)))

    unknown = sorted({k for k in PLACEHOLDER.findall(svg) if k not in vals})
    if unknown:
        errors.append(f"unknown placeholder(s): {', '.join('{{' + k + '}}' for k in unknown)} "
                      f"(allowed: {', '.join('{{' + k + '}}' for k in vals)}, {{{{fit:N}}}})")

    svg = PLACEHOLDER.sub(lambda m: esc(vals[m.group(1)]) if m.group(1) in vals else m.group(0), svg)

    def fit(m: re.Match) -> str:
        before, max_w, after, content = m.group(1), int(m.group(2)), m.group(3), m.group(4)
        attrs = before + after
        squeeze = ""
        if _estimate_width(attrs, content, theme) > max_w:
            squeeze = f'textLength="{max_w}" lengthAdjust="spacingAndGlyphs"'
        return f"<text{before}{squeeze}{after}>{content}</text>"

    svg = FIT_TEXT.sub(fit, svg)
    if re.search(r"\{\{", svg):
        errors.append("leftover '{{' in art — a placeholder is misspelled or {{fit:N}} is outside a <text> start tag")
    if check_name and not has_name:
        warnings.append("art has no {{FIRST}}/{{NAME}} placeholder — if it shows a name, it won't match your profile")
    return svg, errors, warnings
