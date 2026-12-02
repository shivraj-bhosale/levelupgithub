# GitSkin — Product Requirements

## 1. Idea

> Describe any theme — get your GitHub profile redesigned to match.

A user types a theme ("Minecraft-style blocks", "candy land", "cyberpunk samurai",
"90s anime power-up") and gets a complete themed profile: animated banner, dividers,
skill badges, stats cards, footer, bio and status — all matching.

**Delivery (V1):** a "kit" repo. The user clones it, opens it in Claude Code, and runs
`/theme "<prompt>"`. Their own Claude Pro/Max subscription does the AI work, so there are
no servers and no API bills. A hosted web app is a possible V2.

## 2. What GitHub lets us change

| Surface | Automatable? | How |
|---|---|---|
| Profile README (`<login>/<login>` repo) | ✅ | Markdown, HTML subset, SVG images (CSS animations work) |
| Light / dark variants | ✅ | `<picture>` + `prefers-color-scheme` |
| Bio, name, location, blog, company | ✅ | `PATCH /user` via `gh api` (needs the `user` token scope) |
| Status emoji + message | ✅ | GraphQL `changeUserStatus` |
| Repo descriptions / topics | ✅ | REST API |
| Live themed stats | ✅ | GitHub Action regenerates SVGs on a schedule |
| Avatar | ❌ no API | We generate a PNG; user uploads it |
| Pinned repos, repo social previews | ❌ no API | We generate images; user uploads them |
| Contribution graph colours, page background | ❌ impossible | — |

**Conclusion:** the README is the canvas. Animated SVG is the main design tool.

## 3. What the AI is good and bad at (validated by prototypes, see `examples/`)

| Asset kind | Quality from Claude-written SVG |
|---|---|
| Geometric / neon / synthwave scenes | Excellent, animated |
| Pixel-art cities & landscapes | Very good |
| UI-style cards (scouter, terminal, HUD) | Excellent |
| Icons/orbs/badges, dividers, lettering | Excellent |
| Creatures with simple forms (serpent dragon) | Good |
| Detailed human characters, anime likenesses, 3D avatars | Weak — use the **hero art slot** |

**Hero art slot:** by default Claude draws the banner. Optionally the user drops in their own
image (from an image generator such as ChatGPT/Gemini/Midjourney, or self-made); GitSkin
overlays themed text/effects and matches every other asset's palette to it.

## 4. Users
- Developers who want a memorable profile (students, job seekers, OSS maintainers).
- Claude Code users (Pro/Max). Codex CLI users can use the same repo via `AGENTS.md`.

## 5. User stories
1. I describe any theme in plain words and get a complete themed profile.
2. I see a preview before anything is published.
3. I can tweak it ("darker", "less busy", "add my skills: Java, Spring").
4. I can revert to my old profile with one command.
5. My real info (name, skills, projects) is kept; only look and copy tone change.

## 6. Functional requirements
| ID | Requirement |
|---|---|
| FR1 | **Theme spec** — prompt → `theme.json` (palette, typography, motifs, animation style, copy tone), validated against `schema/theme.schema.json` |
| FR2 | **Assets** — banner (light+dark), dividers, skills, stats card, footer as SVG |
| FR3 | **Composer** — README built from assets + real user data (`gh api user`, repos, languages) |
| FR4 | **Preview** — rendered with GitHub's Markdown API so it matches GitHub; opened locally |
| FR5 | **Apply** — backup, then commit to the profile repo and update bio/status |
| FR6 | **Revert** — restore from backup |
| FR7 | **Manual extras** — avatar PNG + repo preview images with upload steps |
| FR8 | **Live refresh** (later) — GitHub Action regenerates stats/scouter cards |

## 7. Non-functional requirements
- **Safety:** dry-run by default; explicit approval to publish; backup before every change.
- **SVG validity:** < 1 MB, no `<script>`, no external refs, system fonts only.
- **Original art:** inspired-by, no logos/likenesses/trademarks in art, no scraped images.
- **No ToS-grey tricks:** no fake commits, no web-UI automation.
- **Cross-platform:** Windows, macOS, Linux; no native build tools.
- **Reliability:** don't depend on rate-limited public card services in the final design
  (prototype showed the public github-readme-stats instance failing to load).

## 8. Out of scope (V1)
Web app, payments, GitHub OAuth app, anything GitHub's API doesn't allow.

## 9. Success metrics
- Prompt → applied profile in **< 5 minutes**.
- **≥ 90%** of generated SVGs render correctly on GitHub on the first try.

## 10. Architecture

```
prompt ─► /theme (Claude) ─► theme.json ─► schema check
                                  │
              ┌───────────────────┴───────────────────┐
     templates (code, reliable)            freeform SVG (Claude) / hero art slot
              └───────────────────┬───────────────────┘
                          validate_svg.py
                                  │
                 compose README + real data (gh api)
                                  │
              preview (GitHub Markdown API) ─► user approves
                                  │
            apply: backup ─► commit profile repo ─► bio/status
```

**Stack:** Python ≥ 3.10 (standard library only), GitHub CLI (`gh`), Claude Code slash commands.
One command-line entry point: `python -m gitskin <command>`.

**Why Python:** readable for contributors who are learning, a natural fit for the tools Phase 5
may need (image processing such as Pillow), and the standard library covers everything so far
(JSON, files, subprocess for `gh`, unittest). The project started in Node.js and was ported
after Phase 2, while it was still small.
