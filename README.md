# GitSkin

> Describe any theme. Get a GitHub profile that looks like it.

Type an idea like *"Minecraft-style blocks"*, *"candy land"* or *"90s anime power-up"*. GitSkin uses
**Claude Code** (with your own Claude subscription) to design your whole GitHub profile page:
animated banner, skill badges, stats card, footer, bio, status, plus a matching avatar. You see a
preview first, nothing is published until you say yes, and one command undoes it.

<p align="center"><img src="docs/images/profile-example.png" width="720"
  alt="Example: a GitHub profile in the '90s anime power-up' theme, with an animated banner, skill orbs, a scouter-style stats card and a dragon footer"></p>
<p align="center"><sub>Made from the prompt <i>"90s anime power-up"</i> (sample data). More in the <a href="examples/README.md">example gallery</a>.</sub></p>

**Who it's for:** anyone with a GitHub account and a Claude Pro or Max plan. You don't need to
code — Claude runs the commands and explains each step. Setup takes about 15 minutes, once.

---

## Decorate your profile in 5 steps

### 1. Install the tools (once)

| Tool | Windows | macOS |
|---|---|---|
| **Python 3.10+** | [python.org/downloads](https://www.python.org/downloads/) — tick **"Add python.exe to PATH"** | `brew install python` |
| **Git** | [git-scm.com](https://git-scm.com) | `xcode-select --install` |
| **GitHub CLI** (`gh`) | `winget install --id GitHub.cli` | `brew install gh` |
| **Claude Code** | [claude.com/claude-code](https://claude.com/claude-code) (desktop app or CLI) | same |

Close and reopen your terminal afterwards so the new tools are found.

### 2. Get GitSkin

Pick one:

- **Plugin** (works from any folder — your files stay in that folder). In Claude Code:
  ```
  /plugin marketplace add shivraj-bhosale/levelupgithub
  /plugin install gitskin@gitskin
  ```
- **Clone** the repo and open the `levelupgithub` folder in Claude Code:
  ```powershell
  git clone https://github.com/shivraj-bhosale/levelupgithub.git
  ```

### 3. Set up (once)

In Claude Code:

```
/gitskin-setup
```

Claude checks your tools, helps you log in to GitHub, creates your profile repo (after asking),
and fills `profile.json` with your name, skills and projects, then asks you for what GitHub
can't know (your role, what you're learning, a few "about me" lines). `profile.json` stays on
your computer.

<details><summary>Doing it by hand instead</summary>

```powershell
gh auth login
```
```powershell
gh auth refresh -s user
```
```powershell
gh repo create <your-username> --public --add-readme
```
```powershell
python -m gitskin check
```
```powershell
python -m gitskin fetch-user
```

- `gh auth login`: log in (GitHub.com → HTTPS → Login with a web browser).
- `-s user`: lets GitSkin set your bio and status.
- `gh repo create`: the special repo `<username>/<username>`, whose README GitHub shows on your profile.
- `check`: every line should be ✔ (or a "how to fix" hint).
- `fetch-user`: fills `profile.json`; then edit it to adjust your role, skills and "about" lines.

On macOS/Linux type `python3` instead of `python`.
</details>

### 4. Design your theme

```
/theme a cozy pixel-art forest with fireflies
```

Claude designs the palette, fonts and copy, draws the banner and builds everything into
`themes/<name>/`. Open **`themes/<name>/readme-preview.html`** in your browser: that's your profile
exactly as GitHub will show it, with a Dark/Light switch.

Not quite right? `/theme-tweak <name> warmer colours and less motion`.

### 5. Publish it

```
/theme-apply <name>
```

Claude first shows exactly what will change (files, bio, status) and asks you. After your
"yes" it saves a backup of your current profile, then publishes. Visit
`https://github.com/<your-username>` to see it.

Changed your mind? `/theme-revert` puts everything back exactly as it was.

### Optional extras

- **Matching avatar and repo images:** `/theme-extras <name>` makes a themed profile picture and
  preview cards for your repos, with step-by-step upload instructions (GitHub doesn't let apps
  upload these, so that part is a few clicks for you).
- **Stats that update themselves:** ask Claude to publish with `--live-stats`. A small GitHub
  Action in your profile repo refreshes the stats card every night.

---

## Safe by design

- **Preview first, publish only on your "yes".** Every publish and undo starts as a dry run.
- **Backups.** Your old README, bio and status are saved in `backups/` before anything changes.
- **Exact undo.** `/theme-revert` restores the previous state in one new commit; if you edited
  things since, it stops and asks instead of overwriting.
- **Touches only your profile.** Just `README.md` and `assets/*.svg` in `<username>/<username>`,
  plus bio and status. Never a force-push, never other repos.
- **No passwords or tokens.** The GitHub CLI handles your login; GitSkin never sees a token.
- **Original art.** Themes are *inspired by* a style — no logos, official characters or images copied from the web.

## What GitHub doesn't allow

Apps can't change your avatar, pinned repos, repo preview images or the contribution-graph
colours. GitSkin makes the images and tells you where to click. Commit counts are GitHub's own:
only commits on a repo's default branch count, and private work only if "Include private
contributions" is on in your profile settings.

## Help

- Longer step-by-step guide with a troubleshooting table: [docs/GETTING-STARTED.md](docs/GETTING-STARTED.md)
- Something failing? Run `python -m gitskin check` (or `/gitskin-setup`) — every problem comes with a "how to fix" line.

---

## For developers

<details><summary>Commands, how it works, project structure</summary>

Everything runs through one entry point: `python -m gitskin <command>` (inside the repo) or
`python path/to/gitskin.py <command>` (from any folder; used by the plugin). Python standard
library only — nothing to `pip install`.

| Command | What it does |
|---|---|
| `check` | Checks your tools and GitHub login (read-only) |
| `fetch-user` | Fills `profile.json` from your GitHub account (read-only) |
| `validate themes/<name>` | Checks a `theme.json` (schema and readable colours); also takes a folder of themes |
| `validate-svg <folder or files>` | Checks SVGs will render on GitHub (fills art placeholders first) |
| `render themes/<name>` | Builds all assets (dark and light) plus `assets/preview.html` |
| `compose themes/<name>` | Writes the profile `README.md` |
| `preview themes/<name>` | Renders `readme-preview.html` (`--offline`, `--open`; add `#dark`/`#light` to the URL) |
| `build themes/<name>` | render + compose + preview |
| `extras themes/<name>` | Avatar + repo social-preview images (SVG/PNG) and `UPLOAD.md` |
| `apply themes/<name>` | Dry run of publishing; `--yes` backs up and publishes; `--live-stats` adds the daily Action |
| `revert` | Dry run of undo; `--yes` restores the latest backup (`--backup`, `--force`) |
| `live-stats <theme.json> --login <you>` | Re-renders only the stats card (what the Action runs) |

Slash commands: `/gitskin-setup`, `/theme`, `/theme-tweak`, `/theme-extras`, `/theme-apply`, `/theme-revert`.

**How a theme is built**

```
/theme "your idea"
   └─► themes/<name>/theme.json      look & voice: palette, fonts, motifs, styles, copy
   └─► themes/<name>/art/*.svg       Claude-drawn banner (and optional footer/avatar), with {{placeholders}}
   └─► python -m gitskin build
         ├─► themes/<name>/assets/   banner, divider, skills, stats, footer × dark/light (validated)
         ├─► themes/<name>/README.md the profile README (light/dark images via <picture>)
         └─► themes/<name>/readme-preview.html
/theme-apply <name>   → backups/<time>-<name>/  then one commit to <you>/<you> + bio + status
/theme-revert         → restores the backup exactly
```

The divider, skills and stats card come from code templates, so they always render correctly.
The banner is drawn by Claude, which gives each theme its personality; a template banner is the
fallback. `heroArt: "user-image"` uses your own picture instead.

**Project structure**

```
CLAUDE.md              rules for the AI (safety, GitHub limits, original art only)
AGENTS.md              same rules for other agents (e.g. Codex CLI)
.claude/commands/      the slash commands
.claude-plugin/        Claude Code plugin + marketplace manifests
gitskin.py             launcher: run GitSkin from any folder (GITSKIN_HOME = your folder)
gitskin/               the Python package (one module per command, lib/, templates/)
schema/                theme.json and profile.json schemas
examples/              five complete example themes (sample data only)
docs/                  getting-started guide, PRD, roadmap, images
tests/                 python -m unittest (CI: Windows, macOS, Linux × Python 3.10, 3.12)
profile.example.json   sample personal details
themes/, backups/, profile.json   your files (git-ignored)
```

Built in phases 0–6 — see the [roadmap](docs/ROADMAP.md) and [changelog](CHANGELOG.md).
</details>

## Licence

MIT — see [LICENSE](LICENSE).
