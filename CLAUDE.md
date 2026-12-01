# GitSkin — instructions for AI agents

GitSkin turns a user's theme prompt ("minecraft", "candy land", "90s anime power-up", anything)
into a themed GitHub profile: a profile README with animated SVG art, themed stats cards,
a matching bio/status, and manual-upload extras (avatar, repo preview images).

The user runs this repo with their own Claude Code subscription. You (the agent) do the design
work; the Node scripts in `scripts/` do the reliable, repeatable work.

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
- **Templates (code)** in `templates/` for things that must always render right: dividers,
  skill badges, stats/streak cards, footers. Parameterised by `theme.json`.
- **Freeform (Claude-written SVG)** for the hero banner and decorative art, validated by
  `scripts/validate-svg.js` (Phase 2).
- Prefer simple bold shapes, silhouettes, glow, and motion over detailed figures —
  detailed characters are where hand-written SVG looks weakest.

## Code conventions
- Node.js ≥ 20, plain JavaScript (CommonJS), **no dependencies unless they earn their place**.
- Must work on Windows, macOS and Linux: use `path.join`, no shell-specific syntax in scripts.
- Call GitHub only through the `gh` CLI (`gh api …`), so auth stays in `gh`.
- Scripts print clear ✔ / ✖ lines and a "how to fix" hint on failure.

## Project workflow
- Work phase by phase (`docs/ROADMAP.md`). Before each phase, list what the user must prepare.
- **Update `README.md` at the end of every phase** (status table, new commands, new prerequisites).
- The user is learning: explain setup and security choices briefly in plain words.
