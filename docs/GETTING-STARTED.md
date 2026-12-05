# Getting started with GitSkin

This guide takes you from nothing to a themed GitHub profile in about 15 minutes. You never
type a password or token into GitSkin. The GitHub CLI (`gh`) handles your login.

## 1. Install the tools (once)

| Tool | Windows | macOS |
|---|---|---|
| Python 3.10+ | https://www.python.org/downloads/ (tick **Add python.exe to PATH**) | `brew install python` |
| Git | https://git-scm.com | `xcode-select --install` |
| GitHub CLI | `winget install --id GitHub.cli` | `brew install gh` |
| Claude Code | https://claude.com/claude-code (needs Claude Pro or Max) | same |

Open a **new** terminal afterwards so the new tools are found. On macOS/Linux type `python3`
wherever this guide says `python`.

## 2. Get GitSkin

Either clone the repo and open the folder in Claude Code:

```powershell
git clone https://github.com/shivraj-bhosale/levelupgithub.git
```

or install it as a Claude Code plugin and use it from any folder:

```
/plugin marketplace add shivraj-bhosale/levelupgithub
/plugin install gitskin@gitskin
```

With the plugin, your themes, `profile.json` and backups are kept in the folder you run Claude
Code in. The examples below use `python -m gitskin` (inside the repo); the slash commands handle
the plugin case for you.

## 3. Set up (once)

The easy way: in Claude Code run `/gitskin-setup`. Claude does this whole step with you — checks
your tools, walks you through the GitHub login, creates the profile repo after asking, and fills
`profile.json`. Prefer to do it yourself? Here's what it runs:

```powershell
gh auth login
```

Choose **GitHub.com → HTTPS → Login with a web browser**. Then give GitSkin permission to set
your bio and status, and create the special profile repo GitHub shows on your profile page:

```powershell
gh auth refresh -s user
```

```powershell
gh repo create <your-username> --public --add-readme
```

Check everything:

```powershell
python -m gitskin check
```

### Your details

```powershell
python -m gitskin fetch-user
```

This reads your public GitHub data into `profile.json` (it only reads; it changes nothing).
Open `profile.json` and adjust `role`, `skills`, `about` and `learning`. It's git-ignored and
stays on your machine.

## 4. Design a theme

In Claude Code:

```
/theme a cozy pixel-art forest with fireflies
```

Claude writes `themes/<name>/theme.json`, draws the banner and builds everything. Open
`themes/<name>/readme-preview.html` to see your profile exactly as GitHub will show it.
Want changes? `/theme-tweak <name> warmer colours and less motion`.

## 5. Publish (and undo)

```
/theme-apply <name>
```

Claude shows exactly what will change and asks first. Your current README, bio and status are
backed up to `backups/`. Changed your mind?

```
/theme-revert
```

That restores the exact previous state in one new commit. For fresh stats every day, ask Claude
to publish with `--live-stats` (adds a small GitHub Action to your profile repo).

## 6. Avatar and repo images

In Claude Code: `/theme-extras <name>`, or in a terminal:

```powershell
python -m gitskin extras themes/<name>
```

Makes a themed avatar and social-preview cards for your projects in `themes/<name>/extras/`.
GitHub doesn't let apps upload these, so `extras/UPLOAD.md` lists the clicks.

## Troubleshooting

| Problem | Fix |
|---|---|
| `gh` / `python` not found | Open a new terminal after installing; on Windows re-run the installer with "Add to PATH". |
| `Scope "user" missing` | `gh auth refresh -s user` (opens your browser). |
| `profile repo not found` | `gh repo create <your-username> --public --add-readme`. |
| Few commits counted | GitHub counts commits on a repo's **default branch** only; private work only if "Include private contributions" is on in your profile settings. |
| Images don't show on GitHub | Run `python -m gitskin validate-svg themes/<name>/assets` and fix what it reports. |
| No PNGs from `extras` | Install Edge, Chrome or Chromium, or open `extras/index.html` and click **Download PNG**. |
