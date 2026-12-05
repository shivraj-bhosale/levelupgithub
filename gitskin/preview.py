"""Preview a theme's README the way it will look on your GitHub profile page.

    python -m gitskin preview themes/my-theme [--offline] [--open]

Rendering:
- GitHub mode (default when `gh` is installed and logged in): GitHub's own Markdown API
  renders the README, so the preview matches GitHub exactly. Read-only, nothing is published.
- Offline mode (--offline, or automatic fallback): a small built-in renderer for the
  Markdown that `compose` writes. Close, but GitHub's exact spacing may differ.

Writes themes/<name>/readme-preview.html next to README.md and assets/.
"""

import html
import json
import re
import shutil
import subprocess
import webbrowser
from pathlib import Path

from .render import RenderError, load_profile, profile_for
from .validate_theme import check_theme


class PreviewError(Exception):
    pass


# ---------------------------------------------------------------- renderers

def render_with_github(markdown: str) -> str:
    """GitHub's Markdown API through gh (sends the README text to GitHub, publishes nothing)."""
    exe = shutil.which("gh")
    if not exe:
        raise PreviewError("gh not installed")
    body = json.dumps({"text": markdown, "mode": "gfm"})
    r = subprocess.run([exe, "api", "markdown", "--input", "-"], input=body, capture_output=True,
                       text=True, encoding="utf-8", errors="replace", timeout=60)
    if r.returncode != 0:
        raise PreviewError((r.stderr or r.stdout).strip() or "gh api markdown failed")
    return r.stdout


_ESCAPED = re.compile(r"\\([\\`*_\[\]#|])")


def _inline(text: str) -> str:
    """Inline Markdown used by compose: \\escapes, [links](url), **bold**. HTML passes through."""
    keep: list[str] = []

    def protect(m: re.Match) -> str:
        keep.append(m.group(1))
        return f"\x00{len(keep) - 1}\x00"

    text = _ESCAPED.sub(protect, text)
    text = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", lambda m: f'<a href="{html.escape(m.group(2))}">{m.group(1)}</a>', text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    return re.sub(r"\x00(\d+)\x00", lambda m: keep[int(m.group(1))], text)


def render_offline(markdown: str) -> str:
    """Tiny renderer for the subset compose writes: HTML blocks, headings, lists, paragraphs."""
    out = []
    for block in re.split(r"\n\s*\n", markdown.strip()):
        lines = block.splitlines()
        first = lines[0].lstrip()
        if first.startswith("<"):
            out.append(block)                                   # raw HTML (GitHub allows a safe subset)
        elif m := re.match(r"(#{1,6})\s+(.*)", first):
            level = len(m.group(1))
            out.append(f"<h{level}>{_inline(m.group(2))}</h{level}>")
        elif all(line.startswith("- ") for line in lines):
            out.append("<ul>\n" + "\n".join(f"<li>{_inline(line[2:])}</li>" for line in lines) + "\n</ul>")
        else:
            out.append(f"<p>{_inline(' '.join(lines))}</p>")
    return "\n".join(out)


# ---------------------------------------------------------------- page

PAGE_CSS = """
:root{--bg:#0d1117;--fg:#e6edf3;--muted:#8b949e;--border:#30363d;--link:#4493f8;--card:#0d1117}
body.light{--bg:#ffffff;--fg:#1f2328;--muted:#59636e;--border:#d1d9e0;--link:#0969da;--card:#ffffff}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:14px/1.5 -apple-system,"Segoe UI","Noto Sans",Helvetica,Arial,sans-serif}
.bar{position:sticky;top:0;z-index:2;display:flex;gap:8px;align-items:center;padding:10px 24px;border-bottom:1px solid var(--border);background:var(--bg);color:var(--muted);font-size:12px}
.bar button{background:transparent;color:var(--fg);border:1px solid var(--border);border-radius:6px;padding:4px 12px;cursor:pointer}
.bar button.on{background:var(--border)}
.page{display:flex;gap:32px;max-width:1280px;margin:0 auto;padding:32px 24px}
.side{width:296px;flex:none}.avatar{width:296px;height:296px;border-radius:50%;border:1px solid var(--border);display:flex;align-items:center;justify-content:center;font-size:110px;font-weight:600;color:var(--muted);background:linear-gradient(135deg,#30363d33,#8b949e22)}
.side h1{margin:16px 0 0;font-size:24px;line-height:1.25}.side .login{font-size:20px;font-weight:300;color:var(--muted)}
.side p{margin:12px 0}.side .meta{color:var(--muted)}
.main{flex:1;min-width:0}.card{border:1px solid var(--border);border-radius:6px;padding:24px;background:var(--card)}
.path{font:12px ui-monospace,SFMono-Regular,Consolas,monospace;color:var(--fg);margin-bottom:16px}
.md h2{font-size:1.5em;border-bottom:1px solid var(--border);padding-bottom:.3em;margin:24px 0 16px}
.md h3{font-size:1.25em;margin:24px 0 16px}.md ul{padding-left:2em}.md li+li{margin-top:.25em}
.md a{color:var(--link);text-decoration:none}.md a:hover{text-decoration:underline}
.md img{max-width:100%;box-sizing:content-box}.md p{margin:0 0 16px}
@media (max-width:900px){.page{flex-direction:column}.side{width:auto}.avatar{width:120px;height:120px;font-size:48px}}
"""

# Switches every <picture> between its dark and light <source> (preview only; GitHub does this itself).
PAGE_JS = """
function setMode(m){
  document.body.className = m;
  document.querySelectorAll('picture source').forEach(s => {
    const want = s.dataset.media || (s.dataset.media = s.media);
    s.media = want.includes(m) ? 'all' : 'not all';
  });
  document.querySelectorAll('.bar button').forEach(b => b.classList.toggle('on', b.dataset.m === m));
}
// readme-preview.html#light / #dark forces a mode (handy for screenshots)
setMode(location.hash === '#light' || location.hash === '#dark' ? location.hash.slice(1)
        : matchMedia('(prefers-color-scheme: light)').matches ? 'light' : 'dark');
"""


def page(rendered: str, profile: dict, theme: dict, mode_label: str) -> str:
    login = profile.get("login", "your-username")
    initial = html.escape(profile["name"][:1].upper())
    loc = f'<p class="meta">📍 {html.escape(profile["location"])}</p>' if profile.get("location") else ""
    return f"""<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(login)} — {html.escape(theme["title"])} preview</title><style>{PAGE_CSS}</style></head><body>
<div class="bar"><button data-m="dark" onclick="setMode('dark')">Dark</button><button data-m="light" onclick="setMode('light')">Light</button>
<span>Preview of README.md · rendered {html.escape(mode_label)} · nothing has been published</span></div>
<div class="page"><aside class="side"><div class="avatar">{initial}</div>
<h1>{html.escape(profile["name"])}</h1><div class="login">{html.escape(login)}</div>
<p>{html.escape(profile["role"])}</p>{loc}</aside>
<main class="main"><div class="card"><div class="path">{html.escape(login)} / README.md</div>
<article class="md">
{rendered}
</article></div></main></div>
<script>{PAGE_JS}</script></body></html>
"""


# ---------------------------------------------------------------- command

def preview(theme_dir: Path, profile_path: str | None = None, offline: bool = False) -> tuple[Path, str]:
    readme = theme_dir / "README.md"
    if not readme.exists():
        raise PreviewError(f"{readme} not found. Run first:  python -m gitskin compose {theme_dir}")
    errors, _, theme = check_theme(theme_dir / "theme.json")
    if errors:
        raise PreviewError("theme.json is invalid")
    try:
        profile, _ = load_profile(profile_for(theme_dir, profile_path))
    except RenderError as e:
        raise PreviewError(str(e)) from e

    markdown = readme.read_text(encoding="utf-8")
    label = "offline (approximate)"
    rendered = None
    if not offline:
        try:
            rendered = render_with_github(markdown)
            label = "by GitHub (exact)"
        except PreviewError as e:
            label = f"offline (approximate — GitHub renderer unavailable: {e})"
    if rendered is None:
        rendered = render_offline(markdown)

    out = theme_dir / "readme-preview.html"
    out.write_text(page(rendered, profile, theme, label), encoding="utf-8", newline="\n")
    return out, label


def main(theme_dir: str, profile: str | None = None, offline: bool = False, open_browser: bool = False) -> int:
    try:
        out, label = preview(Path(theme_dir), profile, offline)
    except PreviewError as e:
        print(f"✖ {e}")
        return 1
    print(f"✔ Preview rendered {label}\n  {out.resolve()}")
    if open_browser:
        webbrowser.open(out.resolve().as_uri())
    return 0
