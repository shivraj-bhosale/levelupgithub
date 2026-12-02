# GitSkin

> Describe any theme. Get a GitHub profile that looks like it.

Type a theme like *"Minecraft-style blocks"*, *"candy land"* or *"90s anime power-up"*, and GitSkin
uses **Claude Code** (with your own Claude subscription) to design a complete themed GitHub profile:
an animated banner, dividers, skill badges, a stats card, a footer, and a matching bio. You preview
everything first, and nothing is published until you say so.

<img src="examples/anime-power-up/assets/banner-dark.svg" width="100%" alt="Example: anime power-up theme">

More in the [example gallery](examples/README.md).

## Status

**Phases 0–2 done, now in Python:** you can design a theme and generate all its artwork locally.
Putting it on GitHub comes in Phases 3–4. See the [roadmap](docs/ROADMAP.md).

| Phase | What | Status |
|---|---|---|
| 0 | Scaffold, rules, environment check | ✅ |
| 1 | Theme spec + `/theme` command | ✅ |
| 2 | SVG assets (templates, Claude art, validator) | ✅ |
| 2.5 | Port from Node.js to Python | ✅ |
| 3 | README composer + preview | ⏳ next |
| 4 | Apply & revert | — |
| 5 | Avatar, extras, live stats | — |
| 6 | Polish & release | — |

## Prerequisites

| Tool | Why | Install (Windows) |
|---|---|---|
| Python 3.10+ | runs GitSkin (standard library only, nothing to `pip install`) | https://www.python.org/downloads/ (tick "Add python.exe to PATH") |
| Git | version control | https://git-scm.com |
| GitHub CLI `gh` | talks to GitHub safely; your login stays inside `gh`, GitSkin never sees a token. **Needed from Phase 3.** | `winget install --id GitHub.cli` |
| Claude Code | the AI designer (desktop app or CLI), needs Claude Pro/Max | https://claude.com/claude-code |

On macOS/Linux use `python3` wherever this README says `python`.

Check your setup. It prints ✔ / ! / ✖ with a "how to fix" line, and never changes anything:

```powershell
python -m gitskin check
```

## Use it now (Phases 1–2)

1. **Your details:** copy the sample profile and edit it (name, role, skills, demo stats).
   `profile.json` is git-ignored, so your details stay on your machine.
   ```powershell
   Copy-Item profile.example.json profile.json
   ```
2. **Design a theme:** open this folder in Claude Code and run:
   ```
   /theme a cozy pixel-art forest with fireflies
   ```
   Claude writes `themes/<name>/theme.json`, draws the banner in `themes/<name>/art/`,
   and renders everything.
3. **Look at it:** open `themes/<name>/assets/preview.html` in your browser and use the Dark/Light switch.

Already have a theme and only want to re-render it?

```powershell
python -m gitskin render themes/<name>
```

### Commands

Everything runs through one entry point: `python -m gitskin <command>`.

| Command | What it does |
|---|---|
| `python -m gitskin check` | Checks your tools and GitHub login |
| `python -m gitskin validate themes/<name>` | Checks a `theme.json` (schema and readable colours) |
| `python -m gitskin validate-svg <folder or files>` | Checks SVGs will render on GitHub |
| `python -m gitskin render themes/<name>` | Builds all assets (dark and light) plus `preview.html` |
| `python -m unittest` | Runs the test suite |

### How a theme is built

```
/theme "your idea"
   └─► themes/<name>/theme.json      look & voice: palette, fonts, motifs, styles, copy
   └─► themes/<name>/art/*.svg       Claude-drawn banner (and optional footer)
   └─► python -m gitskin render
         └─► themes/<name>/assets/   banner, divider, skills, stats, footer × dark/light
                                     (every file checked against GitHub's rules)
```

The divider, skills and stats card come from code templates, so they always render correctly.
The banner is drawn by Claude, which is what gives each theme its personality. If Claude's art is
missing, a template banner is used. You can also set `heroArt` to `"user-image"` and use your own
picture, for example one made with an image generator.

## Project structure

```
CLAUDE.md              rules for the AI (safety, GitHub limits, original art only)
AGENTS.md              same rules for other agents (e.g. Codex CLI)
.claude/commands/      /theme slash command
docs/                  PRD and roadmap
schema/                theme.json and profile.json schemas
gitskin/               the Python package
  __main__.py          command-line entry point (python -m gitskin …)
  check_env.py         environment checker
  validate_theme.py    theme.json checks
  validate_svg.py      GitHub SVG rules
  render.py            builds a theme's assets
  lib/                 fonts, colours, schema validator, SVG helpers
  templates/           divider, skills, stats, banner, footer, decorations
tests/                 python -m unittest
profile.example.json   sample personal details (copy to profile.json)
themes/                your generated themes (git-ignored)
examples/              five complete example themes
```

## Principles
- **Safe by default:** dry-run, backup first, explicit approval before publishing.
- **Original art:** themes are *inspired by*, never copies. No logos, official characters or scraped images.
- **Honest limits:** GitHub doesn't allow changing the avatar, pinned repos or contribution-graph colours
  through its API, so GitSkin generates those images and tells you where to upload them.
- **No dependencies** unless they earn their place. Everything so far is the Python standard library.
