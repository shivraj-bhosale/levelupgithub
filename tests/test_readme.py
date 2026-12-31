"""Phase 3 tests: fetch-user (with a fake gh), compose, preview. Run with: python -m unittest"""

import copy
import datetime as dt
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from gitskin import ROOT
from gitskin.compose import LINK_LABELS, MARKER, compose, md
from gitskin.fetch_user import FetchError, current_streak, fetch, merge
from gitskin.preview import preview, render_offline
from gitskin.render import render

THEME = json.loads((ROOT / "examples" / "anime-power-up" / "theme.json").read_text(encoding="utf-8"))
PROFILE = json.loads((ROOT / "profile.example.json").read_text(encoding="utf-8"))
TODAY = dt.date(2026, 12, 2)


def calendar(counts_by_days_ago: dict[int, int]) -> dict:
    """Contribution calendar for the 30 days up to TODAY."""
    days = [{"date": (TODAY - dt.timedelta(days=n)).isoformat(), "contributionCount": counts_by_days_ago.get(n, 0)}
            for n in range(29, -1, -1)]
    return {"weeks": [{"contributionDays": days}]}


def fake_viewer(**overrides) -> dict:
    v = {
        "login": "octo-tester", "name": "Octo Tester", "bio": "Backend engineer\nlikes tea",
        "websiteUrl": "octo.example.org", "twitterUsername": "octo", "location": "Pune",
        "contributionsCollection": {"totalCommitContributions": 812, "totalPullRequestContributions": 64,
                                    "contributionCalendar": calendar({0: 2, 1: 1, 2: 5, 4: 1})},
        "repositories": {"nodes": [
            {"name": "big", "description": "Most starred", "url": "https://github.com/octo-tester/big",
             "stargazerCount": 90, "primaryLanguage": {"name": "Go"}},
            {"name": "mid", "description": None, "url": "https://github.com/octo-tester/mid",
             "stargazerCount": 10, "primaryLanguage": {"name": "Python"}},
            {"name": "tiny", "description": "", "url": "https://github.com/octo-tester/tiny",
             "stargazerCount": 0, "primaryLanguage": {"name": "Go"}},
        ]},
    }
    v.update(overrides)
    return v


def fake_gh(viewer: dict):
    calls = []

    def gh(args):
        calls.append(args)
        return {"data": {"viewer": viewer}}
    gh.calls = calls
    return gh


class FetchUser(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="gitskin-"))

    def test_fresh_profile_from_github(self):
        gh = fake_gh(fake_viewer())
        profile, notes = fetch(self.tmp / "profile.json", gh=gh, today=TODAY)
        self.assertEqual(profile["login"], "octo-tester")
        self.assertEqual(profile["role"], "Backend engineer")
        self.assertEqual(profile["skills"], ["Go", "Python"])
        self.assertEqual(profile["stats"], {"commits": 812, "pullRequests": 64, "stars": 100, "streakDays": 3})
        self.assertEqual([p["name"] for p in profile["projects"]], ["big", "mid", "tiny"])
        self.assertNotIn("description", profile["projects"][1])
        self.assertEqual(profile["links"]["website"], "https://octo.example.org")
        self.assertEqual(profile["links"]["x"], "https://x.com/octo")
        self.assertTrue(any("role set" in n for n in notes))
        self.assertEqual(gh.calls[0][:2], ["api", "graphql"])   # read-only query, nothing else

    def test_refetch_keeps_your_edits_and_refreshes_stats(self):
        mine = copy.deepcopy(PROFILE)
        mine["links"]["website"] = "https://mine.example.com"
        (self.tmp / "profile.json").write_text(json.dumps(mine), encoding="utf-8")
        profile, _ = fetch(self.tmp / "profile.json", gh=fake_gh(fake_viewer()), today=TODAY)
        for key in ("name", "role", "skills", "about", "learning"):
            self.assertEqual(profile[key], mine[key], key)
        self.assertEqual(profile["links"]["website"], "https://mine.example.com")   # yours wins
        self.assertEqual(profile["links"]["x"], "https://x.com/octo")               # missing ones added
        self.assertEqual(profile["stats"]["commits"], 812)
        self.assertEqual(profile["login"], "octo-tester")

    def test_profile_repo_is_not_a_project(self):
        repos = [{"name": n, "description": None, "url": f"https://github.com/octo-tester/{n}", "stargazerCount": 0,
                  "primaryLanguage": None} for n in ("Octo-Tester", "app")]
        profile, _ = fetch(self.tmp / "p.json", gh=fake_gh(fake_viewer(repositories={"nodes": repos})), today=TODAY)
        self.assertEqual([p["name"] for p in profile["projects"]], ["app"])

    def test_refetch_keeps_your_project_descriptions(self):
        mine = copy.deepcopy(PROFILE)
        mine["projects"] = [{"name": "big", "url": "https://github.com/octo-tester/big", "stars": 1, "description": "My words"}]
        (self.tmp / "profile.json").write_text(json.dumps(mine), encoding="utf-8")
        profile, _ = fetch(self.tmp / "profile.json", gh=fake_gh(fake_viewer()), today=TODAY)
        self.assertEqual(profile["projects"][0]["description"], "My words")
        self.assertEqual(profile["projects"][0]["stars"], 90)
        self.assertNotIn("description", profile["projects"][1])

    def test_no_bio_no_repos(self):
        profile, _ = fetch(self.tmp / "p.json", gh=fake_gh(fake_viewer(bio=None, name=None, repositories={"nodes": []})), today=TODAY)
        self.assertEqual(profile["name"], "octo-tester")
        self.assertEqual(profile["role"], "Developer")
        self.assertEqual(profile["projects"], [])

    def test_graphql_errors_are_reported(self):
        def gh(args):
            return {"errors": [{"message": "Bad credentials"}]}
        with self.assertRaises(FetchError):
            fetch(self.tmp / "p.json", gh=gh, today=TODAY)

    def test_streak_counts_back_from_yesterday_when_today_is_empty(self):
        days = calendar({1: 3, 2: 1, 3: 1, 5: 9})["weeks"][0]["contributionDays"]
        self.assertEqual(current_streak(days, TODAY), 3)
        self.assertEqual(current_streak(calendar({})["weeks"][0]["contributionDays"], TODAY), 0)

    def test_projects_with_equal_stars_are_ordered_by_last_push(self):
        repos = [{"name": n, "description": None, "url": f"https://github.com/o/{n}", "stargazerCount": 0,
                  "pushedAt": d, "primaryLanguage": None}
                 for n, d in (("old", "2024-01-01T00:00:00Z"), ("new", "2026-11-30T00:00:00Z"), ("mid", "2025-06-01T00:00:00Z"))]
        profile, _ = fetch(Path(tempfile.mkdtemp()) / "p.json", gh=fake_gh(fake_viewer(repositories={"nodes": repos})), today=TODAY)
        self.assertEqual([p["name"] for p in profile["projects"]], ["new", "mid", "old"])

    def test_merge_drops_empty_location(self):
        self.assertNotIn("location", merge({}, {**_minimal(), "location": ""}))


def _minimal() -> dict:
    return {"login": "a", "name": "A", "role": "Dev", "skills": ["Go"], "links": {}, "stats": PROFILE["stats"], "projects": []}


class Compose(unittest.TestCase):
    def setUp(self):
        self.readme = compose(THEME, PROFILE)

    def test_marker_and_pictures(self):
        self.assertTrue(self.readme.startswith(MARKER))
        for asset in ("banner", "divider", "skills", "stats", "footer"):
            self.assertIn(f'srcset="./assets/{asset}-dark.svg"', self.readme)
            self.assertIn(f'srcset="./assets/{asset}-light.svg"', self.readme)
        self.assertIn('media="(prefers-color-scheme: dark)"', self.readme)

    def test_theme_copy_and_learning_placeholder(self):
        self.assertIn("## Training Log", self.readme)
        self.assertIn("## Missions Completed", self.readme)
        self.assertIn("Current training arc: Kubernetes", self.readme)
        self.assertNotIn("{learning}", self.readme)

    def test_phrases_with_learning_are_skipped_when_unknown(self):
        p = copy.deepcopy(PROFILE)
        del p["learning"]
        self.assertNotIn("training arc", compose(THEME, p))

    def test_user_text_cannot_inject_html_or_markdown(self):
        p = copy.deepcopy(PROFILE)
        p["about"] = ["<img src=x onerror=alert(1)> **bold** [link](https://evil.example)"]
        p["name"] = 'Al"ex'
        out = compose(THEME, p)
        self.assertNotIn("<img src=x", out)
        self.assertIn("&lt;img", out)
        self.assertIn(r"\*\*bold\*\*", out)
        self.assertIn('alt="Hi, I\'m Al&quot;ex', out)

    def test_md_escape(self):
        self.assertEqual(md("a_b*c#[d]"), r"a\_b\*c\#\[d\]")

    def test_email_link_uses_mailto(self):
        p = copy.deepcopy(PROFILE)
        p["links"]["email"] = "me@example.com"
        self.assertIn('href="mailto:me@example.com"', compose(THEME, p))

    def test_leetcode_link(self):
        p = copy.deepcopy(PROFILE)
        p["links"]["leetcode"] = "https://leetcode.com/u/octo/"
        self.assertIn('<a href="https://leetcode.com/u/octo/">🧩 LeetCode</a>', compose(THEME, p))

    def test_every_schema_link_has_a_label(self):
        schema = json.loads((ROOT / "schema" / "profile.schema.json").read_text(encoding="utf-8"))
        self.assertEqual(set(schema["properties"]["links"]["properties"]), set(LINK_LABELS))


class Preview(unittest.TestCase):
    def test_offline_renderer_handles_compose_output(self):
        html = render_offline(compose(THEME, PROFILE))
        self.assertIn("<h2>Training Log</h2>", html)
        self.assertIn("<li>Current training arc: Kubernetes</li>", html)
        self.assertIn('<a href="https://github.com/your-username/order-service">order-service</a>', html)
        self.assertIn("<picture>", html)

    def test_offline_renderer_keeps_escapes_literal(self):
        self.assertEqual(render_offline(r"- a\_b \*\*c\*\*"), "<ul>\n<li>a_b **c**</li>\n</ul>")

    def test_full_build_writes_preview_page(self):
        folder = Path(tempfile.mkdtemp(prefix="gitskin-")) / "candy-land"
        shutil.copytree(ROOT / "examples" / "candy-land", folder, ignore=shutil.ignore_patterns("assets", "README.md", "*.html"))
        example = ROOT / "profile.example.json"
        render(folder, example)
        (folder / "README.md").write_text(compose(json.loads((folder / "theme.json").read_text(encoding="utf-8")), PROFILE), encoding="utf-8")
        out, label = preview(folder, str(example), offline=True)
        page = out.read_text(encoding="utf-8")
        self.assertIn("offline", label)
        self.assertIn("your-username / README.md", page)
        self.assertIn("setMode", page)


if __name__ == "__main__":
    unittest.main()
