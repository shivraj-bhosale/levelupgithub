"""Theme validation tests. Run with: python -m unittest"""

import copy
import json
import tempfile
import unittest
from pathlib import Path

from gitskin import ROOT
from gitskin.lib.color import contrast, mix
from gitskin.lib.fonts import FONT_STACKS, font_stack
from gitskin.validate_theme import check_theme

EXAMPLE_THEMES = sorted((ROOT / "examples").glob("*/theme.json"))
BASE = json.loads(EXAMPLE_THEMES[0].read_text(encoding="utf-8"))


def write_variant(mutate) -> Path:
    """Write a modified copy of a valid theme into a temp folder named after it."""
    theme = copy.deepcopy(BASE)
    mutate(theme)
    folder = Path(tempfile.mkdtemp(prefix="gitskin-")) / theme["name"]
    folder.mkdir()
    file = folder / "theme.json"
    file.write_text(json.dumps(theme), encoding="utf-8")
    return file


class ExampleThemes(unittest.TestCase):
    def test_at_least_five_examples(self):
        self.assertGreaterEqual(len(EXAMPLE_THEMES), 5)

    def test_every_example_is_valid_without_warnings(self):
        for file in EXAMPLE_THEMES:
            with self.subTest(theme=file.parent.name):
                errors, warnings, _ = check_theme(file)
                self.assertEqual(errors, [])
                self.assertEqual(warnings, [])


class InvalidThemes(unittest.TestCase):
    def errors_for(self, mutate) -> str:
        errors, _, _ = check_theme(write_variant(mutate))
        return "\n".join(errors)

    def test_bad_hex_colour(self):
        def m(t): t["palette"]["dark"]["primary"] = "gold"
        self.assertIn("palette.dark.primary", self.errors_for(m))

    def test_font_not_in_safe_list(self):
        def m(t): t["typography"]["heading"]["font"] = "Roboto"
        self.assertIn("typography.heading.font", self.errors_for(m))

    def test_missing_and_unknown_fields(self):
        def m(t):
            del t["avoid"]
            t["extra"] = 1
        msg = self.errors_for(m)
        self.assertIn('missing required "avoid"', msg)
        self.assertIn('unknown property "extra"', msg)

    def test_unreadable_text_colour(self):
        def m(t): t["palette"]["dark"]["text"] = t["palette"]["dark"]["background"]
        self.assertIn("contrast", self.errors_for(m))

    def test_user_image_needs_path(self):
        def m(t): t["assets"]["banner"]["heroArt"] = "user-image"
        self.assertIn("userImage is missing", self.errors_for(m))

    def test_unreadable_json(self):
        folder = Path(tempfile.mkdtemp(prefix="gitskin-"))
        (folder / "theme.json").write_text("{ not json", encoding="utf-8")
        errors, _, theme = check_theme(folder / "theme.json")
        self.assertIsNone(theme)
        self.assertIn("cannot read JSON", errors[0])


class Helpers(unittest.TestCase):
    def test_contrast_known_values(self):
        self.assertEqual(round(contrast("#000000", "#FFFFFF")), 21)
        self.assertEqual(contrast("#777777", "#777777"), 1)

    def test_mix_rounds_half_up_like_javascript(self):
        # #FFD700 → 70% toward white: 215 + 40*0.7 = 243.0 (f3), 0 + 255*0.7 = 178.5 → b3 (not b2)
        self.assertEqual(mix("#FFD700", "#ffffff", 0.7), "#fff3b3")

    def test_every_font_key_has_generic_fallback(self):
        for key in FONT_STACKS:
            self.assertRegex(font_stack(key), r"(sans-serif|serif|monospace|cursive)$")
        with self.assertRaises(ValueError):
            font_stack("Roboto")


if __name__ == "__main__":
    unittest.main()
