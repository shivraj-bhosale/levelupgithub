# GitSkin

> Describe any theme. Get a GitHub profile that looks like it.

Type a theme like *"Minecraft-style blocks"*, *"candy land"* or *"90s anime power-up"*, and GitSkin
uses **Claude Code** (with your own Claude subscription) to design a complete themed GitHub profile:
an animated banner, dividers, skill badges, stats cards, a footer, and a matching bio. You preview
everything first, and nothing is published until you say so.

<img src="examples/anime-power-up/assets/banner-dark.svg" width="100%" alt="Example: anime power-up theme">

More in the [example gallery](examples/README.md).

## Status

**Phase 0 done: project scaffolded.** The theme commands don't exist yet. See the [roadmap](docs/ROADMAP.md).

| Phase | What | Status |
|---|---|---|
| 0 | Scaffold, rules, environment check | ✅ |
| 1 | Theme spec + `/theme` command | ⏳ next |
| 2 | SVG assets | — |
| 3 | README composer + preview | — |
| 4 | Apply & revert | — |
| 5 | Avatar, extras, live stats | — |
| 6 | Polish & release | — |

## Prerequisites

| Tool | Why | Install (Windows) |
|---|---|---|
| Node.js 20+ | runs GitSkin's scripts | https://nodejs.org (LTS) |
| Git | version control | https://git-scm.com |
| GitHub CLI `gh` | talks to GitHub safely; your login stays inside `gh`, GitSkin never sees a token | `winget install --id GitHub.cli` |
| Claude Code | the AI designer (desktop app or CLI), needs Claude Pro/Max | https://claude.com/claude-code |

After installing `gh`, open a **new** terminal and log in:

```powershell
gh auth login
```

Then check your setup:

```powershell
npm run check
```

It prints ✔ / ! / ✖ for each item, with a "how to fix" line for anything missing. It only reads
information and never changes anything.

## How it will work (from Phase 1 on)

```
/theme "your idea"  →  theme.json  →  SVG art + README  →  preview  →  you approve  →  published
                                                                           ↘  /theme-revert restores your old profile
```

## Project structure

```
CLAUDE.md            rules for the AI (safety, GitHub limits, original art only)
AGENTS.md            same rules for other agents (e.g. Codex CLI)
docs/PRD.md          product requirements and architecture
docs/ROADMAP.md      phases and what to prepare before each
.claude/commands/    slash commands (/theme …), from Phase 1
schema/              theme.json schema, from Phase 1
templates/           reusable SVG templates, from Phase 2
scripts/             Node scripts (check-env.js now; compose/preview/apply later)
themes/              your generated themes (git-ignored: personal data)
backups/             your profile backups (git-ignored)
examples/            prototype themes and gallery
```

## Principles
- **Safe by default:** dry-run, backup first, explicit approval before publishing.
- **Original art:** themes are *inspired by*, never copies. No logos, official characters or scraped images.
- **Honest limits:** GitHub doesn't allow changing the avatar, pinned repos or contribution-graph colours
  through its API, so GitSkin generates those images and tells you where to upload them.
