---
description: One-time GitSkin setup — check tools and GitHub login, then fill profile.json with your details
---

> **Running GitSkin.** If the current folder contains `gitskin/` (you're inside the GitSkin repo),
> run the commands below exactly as written. Otherwise GitSkin is installed as a Claude Code
> plugin: replace `python -m gitskin` with `python "${CLAUDE_PLUGIN_ROOT}/gitskin.py"` (same
> arguments), and read `CLAUDE.md`, `schema/`, `examples/` and `gitskin/` from that plugin folder.
> If `${CLAUDE_PLUGIN_ROOT}` wasn't replaced by a real path, find `gitskin.py` under
> `~/.claude/plugins`. Your `themes/`, `profile.json` and `backups/` always stay in the current folder.

Get the user ready to decorate their GitHub profile. Explain each step in plain words — the user
may be new to the terminal. Never ask for or handle a password or token: `gh` does the login.

## Step 1 — Check the tools
```
python -m gitskin check
```
(If `python` isn't found, try `python3`. If neither works, tell the user to install Python 3.10+
from https://www.python.org/downloads/ — ticking "Add python.exe to PATH" on Windows — open a new
terminal, and run `/gitskin-setup` again. Stop there.)

For every ✖ or ! line, explain the "how to fix" in one sentence. Some fixes the user must do
themselves because they open a browser login; give them the exact command to run in their own
terminal and wait for "done":
- not logged in → `gh auth login` (GitHub.com → HTTPS → Login with a web browser)
- `Scope "user"` missing → `gh auth refresh -s user`
- GitHub CLI missing → `winget install --id GitHub.cli` (Windows) / `brew install gh` (macOS)

Missing profile repo: explain it's the special public repo `<username>/<username>` whose README
GitHub shows on the profile page, and ask whether you should create it with
`gh repo create <username> --public --add-readme`. Create it only after a clear yes.

Run the check again until there are no ✖ lines (the optional Claude Code CLI warning is fine).

## Step 2 — Their details
```
python -m gitskin fetch-user
```
This only reads their public GitHub data into `profile.json` (git-ignored, stays on their machine).
Show what it found (name, role, skills, projects), then ask about the parts GitHub can't know:
their role/title, what they're learning now, 2–3 short "about me" lines, and skills or tools to
add. Write the answers into `profile.json` (it must stay valid against
`schema/profile.schema.json`), then confirm with `python -m gitskin fetch-user --dry-run`.

## Step 3 — Next
Tell them they're ready: `/theme <any idea, e.g. "cozy pixel-art forest">` designs their profile,
and nothing is published until they approve it with `/theme-apply`.
