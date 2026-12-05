"""Render a theme's SVG assets (dark + light) into <theme folder>/assets/.

    python -m gitskin render themes/my-theme [--profile path/to/profile.json]

- divider, skills, stats: always from gitskin/templates/
- banner, footer: freeform art from <theme>/art/<asset>-<mode>.svg if present
  (a missing -light file reuses -dark), otherwise the template fallback.
- every output is checked with validate_svg before it is written.
"""

import html
import json
from dataclasses import dataclass, field
from pathlib import Path

from . import HOME, ROOT
from .art import fill_art
from .lib.schema import validate
from .templates import TEMPLATES
from .validate_svg import check_svg
from .validate_theme import check_theme

MODES = ("dark", "light")


class RenderError(Exception):
    """Something the user needs to fix before assets can be built."""


@dataclass
class AssetReport:
    name: str
    source: str
    kb: float
    warnings: list[str] = field(default_factory=list)


def profile_for(theme_dir: str | Path, explicit: str | Path | None) -> str | Path | None:
    """Examples are committed to the repo, so they always use the sample profile, never your real one."""
    if explicit:
        return explicit
    examples = (ROOT / "examples").resolve()
    if examples in Path(theme_dir).resolve().parents:
        return ROOT / "profile.example.json"
    return None


def load_profile(explicit: str | Path | None = None) -> tuple[dict, Path]:
    """Load and validate profile.json (or the given file, or the example profile)."""
    candidates = [Path(explicit)] if explicit else [HOME / "profile.json", ROOT / "profile.example.json"]
    file = next((f for f in candidates if f.exists()), None)
    if file is None:
        raise RenderError(f"profile not found: {' or '.join(map(str, candidates))}")
    profile = json.loads(file.read_text(encoding="utf-8-sig"))
    schema = json.loads((ROOT / "schema" / "profile.schema.json").read_text(encoding="utf-8-sig"))
    errors = validate(schema, profile)
    if errors:
        raise RenderError(f"{file} is invalid:\n  " + "\n  ".join(errors))
    return profile, file


def find_art(theme_dir: Path, asset: str, mode: str) -> tuple[Path, bool] | None:
    """Freeform art for banner/footer as (file, reused_dark), or None to use the template."""
    own = theme_dir / "art" / f"{asset}-{mode}.svg"
    if own.exists():
        return own, False
    dark = theme_dir / "art" / f"{asset}-dark.svg"
    if mode == "light" and dark.exists():
        return dark, True
    return None


def render(theme_dir: str | Path, profile_path: str | Path | None = None) -> tuple[dict, Path, Path, list[AssetReport]]:
    """Build every asset. Returns (theme, profile file, output folder, report)."""
    theme_dir = Path(theme_dir)
    errors, _, theme = check_theme(theme_dir / "theme.json")
    if errors:
        raise RenderError("theme.json is invalid:\n  " + "\n  ".join(errors))
    profile, profile_file = load_profile(profile_for(theme_dir, profile_path))

    out_dir = theme_dir / "assets"
    out_dir.mkdir(parents=True, exist_ok=True)
    user_image = theme["assets"]["banner"]["heroArt"] == "user-image"
    report: list[AssetReport] = []

    for asset, template in TEMPLATES.items():
        for mode in MODES:
            art = None
            if asset == "footer" or (asset == "banner" and not user_image):
                art = find_art(theme_dir, asset, mode)
            art_warnings: list[str] = []
            if art:
                svg, art_errors, art_warnings = fill_art(art[0].read_text(encoding="utf-8"), theme, profile,
                                                         check_name=asset == "banner")
                if art_errors:
                    raise RenderError(f"{art[0]}:\n  " + "\n  ".join(art_errors))
                source = "art (dark reused)" if art[1] else "art"
            else:
                try:
                    svg = template.render(theme, mode, profile, theme_dir)
                except FileNotFoundError as e:
                    raise RenderError(str(e)) from e
                source = "template + your image" if asset == "banner" and user_image else "template"
            errs, warns, size = check_svg(svg)
            if errs:
                raise RenderError(f"{asset}-{mode}.svg ({source}) would not render on GitHub:\n  " + "\n  ".join(errs))
            name = f"{asset}-{mode}.svg"
            (out_dir / name).write_text(svg, encoding="utf-8", newline="\n")
            report.append(AssetReport(name, source, size / 1024, art_warnings + warns))

    write_preview(out_dir, theme)
    return theme, profile_file, out_dir, report


def write_preview(out_dir: Path, theme: dict) -> None:
    """A local gallery of every asset with a dark/light switch (preview only, not for GitHub)."""
    imgs = "\n".join(f'<h2>{a}</h2><img data-a="{a}" src="{a}-dark.svg" alt="{a}">' for a in TEMPLATES)
    title = html.escape(theme["title"])
    page = f"""<!doctype html><html><head><meta charset="utf-8"><title>{title} — assets</title>
<style>body{{margin:0;padding:24px;font-family:Segoe UI,Arial,sans-serif;background:#0d1117;color:#e6edf3}}body.light{{background:#fff;color:#1f2328}}
main{{max-width:900px;margin:auto}}img{{width:100%;display:block;margin-bottom:8px}}img[data-a=stats]{{width:80%;margin:auto}}
h2{{font-size:13px;color:#8b949e;text-transform:uppercase;letter-spacing:2px;margin:28px 0 8px}}
button{{padding:6px 14px;border-radius:6px;border:1px solid #30363d;background:#21262d;color:#e6edf3;cursor:pointer}}</style></head>
<body><main><h1>{title}</h1><button onclick="m('dark')">Dark</button> <button onclick="m('light')">Light</button>
{imgs}</main><script>function m(x){{document.body.className=x;document.querySelectorAll('img').forEach(i=>i.src=i.dataset.a+'-'+x+'.svg')}}</script></body></html>
"""
    (out_dir / "preview.html").write_text(page, encoding="utf-8", newline="\n")


def main(theme_dir: str, profile: str | None = None) -> int:
    try:
        theme, profile_file, out_dir, report = render(theme_dir, profile)
    except RenderError as e:
        print(f"✖ {e}")
        return 1
    try:
        shown = profile_file.relative_to(Path.cwd())
    except ValueError:
        shown = profile_file
    print(f'Rendered "{theme["title"]}" using {shown}\n')
    for r in report:
        print(f"✔ {r.name:<20} {r.source:<22} {r.kb:>6.1f} KB")
        for w in r.warnings:
            print(f"    warning: {w}")
    print(f"\nAssets in {out_dir}\nPreview:  {out_dir / 'preview.html'}")
    return 0
