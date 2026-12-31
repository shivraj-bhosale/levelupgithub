"""Fill profile.json with your real data from GitHub (via the `gh` CLI).

    python -m gitskin fetch-user              (writes profile.json)
    python -m gitskin fetch-user --dry-run    (shows the result, writes nothing)

READ-ONLY on GitHub: one GraphQL query about the logged-in user. Nothing is changed.

Merge rules, so your own edits survive a re-fetch:
- always refreshed from GitHub: login, stats, projects (without the <login>/<login> profile repo)
- kept per project: a description already in profile.json (delete it there to take GitHub's again)
- kept if you already set them: name, role, learning, about, skills, links (missing links are added)
"""

import datetime as dt
import json
import shutil
import subprocess
from collections import Counter
from pathlib import Path
from typing import Callable

from . import HOME, ROOT
from .lib.schema import validate

QUERY = """
query {
  viewer {
    login name bio websiteUrl twitterUsername location
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      contributionCalendar { weeks { contributionDays { date contributionCount } } }
    }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC,
                 orderBy: {field: STARGAZERS, direction: DESC}) {
      nodes { name description url stargazerCount pushedAt primaryLanguage { name } }
    }
  }
}
"""

# Same fields for any user by login (used by the live-stats GitHub Action, where the token
# belongs to the Action, not to you — so only PUBLIC contributions are counted there).
USER_QUERY = QUERY.replace("query {", "query($login: String!) {", 1).replace("viewer {", "user(login: $login) {", 1)

GhRunner = Callable[[list[str]], dict]


class FetchError(Exception):
    """Something the user needs to fix (gh missing, not logged in, …)."""


def run_gh(args: list[str]) -> dict:
    """Call `gh` with an argument list (no shell) and parse its JSON output."""
    exe = shutil.which("gh")
    if not exe:
        raise FetchError("GitHub CLI (gh) not found. Install it: winget install --id GitHub.cli  (then open a NEW terminal)")
    r = subprocess.run([exe, *args], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
    if r.returncode != 0:
        msg = (r.stderr or r.stdout).strip()
        if "auth" in msg.lower() or "login" in msg.lower():
            raise FetchError(f"gh is not logged in. Run: gh auth login\n  ({msg})")
        raise FetchError(f"gh failed: {msg}")
    return json.loads(r.stdout)


def current_streak(days: list[dict], today: dt.date) -> int:
    """Consecutive days with contributions ending today (or yesterday, if today has none yet)."""
    counts = {d["date"]: d["contributionCount"] for d in days}
    day = today if counts.get(today.isoformat(), 0) > 0 else today - dt.timedelta(days=1)
    streak = 0
    while counts.get(day.isoformat(), 0) > 0:
        streak += 1
        day -= dt.timedelta(days=1)
    return streak


def from_github(viewer: dict, today: dt.date) -> dict:
    """Turn the GraphQL `viewer` object into profile fields."""
    cc = viewer["contributionsCollection"]
    days = [d for w in cc["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    # most stars first; ties (e.g. all 0 stars) broken by most recently pushed
    repos = sorted(viewer["repositories"]["nodes"], key=lambda r: (r["stargazerCount"], r.get("pushedAt") or ""), reverse=True)
    langs = Counter(r["primaryLanguage"]["name"] for r in repos if r.get("primaryLanguage"))

    links = {"github": f"https://github.com/{viewer['login']}"}
    site = (viewer.get("websiteUrl") or "").strip()
    if site:
        links["website"] = site if site.startswith("https://") else "https://" + site.removeprefix("http://")
    if viewer.get("twitterUsername"):
        links["x"] = f"https://x.com/{viewer['twitterUsername']}"

    projects = []
    # the <login>/<login> repo only holds the profile README, so it is not a project
    featured = [r for r in repos if r["name"].lower() != viewer["login"].lower()]
    for r in featured[:6]:
        p = {"name": r["name"], "url": r["url"], "stars": r["stargazerCount"]}
        if r.get("description"):
            p["description"] = r["description"][:300]
        if r.get("primaryLanguage"):
            p["language"] = r["primaryLanguage"]["name"]
        projects.append(p)

    bio = (viewer.get("bio") or "").strip()
    return {
        "login": viewer["login"],
        "name": (viewer.get("name") or viewer["login"])[:40],
        "role": (bio.splitlines()[0][:60] if len(bio) >= 2 else "Developer"),
        "location": (viewer.get("location") or "")[:60],
        "skills": [name[:24] for name, _ in langs.most_common(7)] or ["Git"],
        "links": links,
        "stats": {
            "commits": cc["totalCommitContributions"],
            "pullRequests": cc["totalPullRequestContributions"],
            "stars": sum(r["stargazerCount"] for r in repos),
            "streakDays": current_streak(days, today),
        },
        "projects": projects,
    }


def merge(existing: dict, fetched: dict) -> dict:
    """Combine an existing profile with fresh GitHub data (see module docstring)."""
    out = dict(existing)
    for key in ("login", "stats", "projects"):
        out[key] = fetched[key]
    own = {p["url"]: p["description"] for p in existing.get("projects", []) if p.get("description")}
    out["projects"] = [{**p, "description": own[p["url"]]} if p["url"] in own else p for p in fetched["projects"]]
    for key in ("name", "role", "skills", "location"):
        if not out.get(key) and fetched.get(key):
            out[key] = fetched[key]
    out["links"] = {**fetched["links"], **existing.get("links", {})}
    out.setdefault("$schema", "./schema/profile.schema.json")
    if not out.get("location"):
        out.pop("location", None)
    return out


def fetch(profile_path: Path, gh: GhRunner = run_gh, today: dt.date | None = None) -> tuple[dict, list[str]]:
    """Return (merged profile, notes). Raises FetchError."""
    data = gh(["api", "graphql", "-f", f"query={QUERY}"])
    if data.get("errors"):
        raise FetchError("GitHub returned errors: " + "; ".join(e.get("message", "?") for e in data["errors"]))
    fetched = from_github(data["data"]["viewer"], today or dt.date.today())

    notes = []
    existing = {}
    if profile_path.exists():
        existing = json.loads(profile_path.read_text(encoding="utf-8-sig"))
        notes.append(f"kept your own name/role/skills/about/links from {profile_path.name}; refreshed stats and projects")
    profile = merge(existing, fetched)
    if not existing.get("role"):
        notes.append(f'role set to "{profile["role"]}" from your GitHub bio — edit profile.json to change it')
    if not existing.get("skills"):
        notes.append("skills guessed from your repos' languages — add frameworks/tools in profile.json")

    schema = json.loads((ROOT / "schema" / "profile.schema.json").read_text(encoding="utf-8-sig"))
    errors = validate(schema, profile)
    if errors:
        raise FetchError("the merged profile is invalid:\n  " + "\n  ".join(errors))
    return profile, notes


def fetch_public(login: str, gh: GhRunner = run_gh, today: dt.date | None = None) -> dict:
    """Profile fields (name, login, stats, projects…) for any user, from public data."""
    data = gh(["api", "graphql", "-f", f"query={USER_QUERY}", "-F", f"login={login}"])
    if data.get("errors") or not (data.get("data") or {}).get("user"):
        raise FetchError("GitHub returned errors: " + "; ".join(e.get("message", "?") for e in data.get("errors", [])))
    return from_github(data["data"]["user"], today or dt.date.today())


def main(out: str | None = None, dry_run: bool = False) -> int:
    path = Path(out) if out else HOME / "profile.json"
    try:
        profile, notes = fetch(path)
    except FetchError as e:
        print(f"✖ {e}")
        return 1
    s = profile["stats"]
    print(f"✔ @{profile['login']} — {profile['name']}, {profile['role']}")
    print(f"    commits (12 months): {s['commits']:,}   PRs: {s['pullRequests']:,}   stars: {s['stars']:,}   streak: {s['streakDays']} days")
    print(f"    skills: {', '.join(profile['skills'])}")
    print(f"    projects: {', '.join(p['name'] for p in profile.get('projects', [])) or '(none public)'}")
    for n in notes:
        print(f"    note: {n}")
    if dry_run:
        print("\n(dry run — nothing written)\n" + json.dumps(profile, indent=2, ensure_ascii=False))
        return 0
    path.write_text(json.dumps(profile, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(f"\nWrote {path} (git-ignored — stays on your machine)")
    return 0
