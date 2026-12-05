"""GitSkin: describe any theme, get a themed GitHub profile."""

import os
from pathlib import Path

__version__ = "0.4.0"

# repository root (the folder that contains gitskin/, schema/, examples/ …)
ROOT = Path(__file__).resolve().parent.parent

# public GitHub repo of this tool; the live-stats Action checks it out (forks: set GITSKIN_UPSTREAM)
UPSTREAM = os.environ.get("GITSKIN_UPSTREAM", "shivraj-bhosale/levelupgithub")
