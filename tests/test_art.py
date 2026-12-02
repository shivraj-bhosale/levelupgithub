"""Freeform-art placeholder tests. Run with: python -m unittest"""

import json
import unittest

from gitskin import ROOT
from gitskin.art import fill_art

THEME = json.loads((ROOT / "examples" / "anime-power-up" / "theme.json").read_text(encoding="utf-8"))
PROFILE = {"name": "Shivraj Bhosale", "login": "someone", "role": "Developer", "skills": ["Go"],
           "stats": {"commits": 1, "pullRequests": 0, "stars": 0, "streakDays": 0}}
SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 400">{}</svg>'


class Placeholders(unittest.TestCase):
    def fill(self, body, profile=PROFILE, check_name=True):
        return fill_art(SVG.format(body), THEME, profile, check_name)

    def test_values_and_uppercase(self):
        svg, errors, warnings = self.fill("<text>{{FIRST}}|{{name}}|{{ROLE}}|{{login}}</text>")
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])
        self.assertIn("SHIVRAJ|Shivraj Bhosale|DEVELOPER|someone", svg)

    def test_values_are_xml_escaped(self):
        svg, _, _ = self.fill("<text>{{name}}</text>", {**PROFILE, "name": "<b>&Co"})
        self.assertIn("&lt;b&gt;&amp;Co", svg)

    def test_fit_squeezes_only_long_text(self):
        long_svg, _, _ = self.fill('<text font-size="104" {{fit:300}}>HI, I\'M {{FIRST}}</text>')
        self.assertIn('textLength="300" lengthAdjust="spacingAndGlyphs"', long_svg)
        short_svg, _, _ = self.fill('<text font-size="20" {{fit:300}}>HI {{FIRST}}</text>')
        self.assertNotIn("textLength", short_svg)
        self.assertNotIn("{{", short_svg)

    def test_unknown_placeholder_is_an_error(self):
        _, errors, _ = self.fill("<text>{{nmae}}</text>")
        self.assertIn("{{nmae}}", errors[0])

    def test_missing_name_placeholder_warns_for_banners(self):
        _, _, warnings = self.fill("<text>HI, I'M ALEX</text>")
        self.assertIn("{{FIRST}}", warnings[0])
        _, _, footer_warnings = self.fill("<text>bye</text>", check_name=False)
        self.assertEqual(footer_warnings, [])

    def test_example_art_has_no_hard_coded_sample_name(self):
        for f in (ROOT / "examples").glob("*/art/banner-*.svg"):
            with self.subTest(file=f"{f.parent.parent.name}/{f.name}"):
                text = f.read_text(encoding="utf-8")
                if "{{" in text:   # pixel-night-city draws its name as pixel shapes (known exception)
                    self.assertNotIn("ALEX", text.upper().replace("{{", ""))


class ExamplesUseSampleProfile(unittest.TestCase):
    def test_examples_never_pick_up_your_profile_json(self):
        from gitskin.render import profile_for
        self.assertEqual(profile_for(ROOT / "examples" / "candy-land", None), ROOT / "profile.example.json")
        self.assertIsNone(profile_for(ROOT / "themes" / "candy-land", None))
        self.assertEqual(profile_for(ROOT / "examples" / "candy-land", "mine.json"), "mine.json")


if __name__ == "__main__":
    unittest.main()
