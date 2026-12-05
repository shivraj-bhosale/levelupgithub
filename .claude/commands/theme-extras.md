---
description: Make a themed avatar and repo preview images for a GitSkin theme, with upload steps
argument-hint: "<theme folder name, e.g. anime-power-up>"
---

> **Running GitSkin.** If the current folder contains `gitskin/` (you're inside the GitSkin repo),
> run the commands below exactly as written. Otherwise GitSkin is installed as a Claude Code
> plugin: replace `python -m gitskin` with `python "${CLAUDE_PLUGIN_ROOT}/gitskin.py"` (same
> arguments), and read `CLAUDE.md`, `schema/`, `examples/` and `gitskin/` from that plugin folder.
> If `${CLAUDE_PLUGIN_ROOT}` wasn't replaced by a real path, find `gitskin.py` under
> `~/.claude/plugins`. Your `themes/`, `profile.json` and `backups/` always stay in the current folder.

Make the extras for `themes/$ARGUMENTS/`. If no theme name was given, list the folders in
`themes/` and ask which one, then stop.

## Step 1 — Build them
```
python -m gitskin extras themes/$ARGUMENTS
```
This writes `themes/$ARGUMENTS/extras/`: `avatar.png` (500×500, GitHub crops it to a circle),
`social/<repo>.png` (1280×640) for each project in `profile.json`, `UPLOAD.md` and `index.html`.
If it says no browser was found for PNGs, tell the user to open `extras/index.html` and click
"Download PNG" under each image.

Want a hand-drawn avatar instead of the template? Write `themes/$ARGUMENTS/art/avatar.svg`
(500×500, the theme's palette, placeholders like `{{FIRST}}` — never the real name, no logos or
character likenesses), check it with `python -m gitskin validate-svg themes/$ARGUMENTS/art`, and run
the command again.

## Step 2 — Tell the user
Show them the avatar (read `extras/avatar.png`) and list the repo images. Then walk them through
`extras/UPLOAD.md`: GitHub doesn't let apps change an avatar or a repo's social preview, so they
upload these themselves on github.com — never try to do it for them.
