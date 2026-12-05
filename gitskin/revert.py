"""Undo the last `apply`. Dry run unless you add --yes.

    python -m gitskin revert                       (latest backup: shows what would be restored)
    python -m gitskin revert --yes                 (restores it)
    python -m gitskin revert --backup backups/<folder> --yes

Restores the exact files, bio and status saved in the backup with ONE new commit (history is
kept; nothing is force-pushed). Files the theme added are removed again.
If you edited a GitSkin file, your bio or your status after applying, revert stops and lists
them; add --force to restore the backup anyway (your edits stay in the repo's history).
"""

import datetime as dt
import json
from dataclasses import dataclass, field
from pathlib import Path

from .apply import BACKUPS
from .lib import github as gh
from .lib.github import Api, GitHubError, Snapshot


class RevertError(Exception):
    """Something the user needs to fix before reverting."""


@dataclass
class RevertPlan:
    folder: Path
    manifest: dict
    snap: Snapshot | None
    files: dict[str, bytes | None]                # path -> backed-up bytes, or None = delete
    bio: str | None = None                        # bio to restore (None = leave alone)
    status: dict | None = None
    change_status: bool = False
    conflicts: list[str] = field(default_factory=list)

    @property
    def empty(self) -> bool:
        return not self.files and self.bio is None and not self.change_status


def latest_backup(backups: Path = BACKUPS) -> Path:
    """The newest backup that was applied and not yet reverted."""
    candidates = []
    for f in backups.glob("*/manifest.json"):
        m = json.loads(f.read_text(encoding="utf-8-sig"))
        if m.get("state") == "applied":
            candidates.append((m["created"], f.parent))
    if not candidates:
        raise RevertError(f"no applied theme to undo in {backups}")
    return max(candidates)[1]


def build_plan(api: Api, folder: Path | None = None, force: bool = False, backups: Path = BACKUPS) -> RevertPlan:
    """Compare the backup with GitHub now. Read-only on GitHub."""
    folder = Path(folder) if folder else latest_backup(backups)
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8-sig"))
    if manifest.get("state") == "reverted":
        raise RevertError(f"{folder.name} was already reverted on {manifest.get('reverted')}")
    owner, repo = manifest["repo"].split("/")
    done = manifest["done"]

    try:
        login, bio_now = gh.get_user(api)
        if login != owner:
            raise RevertError(f"this backup is for @{owner}, but gh is logged in as @{login}")
        snap = gh.snapshot(api, owner, repo) if done["files"] else None
        status_now = gh.get_status(api) if done["status"] else None
    except GitHubError as e:
        raise RevertError(str(e)) from e

    plan = RevertPlan(folder, manifest, snap, {})
    if snap:
        for path, rec in manifest["files"].items():
            now_sha = snap.files.get(path, (None,))[0]
            if now_sha == rec["before"]:
                continue                                   # already as it was
            if now_sha != rec["after"] and path not in manifest.get("live", []):   # live stats change by design
                plan.conflicts.append(f"{path} was changed after GitSkin applied it")
            if rec["before"] is None:
                plan.files[path] = None
            else:
                backup_file = folder / "files" / path
                data = backup_file.read_bytes()
                if gh.blob_sha(data) != rec["before"]:
                    raise RevertError(f"{backup_file} doesn't match the backup record — it was edited; restore it first")
                plan.files[path] = data
    if done["bio"]:
        rec = manifest["bio"]
        if bio_now != rec["before"]:
            if bio_now != rec["after"]:
                plan.conflicts.append(f'your bio was changed after applying (now "{bio_now}")')
            plan.bio = rec["before"]
    if done["status"]:
        rec = manifest["status"]
        if status_now != rec["before"]:
            if status_now != rec["after"]:
                plan.conflicts.append("your status was changed after applying")
            plan.status, plan.change_status = rec["before"], True

    if plan.conflicts and not force:
        raise RevertError("stopped so your later edits aren't overwritten:\n  - " + "\n  - ".join(plan.conflicts)
                          + "\n  Add --force to restore the backup anyway (edits stay in the repo history).")
    return plan


def describe(plan: RevertPlan) -> list[str]:
    m = plan.manifest
    lines = [f'Backup {plan.folder.name} — theme "{m["theme"]}", applied {m["created"]}']
    if plan.files:
        lines.append(f"Repo {m['repo']}:")
        for path, data in plan.files.items():
            lines.append(f"  {'remove' if data is None else 'restore':<8}{path}")
    if plan.bio is not None:
        lines.append(f'Bio:     restore "{plan.bio}"')
    if plan.change_status:
        s = plan.status
        lines.append(f"Status:  restore {s['emoji'] + ' ' + repr(s['message']) if s else '(none)'}")
    return lines


def execute(plan: RevertPlan, api: Api, now: dt.datetime | None = None) -> bool:
    """Restore everything. Returns True when the repo now matches the backup exactly."""
    m = plan.manifest
    exact = True
    if plan.files:
        commit, tree = gh.commit_files(api, plan.snap, plan.files, f"GitSkin: revert theme {m['theme']}")
        m["revert_commit"] = commit
        # exact = same tree as before apply (true unless other files changed in between)
        exact = tree == m["before"]["tree"]
    elif plan.snap:
        exact = plan.snap.tree == m["before"]["tree"]
    if plan.bio is not None:
        gh.set_bio(api, plan.bio)
    if plan.change_status:
        gh.set_status(api, plan.status)
    m["state"] = "reverted"
    m["reverted"] = (now or dt.datetime.now()).isoformat(timespec="seconds")
    (plan.folder / "manifest.json").write_text(json.dumps(m, indent=2, ensure_ascii=False) + "\n",
                                               encoding="utf-8", newline="\n")
    return exact


def main(backup: str | None = None, yes: bool = False, force: bool = False) -> int:
    try:
        plan = build_plan(gh.gh_api, Path(backup) if backup else None, force)
    except (RevertError, OSError) as e:
        print(f"✖ {e}")
        return 1
    print("\n".join(describe(plan)))
    if plan.empty:
        print("\n✔ Everything already matches the backup — nothing to restore.")
        if yes:
            execute(plan, gh.gh_api)
        return 0
    if not yes:
        print("\nDry run — nothing was changed on GitHub.")
        print("To restore:  python -m gitskin revert --yes" + (f" --backup {backup}" if backup else ""))
        return 0
    try:
        exact = execute(plan, gh.gh_api)
    except GitHubError as e:
        print(f"\n✖ {e}")
        return 1
    if exact:
        print("\n✔ Restored. Your profile repo is exactly as it was before the theme.")
    else:
        print("\n✔ Restored GitSkin's files, bio and status. Other changes made since then were kept.")
    return 0
