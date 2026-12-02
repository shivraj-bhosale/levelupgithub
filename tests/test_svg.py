"""Template and SVG validator tests. Run with: python -m unittest"""

import copy
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from gitskin import ROOT
from gitskin.render import RenderError, render
from gitskin.templates import banner, divider, footer, skills, stats
from gitskin.validate_svg import check_svg

BASE = json.loads((ROOT / "examples" / "anime-power-up" / "theme.json").read_text(encoding="utf-8"))
EXAMPLE_PROFILE = ROOT / "profile.example.json"
PROFILE = json.loads((EXAMPLE_PROFILE).read_text(encoding="utf-8"))

STYLES = {
    ("divider", divider): ["beam", "wave", "pixel", "dots", "line"],
    ("skills", skills): ["orbs", "badges", "blocks"],
    ("statsCard", stats): ["hud", "terminal", "card"],
}


def theme_with(**changes) -> dict:
    """Copy of the base theme; keys like assets__divider__style set nested values."""
    t = copy.deepcopy(BASE)
    for path, value in changes.items():
        node = t
        *parents, last = path.split("__")
        for key in parents:
            node = node[key]
        node[last] = value
    return t


class TemplateStyles(unittest.TestCase):
    def test_every_style_and_mode_renders_valid_svg(self):
        for (asset, module), styles in STYLES.items():
            for style in styles:
                for mode in ("dark", "light"):
                    with self.subTest(asset=asset, style=style, mode=mode):
                        t = theme_with(**{f"assets__{asset}__style": style})
                        errors, _, _ = check_svg(module.render(t, mode, PROFILE))
                        self.assertEqual(errors, [])

    def test_banner_and_footer_for_every_shape_and_texture(self):
        for shape in ("rounded", "angular", "blocky", "organic", "geometric"):
            for texture in ("none", "scanlines", "pixel", "grain", "halftone", "paper"):
                for module in (banner, footer):
                    with self.subTest(shape=shape, texture=texture, template=module.__name__):
                        t = theme_with(effects__shapeLanguage=shape, effects__texture=texture)
                        errors, _, _ = check_svg(module.render(t, "dark", PROFILE))
                        self.assertEqual(errors, [])

    def test_user_text_is_escaped(self):
        evil = copy.deepcopy(PROFILE)
        evil["name"] = "<script>alert(1)</script>"
        evil["skills"] = ["C++ & <Go>", '"quoted"']
        t = theme_with(assets__skills__style="badges")
        for module in (skills, banner, stats):
            svg = module.render(t, "dark", evil)
            self.assertNotIn("<script>", svg)
            self.assertEqual(check_svg(svg)[0], [])

    def test_animation_none_disables_animations(self):
        self.assertIn("animation:none!important", divider.render(theme_with(effects__animation="none"), "dark"))

    def test_same_theme_gives_same_output(self):
        self.assertEqual(banner.render(BASE, "dark", PROFILE), banner.render(BASE, "dark", PROFILE))


class Validator(unittest.TestCase):
    def test_rejects_scripts_external_refs_fonts_and_broken_tags(self):
        bad = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><style>@font-face{src:url(https://x/f.woff)}</style>'
               '<script>1</script><image href="https://x/y.png"/><g></svg>')
        msg = "\n".join(check_svg(bad)[0])
        for expected in ("<script>", "@font-face", "external href", "not well-formed"):
            self.assertIn(expected, msg)

    def test_rejects_missing_space_between_attributes(self):
        # the real bug the XML parser caught during the Python port
        bad = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10" aria-label="x"><text x="1" y="2"font-size="3">a</text></svg>'
        self.assertIn("not well-formed", "\n".join(check_svg(bad)[0]))

    def test_rejects_entity_declarations(self):
        bad = '<!DOCTYPE svg [<!ENTITY a "x">]><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1 1">&a;</svg>'
        self.assertIn("DOCTYPE", "\n".join(check_svg(bad)[0]))

    def test_every_generated_example_is_well_formed(self):
        for f in sorted((ROOT / "examples").glob("*/assets/*.svg")):
            with self.subTest(file=f"{f.parent.parent.name}/{f.name}"):
                self.assertEqual(check_svg(f.read_text(encoding="utf-8"))[0], [])

    def test_accepts_embedded_data_images(self):
        ok = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10" aria-label="x">'
              '<image href="data:image/png;base64,AAAA" width="10" height="10"/></svg>')
        self.assertEqual(check_svg(ok)[0], [])

    def test_requires_viewbox(self):
        self.assertIn("viewBox", "\n".join(check_svg('<svg xmlns="http://www.w3.org/2000/svg"></svg>')[0]))


class RenderCommand(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp(prefix="gitskin-")) / "blocky-craft"
        shutil.copytree(ROOT / "examples" / "blocky-craft", self.dir, ignore=shutil.ignore_patterns("assets"))

    def test_renders_all_assets_in_both_modes(self):
        _, _, out_dir, report = render(self.dir, EXAMPLE_PROFILE)
        self.assertEqual(len(report), 10)
        for name in ("banner", "divider", "skills", "stats", "footer"):
            for mode in ("dark", "light"):
                self.assertTrue((out_dir / f"{name}-{mode}.svg").exists())
        self.assertTrue((out_dir / "preview.html").exists())

    def test_freeform_art_replaces_template_and_light_reuses_dark(self):
        art = self.dir / "art"
        art.mkdir()
        (art / "banner-dark.svg").write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 400" aria-label="art"><rect width="10" height="10"/></svg>',
            encoding="utf-8")
        _, _, _, report = render(self.dir, EXAMPLE_PROFILE)
        sources = {r.name: r.source for r in report}
        self.assertEqual(sources["banner-dark.svg"], "art")
        self.assertEqual(sources["banner-light.svg"], "art (dark reused)")
        self.assertEqual(sources["divider-dark.svg"], "template")

    def test_invalid_art_is_refused(self):
        art = self.dir / "art"
        art.mkdir()
        (art / "banner-dark.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1 1"><script/></svg>', encoding="utf-8")
        with self.assertRaises(RenderError):
            render(self.dir, EXAMPLE_PROFILE)

    def test_user_image_hero_is_embedded(self):
        theme = json.loads((self.dir / "theme.json").read_text(encoding="utf-8"))
        theme["assets"]["banner"].update(heroArt="user-image", userImage="hero.png")
        (self.dir / "theme.json").write_text(json.dumps(theme), encoding="utf-8")
        (self.dir / "hero.png").write_bytes(b"\x89PNG\r\n\x1a\n" + b"0" * 32)
        _, _, out_dir, report = render(self.dir, EXAMPLE_PROFILE)
        self.assertIn("data:image/png;base64,", (out_dir / "banner-dark.svg").read_text(encoding="utf-8"))
        self.assertEqual({r.name: r.source for r in report}["banner-dark.svg"], "template + your image")


if __name__ == "__main__":
    unittest.main()
