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

## Phase 4 — Apply & revert ✅
**You prepare:** `gh` installed and logged in; `gh auth refresh -s user` (to update bio/status);
a public repo named exactly like your username (`gh repo create <username> --public --add-readme`); decide whether to test on a secondary GitHub account first (recommended).
**Delivered:**
- `apply` (`gitskin/apply.py`): rebuilds the theme with `profile.json`, compares it with the
  profile repo by git blob id, and prints the plan (files added/updated/unchanged, bio, status).
  Dry run unless `--yes`. With `--yes`: back up every file it will overwrite plus bio and status to
  `backups/<time>-<theme>/` (with `manifest.json`), then one commit via the Git Data API
  (blobs → tree → commit → fast-forward the branch, never forced), then bio, then status. Each
  step is recorded so a partial failure can still be undone.
- `revert` (`gitskin/revert.py`): restores the latest (or `--backup`) applied backup in one new
  commit — previous files back, theme-added files removed — then bio and status. Reports
  "exact" when the repo tree equals the pre-apply tree. Stops if you edited GitSkin's files,
  bio or status afterwards (`--force` overrides).
- Guards: refuses `examples/` (sample data), a `profile.json` login that isn't the gh account,
  bio/status changes without the `user` scope, a missing or empty profile repo; warns on a private one.
- Theme schema: optional `copy.bio` (≤160 chars, `{role}` `{learning}` `{name}`) and
  `copy.status` (`emoji`, `message`). Without them bio/status are left alone.
- `/theme-apply`, `/theme-revert`: dry run → explain → ask → `--yes` only after the user's yes.
- `gitskin/lib/github.py`: all GitHub calls through `gh api`. 9 tests against an in-memory fake
  GitHub with real git blob ids, including the exact round trip (58 tests total).
**Confirmed live:** published to a real profile (README, 10 SVGs, bio, status; all images load on
github.com), re-apply was a no-op, then revert restored the repo to the identical tree hash and
emptied bio/status again. The dry run now shows the full plan even when a permission is missing
(listed as a blocker that only stops `--yes`).

## Phase 5 — Extras ✅
**You prepare:** nothing new. For PNGs, Edge, Chrome or Chromium installed (Edge ships with Windows).
**Delivered:**
- `extras` (`gitskin/extras.py`): themed avatar (500×500, content inside GitHub's circle crop) and a
  social-preview card (1280×640) per project, as SVG and PNG, plus `UPLOAD.md` (avatar, social
  preview and pinned-repo steps) and `index.html` (gallery with canvas "Download PNG" buttons).
  PNGs come from a headless Edge/Chrome/Chromium screenshot — no image library needed, so the
  project stays standard-library only. `art/avatar.svg` (with placeholders) overrides the template.
  Extras are static (animation off) and git-ignored (personal).
- `/theme-tweak`: small plain-language changes to an existing theme (palette, fonts, effects,
  styles, copy, art) → validate → rebuild → list what changed.
- Live stats: `apply --live-stats` adds `.github/workflows/gitskin-live-stats.yml` and
  `.gitskin/theme.json` to the profile repo. The daily Action checks out this repo **pinned to an
  exact commit**, runs `python -m gitskin live-stats` (public data via the Action's own token) and
  commits only `assets/stats-*.svg` when they change. Revert removes both files and doesn't treat
  the Action's stats commits as user edits. Replaces third-party stats-card services.
- 8 new tests (66 total).
**Confirmed live:** PNG export with Edge; `live-stats` against a real account; `apply --live-stats` dry run.
**Not yet run live:** the Action itself (runs once you publish with `--live-stats`; trigger it from
the repo's Actions tab → "GitSkin live stats" → Run workflow). Stats there count public
contributions only.

## Phase 6 — Polish & release ✅ (v1.0.0)
**Delivered:**
- Claude Code plugin: `.claude-plugin/plugin.json` + `marketplace.json`
  (`/plugin marketplace add shivraj-bhosale/levelupgithub`, `/plugin install gitskin@gitskin`).
  `gitskin.py` launcher runs GitSkin from any folder; `GITSKIN_HOME` keeps `profile.json` and
  `backups/` in the user's folder, so plugin updates never touch user data. Every slash command
  explains how to run GitSkin in repo vs plugin mode.
- Fixes found while polishing: `validate-svg` now fills art placeholders before checking (the
  `/theme` art check failed on `{{fit:N}}` before); `validate` takes a folder of themes and
  `validate-svg` checks subfolders; JSON files with a BOM (PowerShell 5.1) load.
- pixel-night-city art uses text placeholders — no example hard-codes a name.
- Docs: `docs/GETTING-STARTED.md`, refreshed example gallery, `CHANGELOG.md`, MIT `LICENSE`.
- CI: `.github/workflows/tests.yml` runs the tests and validators on Windows, macOS and Linux with
  Python 3.10 and 3.12. 74 tests.
**Not verified here:** installing via `/plugin` (no Claude Code CLI on this machine) and the
CI run itself (check the repo's Actions tab after the push).
