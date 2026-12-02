# Roadmap

Each phase lists what **you** need to prepare first. `README.md` is updated at the end of every phase.

| Phase | Goal | Status |
|---|---|---|
| 0 | Scaffold repo, rules, environment check | ✅ Done |
| 1 | Theme spec (`theme.json`) + `/theme` command | ✅ Done |
| 2 | SVG assets: templates + freeform banner + validator | ✅ Done |
| 2.5 | Port from Node.js to Python | ✅ Done |
| 3 | README composer + accurate preview | ⏳ Next |
| 4 | Apply & revert (backups, dry-run default) | — |
| 5 | Extras: avatar PNG, repo previews, `/theme-tweak`, refresh Action | — |
| 6 | Polish: example gallery, docs, tests, plugin packaging | — |
| V2 | Web app (GitHub OAuth + Anthropic API) | idea |

---

## Phase 0 — Scaffold ✅
**You prepare:** Python 3.10+, Git, GitHub CLI (`gh`), Claude Code (desktop app or CLI).
**Delivered:** folder structure, `CLAUDE.md` / `AGENTS.md` rules, `docs/PRD.md`, this roadmap,
environment checker (`python -m gitskin check`), prototype examples.

## Phase 1 — Theme spec ✅
**You prepare:** nothing (works offline).
**Delivered:** `schema/theme.schema.json` (palette for both modes, safe font keys, effects, motifs,
asset styles, copy, `avoid` list); `gitskin/validate_theme.py` (schema + colour-contrast checks);
`/theme` command; 5 example specs; tests (`python -m unittest`).

## Phase 2 — SVG assets ✅
**You prepare:** nothing (works offline).
**Delivered:** templates for divider (beam/wave/pixel/dots/line), skills (orbs/badges/blocks),
stats (hud/terminal/card), fallback banner and footer (5 shape languages × 6 textures),
user-image hero; `gitskin/validate_svg.py`; `gitskin/render.py` (dark + light, validated,
`preview.html`); `profile.example.json` + schema; `/theme` now draws freeform art; full test suite.

## Phase 2.5 — Port to Python ✅
**Why:** readability for learners and Python's ecosystem for later phases.
**Delivered:** everything from Phases 0–2 rewritten as the `gitskin` Python package
(standard library only), one CLI `python -m gitskin`, tests on `unittest`, Node.js files removed.
**Still to confirm:** the assets rendering inside a real GitHub README. That check happens in Phase 3/4,
once `gh` is set up.

## Phase 3 — Composer & preview
**You prepare:** install GitHub CLI and log in (`winget install --id GitHub.cli`, then `gh auth login`);
run `python -m gitskin check` until it shows no ✖.
**Work:** `gitskin/fetch_user.py`, `gitskin/compose.py`, `gitskin/preview.py`
(GitHub Markdown API → local HTML with light/dark toggle).
**Done when:** preview matches what GitHub shows.

## Phase 4 — Apply & revert
**You prepare:** decide whether to test on a secondary GitHub account first (recommended).
**Work:** `gitskin/apply.py` (backup → commit → bio/status), `gitskin/revert.py`,
`/theme-apply`, `/theme-revert`. Dry-run unless `--yes`.
**Done when:** apply → revert round-trips your profile exactly.

## Phase 5 — Extras
**Work:** avatar PNG export (may add one image library, e.g. `resvg-py` or Pillow), repo social-preview images + upload guide, `/theme-tweak`,
optional GitHub Action for live stats (replaces flaky public card services).

## Phase 6 — Polish & release
**Work:** example gallery, docs, script tests, Claude Code plugin packaging, licence.
