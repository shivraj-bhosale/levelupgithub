# Example themes

Prototypes made before Phase 1 to test what hand-written, animated SVG can do on a GitHub profile.
All art is original. Every file is CSS-animated only: no scripts, no external fonts, no links.

## Synthwave neon
Prompt idea: *"80s synthwave, neon grid, retro sun"*

<img src="synthwave-neon/banner.svg" width="100%" alt="Synthwave banner">

## Pixel-art night city
Prompt idea: *"cozy pixel-art city at night, someone walking their dog"*

<img src="pixel-night-city/banner.svg" width="100%" alt="Pixel-art night city banner">

## Anime power-up (full profile)
Prompt idea: *"90s action anime, hero powering up with a golden aura"* — a complete README with
light/dark banner, energy-beam dividers, skill orbs, "scouter" stats card and dragon footer.
See [anime-power-up/README.md](anime-power-up/README.md).

<img src="anime-power-up/assets/banner-dark.svg" width="100%" alt="Anime power-up banner">

## What these prototypes taught us
- Geometric, neon, pixel-art and UI-style art: excellent quality from code.
- Detailed human characters: weak. That's why GitSkin will have a **hero art slot** for a user-supplied image.
- The public github-readme-stats server is unreliable, so live stats will come from a GitHub Action (Phase 5).

## Regenerating
The original generator scripts are in [`_prototypes/`](_prototypes). They are throwaway code; Phase 2 replaces them
with proper templates.

```powershell
node examples/_prototypes/banners/gen.js
node examples/_prototypes/anime/gen.js
```
