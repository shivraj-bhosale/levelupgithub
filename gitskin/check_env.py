"""Check that everything GitSkin needs is installed and set up.

    python -m gitskin check

It only READS information; it never changes anything on your machine or GitHub.
"""

import re
import shutil
import subprocess
import sys

_levels: list[str] = []


def _run(*args: str) -> tuple[bool, str]:
    """Run a tool (argument list, no shell) and return (ok, combined output)."""
    exe = shutil.which(args[0])
    if not exe:
        return False, ""
    try:
        r = subprocess.run([exe, *args[1:]], capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=30)
    except (OSError, subprocess.TimeoutExpired) as e:
        return False, str(e)
    return r.returncode == 0, (r.stdout + r.stderr).strip()


def _report(level: str, name: str, detail: str = "", fix: str = "") -> None:
    _levels.append(level)
    icon = {"ok": "✔", "warn": "!", "fail": "✖"}[level]
    print(f"{icon} {name}{' — ' + detail if detail else ''}")
    if fix and level != "ok":
        print(f"    how to fix: {fix}")


def main() -> int:
    _levels.clear()
    print("\nGitSkin environment check\n")

    # 1. Python 3.10+
    v = sys.version_info
    if v >= (3, 10):
        _report("ok", "Python", f"{v.major}.{v.minor}.{v.micro}")
    else:
        _report("fail", "Python", f"{v.major}.{v.minor} (need 3.10+)", "install from https://www.python.org/downloads/")

    # 2. Git
    ok, out = _run("git", "--version")
    _report("ok", "Git", out) if ok else _report("fail", "Git", "not found", "install from https://git-scm.com")

    # 3. GitHub CLI
    ok, out = _run("gh", "--version")
    if not ok:
        _report("fail", "GitHub CLI (gh)", "not found", "winget install --id GitHub.cli   (then open a NEW terminal)")
    else:
        _report("ok", "GitHub CLI (gh)", out.splitlines()[0])

        # 4. Logged in?
        ok, auth = _run("gh", "auth", "status")
        if not ok:
            _report("fail", "GitHub login", "not logged in", "gh auth login   (choose GitHub.com → HTTPS → login with browser)")
        else:
            _, login = _run("gh", "api", "user", "--jq", ".login")
            _report("ok", "GitHub login", f"@{login}")

            # 5. Token scopes: "repo" to push the README, "user" to update bio (later phases)
            m = re.search(r"Token scopes:\s*(.*)", auth, re.I)
            scopes = [s.strip().strip("'") for s in m.group(1).split(",")] if m else []
            if "repo" in scopes:
                _report("ok", 'Scope "repo"', "can push your profile README")
            else:
                _report("fail", 'Scope "repo"', "missing", "gh auth refresh -s repo")
            if "user" in scopes:
                _report("ok", 'Scope "user"', "can update bio/status")
            else:
                _report("warn", 'Scope "user"', "missing (needed from Phase 4)", "gh auth refresh -s user")

            # 6. Profile repo <login>/<login>
            ok, repo = _run("gh", "api", f"repos/{login}/{login}", "--jq", ".full_name")
            if ok:
                _report("ok", "Profile repo", repo)
            else:
                _report("warn", "Profile repo", f"{login}/{login} not found (needed from Phase 4)",
                        f'create a PUBLIC repo named exactly "{login}" with a README: gh repo create {login} --public --add-readme')

    # 7. Claude Code (CLI is optional — the desktop app works too)
    ok, out = _run("claude", "--version")
    if ok:
        _report("ok", "Claude Code CLI", out.splitlines()[0])
    else:
        _report("warn", "Claude Code CLI", "not on PATH (fine if you use the Claude desktop app)",
                "optional: see https://claude.com/claude-code")

    fails, warns = _levels.count("fail"), _levels.count("warn")
    print(f"\n{'✖' if fails else '✔'} {fails} problem(s), {warns} warning(s)\n")
    return 1 if fails else 0
