"""The few GitHub calls apply/revert need, all through `gh api` (gh keeps the login token).

Files are changed with GitHub's Git Data API (blobs → tree → commit → move the branch), so
there is no local clone and no extra git credentials. The branch is only ever moved forward
(`force: false`) — GitSkin never force-pushes.
"""

import base64
import hashlib
import json
import re
import shutil
import subprocess
from dataclasses import dataclass
from typing import Any, Callable

# (method, path, JSON body or None) -> parsed JSON response
Api = Callable[[str, str, Any], Any]


class GitHubError(Exception):
    """A GitHub call failed. `status` is the HTTP status when known (404, 409, 422, …)."""

    def __init__(self, message: str, status: int | None = None):
        super().__init__(message)
        self.status = status


def gh_api(method: str, path: str, body: Any = None) -> Any:
    """Call `gh api` (argument list, no shell). The body goes in on stdin as JSON."""
    exe = shutil.which("gh")
    if not exe:
        raise GitHubError("GitHub CLI (gh) not found. Install it: winget install --id GitHub.cli")
    args = [exe, "api", "--method", method, path]
    if body is not None:
        args += ["--input", "-"]
    r = subprocess.run(args, input=json.dumps(body) if body is not None else None, capture_output=True,
                       text=True, encoding="utf-8", errors="replace", timeout=60)
    if r.returncode != 0:
        msg = (r.stderr or r.stdout).strip()
        m = re.search(r"HTTP (\d{3})", msg)
        raise GitHubError(msg or f"gh api {method} {path} failed", int(m.group(1)) if m else None)
    return json.loads(r.stdout) if r.stdout.strip() else None


def token_scopes() -> list[str]:
    """Scopes of the token gh is logged in with (from `gh auth status`)."""
    exe = shutil.which("gh")
    if not exe:
        return []
    r = subprocess.run([exe, "auth", "status"], capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=30)
    m = re.search(r"Token scopes:\s*(.*)", r.stdout + r.stderr, re.I)
    return [s.strip().strip("'") for s in m.group(1).split(",")] if m else []


def blob_sha(data: bytes) -> str:
    """The id git gives a file's content — lets us see which files really change."""
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


# ---------------------------------------------------------------- profile repo

@dataclass
class Snapshot:
    """The profile repo's default branch at one moment."""
    owner: str
    repo: str
    branch: str
    commit: str
    tree: str
    files: dict[str, tuple[str, str]]   # path -> (blob sha, mode)
    private: bool = False

    @property
    def base(self) -> str:
        return f"repos/{self.owner}/{self.repo}"


def snapshot(api: Api, owner: str, repo: str) -> Snapshot:
    """Read the default branch's latest commit and file list (read-only)."""
    base = f"repos/{owner}/{repo}"
    try:
        info = api("GET", base, None)
    except GitHubError as e:
        if e.status == 404:
            raise GitHubError(f"profile repo {owner}/{repo} not found. Create it (public, with a README):\n"
                              f"    gh repo create {repo} --public --add-readme", 404) from e
        raise
    branch = info["default_branch"]
    try:
        ref = api("GET", f"{base}/git/ref/heads/{branch}", None)
    except GitHubError as e:
        if e.status in (404, 409):
            raise GitHubError(f"{owner}/{repo} is empty. Add a first README on github.com "
                              "(or recreate it with --add-readme), then try again.", e.status) from e
        raise
    commit = ref["object"]["sha"]
    tree = api("GET", f"{base}/git/commits/{commit}", None)["tree"]["sha"]
    listing = api("GET", f"{base}/git/trees/{tree}?recursive=1", None)
    if listing.get("truncated"):
        raise GitHubError(f"{owner}/{repo} has too many files to list; GitSkin expects a small profile repo")
    files = {e["path"]: (e["sha"], e["mode"]) for e in listing["tree"] if e["type"] == "blob"}
    return Snapshot(owner, repo, branch, commit, tree, files, bool(info.get("private")))


def read_blob(api: Api, snap: Snapshot, sha: str) -> bytes:
    data = api("GET", f"{snap.base}/git/blobs/{sha}", None)
    return base64.b64decode(data["content"])


def commit_files(api: Api, snap: Snapshot, files: dict[str, bytes | None], message: str) -> tuple[str, str]:
    """One commit on top of `snap`: bytes = write that file, None = delete it.

    Returns (commit sha, tree sha). Moves the branch forward only (never a force-push).
    """
    entries = []
    for path, data in sorted(files.items()):
        mode = snap.files.get(path, (None, "100644"))[1]
        if data is None:
            entries.append({"path": path, "mode": mode, "type": "blob", "sha": None})
            continue
        made = api("POST", f"{snap.base}/git/blobs",
                   {"content": base64.b64encode(data).decode("ascii"), "encoding": "base64"})
        if made["sha"] != blob_sha(data):
            raise GitHubError(f"GitHub stored {path} differently than expected; stopped before committing")
        entries.append({"path": path, "mode": mode, "type": "blob", "sha": made["sha"]})
    tree = api("POST", f"{snap.base}/git/trees", {"base_tree": snap.tree, "tree": entries})["sha"]
    commit = api("POST", f"{snap.base}/git/commits", {"message": message, "tree": tree, "parents": [snap.commit]})["sha"]
    try:
        api("PATCH", f"{snap.base}/git/refs/heads/{snap.branch}", {"sha": commit, "force": False})
    except GitHubError as e:
        if e.status == 422:
            raise GitHubError(f"{snap.owner}/{snap.repo} changed while GitSkin was working "
                              "(someone pushed). Nothing was changed — run the command again.", 422) from e
        raise
    return commit, tree


# ---------------------------------------------------------------- bio and status

STATUS_QUERY = "query { viewer { status { emoji message } } }"
STATUS_MUTATION = ("mutation($input: ChangeUserStatusInput!) "
                   "{ changeUserStatus(input: $input) { status { emoji message } } }")


def get_user(api: Api) -> tuple[str, str]:
    """(login, bio) of the logged-in user."""
    u = api("GET", "user", None)
    return u["login"], u.get("bio") or ""


def set_bio(api: Api, bio: str) -> None:
    api("PATCH", "user", {"bio": bio})          # needs the "user" scope


def get_status(api: Api) -> dict | None:
    """{'emoji', 'message'} or None when no status is set."""
    data = api("POST", "graphql", {"query": STATUS_QUERY})
    status = (data.get("data") or {}).get("viewer", {}).get("status")
    if not status or not (status.get("emoji") or status.get("message")):
        return None
    return {"emoji": status.get("emoji") or "", "message": status.get("message") or ""}


def set_status(api: Api, status: dict | None) -> None:
    """Set the profile status; None clears it. Needs the "user" scope."""
    value = {k: v for k, v in (status or {}).items() if v}
    data = api("POST", "graphql", {"query": STATUS_MUTATION, "variables": {"input": value}})
    if data.get("errors"):
        raise GitHubError("status update failed: " + "; ".join(e.get("message", "?") for e in data["errors"]))
