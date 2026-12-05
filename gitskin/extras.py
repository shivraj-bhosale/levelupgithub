"""Images you upload yourself on github.com (GitHub's API can't set them):

    python -m gitskin extras themes/my-theme [--profile profile.json] [--mode dark|light] [--no-png]

Writes themes/<name>/extras/:
- avatar.svg / avatar.png             themed profile picture (500x500; GitHub crops it to a circle)
- social/<repo>.svg / .png            repo social-preview cards (1280x640) for your projects
- UPLOAD.md                           where to upload each one, step by step
- index.html                          gallery with "Download PNG" buttons (works without a browser install)

PNGs are made with Edge/Chrome/Chromium in headless mode if one is installed (nothing to pip install).
Freeform art: themes/<name>/art/avatar.svg (placeholders like {{FIRST}} work) replaces the avatar template.
Extras are static images, so animations are switched off.
"""

import base64
import copy
import html
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from .art import fill_art
from .lib.color import mix
from .lib.svg import Rng, esc, fmt, font_attrs, glow_filter, heading_text, pal, svg_doc, text_width
from .render import RenderError, load_profile, profile_for
from .templates.decor import shapes, texture
from .validate_svg import check_svg
from .validate_theme import check_theme

AVATAR = 500
SOCIAL_W, SOCIAL_H = 1280, 640


def static(theme: dict) -> dict:
    """A copy of the theme with animation off (extras become PNGs)."""
    t = copy.deepcopy(theme)
    t["effects"]["animation"] = "none"
    return t


def initials(name: str) -> str:
    parts = [p for p in name.replace("-", " ").split() if p[:1].isalnum()]
    return "".join(p[0] for p in parts[:2]).upper() or "?"


# ---------------------------------------------------------------- templates

def avatar_svg(theme: dict, mode: str, profile: dict) -> str:
    """Square avatar; everything important sits inside the centre circle GitHub keeps."""
    t = static(theme)
    c = pal(t, mode)
    s = AVATAR
    deco_css, deco_svg = shapes(t, mode, s, s, 26, "avatar", clear=(110, 110, 390, 390))
    tex_defs, tex_svg = texture(t, mode, s, s)
    text = initials(profile["name"])
    size = 190 if len(text) == 1 else 170
    while text_width(t, "heading", text, size) > 300 and size > 80:
        size -= 10
    glow = t["effects"]["glow"]
    defs = (f'<radialGradient id="bg" cx=".5" cy=".42" r=".7"><stop offset="0" stop-color="{mix(c.primary, c.surface, 0.55)}"/>'
            f'<stop offset=".6" stop-color="{c.surface}"/><stop offset="1" stop-color="{c.background}"/></radialGradient>'
            f'<linearGradient id="tg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{mix(c.primary, "#ffffff", 0.4)}"/>'
            f'<stop offset="1" stop-color="{c.primary}"/></linearGradient>' + (glow_filter("g", 8) if glow else "") + tex_defs)
    outline = "#000000" if mode == "dark" else c.background
    glow_attr = ' filter="url(#g)"' if glow else ""
    body = (f'<rect width="{s}" height="{s}" fill="url(#bg)"/>' + deco_svg + tex_svg
            + f'<circle cx="250" cy="250" r="168" fill="none" stroke="{c.secondary}" stroke-width="10" opacity=".9"{glow_attr}/>'
            + f'<circle cx="250" cy="250" r="186" fill="none" stroke="{c.accent}" stroke-width="3" stroke-dasharray="14 10" opacity=".7"/>'
            + f'<text x="250" y="{fmt(250 + size * 0.35)}" text-anchor="middle" {font_attrs(t, "heading", size)} fill="url(#tg)" '
              f'stroke="{outline}" stroke-width="10" paint-order="stroke" stroke-linejoin="round"{glow_attr}>{esc(text)}</text>')
    return svg_doc(s, s, f"Avatar for {profile['name']}", body, deco_css + "*{animation:none!important}", defs)


def _wrap(text: str, max_chars: int, max_lines: int) -> list[str]:
    lines, line = [], ""
    for word in text.split():
        if len(line) + len(word) + 1 > max_chars and line:
            lines.append(line)
            line = word
        else:
            line = f"{line} {word}".strip()
    if line:
        lines.append(line)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = lines[-1][: max_chars - 1].rstrip() + "…"
    return lines


def social_svg(theme: dict, mode: str, profile: dict, project: dict) -> str:
    """Repo social-preview card, 1280x640 (shown when the repo link is shared)."""
    t = static(theme)
    c = pal(t, mode)
    w, h = SOCIAL_W, SOCIAL_H
    deco_css, deco_svg = shapes(t, mode, w, h, 40, "social-" + project["name"], clear=(40, 90, 1240, 610))
    tex_defs, tex_svg = texture(t, mode, w, h)
    name = project["name"]
    size = 104
    while text_width(t, "heading", heading_text(t, name), size) > w - 160 and size > 40:
        size -= 4
    glow = t["effects"]["glow"]
    defs = (f'<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{c.background}"/>'
            f'<stop offset=".7" stop-color="{c.surface}"/><stop offset="1" stop-color="{mix(c.primary, c.background, 0.65)}"/></linearGradient>'
            + (glow_filter("g", 6) if glow else "") + tex_defs)
    glow_attr = ' filter="url(#g)"' if glow else ""
    rng = Rng(name)
    bar = rng.pick([c.primary, c.secondary, c.accent])
    body = (f'<rect width="{w}" height="{h}" fill="url(#bg)"/>' + deco_svg + tex_svg
            + f'<rect x="0" y="0" width="{w}" height="14" fill="{bar}"/>'
            + f'<text x="80" y="140" {font_attrs(t, "mono", 30)} fill="{c.textMuted}">{esc(profile.get("login", ""))} /</text>'
            + f'<text x="80" y="{fmt(150 + size)}" {font_attrs(t, "heading", size)} fill="{c.primary}" stroke="{c.background}" '
              f'stroke-width="6" paint-order="stroke"{glow_attr}>{esc(heading_text(t, name))}</text>')
    y = 150 + size + 70
    for line in _wrap(project.get("description", ""), 52, 3):
        body += f'<text x="80" y="{fmt(y)}" {font_attrs(t, "body", 38)} fill="{c.text}">{esc(line)}</text>'
        y += 52
    stars = f"★ {project['stars']:,}" if project.get("stars") else ""
    meta = " · ".join(x for x in (project.get("language", ""), stars) if x)
    body += (f'<text x="80" y="{h - 60}" {font_attrs(t, "body", 30)} fill="{c.secondary}">{esc(meta)}</text>'
             f'<text x="{w - 80}" y="{h - 60}" text-anchor="end" {font_attrs(t, "body", 26)} fill="{c.textMuted}">'
             f'{esc(theme["title"])}</text>')
    return svg_doc(w, h, f"{name}: {project.get('description', '')}", body, deco_css + "*{animation:none!important}", defs)


# ---------------------------------------------------------------- PNG export

BROWSER_PATHS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
]


def find_browser() -> str | None:
    """A Chromium-based browser that can take headless screenshots, or None."""
    if os.environ.get("GITSKIN_BROWSER"):
        return os.environ["GITSKIN_BROWSER"]
    for name in ("msedge", "chrome", "google-chrome", "google-chrome-stable", "chromium", "chromium-browser"):
        if exe := shutil.which(name):
            return exe
    return next((p for p in BROWSER_PATHS if Path(p).exists()), None)


def to_png(svg_file: Path, png_file: Path, width: int, height: int, browser: str) -> bool:
    """Screenshot the SVG with a headless browser. Returns True when the PNG was written."""
    with tempfile.TemporaryDirectory(prefix="gitskin-png-") as tmp:
        page = Path(tmp) / "page.html"
        data = base64.b64encode(svg_file.read_bytes()).decode("ascii")
        page.write_text(f'<!doctype html><html><body style="margin:0;overflow:hidden"><img style="display:block" '
                        f'width="{width}" height="{height}" src="data:image/svg+xml;base64,{data}"></body></html>',
                        encoding="utf-8")
        png_file.unlink(missing_ok=True)
        args = [browser, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
                "--no-default-browser-check", f"--user-data-dir={Path(tmp) / 'profile'}",
                f"--window-size={width},{height}", f"--screenshot={png_file.resolve()}", page.as_uri()]
        try:
            subprocess.run(args, capture_output=True, timeout=60)
        except (OSError, subprocess.TimeoutExpired):
            return False
    return png_file.exists() and png_file.stat().st_size > 0


# ---------------------------------------------------------------- guide + gallery

def upload_guide(profile: dict, socials: list[str], has_png: bool) -> str:
    ext = "png" if has_png else "png (download it from index.html first)"
    login = profile.get("login", "<your-username>")
    lines = [
        "# Upload your themed extras",
        "",
        "GitHub doesn't let apps change these, so they're a one-time manual step.",
        "",
        "## Avatar",
        f"1. Open https://github.com/settings/profile",
        "2. Under **Profile picture** click **Edit → Upload a photo…**",
        f"3. Choose `avatar.{ext}` and click **Set new profile picture**.",
        "",
        "## Repo social previews",
        "Shown when a repo link is shared (Slack, X, LinkedIn…). For each repo:",
        "",
    ]
    for name in socials:
        lines.append(f"- **{name}** → https://github.com/{login}/{name}/settings → **Social preview → Edit → "
                     f"Upload an image…** → `social/{name}.{ext}`")
    lines += [
        "",
        "## Pinned repositories",
        f"On https://github.com/{login} click **Customize your pins** and pick: "
        + (", ".join(socials) if socials else "your best repos") + ".",
        "",
        "To undo: upload your old picture again, or **Social preview → Remove**.",
        "",
    ]
    return "\n".join(lines)


def gallery(title: str, files: list[tuple[str, Path, int, int]]) -> str:
    cards = ""
    for label, svg, w, h in files:
        data = base64.b64encode(svg.read_bytes()).decode("ascii")
        cards += (f'<figure><img src="data:image/svg+xml;base64,{data}" data-w="{w}" data-h="{h}" '
                  f'data-name="{html.escape(svg.stem)}.png" alt="{html.escape(label)}"><figcaption>{html.escape(label)} '
                  f'<button onclick="png(this)">Download PNG</button></figcaption></figure>\n')
    return f"""<!doctype html><html><head><meta charset="utf-8"><title>{html.escape(title)} — extras</title>
<style>body{{margin:0;padding:24px;background:#0d1117;color:#e6edf3;font:14px Segoe UI,Arial,sans-serif}}
main{{max-width:1000px;margin:auto}}figure{{margin:0 0 28px}}img{{max-width:100%;display:block;border-radius:8px}}
img[data-w="500"]{{width:260px;border-radius:50%}}figcaption{{margin-top:8px;color:#8b949e}}
button{{margin-left:8px;padding:4px 12px;border-radius:6px;border:1px solid #30363d;background:#21262d;color:#e6edf3;cursor:pointer}}</style>
</head><body><main><h1>{html.escape(title)} — extras</h1><p>Upload steps: see UPLOAD.md next to this file.</p>
{cards}</main><script>
function png(btn){{const img=btn.closest('figure').querySelector('img');const c=document.createElement('canvas');
c.width=img.dataset.w;c.height=img.dataset.h;c.getContext('2d').drawImage(img,0,0,c.width,c.height);
c.toBlob(b=>{{const a=document.createElement('a');a.href=URL.createObjectURL(b);a.download=img.dataset.name;a.click();}},'image/png');}}
</script></body></html>
"""


# ---------------------------------------------------------------- command

def build(theme_dir: str | Path, profile_path: str | Path | None = None, mode: str = "dark",
          png: bool = True) -> tuple[Path, list[str], bool]:
    """Write all extras. Returns (folder, written file names, pngs made)."""
    theme_dir = Path(theme_dir)
    errors, _, theme = check_theme(theme_dir / "theme.json")
    if errors:
        raise RenderError("theme.json is invalid:\n  " + "\n  ".join(errors))
    profile, _ = load_profile(profile_for(theme_dir, profile_path))
    out = theme_dir / "extras"
    (out / "social").mkdir(parents=True, exist_ok=True)

    art = theme_dir / "art" / "avatar.svg"
    if art.exists():
        avatar, art_errors, _ = fill_art(art.read_text(encoding="utf-8"), theme, profile)
        if art_errors:
            raise RenderError(f"{art}:\n  " + "\n  ".join(art_errors))
    else:
        avatar = avatar_svg(theme, mode, profile)
    items = [("Avatar", out / "avatar.svg", avatar, AVATAR, AVATAR)]
    for p in profile.get("projects", []):
        items.append((f"Social preview: {p['name']}", out / "social" / f"{p['name']}.svg",
                      social_svg(theme, mode, profile, p), SOCIAL_W, SOCIAL_H))

    written = []
    for label, file, svg, _, _ in items:
        errs, _, _ = check_svg(svg)
        if errs:
            raise RenderError(f"{label} is not a valid SVG:\n  " + "\n  ".join(errs))
        file.write_text(svg, encoding="utf-8", newline="\n")
        written.append(str(file.relative_to(theme_dir)))

    made_png = False
    browser = find_browser() if png else None
    if browser:
        made_png = all(to_png(f, f.with_suffix(".png"), w, h, browser) for _, f, _, w, h in items)
        if made_png:
            written += [str(f.with_suffix(".png").relative_to(theme_dir)) for _, f, _, _, _ in items]

    socials = [p["name"] for p in profile.get("projects", [])]
    (out / "UPLOAD.md").write_text(upload_guide(profile, socials, made_png), encoding="utf-8", newline="\n")
    (out / "index.html").write_text(gallery(theme["title"], [(l, f, w, h) for l, f, _, w, h in items]),
                                    encoding="utf-8", newline="\n")
    return out, written + ["UPLOAD.md", "index.html"], made_png


def main(theme_dir: str, profile: str | None = None, mode: str = "dark", png: bool = True) -> int:
    try:
        out, written, made_png = build(theme_dir, profile, mode, png)
    except RenderError as e:
        print(f"✖ {e}")
        return 1
    for name in written:
        print(f"✔ {name}")
    if png and not made_png:
        print("! No Edge/Chrome/Chromium found for PNG export — open extras/index.html and use \"Download PNG\".")
    print(f"\nExtras in {out}\nUpload steps: {out / 'UPLOAD.md'}")
    return 0
