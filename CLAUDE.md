# GitSkin — instructions for AI agents

GitSkin turns a user's theme prompt ("minecraft", "candy land", "90s anime power-up", anything)
into a themed GitHub profile: a profile README with animated SVG art, themed stats cards,
a matching bio/status, and manual-upload extras (avatar, repo preview images).

The user runs this repo with their own Claude Code subscription. You (the agent) do the design
work; the Python package in `gitskin/` does the reliable, repeatable work.

Read `docs/PRD.md` for the product, `docs/ROADMAP.md` for the current phase.

## Hard rules

### 1. Safety: never publish without explicit approval
- Default to **dry-run**. Generate into `themes/<theme-name>/` and show a preview first.
- Before changing anything on GitHub, **back up** the current README, bio and status into `backups/<timestamp>/`.
- Only push / call `PATCH /user` after the user explicitly says to apply, in this conversation.
- Never force-push, never delete repos, never touch repos other than `<login>/<login>` unless asked.
- Never print, log or commit tokens. `gh` handles auth; do not ask the user for a token.

### 2. GitHub rendering constraints (what actually works in a profile README)
- Markdown + GitHub's HTML subset. **No JavaScript, no `<style>` in the README, no iframes.**
- SVGs are shown through `<img>`, so inside an SVG:
  - CSS `<style>` + `@keyframes` animations: ✅ work.
  - `<script>`, event handlers, `<foreignObject>`: ❌ stripped or broken.
  - External references (`href="http…"`, web fonts, `@import`): ❌ blocked. Use system fonts only
    (Impact, Arial Black, Trebuchet MS, Verdana, Consolas, Courier New, Segoe UI, Georgia).
  - Keep each SVG **under 1 MB** (aim for < 100 KB).
- Light/dark: use `<picture>` with `<source media="(prefers-color-scheme: dark)">`.
- Every image needs meaningful `alt` text.
- Contribution graph colours, page background and avatar cannot be changed by API. Don't pretend otherwise.

### 3. Original art only (copyright & trademark)
- Themes are **inspired by** a game, show, or style — never copies.
- Do not draw logos, official character likenesses, or names/trademarks *inside* the art.
  Capture the style instead (palette, shapes, motifs, mood). Copy text in the README may reference the theme.
- Never download or hotlink images/GIFs from Pinterest, Giphy, fan sites, etc.
- User-supplied images (the "hero art slot") are the user's responsibility; still don't fetch from the web.

### 4. No ToS-grey tricks
- No fake / backdated commits to draw on the contribution graph.
- No automation of the GitHub web UI (avatar upload, pinning). Give the user step-by-step instructions instead.

## How design work is split
- `themes/<name>/theme.json` = look and voice (schema: `schema/theme.schema.json`).
  `profile.json` = the user's details (schema: `schema/profile.schema.json`, git-ignored;
  `profile.example.json` is sample data).
- **Templates (code)** in `gitskin/templates/` for things that must always render right: divider,
  skills, stats card, plus fallback banner and footer. Parameterised by `theme.json`.
- **Freeform (Claude-written SVG)** in `themes/<name>/art/` (`banner-dark.svg`, `banner-light.svg`,
  optional `footer-*.svg`). When present they replace the template banner/footer.
  **Never hard-code a person's name, role or details in art** — use placeholders such as
  `{{FIRST}}`, `{{ROLE}}`, `{{name}}` and `{{fit:N}}` (see `gitskin/art.py`); render fills them in.
- `examples/` is committed and always rendered with `profile.example.json` (enforced in code).
  Never put the user's real `profile.json` data into `examples/`.
- `python -m gitskin render themes/<name>` builds everything into `themes/<name>/assets/` and
  validates every file (`gitskin/validate_svg.py`). Never hand-edit files in `assets/`; edit `art/` or templates.
- `python -m gitskin compose` writes `themes/<name>/README.md` (images via `<picture>`, paths `./assets/…`);
  `preview` renders it as a profile page; `build` = render + compose + preview.
- `python -m gitskin fetch-user` fills `profile.json` from GitHub (read-only GraphQL via `gh`).
- `python -m gitskin apply themes/<name>` is a dry run; only run it with `--yes` after the user
  approved the printed plan in this conversation (`/theme-apply`). `revert` works the same way
  (`/theme-revert`). Backups live in `backups/` (git-ignored); never delete or edit them.
- `python -m gitskin extras themes/<name>` makes the avatar and repo social previews (the user
  uploads them; never automate github.com). `/theme-tweak` changes an existing theme minimally.
- `apply --live-stats` ships a GitHub Action pinned to an exact commit of this repo; never point
  it at a moving branch.
- Slash commands: `/gitskin-setup` (first run), `/theme`, `/theme-tweak`, `/theme-extras`,
  `/theme-apply`, `/theme-revert`. Use `/theme` (`.claude/commands/theme.md`) for the full flow.
- Prefer simple bold shapes, silhouettes, glow, and motion over detailed figures —
  detailed characters are where hand-written SVG looks weakest.

## Running GitSkin
- Inside this repo: `python -m gitskin <command>`. As a plugin: `python "${CLAUDE_PLUGIN_ROOT}/gitskin.py" <command>`
  from the user's folder; `GITSKIN_HOME` (set by the launcher) holds `profile.json` and `backups/`.

## Code conventions
- Python ≥ 3.10, **standard library only** — no third-party packages unless they clearly earn their place.
- One entry point: `python -m gitskin <command>` (`gitskin/__main__.py`). Add new commands there.
- Must work on Windows, macOS and Linux: use `pathlib`, read/write files with `encoding="utf-8"`,
  no shell-specific syntax. Call external tools with `subprocess.run([...])` (argument list, no `shell=True`).
- Call GitHub only through the `gh` CLI (`gh api …`), so auth stays in `gh`.
- Type hints and short docstrings on public functions; PEP 8 style, 4-space indents.
- Tests use the built-in `unittest` (`python -m unittest`); CI runs them on Windows, macOS, Linux.
- Read JSON with `encoding="utf-8-sig"` (users' editors may add a BOM); write UTF-8 without BOM.
- Keep f-strings Python 3.10-compatible: never reuse the outer quote character inside `{…}`.
- Scripts print clear ✔ / ✖ lines and a "how to fix" hint on failure.

## Project workflow
- Work phase by phase (`docs/ROADMAP.md`). Before each phase, list what the user must prepare.
- **Update `README.md` at the end of every phase** (status table, new commands, new prerequisites).
- The user is learning: explain setup and security choices briefly in plain words.
