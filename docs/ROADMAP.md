# Roadmap

Each phase lists what **you** need to prepare first. `README.md` is updated at the end of every phase.

| Phase | Goal | Status |
|---|---|---|
| 0 | Scaffold repo, rules, environment check | ✅ Done |
| 1 | Theme spec (`theme.json`) + `/theme` command | ⏳ Next |
| 2 | SVG assets: templates + freeform banner + validator | — |
| 3 | README composer + accurate preview | — |
| 4 | Apply & revert (backups, dry-run default) | — |
| 5 | Extras: avatar PNG, repo previews, `/theme-tweak`, refresh Action | — |
| 6 | Polish: example gallery, docs, tests, plugin packaging | — |
| V2 | Web app (GitHub OAuth + Anthropic API) | idea |

---

## Phase 0 — Scaffold ✅
**You prepare:** Node.js 20+, Git, GitHub CLI (`gh`), Claude Code (desktop app or CLI).
**Delivered:** folder structure, `CLAUDE.md` / `AGENTS.md` rules, `docs/PRD.md`, this roadmap,
`npm run check` environment checker, prototype examples.

## Phase 1 — Theme spec
**You prepare:** `gh auth login` done; `gh auth refresh -s user` (lets us edit bio later);
a profile repo named exactly like your username (GitHub → New repository → `<username>`).
**Work:** `schema/theme.schema.json`; `scripts/validate-theme.js`; `.claude/commands/theme.md`
(prompt → `themes/<name>/theme.json`).
**Done when:** 5 very different prompts all produce valid specs.

## Phase 2 — SVG assets
**You prepare:** nothing new. Optional: a spare test repo to paste assets into.
**Work:** templates (divider, skills, stats card, footer); freeform banner instructions;
`scripts/validate-svg.js`; light + dark banners; hero-art-slot support.
**Done when:** assets pasted into a real GitHub README render correctly.

## Phase 3 — Composer & preview
**Work:** `scripts/fetch-user.js`, `scripts/compose.js`, `scripts/preview.js`
(GitHub Markdown API → local HTML with light/dark toggle).
**Done when:** preview matches what GitHub shows.

## Phase 4 — Apply & revert
**You prepare:** decide whether to test on a secondary GitHub account first (recommended).
**Work:** `scripts/apply.js` (backup → commit → bio/status), `scripts/revert.js`,
`/theme-apply`, `/theme-revert`. Dry-run unless `--yes`.
**Done when:** apply → revert round-trips your profile exactly.

## Phase 5 — Extras
**Work:** avatar PNG export, repo social-preview images + upload guide, `/theme-tweak`,
optional GitHub Action for live stats (replaces flaky public card services).

## Phase 6 — Polish & release
**Work:** example gallery, docs, script tests, Claude Code plugin packaging, licence.
