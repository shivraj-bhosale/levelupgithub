"""Command-line entry point:  python -m gitskin <command> [...]"""

import argparse
import sys

from . import __version__


def main(argv: list[str] | None = None) -> int:
    # Windows consoles may default to a legacy code page; make ✔ / ✖ print correctly
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(prog="python -m gitskin", description="GitSkin: themed GitHub profiles.")
    parser.add_argument("--version", action="version", version=f"gitskin {__version__}")
    sub = parser.add_subparsers(dest="command", required=True, metavar="<command>")

    sub.add_parser("check", help="check your tools and GitHub login (read-only)")

    p = sub.add_parser("validate", help="check theme.json files (schema + readable colours)")
    p.add_argument("paths", nargs="+", help="theme folders or theme.json files")

    p = sub.add_parser("validate-svg", help="check SVGs will render on GitHub")
    p.add_argument("paths", nargs="+", help="folders (every .svg) or .svg files")

    p = sub.add_parser("render", help="build a theme's assets (dark + light) and preview.html")
    p.add_argument("theme_dir", help="theme folder, e.g. themes/my-theme")
    p.add_argument("--profile", help="profile JSON (default: profile.json, else profile.example.json)")

    args = parser.parse_args(argv)

    # import lazily so `check` works even if a later module has a problem
    if args.command == "check":
        from .check_env import main as run
        return run()
    if args.command == "validate":
        from .validate_theme import main as run
        return run(args.paths)
    if args.command == "validate-svg":
        from .validate_svg import main as run
        return run(args.paths)
    if args.command == "render":
        from .render import main as run
        return run(args.theme_dir, args.profile)
    return 2


if __name__ == "__main__":
    sys.exit(main())
