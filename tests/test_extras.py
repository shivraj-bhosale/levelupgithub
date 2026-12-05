"""Phase 5 tests: extras (avatar, social previews) and live stats. Run with: python -m unittest"""

import contextlib
import io
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from gitskin import ROOT, extras, live_stats
from gitskin.validate_svg import check_svg
from tests.test_readme import fake_viewer

THEMES = sorted(p.parent for p in (ROOT / "examples").glob("*/theme.json"))
PROFILE = json.loads((ROOT / "profile.example.json").read_text(encoding="utf-8"))


def load(theme_dir: Path) -> dict:
    return json.loads((theme_dir / "theme.json").read_text(encoding="utf-8"))


class Templates(unittest.TestCase):
    def test_avatar_and_social_cards_are_valid_and_static_for_every_example(self):
        for theme_dir in THEMES:
            theme = load(theme_dir)
            for mode in ("dark", "light"):
                with self.subTest(theme=theme_dir.name, mode=mode):
                    avatar = extras.avatar_svg(theme, mode, PROFILE)
                    social = extras.social_svg(theme, mode, PROFILE, PROFILE["projects"][0])
                    for svg in (avatar, social):
                        self.assertEqual(check_svg(svg)[0], [])
                        self.assertIn("animation:none!important", svg)
                    self.assertIn('viewBox="0 0 500 500"', avatar)
                    self.assertIn('viewBox="0 0 1280 640"', social)

    def test_initials_and_escaping(self):
        self.assertEqual(extras.initials("Shivraj Bhosale"), "SB")
        self.assertEqual(extras.initials("alex"), "A")
        evil = {**PROFILE, "name": "<b>&Co"}
        project = {"name": "x<y", "url": "https://example.org", "stars": 3, "description": "a & b"}
        theme = load(THEMES[0])
        for svg in (extras.avatar_svg(theme, "dark", evil), extras.social_svg(theme, "dark", evil, project)):
            self.assertNotIn("<b>", svg)
            self.assertEqual(check_svg(svg)[0], [])

    def test_long_descriptions_are_wrapped_and_cut(self):
        lines = extras._wrap("word " * 80, 52, 3)
        self.assertEqual(len(lines), 3)
        self.assertTrue(lines[-1].endswith("…"))


class Build(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp(prefix="gitskin-")) / "candy-land"
        shutil.copytree(ROOT / "examples" / "candy-land", self.dir, ignore=shutil.ignore_patterns("assets"))

    def tearDown(self):
        shutil.rmtree(self.dir.parent, ignore_errors=True)

    def test_build_writes_svgs_guide_and_gallery(self):
        out, written, made_png = extras.build(self.dir, ROOT / "profile.example.json", png=False)
        self.assertFalse(made_png)
        self.assertTrue((out / "avatar.svg").exists())
        for p in PROFILE["projects"]:
            self.assertTrue((out / "social" / f"{p['name']}.svg").exists())
        guide = (out / "UPLOAD.md").read_text(encoding="utf-8")
        self.assertIn("github.com/settings/profile", guide)
        self.assertIn("Social preview", guide)
        self.assertIn("Download PNG", (out / "index.html").read_text(encoding="utf-8"))

    def test_avatar_art_with_placeholders_replaces_template(self):
        (self.dir / "art").mkdir(exist_ok=True)
        (self.dir / "art" / "avatar.svg").write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 500 500" aria-label="{{name}}"><text>{{FIRST}}</text></svg>',
            encoding="utf-8")
        out, _, _ = extras.build(self.dir, ROOT / "profile.example.json", png=False)
        self.assertIn("<text>ALEX</text>", (out / "avatar.svg").read_text(encoding="utf-8"))


class LiveStats(unittest.TestCase):
    def test_cards_use_fresh_public_numbers(self):
        calls = []

        def gh(args):
            calls.append(args)
            return {"data": {"user": fake_viewer()}}
        out = Path(tempfile.mkdtemp(prefix="gitskin-"))
        with contextlib.redirect_stdout(io.StringIO()) as printed:     # ✔ marks can't go to a cp1252 console
            self.assertEqual(live_stats.main(str(THEMES[0] / "theme.json"), "octo-tester", str(out), gh=gh), 0)
        self.assertIn("updated", printed.getvalue())
        self.assertIn("login=octo-tester", calls[0])
        svg = (out / "stats-dark.svg").read_text(encoding="utf-8")
        self.assertIn("812", svg)                                      # commits from the fake user
        self.assertEqual(check_svg(svg)[0], [])
        shutil.rmtree(out, ignore_errors=True)

    def test_workflow_pins_the_tool_and_only_commits_stats(self):
        wf = live_stats.workflow("abc123", "someone/gitskin")
        self.assertIn("repository: someone/gitskin", wf)
        self.assertIn("ref: abc123", wf)
        self.assertIn("git add assets/stats-dark.svg assets/stats-light.svg", wf)
        self.assertIn("${{ github.token }}", wf)
        self.assertNotIn("--force", wf)


if __name__ == "__main__":
    unittest.main()
