"""Validate theme.json files: the schema, plus checks a schema can't express
(readable colour contrast, folder name, hero image present).

    python -m gitskin validate themes/my-theme            (folder or file)
    python -m gitskin validate examples/*/theme.json      (several)
"""

import json
from pathlib import Path

from . import ROOT
from .lib.color import contrast
from .lib.schema import validate

SCHEMA = json.loads((ROOT / "schema" / "theme.schema.json").read_text(encoding="utf-8-sig"))


def resolve_theme_path(p: str | Path) -> Path:
    p = Path(p)
    return p / "theme.json" if p.is_dir() else p


def check_theme(file: str | Path) -> tuple[list[str], list[str], dict | None]:
    """Return (errors, warnings, theme). theme is None if the file can't be read."""
    file = Path(file)
    errors: list[str] = []
    warnings: list[str] = []
    try:
        theme = json.loads(file.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as e:
        return [f"cannot read JSON: {e}"], warnings, None

    errors += validate(SCHEMA, theme)
    if errors:
        return errors, warnings, theme

    # folder name should match theme.name
    folder = file.resolve().parent.name
    if folder != theme["name"]:
        warnings.append(f'folder "{folder}" doesn\'t match name "{theme["name"]}"')

    # readable colours in both modes (WCAG: 4.5 body text, 3 large text / graphics)
    for mode in ("dark", "light"):
        p = theme["palette"][mode]

        def c(a: str, b: str) -> float:
            return contrast(p[a], p[b])

        if c("text", "background") < 4.5:
            errors.append(f"palette.{mode}: text on background contrast {c('text', 'background'):.2f} < 4.5 (hard to read)")
        if c("text", "surface") < 4.5:
            errors.append(f"palette.{mode}: text on surface contrast {c('text', 'surface'):.2f} < 4.5 (hard to read)")
        if c("textMuted", "background") < 3:
            warnings.append(f"palette.{mode}: textMuted on background contrast {c('textMuted', 'background'):.2f} < 3")
        if c("primary", "background") < 3:
            warnings.append(f"palette.{mode}: primary on background contrast {c('primary', 'background'):.2f} < 3 (headings may look faint)")

    # hero image slot
    banner = theme["assets"]["banner"]
    if banner["heroArt"] == "user-image":
        if not banner.get("userImage"):
            errors.append('assets.banner: heroArt is "user-image" but userImage is missing')
        elif not (file.parent / banner["userImage"]).exists():
            warnings.append(f'assets.banner.userImage "{banner["userImage"]}" not found next to theme.json yet')
    elif banner.get("userImage"):
        warnings.append('assets.banner.userImage is set but heroArt is "drawn" — it will be ignored')

    return errors, warnings, theme


def main(paths: list[str]) -> int:
    failed = 0
    files = []
    for arg in paths:   # a theme folder, a theme.json, or a folder of theme folders (e.g. examples/)
        d = Path(arg)
        nested = sorted(d.glob("*/theme.json")) if d.is_dir() and not (d / "theme.json").exists() else []
        files += nested or [resolve_theme_path(arg)]
    for file in files:
        errors, warnings, _ = check_theme(file)
        print(f"{'✖' if errors else '✔'} {file}")
        for e in errors:
            print(f"    error:   {e}")
        for w in warnings:
            print(f"    warning: {w}")
        failed += bool(errors)
    print(f"\n{failed} theme(s) invalid" if failed else "\nAll themes valid")
    return 1 if failed else 0
