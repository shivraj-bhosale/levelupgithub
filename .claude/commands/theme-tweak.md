---
description: Change an existing GitSkin theme in plain words ("more purple", "calmer", "bigger title") without redesigning it
argument-hint: "<theme name> <what to change>"
---

> **Running GitSkin.** If the current folder contains `gitskin/` (you're inside the GitSkin repo),
> run the commands below exactly as written. Otherwise GitSkin is installed as a Claude Code
> plugin: replace `python -m gitskin` with `python "${CLAUDE_PLUGIN_ROOT}/gitskin.py"` (same
> arguments), and read `CLAUDE.md`, `schema/`, `examples/` and `gitskin/` from that plugin folder.
> If `${CLAUDE_PLUGIN_ROOT}` wasn't replaced by a real path, find `gitskin.py` under
> `~/.claude/plugins`. Your `themes/`, `profile.json` and `backups/` always stay in the current folder.

Tweak an existing theme. The first word of the request is the theme folder name, the rest is what
to change:

<tweak-request>
$ARGUMENTS
</tweak-request>

Follow `CLAUDE.md` (GitHub rendering limits, original art only, placeholders in art). This command
**never publishes** — it only edits files under `themes/<name>/`.

If the theme name is missing or `themes/<name>/theme.json` doesn't exist, list the folders in
`themes/` and ask which one, then stop. If the request is empty, ask what to change.

## Step 1 — Decide where the change belongs
Make the **smallest** change that does what was asked, and keep everything else as it is:

| Request is about… | Edit |
|---|---|
| colours, contrast | `palette.dark` / `palette.light` (keep text readable) |
| fonts, uppercase, slant | `typography` (font keys from the schema only) |
| more/less motion, glow, texture, shape style | `effects` |
| divider / skills / stats / footer look | `assets.<asset>.style` |
| wording, section titles, tagline, bio, status | `copy` |
| the banner/footer drawing itself | `themes/<name>/art/*.svg` (keep the `{{…}}` placeholders) |
| the avatar | `themes/<name>/art/avatar.svg` (create it from the template look if missing) |

Change both dark and light versions when the request applies to both.

## Step 2 — Validate and rebuild
```
python -m gitskin validate themes/<name>
python -m gitskin validate-svg themes/<name>/art
python -m gitskin build themes/<name>
```
If the avatar or repo images matter for the change, also run `python -m gitskin extras themes/<name>`.
Fix anything reported and run again.

## Step 3 — Tell the user
List what you changed (file and setting, old → new) in a few lines, point them to
`themes/<name>/readme-preview.html`, and offer a follow-up tweak. If the theme is already
published, say that `/theme-apply <name>` will update only the files that changed.
