"""Check SVG files against what GitHub will actually render in a README.

    python -m gitskin validate-svg themes/my-theme/assets      (folder: every .svg, subfolders too)
    python -m gitskin validate-svg banner.svg footer.svg
"""

import re
import xml.etree.ElementTree as ET
from pathlib import Path

MAX_BYTES = 1024 * 1024   # hard limit we enforce
WARN_BYTES = 200 * 1024   # big files load slowly

FORBIDDEN = [
    (r"<script\b", "<script> is stripped by GitHub — use CSS animations"),
    (r"<foreignObject\b", "<foreignObject> does not render in GitHub images"),
    (r"<iframe\b", "<iframe> is not allowed"),
    (r"\son[a-z]+\s*=", "event handler attributes (onclick=…) are not allowed"),
    (r"javascript:", "javascript: URLs are not allowed"),
    (r"@import\b", "@import (external CSS) is blocked"),
    (r"@font-face\b", "@font-face (web fonts) is blocked — use the safe system font stacks"),
    (r"url\(\s*['\"]?\s*(https?:)?//", "external url(...) references are blocked"),
    (r"(?:xlink:)?href\s*=\s*[\"']\s*(https?:)?//", "external href links are blocked inside SVG images"),
]


def _check_xml(svg: str) -> str | None:
    """Real well-formedness check with Python's XML parser (browsers refuse malformed SVG)."""
    if re.search(r"<!(DOCTYPE|ENTITY)\b", svg, re.I):
        return "DOCTYPE / ENTITY declarations are not allowed"  # not needed in SVG; blocks entity tricks
    try:
        ET.fromstring(svg)
    except ET.ParseError as e:
        line, col = e.position
        snippet = svg.splitlines()[line - 1][max(0, col - 40):col + 20] if line <= len(svg.splitlines()) else ""
        return f"not well-formed XML — {e} — near: …{snippet}…"
    return None


def check_svg(svg: str) -> tuple[list[str], list[str], int]:
    """Return (errors, warnings, size in bytes)."""
    errors: list[str] = []
    warnings: list[str] = []
    size = len(svg.encode("utf-8"))
    if size > MAX_BYTES:
        errors.append(f"file is {size / 1024:.0f} KB (max 1024 KB)")
    elif size > WARN_BYTES:
        warnings.append(f"file is {size / 1024:.0f} KB — consider simplifying")

    head = re.sub(r"^\s*(<\?xml.*?\?>\s*)?(<!--.*?-->\s*)*", "", svg.lstrip("﻿"), flags=re.S)
    if not head.startswith("<svg"):
        errors.append("file must start with an <svg> element")
    m = re.search(r"<svg\b[^>]*>", svg, re.I)
    root = m.group(0) if m else ""
    if not re.search(r"xmlns\s*=\s*[\"']http://www\.w3\.org/2000/svg[\"']", root):
        errors.append('root <svg> needs xmlns="http://www.w3.org/2000/svg"')
    if not re.search(r"viewBox\s*=", root):
        errors.append("root <svg> needs a viewBox (so it scales on mobile)")
    if not re.search(r"aria-label\s*=|<title\b", svg, re.I):
        warnings.append("no aria-label or <title> — add one for screen readers")

    # ignore the xmlns namespace URIs when looking for external refs
    body = re.sub(r"xmlns(:\w+)?\s*=\s*[\"'][^\"']*[\"']", "", svg)
    for pattern, msg in FORBIDDEN:
        if re.search(pattern, body, re.I):
            errors.append(msg)

    xml_error = _check_xml(svg)
    if xml_error:
        errors.append(xml_error)
    return errors, warnings, size


def _collect(paths: list[str]) -> list[Path]:
    files: list[Path] = []
    for a in paths:
        p = Path(a)
        files += sorted(p.rglob("*.svg")) if p.is_dir() else [p]   # subfolders too
    return files


def _fill_placeholders(file: Path, svg: str) -> tuple[str, list[str]]:
    """Freeform art keeps {{FIRST}}, {{fit:N}} … until render; fill them with sample data to check it."""
    if "{{" not in svg:
        return svg, []
    import json

    from . import ROOT
    from .art import fill_art
    theme_file = file.parent.parent / "theme.json"
    if not theme_file.exists():
        theme_file = ROOT / "examples" / "anime-power-up" / "theme.json"
    theme = json.loads(theme_file.read_text(encoding="utf-8-sig"))
    profile = json.loads((ROOT / "profile.example.json").read_text(encoding="utf-8"))
    filled, errors, _ = fill_art(svg, theme, profile)
    return filled, errors


def main(paths: list[str]) -> int:
    files = _collect(paths)
    if not files:
        print("No .svg files found.")
        return 2
    failed = 0
    for file in files:
        svg, placeholder_errors = _fill_placeholders(file, file.read_text(encoding="utf-8"))
        errors, warnings, size = check_svg(svg)
        errors = placeholder_errors + errors
        print(f"{'✖' if errors else '✔'} {file}  ({size / 1024:.1f} KB)")
        for e in errors:
            print(f"    error:   {e}")
        for w in warnings:
            print(f"    warning: {w}")
        failed += bool(errors)
    print(f"\n{failed} file(s) would not render correctly on GitHub" if failed else "\nAll SVGs OK for GitHub")
    return 1 if failed else 0
