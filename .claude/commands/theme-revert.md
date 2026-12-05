---
description: Undo the last published GitSkin theme from its backup (dry run first, then only with approval)
argument-hint: "[optional backup folder, e.g. backups/20261203-101500-anime-power-up]"
---

> **Running GitSkin.** If the current folder contains `gitskin/` (you're inside the GitSkin repo),
> run the commands below exactly as written. Otherwise GitSkin is installed as a Claude Code
> plugin: replace `python -m gitskin` with `python "${CLAUDE_PLUGIN_ROOT}/gitskin.py"` (same
> arguments), and read `CLAUDE.md`, `schema/`, `examples/` and `gitskin/` from that plugin folder.
> If `${CLAUDE_PLUGIN_ROOT}` wasn't replaced by a real path, find `gitskin.py` under
> `~/.claude/plugins`. Your `themes/`, `profile.json` and `backups/` always stay in the current folder.

Restore the user's GitHub profile from a GitSkin backup. Follow `CLAUDE.md` — nothing changes on
GitHub without the user's explicit "yes" in this conversation.

## Step 1 — Dry run (changes nothing)
```
python -m gitskin revert $ARGUMENTS
```
(With an argument, run `python -m gitskin revert --backup $ARGUMENTS`.) It shows which files are
restored or removed and the bio/status that comes back. If it stops because the user edited
things after applying, explain the list and ask whether to overwrite with `--force` (their edits
stay in the repo's history).

## Step 2 — Ask
Summarise the restore in plain words and ask: "Restore your profile to how it was?" **Wait** for
a clear yes.

## Step 3 — Restore (only after a clear yes)
```
python -m gitskin revert --yes
```
(add `--backup <folder>` / `--force` if used above). Report whether the repo now matches the
backup exactly, and that the theme files in `themes/` are untouched so they can apply it again later.
