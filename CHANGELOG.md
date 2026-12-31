# Changelog

## Unreleased
- `fetch-user` no longer lists the `<login>/<login>` profile repo as a project, and keeps project
  descriptions you edited in `profile.json`.
- Project lines in the README no longer put a dash before the description.
- New `leetcode` link type for `profile.json`, shown as a LeetCode link in the README.
- README steps rewritten for complete beginners: one path instead of a choice, which folder to
  use, and whether each command goes in the terminal or in Claude.
- Corrected the plugin instructions: they need the Claude Code command-line tool, and plugin
  commands are named `/gitskin:theme` etc. Moved to the developer section.

## 1.0.1 — easier for newcomers
- README rewritten as "Decorate your profile in 5 steps", with a screenshot of a full example
  profile; developer details moved to the end.
- New slash commands so plugin users never need the terminal: `/gitskin-setup` (check tools,
  log in, create the profile repo, fill `profile.json`) and `/theme-extras` (avatar + repo images).
- `readme-preview.html#dark` / `#light` forces a mode.
- GitHub Actions bumped to `actions/checkout@v5` and `actions/setup-python@v6` (Node 24), in CI
  and in the live-stats workflow.

## 1.0.0 — Phase 6: polish & release
- Claude Code plugin: `.claude-plugin/plugin.json` + `marketplace.json`; `gitskin.py` launcher
  runs GitSkin from any folder and keeps your files there (`GITSKIN_HOME`).
- `validate` accepts a folder of themes (`validate examples`); `validate-svg` checks subfolders
  and fills art placeholders (`{{FIRST}}`, `{{fit:N}}`) before checking, so `/theme`'s art check works.
- JSON files saved with a BOM (Windows PowerShell 5.1, some editors) are read correctly.
- pixel-night-city art uses text placeholders — no example hard-codes a name any more.
- MIT licence, getting-started guide, refreshed example gallery, CI on Windows/macOS/Linux.
- Tests for the CLI, launcher and environment check (74 tests).

## 0.4.0 — Phase 5: extras
- `extras`: themed avatar and repo social-preview cards (SVG + PNG via headless Edge/Chrome) with an upload guide.
- `/theme-tweak` for small plain-language changes.
- `live-stats` and `apply --live-stats`: a daily GitHub Action, pinned to an exact commit, refreshes the stats card.

## 0.3.0 — Phase 4: apply & revert
- `apply` (dry run unless `--yes`): backup, one fast-forward commit via the Git Data API, bio, status.
- `revert`: exact restore in one new commit; stops on later edits unless `--force`.
- `/theme-apply`, `/theme-revert`.

## 0.2.0 — Phases 1–3
- Theme schema + `/theme`, SVG templates and validator, freeform art with placeholders.
- `fetch-user`, `compose`, `preview` (GitHub's own renderer), `build`. Ported from Node.js to Python.

## 0.1.0 — Phase 0
- Scaffold, agent rules (`CLAUDE.md`), environment check.
