"""Publish a theme to your GitHub profile. Dry run unless you add --yes.

    python -m gitskin apply themes/my-theme          (shows exactly what would change; changes nothing)
    python -m gitskin apply themes/my-theme --yes    (backs up, then publishes)

What it touches, and nothing else:
- in the repo <login>/<login>: README.md and assets/{banner,divider,skills,stats,footer}-{dark,light}.svg
  (one normal commit — never a force-push; other files in the repo are left alone)
- your bio, only if the theme has copy.bio
- your status, only if the theme has copy.status

Before anything changes, the current versions are saved in backups/<time>-<theme>/ (git-ignored).
`python -m gitskin revert --yes` puts them back.
"""

import datetime as dt
import json
from dataclasses import dataclass, field
from pathlib import Path

from . import HOME, ROOT, UPSTREAM
from . import live_stats as live
from .compose import ASSETS, compose
from .lib import github as gh
from .lib.github import Api, GitHubError, Snapshot
from .render import RenderError, load_profile, render

BACKUPS = HOME / "backups"
MODES = ("dark", "light")


class ApplyError(Exception):
    """Something the user needs to fix before publishing."""


@dataclass
class Plan:
    theme: dict
    login: str
    snap: Snapshot
    files: dict[str, bytes]                       # only files that will really change
    unchanged: list[str] = field(default_factory=list)
    bio_before: str = ""
    bio_after: str | None = None                  # None = leave the bio alone
    status_before: dict | None = None
    status_after: dict | None = None
    change_status: bool = False
    warnings: list[str] = field(default_factory=list)
    blockers: list[str] = field(default_factory=list)   # shown in the dry run; stop --yes
    live_stats: bool = False

    @property
    def empty(self) -> bool:
        return not self.files and self.bio_after is None and not self.change_status


def managed_paths() -> list[str]:
    return ["README.md"] + [f"assets/{a}-{m}.svg" for a in ASSETS for m in MODES]


def fill_bio(template: str, profile: dict) -> str:
    bio = (template.replace("{role}", profile.get("role", ""))
           .replace("{learning}", profile.get("learning", "").strip())
           .replace("{name}", profile.get("name", "")))
    return " ".join(bio.split())


def build_plan(theme_dir: str | Path, api: Api, profile_path: str | Path | None = None,
               scopes: list[str] | None = None, live_stats: bool = False) -> Plan:
    """Rebuild the theme with your profile and compare it with GitHub. Read-only on GitHub."""
    theme_dir = Path(theme_dir)
    if (ROOT / "examples").resolve() in theme_dir.resolve().parents:
        raise ApplyError("examples/ are built from sample data and can't be published. Copy the folder to "
                         f"themes/ first, e.g.  themes/{theme_dir.name}, then run build and apply on that copy.")
    profile_file = Path(profile_path) if profile_path else HOME / "profile.json"
    if not profile_file.exists():
        raise ApplyError(f"{profile_file} not found. Run first:  python -m gitskin fetch-user")

    # rebuild so what gets published always matches the current theme + profile
    try:
        theme, _, out_dir, _ = render(theme_dir, profile_file)
        profile, _ = load_profile(profile_file)
    except RenderError as e:
        raise ApplyError(str(e)) from e
    readme = compose(theme, profile)
    (theme_dir / "README.md").write_text(readme, encoding="utf-8", newline="\n")

    try:
        login, bio = gh.get_user(api)
        if profile["login"] != login:
            raise ApplyError(f'profile login "{profile["login"]}" doesn\'t match the GitHub account gh is '
                             f'logged in as (@{login}). Run  python -m gitskin fetch-user  or log in as the right user.')
        snap = gh.snapshot(api, login, login)
        status = gh.get_status(api) if "status" in theme["copy"] else None
    except GitHubError as e:
        raise ApplyError(str(e)) from e

    wanted = {"README.md": readme.encode("utf-8")}
    for path in managed_paths()[1:]:
        wanted[path] = (out_dir / Path(path).name).read_bytes()
    if live_stats:
        try:
            ref = api("GET", f"repos/{UPSTREAM}/commits/HEAD", None)["sha"]
        except GitHubError as e:
            raise ApplyError(f"live stats need the public GitSkin repo {UPSTREAM} (set GITSKIN_UPSTREAM for a fork): {e}") from e
        wanted[live.WORKFLOW_PATH] = live.workflow(ref).encode("utf-8")
        wanted[live.THEME_PATH] = (json.dumps(theme, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    files = {p: data for p, data in wanted.items() if snap.files.get(p, (None,))[0] != gh.blob_sha(data)}
    plan = Plan(theme, login, snap, files, [p for p in wanted if p not in files], bio_before=bio)
    plan.live_stats = live_stats

    if "bio" in theme["copy"]:
        new_bio = fill_bio(theme["copy"]["bio"], profile)
        if len(new_bio) > 160:
            raise ApplyError(f"copy.bio is {len(new_bio)} characters after filling in your details (GitHub allows 160)")
        if new_bio != bio:
            plan.bio_after = new_bio
    if "status" in theme["copy"]:
        plan.status_before = status
        wanted_status = {"emoji": theme["copy"]["status"]["emoji"], "message": theme["copy"]["status"]["message"]}
        plan.change_status = wanted_status != status
        plan.status_after = wanted_status

    if snap.private:
        plan.warnings.append(f"{login}/{login} is private — GitHub only shows a profile README from a PUBLIC repo")
    if (plan.bio_after is not None or plan.change_status) and "user" not in (scopes if scopes is not None else gh.token_scopes()):
        plan.blockers.append('changing your bio/status needs the "user" permission. Run:  gh auth refresh -s user')
    return plan


def describe(plan: Plan) -> list[str]:
    """Human-readable list of every change."""
    lines = [f"Repo {plan.snap.owner}/{plan.snap.repo} (branch {plan.snap.branch}):"]
    for path in plan.files:
        verb = "update" if path in plan.snap.files else "add"
        note = "  (your current README is backed up first)" if path == "README.md" and verb == "update" else ""
        lines.append(f"  {verb:<7}{path}{note}")
    if plan.unchanged:
        lines.append(f"  same   {len(plan.unchanged)} file(s) already up to date")
    if plan.bio_after is not None:
        lines.append(f'Bio:     "{plan.bio_before}"  →  "{plan.bio_after}"')
    if plan.change_status:
        lines.append(f"Status:  {_status(plan.status_before)}  →  {_status(plan.status_after)}")
    return lines


def _status(s: dict | None) -> str:
    return f'{s["emoji"]} "{s["message"]}"' if s else "(none)"


def execute(plan: Plan, api: Api, backups: Path = BACKUPS, now: dt.datetime | None = None) -> Path:
    """Back up, then publish. Returns the backup folder (revert uses it)."""
    if plan.blockers:
        raise ApplyError("can't publish yet:\n  " + "\n  ".join(plan.blockers))
    now = now or dt.datetime.now()
    folder = backups / f"{now:%Y%m%d-%H%M%S}-{plan.theme['name']}"
    folder.mkdir(parents=True, exist_ok=False)

    # 1. backup: every file we will overwrite, plus bio and status
    files = {}
    for path in plan.files:
        before = plan.snap.files.get(path)
        if before:
            target = folder / "files" / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(gh.read_blob(api, plan.snap, before[0]))
        files[path] = {"before": before[0] if before else None, "after": gh.blob_sha(plan.files[path])}
    manifest = {
        "gitskin": 1, "theme": plan.theme["name"], "repo": f"{plan.snap.owner}/{plan.snap.repo}",
        "branch": plan.snap.branch, "created": now.isoformat(timespec="seconds"),
        "before": {"commit": plan.snap.commit, "tree": plan.snap.tree},
        "files": files,
        "live": list(live.STATS_PATHS) if plan.live_stats else [],   # the Action may change these
        "bio": {"before": plan.bio_before, "after": plan.bio_after} if plan.bio_after is not None else None,
        "status": {"before": plan.status_before, "after": plan.status_after} if plan.change_status else None,
        "done": {"files": False, "bio": False, "status": False},
        "state": "backed-up",
    }
    save = lambda: (folder / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
                                                         encoding="utf-8", newline="\n")
    save()

    # 2. publish, recording each step so revert undoes exactly what happened
    if plan.files:
        commit, tree = gh.commit_files(api, plan.snap, dict(plan.files), f"GitSkin: apply theme {plan.theme['name']}")
        manifest["after"] = {"commit": commit, "tree": tree}
        manifest["done"]["files"] = True
        manifest["state"] = "applied"
        save()
    if plan.bio_after is not None:
        gh.set_bio(api, plan.bio_after)
        manifest["done"]["bio"] = True
        manifest["state"] = "applied"
        save()
    if plan.change_status:
        gh.set_status(api, plan.status_after)
        manifest["done"]["status"] = True
        manifest["state"] = "applied"
        save()
    return folder


def main(theme_dir: str, profile: str | None = None, yes: bool = False, live_stats: bool = False) -> int:
    try:
        plan = build_plan(theme_dir, gh.gh_api, profile, live_stats=live_stats)
    except ApplyError as e:
        print(f"✖ {e}")
        return 1
    print(f'Theme "{plan.theme["title"]}" → @{plan.login}\n')
    for w in plan.warnings:
        print(f"! {w}")
    if plan.empty:
        print("✔ Your profile already matches this theme — nothing to do.")
        return 0
    print("\n".join(describe(plan)))
    if plan.blockers:
        print("\n✖ Before you can publish:\n  " + "\n  ".join(plan.blockers))
        print("\nDry run — nothing was changed on GitHub.")
        return 1
    if not yes:
        print("\nDry run — nothing was changed on GitHub.")
        print(f"To publish:  python -m gitskin apply {theme_dir} --yes")
        return 0
    try:
        folder = execute(plan, gh.gh_api)
    except (GitHubError, OSError) as e:
        print(f"\n✖ {e}\n  What already happened is recorded in backups/ — `python -m gitskin revert` can undo it.")
        return 1
    print(f"\n✔ Published. Backup: {folder}")
    print(f"  See it:   https://github.com/{plan.login}")
    print("  Undo it:  python -m gitskin revert --yes")
    return 0
