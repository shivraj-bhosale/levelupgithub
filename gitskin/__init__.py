"""GitSkin: describe any theme, get a themed GitHub profile."""

import os
from pathlib import Path

__version__ = "1.0.1"

# repository root (the folder that contains gitskin/, schema/, examples/ …)
ROOT = Path(__file__).resolve().parent.parent

# where YOUR files live: profile.json and backups/ (themes/ paths are given on the command line).
# Same as ROOT when you work inside this repo; the plugin launcher (gitskin.py) points it at
# the folder you run Claude Code in, so updates to the plugin never touch your data.
HOME = Path(os.environ.get("GITSKIN_HOME") or ROOT).resolve()

# public GitHub repo of this tool; the live-stats Action checks it out (forks: set GITSKIN_UPSTREAM)
UPSTREAM = os.environ.get("GITSKIN_UPSTREAM", "shivraj-bhosale/levelupgithub")
