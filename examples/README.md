# Example themes

Five complete themes, each made of a `theme.json` (look and voice) plus generated `assets/`
(dark and light versions of every asset). All art is original. Every SVG passes
`python -m gitskin validate-svg`: CSS animations only, no scripts, no external fonts or links.

Rendered with the sample details in [`profile.example.json`](../profile.example.json).
Each folder also has the full profile `README.md` that GitSkin composed for it, e.g.
[anime-power-up/README.md](anime-power-up/README.md).

| Theme | Prompt | Banner | Divider · Skills · Stats |
|---|---|---|---|
| [anime-power-up](anime-power-up/theme.json) | *90s action anime, hero powering up* | Claude-drawn art | beam · orbs · hud |
| [synthwave-neon](synthwave-neon/theme.json) | *80s synthwave, neon grid, retro sun* | Claude-drawn art | line · badges · terminal |
| [pixel-night-city](pixel-night-city/theme.json) | *cozy pixel-art city at night* | Claude-drawn art | pixel · blocks · card |
| [blocky-craft](blocky-craft/theme.json) | *Minecraft* | template fallback | pixel · blocks · card |
| [candy-land](candy-land/theme.json) | *candy crush* | template fallback | dots · orbs · card |

## Anime power-up
<img src="anime-power-up/assets/banner-dark.svg" width="100%" alt="Anime power-up banner">
<img src="anime-power-up/assets/divider-dark.svg" width="100%" alt="">
<img src="anime-power-up/assets/skills-dark.svg" width="100%" alt="Skills">
<p align="center"><img src="anime-power-up/assets/stats-dark.svg" width="70%" alt="Stats"></p>
<img src="anime-power-up/assets/footer-dark.svg" width="100%" alt="Footer">

## Synthwave neon
<img src="synthwave-neon/assets/banner-dark.svg" width="100%" alt="Synthwave banner">
<img src="synthwave-neon/assets/divider-dark.svg" width="100%" alt="">
<img src="synthwave-neon/assets/skills-dark.svg" width="100%" alt="Skills">
<p align="center"><img src="synthwave-neon/assets/stats-dark.svg" width="70%" alt="Stats"></p>

## Pixel night city
<img src="pixel-night-city/assets/banner-dark.svg" width="100%" alt="Pixel-art night city banner">
<img src="pixel-night-city/assets/divider-dark.svg" width="100%" alt="">
<img src="pixel-night-city/assets/skills-dark.svg" width="100%" alt="Skills">
<p align="center"><img src="pixel-night-city/assets/stats-dark.svg" width="70%" alt="Stats"></p>

## Blocky craft
<img src="blocky-craft/assets/banner-dark.svg" width="100%" alt="Blocky craft banner">
<img src="blocky-craft/assets/divider-dark.svg" width="100%" alt="">
<img src="blocky-craft/assets/skills-dark.svg" width="100%" alt="Skills">
<p align="center"><img src="blocky-craft/assets/stats-dark.svg" width="70%" alt="Stats"></p>

## Candy land (light mode)
<img src="candy-land/assets/banner-light.svg" width="100%" alt="Candy land banner">
<img src="candy-land/assets/divider-light.svg" width="100%" alt="">
<img src="candy-land/assets/skills-light.svg" width="100%" alt="Skills">
<p align="center"><img src="candy-land/assets/stats-light.svg" width="70%" alt="Stats"></p>

Every theme also makes a matching avatar and repo social-preview cards:
`python -m gitskin extras examples/<name>` (written to `extras/`, git-ignored).

## What the examples taught us
- Geometric, neon, pixel-art and UI-style art come out very well as code.
- Detailed human characters are weak. That's why themes can use a **user-image** hero instead.
- The template banner (blocky-craft, candy-land) is a safe fallback. Claude-drawn art is what makes a theme special.
- Names in art are placeholders (`{{FIRST}}`, `{{fit:N}}`), so the same art works for anyone. Even the
  pixel-city sign is real text now, in a mono font with a pixel glow.

## Regenerating
```powershell
python -m gitskin build examples/candy-land
```
This re-renders the assets, rewrites the README and creates `readme-preview.html` (git-ignored).

The throwaway Node.js prototype generators that first produced the anime, synthwave and pixel-city
art were removed when the project moved to Python; they are in the git history (commit `e9dc1ac`).
