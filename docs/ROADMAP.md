# Roadmap

Each phase lists what **you** need to prepare first. `README.md` is updated at the end of every phase.

| Phase | Goal | Status |
|---|---|---|
| 0 | Scaffold repo, rules, environment check | ✅ Done |
| 1 | Theme spec (`theme.json`) + `/theme` command | ✅ Done |
| 2 | SVG assets: templates + freeform banner + validator | ✅ Done |
| 2.5 | Port from Node.js to Python | ✅ Done |
| 3 | README composer + accurate preview | ✅ Done |
| 4 | Apply & revert (backups, dry-run default) | ⏳ Next |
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

## Phase 3 — Composer & preview ✅
**You prepare:** install GitHub CLI and log in (`winget install --id GitHub.cli`, then `gh auth login`);
run `python -m gitskin check` until it shows no ✖.
**Delivered:**
- `fetch-user`: one read-only GraphQL query fills `profile.json` (name, role from bio, links, top
  languages as skills, commits/PRs for 12 months, stars, current streak, 6 most-starred repos).
  Re-running keeps your own edits and refreshes stats/projects.
- `compose`: writes `themes/<name>/README.md` with `<picture>` light/dark images, themed section
  titles, about/learning phrases, links, skills, stats, projects, footer. User text is escaped.
- `preview`: renders the README with GitHub's own Markdown API (exact) or an offline renderer
  (approximate), inside a GitHub-profile-style page with a dark/light switch.
- `build`: render + compose + preview in one command. Example READMEs for all five themes. 41 tests.
**Confirmed live:** `fetch-user` against a real account and the GitHub-rendered preview.
**Fixed after the live run:**
- freeform art had the sample name baked in ("HI, I'M ALEX") → art now uses placeholders
  (`{{FIRST}}`, `{{ROLE}}`, `{{fit:N}}` …) filled in at render time (`gitskin/art.py`); this also
  fixed the screen-reader label; banners without a name placeholder get a warning.
- examples could pick up the user's real `profile.json` → examples always use the sample profile.
- repos with equal stars are now ordered by most recently pushed.
**Known limit:** the pixel-night-city example draws its name as pixel shapes, so it keeps "ALEX"
(render warns about it). Contribution counts are GitHub's own: only commits on a repo's default
branch count, and private work only if "private contributions" is enabled in GitHub settings.

## Phase 4 — Apply & revert
**You prepare:** `gh` installed and logged in; `gh auth refresh -s user` (to update bio/status);
a public repo named exactly like your username (`gh repo create <username> --public --add-readme`); decide whether to test on a secondary GitHub account first (recommended).
**Work:** `gitskin/apply.py` (backup → commit → bio/status), `gitskin/revert.py`,
`/theme-apply`, `/theme-revert`. Dry-run unless `--yes`.
**Done when:** apply → revert round-trips your profile exactly.

## Phase 5 — Extras
**Work:** avatar PNG export (may add one image library, e.g. `resvg-py` or Pillow), repo social-preview images + upload guide, `/theme-tweak`,
optional GitHub Action for live stats (replaces flaky public card services).

## Phase 6 — Polish & release
**Work:** example gallery, docs, script tests, Claude Code plugin packaging, licence.
