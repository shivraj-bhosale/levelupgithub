"""Phase 4 tests: apply and revert against an in-memory fake GitHub. Run with: python -m unittest"""

import base64
import datetime as dt
import hashlib
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from gitskin import ROOT, apply, revert
from gitskin.lib.github import GitHubError, blob_sha

LOGIN = "octo-tester"
WRITES = ("POST", "PATCH", "PUT", "DELETE")


class FakeGitHub:
    """Just enough of the GitHub API: one repo with real git blob ids, bio and status."""

    def __init__(self, files: dict[str, bytes] | None = None, repo_exists: bool = True):
        self.blobs: dict[str, bytes] = {}
        self.trees: dict[str, dict] = {}
        self.commits: dict[str, dict] = {}
        self.bio = "Original bio"
        self.status = {"emoji": ":coffee:", "message": "Original status"}
        self.repo_exists = repo_exists
        self.calls: list[tuple[str, str]] = []
        start = files if files is not None else {"README.md": b"# octo-tester\n", "notes.txt": b"keep me\n"}
        tree = self._tree({p: (self._blob(d), "100644") for p, d in start.items()})
        self.head = self._commit(tree, [])

    # helpers
    def _blob(self, data: bytes) -> str:
        sha = blob_sha(data)
        self.blobs[sha] = data
        return sha

    def _tree(self, files: dict) -> str:
        sha = hashlib.sha1(json.dumps(sorted(files.items())).encode()).hexdigest()
        self.trees[sha] = dict(files)
        return sha

    def _commit(self, tree: str, parents: list[str]) -> str:
        sha = hashlib.sha1(json.dumps([tree, parents, len(self.commits)]).encode()).hexdigest()
        self.commits[sha] = {"tree": tree, "parents": parents}
        return sha

    def files(self) -> dict[str, bytes]:
        return {p: self.blobs[s] for p, (s, _) in self.trees[self.commits[self.head]["tree"]].items()}

    def push_outside_gitskin(self, path: str, data: bytes) -> None:
        tree = dict(self.trees[self.commits[self.head]["tree"]])
        tree[path] = (self._blob(data), "100644")
        self.head = self._commit(self._tree(tree), [self.head])

    def writes(self) -> list:
        return [c for c in self.calls if c[0] in WRITES and c[1] != "graphql" or "mutation" in c[2]]

    # the API
    def __call__(self, method: str, path: str, body=None):
        self.calls.append((method, path, json.dumps(body) if body else ""))
        base = f"repos/{LOGIN}/{LOGIN}"
        if path.endswith("/commits/HEAD") and not path.startswith(base):
            return {"sha": "0123456789abcdef0123456789abcdef01234567"}      # the GitSkin repo
        if path == "user":
            if method == "PATCH":
                self.bio = body["bio"]
            return {"login": LOGIN, "bio": self.bio}
        if path == "graphql":
            if "mutation" in body["query"]:
                self.status = body["variables"]["input"] or None
                return {"data": {"changeUserStatus": {"status": self.status}}}
            return {"data": {"viewer": {"status": self.status}}}
        if not self.repo_exists:
            raise GitHubError("Not Found (HTTP 404)", 404)
        if path == base:
            return {"default_branch": "main", "private": False}
        if path == f"{base}/git/ref/heads/main":
            return {"object": {"sha": self.head}}
        if path.startswith(f"{base}/git/commits"):
            if method == "POST":
                return {"sha": self._commit(body["tree"], body["parents"])}
            return {"tree": {"sha": self.commits[path.rsplit("/", 1)[1]]["tree"]}}
        if path.startswith(f"{base}/git/trees"):
            if method == "POST":
                tree = dict(self.trees[body["base_tree"]])
                for e in body["tree"]:
                    if e["sha"] is None:
                        tree.pop(e["path"], None)
                    else:
                        tree[e["path"]] = (e["sha"], e["mode"])
                return {"sha": self._tree(tree)}
            sha = path.split("/")[-1].split("?")[0]
            return {"tree": [{"path": p, "sha": s, "mode": m, "type": "blob"} for p, (s, m) in self.trees[sha].items()],
                    "truncated": False}
        if path.startswith(f"{base}/git/blobs"):
            if method == "POST":
                return {"sha": self._blob(base64.b64decode(body["content"]))}
            return {"content": base64.b64encode(self.blobs[path.rsplit("/", 1)[1]]).decode(), "encoding": "base64"}
        if path == f"{base}/git/refs/heads/main" and method == "PATCH":
            if self.head not in self.commits[body["sha"]]["parents"]:
                raise GitHubError("Update is not a fast forward (HTTP 422)", 422)
            self.head = body["sha"]
            return {}
        raise AssertionError(f"unexpected call {method} {path}")


class ApplyRevert(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="gitskin-"))
        self.theme = self.tmp / "themes" / "anime-power-up"
        shutil.copytree(ROOT / "examples" / "anime-power-up", self.theme, ignore=shutil.ignore_patterns("assets", "README.md"))
        t = json.loads((self.theme / "theme.json").read_text(encoding="utf-8"))
        t["copy"]["bio"] = "{role} · training arc: {learning}"
        t["copy"]["status"] = {"emoji": ":zap:", "message": "Training arc in progress"}
        (self.theme / "theme.json").write_text(json.dumps(t), encoding="utf-8")
        profile = json.loads((ROOT / "profile.example.json").read_text(encoding="utf-8"))
        profile["login"] = LOGIN
        self.profile = self.tmp / "profile.json"
        self.profile.write_text(json.dumps(profile), encoding="utf-8")
        self.backups = self.tmp / "backups"
        self.gh = FakeGitHub()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def plan(self, **kw):
        return apply.build_plan(self.theme, self.gh, self.profile, scopes=kw.pop("scopes", ["repo", "user"]), **kw)

    def apply_now(self):
        return apply.execute(self.plan(), self.gh, self.backups, dt.datetime(2026, 12, 3, 10, 0, 0))

    def test_dry_run_changes_nothing(self):
        before = self.gh.files()
        plan = self.plan()
        self.assertEqual(len(plan.files), 11)                       # README + 10 SVGs
        self.assertEqual(plan.bio_after, "Java Developer · training arc: Kubernetes")
        self.assertTrue(plan.change_status)
        self.assertEqual(self.gh.writes(), [])
        self.assertEqual(self.gh.files(), before)
        self.assertFalse(self.backups.exists())
        self.assertIn("update README.md  (your current README is backed up first)", "\n".join(apply.describe(plan)))

    def test_apply_then_revert_round_trips_exactly(self):
        start_tree = self.gh.commits[self.gh.head]["tree"]
        folder = self.apply_now()

        files = self.gh.files()
        self.assertIn("<!-- generated by GitSkin", files["README.md"].decode())
        self.assertIn("assets/banner-dark.svg", files)
        self.assertEqual(files["notes.txt"], b"keep me\n")          # other files untouched
        self.assertEqual(self.gh.status["message"], "Training arc in progress")
        self.assertEqual((folder / "files" / "README.md").read_bytes(), b"# octo-tester\n")
        self.assertEqual(json.loads((folder / "manifest.json").read_text(encoding="utf-8"))["state"], "applied")

        rplan = revert.build_plan(self.gh, backups=self.backups)
        self.assertEqual(rplan.folder, folder)
        self.assertTrue(revert.execute(rplan, self.gh))
        self.assertEqual(self.gh.commits[self.gh.head]["tree"], start_tree)
        self.assertEqual(self.gh.bio, "Original bio")
        self.assertEqual(self.gh.status, {"emoji": ":coffee:", "message": "Original status"})
        self.assertEqual(json.loads((folder / "manifest.json").read_text(encoding="utf-8"))["state"], "reverted")
        with self.assertRaises(revert.RevertError):                 # nothing left to undo
            revert.build_plan(self.gh, backups=self.backups)

    def test_history_is_kept_no_force_push(self):
        first = self.gh.head
        self.apply_now()
        revert.execute(revert.build_plan(self.gh, backups=self.backups), self.gh)
        commit = self.gh.commits[self.gh.head]
        self.assertIn(first, self.gh.commits[commit["parents"][0]]["parents"])
        self.assertTrue(all(json.loads(b)["force"] is False for m, p, b in self.gh.calls if p.endswith("refs/heads/main")))

    def test_applying_again_is_a_no_op(self):
        self.apply_now()
        self.assertTrue(self.plan().empty)

    def test_theme_without_bio_or_status_leaves_them_alone(self):
        t = json.loads((self.theme / "theme.json").read_text(encoding="utf-8"))
        del t["copy"]["bio"], t["copy"]["status"]
        (self.theme / "theme.json").write_text(json.dumps(t), encoding="utf-8")
        plan = self.plan(scopes=["repo"])                           # no "user" scope needed then
        self.assertIsNone(plan.bio_after)
        self.assertFalse(plan.change_status)

    def test_revert_stops_on_later_edits_unless_forced(self):
        start_tree = self.gh.commits[self.gh.head]["tree"]
        self.apply_now()
        self.gh.push_outside_gitskin("README.md", b"my own edit\n")
        with self.assertRaises(revert.RevertError) as ctx:
            revert.build_plan(self.gh, backups=self.backups)
        self.assertIn("README.md was changed", str(ctx.exception))
        self.assertTrue(revert.execute(revert.build_plan(self.gh, force=True, backups=self.backups), self.gh))
        self.assertEqual(self.gh.commits[self.gh.head]["tree"], start_tree)

    def test_revert_keeps_unrelated_changes(self):
        self.apply_now()
        self.gh.push_outside_gitskin("other.md", b"added later\n")
        exact = revert.execute(revert.build_plan(self.gh, backups=self.backups), self.gh)
        self.assertFalse(exact)
        self.assertEqual(self.gh.files()["other.md"], b"added later\n")
        self.assertEqual(self.gh.files()["README.md"], b"# octo-tester\n")
        self.assertNotIn("assets/banner-dark.svg", self.gh.files())

    def test_refuses_examples_wrong_login_missing_repo_and_scope(self):
        with self.assertRaisesRegex(apply.ApplyError, "sample data"):
            apply.build_plan(ROOT / "examples" / "anime-power-up", self.gh, self.profile, scopes=["repo", "user"])
        no_scope = self.plan(scopes=["repo"])                      # dry run still shows the plan…
        self.assertEqual(len(no_scope.files), 11)
        self.assertIn("user", no_scope.blockers[0])
        with self.assertRaisesRegex(apply.ApplyError, "user"):     # …but publishing is refused
            apply.execute(no_scope, self.gh, self.backups)
        p = json.loads(self.profile.read_text(encoding="utf-8"))
        p["login"] = "someone-else"
        self.profile.write_text(json.dumps(p), encoding="utf-8")
        with self.assertRaisesRegex(apply.ApplyError, "doesn't match"):
            self.plan()
        p["login"] = LOGIN
        self.profile.write_text(json.dumps(p), encoding="utf-8")
        self.gh.repo_exists = False
        with self.assertRaisesRegex(apply.ApplyError, "gh repo create"):
            self.plan()
        self.assertEqual(self.gh.writes(), [])

    def test_live_stats_adds_pinned_workflow_and_revert_tolerates_its_commits(self):
        start_tree = self.gh.commits[self.gh.head]["tree"]
        plan = self.plan(live_stats=True)
        workflow = plan.files[".github/workflows/gitskin-live-stats.yml"].decode()
        self.assertIn("ref: 0123456789abcdef0123456789abcdef01234567", workflow)
        self.assertIn("permissions:\n  contents: write", workflow)
        self.assertIn(".gitskin/theme.json", plan.files)
        apply.execute(plan, self.gh, self.backups)
        self.gh.push_outside_gitskin("assets/stats-dark.svg", b"<svg>fresh numbers</svg>")   # the Action ran
        rplan = revert.build_plan(self.gh, backups=self.backups)
        self.assertEqual(rplan.conflicts, [])
        self.assertTrue(revert.execute(rplan, self.gh))
        self.assertEqual(self.gh.commits[self.gh.head]["tree"], start_tree)

    def test_someone_pushing_meanwhile_stops_the_commit(self):
        plan = self.plan()
        self.gh.push_outside_gitskin("other.md", b"race\n")
        with self.assertRaisesRegex(GitHubError, "changed while"):
            apply.execute(plan, self.gh, self.backups)
        self.assertNotIn("assets/banner-dark.svg", self.gh.files())


if __name__ == "__main__":
    unittest.main()
