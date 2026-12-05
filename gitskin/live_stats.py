"""Refresh only the stats card with fresh numbers — run daily by a GitHub Action.

    python -m gitskin live-stats .gitskin/theme.json --login <user> --out assets

`apply --live-stats` adds the workflow (.github/workflows/gitskin-live-stats.yml) and a copy of
theme.json (.gitskin/theme.json) to your profile repo. The Action checks out this GitSkin
repository at a pinned commit, runs this command, and commits assets/stats-*.svg if they changed.
Stats there come from PUBLIC data only (the Action's token isn't yours).
"""

import json
from pathlib import Path

from . import UPSTREAM
from .fetch_user import FetchError, fetch_public, run_gh
from .templates import stats
from .validate_svg import check_svg
from .validate_theme import check_theme

WORKFLOW_PATH = ".github/workflows/gitskin-live-stats.yml"
THEME_PATH = ".gitskin/theme.json"
STATS_PATHS = ("assets/stats-dark.svg", "assets/stats-light.svg")


def workflow(upstream_ref: str, upstream: str = UPSTREAM) -> str:
    """The Action. `upstream_ref` pins the exact GitSkin commit it runs (no surprise updates)."""
    return f"""# Added by GitSkin (python -m gitskin apply --live-stats). Refreshes assets/stats-*.svg daily.
# Remove this file (or run `python -m gitskin revert`) to stop it.
name: GitSkin live stats
on:
  schedule:
    - cron: "23 4 * * *"
  workflow_dispatch:
permissions:
  contents: write
jobs:
  stats:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v5
      - uses: actions/checkout@v5
        with:
          repository: {upstream}
          ref: {upstream_ref}
          path: .gitskin/tool
      - uses: actions/setup-python@v6
        with:
          python-version: "3.12"
      - name: Render stats card
        env:
          GH_TOKEN: ${{{{ github.token }}}}
          PYTHONPATH: .gitskin/tool
        run: python -m gitskin live-stats {THEME_PATH} --login "${{{{ github.repository_owner }}}}" --out assets
      - name: Commit if changed
        run: |
          git config user.name "github-actions[bot]"
          git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
          git add assets/stats-dark.svg assets/stats-light.svg
          git diff --cached --quiet || (git commit -m "GitSkin: refresh stats" && git push)
"""


def render_cards(theme: dict, profile: dict) -> dict[str, str]:
    """{'stats-dark.svg': svg, 'stats-light.svg': svg}, validated."""
    out = {}
    for mode in ("dark", "light"):
        svg = stats.render(theme, mode, profile)
        errors, _, _ = check_svg(svg)
        if errors:
            raise ValueError(f"stats-{mode}.svg is invalid: {'; '.join(errors)}")
        out[f"stats-{mode}.svg"] = svg
    return out


def main(theme_file: str, login: str, out: str, gh=run_gh) -> int:
    errors, _, theme = check_theme(Path(theme_file))
    if errors:
        print("✖ theme is invalid:\n  " + "\n  ".join(errors))
        return 1
    try:
        profile = fetch_public(login, gh)
    except FetchError as e:
        print(f"✖ {e}")
        return 1
    folder = Path(out)
    folder.mkdir(parents=True, exist_ok=True)
    for name, svg in render_cards(theme, profile).items():
        file = folder / name
        changed = not file.exists() or file.read_text(encoding="utf-8") != svg
        file.write_text(svg, encoding="utf-8", newline="\n")
        print(f"{'✔ updated' if changed else '= same   '} {file}")
    print(json.dumps(profile["stats"]))
    return 0
