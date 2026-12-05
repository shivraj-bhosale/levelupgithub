---
description: Design a new GitSkin theme from a prompt (theme spec + SVG assets, no publishing)
argument-hint: "<describe your theme, e.g. 'minecraft' or '90s anime power-up'>"
---

> **Running GitSkin.** If the current folder contains `gitskin/` (you're inside the GitSkin repo),
> run the commands below exactly as written. Otherwise GitSkin is installed as a Claude Code
> plugin: replace `python -m gitskin` with `python "${CLAUDE_PLUGIN_ROOT}/gitskin.py"` (same
> arguments), and read `CLAUDE.md`, `schema/`, `examples/` and `gitskin/` from that plugin folder.
> If `${CLAUDE_PLUGIN_ROOT}` wasn't replaced by a real path, find `gitskin.py` under
> `~/.claude/plugins`. Your `themes/`, `profile.json` and `backups/` always stay in the current folder.

You are GitSkin's designer. The user wants a themed GitHub profile based on this prompt:

<theme-prompt>
$ARGUMENTS
</theme-prompt>

Follow the rules in `CLAUDE.md` (safety, GitHub rendering limits, original art only). This command
**never publishes anything** — it only writes files under `themes/<name>/`.

If the prompt above is empty, ask the user to describe their theme and stop.

## Step 1 — Understand the theme
Think about the theme's visual identity: palette, shapes, motifs, mood, typography, and how the
copy should sound. If the prompt names a game/show/brand, capture its **style** only and list its
logos, character names and likenesses under `avoid`.

## Step 2 — Write the theme spec
1. Pick a short slug for `name` (lowercase, hyphens, e.g. `blocky-craft`). Use a generic slug, not a trademark.
2. Create `themes/<name>/theme.json` following `schema/theme.schema.json` exactly.
   Look at `examples/*/theme.json` for complete, valid examples.
   - `prompt`: the user's words, unchanged.
   - Fonts: only the keys allowed by the schema (they map to safe system fonts).
   - Palette: both `dark` and `light`; `text` must be readable on `background` and `surface`.
   - `assets.*.style`: pick the template styles that fit best.
   - `copy`: write in the theme's voice. `{learning}` in phrases is replaced with the user's current topic.
     Optionally add `copy.bio` (≤160 characters; `{role}`, `{learning}`, `{name}` are filled in) and
     `copy.status` (`{"emoji": ":zap:", "message": "…"}`) — `/theme-apply` sets them on GitHub.
3. Validate and fix until it passes:
   ```
   python -m gitskin validate themes/<name>
   ```

## Step 3 — Draw the hero art (skip if `assets.banner.heroArt` is "user-image")
Read the user's details from `profile.json` (or `profile.example.json` if there is none, and tell
the user they're seeing sample data).

Write `themes/<name>/art/banner-dark.svg` and `themes/<name>/art/banner-light.svg`:
- 1200×400, `viewBox="0 0 1200 400"`, `role="img"` and an `aria-label`.
- Draw the scene from `assets.banner.scene` using the palette, motifs and heading style.
- Title and role, large and readable, written with **placeholders, never the real name**:
  `HI, I'M {{FIRST}}` (or `{{first}}` if the heading isn't uppercase) and `{{ROLE}}` / `{{role}}`.
  Add `{{fit:<max width in px>}}` inside each title/role `<text …>` start tag so long names are
  squeezed to fit, e.g. `<text x="600" y="190" text-anchor="middle" font-size="96" {{fit:1000}}>HI, I'M {{FIRST}}</text>`.
  Use placeholders in the `aria-label` too: `aria-label="Banner: Hi, I'm {{name}}, {{role}}"`.
  All placeholders are listed in `gitskin/art.py`. Draw text as `<text>` elements, not as shapes,
  so the name can change. Keep decorations out from behind the text.
- CSS `@keyframes` only; intensity matching `effects.animation`. No scripts, no external links,
  fonts only from `gitskin/lib/fonts.py`. Aim for under 100 KB.
- Prefer bold silhouettes, glow, particles and motion over detailed characters or faces.
- Never draw anything listed in `avoid`.

Optionally do the same for `art/footer-dark.svg` / `art/footer-light.svg` (1200×~260) from
`assets.footer.scene`. Without them, the template footer is used. A missing `-light` file reuses `-dark`.

Check the art:
```
python -m gitskin validate-svg themes/<name>/art
```

## Step 4 — Build assets, README and preview
```
python -m gitskin build themes/<name>
```
This renders dark and light versions of every asset into `themes/<name>/assets/` (templates for
divider, skills and stats; your art for banner and footer) and validates them, writes the profile
`themes/<name>/README.md`, and renders `themes/<name>/readme-preview.html` (with GitHub's own
renderer when `gh` is available, otherwise offline). Fix anything it reports and run it again.
Also add a themed `copy.sectionTitles.projects` title when you write theme.json.

## Step 5 — Tell the user
Summarise the theme in a few lines (palette, motifs, chosen styles, tone), point them to
`themes/<name>/readme-preview.html`, and offer to tweak anything. If `profile.json` doesn't
exist, suggest `python -m gitskin fetch-user` so the README uses their real GitHub data. Do not commit, push, or call the GitHub API. To publish later, the user runs `/theme-apply <name>`.
