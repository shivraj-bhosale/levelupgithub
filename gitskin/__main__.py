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

    p = sub.add_parser("fetch-user", help="fill profile.json from your GitHub account (read-only, needs gh)")
    p.add_argument("--out", help="where to write (default: profile.json)")
    p.add_argument("--dry-run", action="store_true", help="show the result, write nothing")

    p = sub.add_parser("compose", help="write the profile README.md for a theme")
    p.add_argument("theme_dir")
    p.add_argument("--profile")

    p = sub.add_parser("preview", help="render README.md as your GitHub profile page (readme-preview.html)")
    p.add_argument("theme_dir")
    p.add_argument("--profile")
    p.add_argument("--offline", action="store_true", help="don't use GitHub's renderer")
    p.add_argument("--open", action="store_true", help="open the preview in your browser")

    p = sub.add_parser("build", help="render + compose + preview in one go")
    p.add_argument("theme_dir")
    p.add_argument("--profile")
    p.add_argument("--offline", action="store_true")
    p.add_argument("--open", action="store_true")

    p = sub.add_parser("extras", help="themed avatar + repo social-preview images and an upload guide")
    p.add_argument("theme_dir")
    p.add_argument("--profile")
    p.add_argument("--mode", choices=("dark", "light"), default="dark")
    p.add_argument("--no-png", action="store_true", help="only write SVGs (no headless browser)")

    p = sub.add_parser("apply",help="publish a theme to your GitHub profile (dry run unless --yes)")
    p.add_argument("theme_dir")
    p.add_argument("--profile", help="profile JSON (default: profile.json)")
    p.add_argument("--yes", action="store_true", help="really publish (after backing up)")
    p.add_argument("--live-stats", action="store_true", help="also add a daily GitHub Action that refreshes the stats card")

    p = sub.add_parser("live-stats", help="re-render the stats card from public GitHub data (used by the Action)")
    p.add_argument("theme_file", help="theme.json")
    p.add_argument("--login", required=True)
    p.add_argument("--out", default="assets", help="folder for stats-dark.svg / stats-light.svg")

    p = sub.add_parser("revert", help="undo the last apply from its backup (dry run unless --yes)")
    p.add_argument("--backup", help="backup folder (default: the latest applied one)")
    p.add_argument("--yes", action="store_true", help="really restore")
    p.add_argument("--force", action="store_true", help="restore even if you edited things after applying")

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
    if args.command == "fetch-user":
        from .fetch_user import main as run
        return run(args.out, args.dry_run)
    if args.command == "compose":
        from .compose import main as run
        return run(args.theme_dir, args.profile)
    if args.command == "preview":
        from .preview import main as run
        return run(args.theme_dir, args.profile, args.offline, args.open)
    if args.command == "build":
        from .compose import main as compose
        from .preview import main as preview
        from .render import main as render
        for step in (lambda: render(args.theme_dir, args.profile),
                     lambda: compose(args.theme_dir, args.profile),
                     lambda: preview(args.theme_dir, args.profile, args.offline, args.open)):
            code = step()
            print()
            if code:
                return code
        return 0
    if args.command == "extras":
        from .extras import main as run
        return run(args.theme_dir, args.profile, args.mode, not args.no_png)
    if args.command == "apply":
        from .apply import main as run
        return run(args.theme_dir, args.profile, args.yes, args.live_stats)
    if args.command == "live-stats":
        from .live_stats import main as run
        return run(args.theme_file, args.login, args.out)
    if args.command == "revert":
        from .revert import main as run
        return run(args.backup, args.yes, args.force)
    return 2


if __name__ == "__main__":
    sys.exit(main())
