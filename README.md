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

## Decorate your profile in 6 steps

**You'll type in two places.** Each step below says which one:

| Place | What it is | How to open it |
|---|---|---|
| 🖥️ **Terminal** | A window where you paste commands. Used only in steps 1, 2 and 4. | **Windows:** Start menu → type `PowerShell` → Enter. **Mac:** Cmd + Space → type `Terminal` → Enter. |
| 💬 **Claude** | The message box in the Claude desktop app, where you chat. | Open the Claude app → click the **Code** tab. |

### 1. Install four things (once)

| Install | Windows | Mac |
|---|---|---|
| **Claude desktop app** (sign in with your Pro or Max account) | [claude.com/download](https://claude.com/download) | same |
| **Python** 3.10 or newer | [python.org/downloads](https://www.python.org/downloads/). In the installer, tick **"Add python.exe to PATH"** | same link |
| **Git** | [git-scm.com](https://git-scm.com), keep all the default options | 🖥️ Terminal: `xcode-select --install` |
| **GitHub CLI** (lets Claude reach your GitHub) | [cli.github.com](https://cli.github.com) | same link |

Then **close the Claude app and any terminal, and open them again**, so they notice the new tools.

### 2. Download GitSkin

🖥️ **In the terminal**, paste these two lines one at a time and press Enter after each. You can
open the terminal in any folder; the first line takes you to your home folder.

```
cd ~
```
```
git clone https://github.com/shivraj-bhosale/levelupgithub.git
```

You now have a folder called **`levelupgithub`** in your home folder:
`C:\Users\<your name>\levelupgithub` on Windows, `/Users/<your name>/levelupgithub` on Mac.

### 3. Open that folder in Claude

1. Open the Claude desktop app and click the **Code** tab.
2. Next to the message box, make sure **Local** is selected (it means "on this computer").
3. Click the folder button beside it, choose **Open folder…**, and pick the **`levelupgithub`** folder.

💬 The message box is where you type everything from now on. To check you're in the right
folder, type `/theme`: GitSkin's commands should appear in the list.

### 4. Set up your details (once)

💬 **In Claude**, type this and press Enter:

```
/gitskin-setup
```

Claude checks your tools, creates your profile repo (it asks first), collects your name, skills and
projects from GitHub, and asks a few questions about you. When Claude wants to run a command,
the app may ask for permission; read it and click allow.

**Claude will ask you to log in to GitHub yourself**, because only you should do that. When it does,
paste the command it gives you in the 🖥️ **terminal**, follow the browser page that opens, then
go back to Claude and type `done`.

### 5. Design your theme

💬 **In Claude**, type `/theme` followed by any idea you like:

```
/theme a cozy pixel-art forest with fireflies
```

When it's finished, Claude tells you the **theme's name** (for example `pixel-forest`) and where the
preview is. Open the `levelupgithub` folder, then `themes`, then your theme's folder, and
double-click **`readme-preview.html`**. That's how your profile will look on GitHub.

Want changes? Use your theme's name and say what to change:

```
/theme-tweak pixel-forest warmer colours and less motion
```

### 6. Publish it

💬 **In Claude**, with your theme's name:

```
/theme-apply pixel-forest
```

Claude shows exactly what will change and waits. Nothing is published until you answer **yes**.
It backs up your current profile first. Then open `https://github.com/<your-username>` to see it. 🎉

Changed your mind? Type `/theme-revert` in Claude to put everything back as it was.

### Optional extras

- **Matching avatar and repo images:** `/theme-extras pixel-forest` makes a themed profile picture and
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
- **`/theme` doesn't appear in Claude?** The wrong folder is open. Repeat step 3 and pick the
  `levelupgithub` folder itself, not the folder that contains it.
- **"python", "git" or "gh" not found?** Close and reopen the Claude app and the terminal. Still
  missing? Install that tool again (step 1).
- **Anything else?** 💬 Type `/gitskin-setup` in Claude again. It finds the problem and tells you the fix.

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

**Install as a plugin instead of cloning** (needs the Claude Code command-line tool). In a terminal:

```
claude plugin marketplace add shivraj-bhosale/levelupgithub
claude plugin install gitskin@gitskin
```

Then start a new Claude Code session in any folder. Your themes, `profile.json` and backups are kept
in that folder. Plugin commands carry the plugin's name: `/gitskin:theme`, `/gitskin:theme-apply` and so on.

**Set up by hand instead of `/gitskin-setup`**, in a terminal inside the `levelupgithub` folder
(`python3` on macOS/Linux):

```
gh auth login
gh auth refresh -s user
gh repo create <your-username> --public --add-readme
python -m gitskin check
python -m gitskin fetch-user
```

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
