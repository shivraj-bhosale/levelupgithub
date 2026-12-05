"""Phase 6 tests: the command line, the plugin launcher and the environment check. Run with: python -m unittest"""

import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from gitskin import ROOT, check_env
from gitskin.__main__ import main
from gitskin.render import load_profile

COMMANDS = ["check", "validate", "validate-svg", "render", "fetch-user", "compose", "preview", "build",
            "extras", "apply", "revert", "live-stats"]


def run_main(*args: str) -> tuple[int, str]:
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        try:
            code = main(list(args))
        except SystemExit as e:              # argparse --help / usage errors
            code = e.code
    return code, out.getvalue()


class Cli(unittest.TestCase):
    def test_every_command_has_help(self):
        for cmd in COMMANDS:
            with self.subTest(cmd=cmd):
                code, text = run_main(cmd, "--help")
                self.assertEqual(code, 0)
                self.assertIn("usage:", text)

    def test_validate_exit_codes(self):
        self.assertEqual(run_main("validate", str(ROOT / "examples"))[0], 0)
        tmp = Path(tempfile.mkdtemp(prefix="gitskin-"))
        (tmp / "theme.json").write_text('{"name": "Bad Name"}', encoding="utf-8")
        self.assertEqual(run_main("validate", str(tmp))[0], 1)
        shutil.rmtree(tmp, ignore_errors=True)

    def test_validate_svg_on_examples(self):
        self.assertEqual(run_main("validate-svg", str(ROOT / "examples"))[0], 0)

    def test_validate_svg_fills_art_placeholders_first(self):
        # /theme tells Claude to run validate-svg on art/, where {{fit:N}} isn't valid XML until filled
        tmp = Path(tempfile.mkdtemp(prefix="gitskin-")) / "art"
        tmp.mkdir()
        good = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 400" aria-label="{{name}}"><text font-size="90" {{fit:500}}>HI {{FIRST}}</text></svg>'
        (tmp / "banner-dark.svg").write_text(good, encoding="utf-8")
        self.assertEqual(run_main("validate-svg", str(tmp))[0], 0)
        (tmp / "banner-dark.svg").write_text(good.replace("{{FIRST}}", "{{frist}}"), encoding="utf-8")
        code, text = run_main("validate-svg", str(tmp))
        self.assertEqual(code, 1)
        self.assertIn("{{frist}}", text)
        shutil.rmtree(tmp.parent, ignore_errors=True)


class Launcher(unittest.TestCase):
    """gitskin.py (used by the plugin) keeps your files in the folder you run it from."""

    def test_runs_from_another_folder_and_uses_its_profile(self):
        home = Path(tempfile.mkdtemp(prefix="gitskin-home-"))
        try:
            (home / "themes" / "candy-land").mkdir(parents=True)
            shutil.copy(ROOT / "examples" / "candy-land" / "theme.json", home / "themes" / "candy-land")
            profile = json.loads((ROOT / "profile.example.json").read_text(encoding="utf-8"))
            profile["name"] = "Robin Sample"
            # written WITH a BOM, like Windows PowerShell 5.1 does
            (home / "profile.json").write_text(json.dumps(profile), encoding="utf-8-sig")
            env = {k: v for k, v in os.environ.items() if k != "GITSKIN_HOME"}
            env["PYTHONIOENCODING"] = "utf-8"
            r = subprocess.run([sys.executable, str(ROOT / "gitskin.py"), "build", "themes/candy-land", "--offline"],
                               cwd=home, env=env, capture_output=True, text=True, encoding="utf-8", timeout=120)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            readme = (home / "themes" / "candy-land" / "README.md").read_text(encoding="utf-8")
            self.assertIn("Robin Sample", readme)
            self.assertTrue((home / "themes" / "candy-land" / "assets" / "banner-dark.svg").exists())
        finally:
            shutil.rmtree(home, ignore_errors=True)

    def test_bom_profile_loads(self):
        tmp = Path(tempfile.mkdtemp(prefix="gitskin-"))
        f = tmp / "profile.json"
        f.write_text((ROOT / "profile.example.json").read_text(encoding="utf-8"), encoding="utf-8-sig")
        self.assertEqual(load_profile(f)[0]["name"].split()[0], "Alex")
        shutil.rmtree(tmp, ignore_errors=True)


class CheckEnv(unittest.TestCase):
    def fake(self, scopes: str, repo_ok: bool):
        def run(*args):
            if args[:2] == ("gh", "auth"):
                return True, f"Logged in to github.com\n  - Token scopes: {scopes}"
            if args[:3] == ("gh", "api", "user"):
                return True, "octo"
            if args[:2] == ("gh", "api"):
                return repo_ok, "octo/octo" if repo_ok else ""
            return True, f"{args[0]} 1.0"
        return run

    def test_all_good(self):
        with mock.patch.object(check_env, "_run", self.fake("'repo', 'user'", True)), \
                contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(check_env.main(), 0)
        self.assertIn("✔ Profile repo — octo/octo", out.getvalue())
        self.assertIn("0 problem(s), 0 warning(s)", out.getvalue())

    def test_missing_scope_and_repo_are_warnings_with_fixes(self):
        with mock.patch.object(check_env, "_run", self.fake("'repo'", False)), \
                contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(check_env.main(), 0)
        text = out.getvalue()
        self.assertIn("gh auth refresh -s user", text)
        self.assertIn("gh repo create octo --public --add-readme", text)


if __name__ == "__main__":
    unittest.main()
