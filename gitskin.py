"""Run GitSkin from any folder:  python path/to/gitskin.py <command> ...

Used by the Claude Code plugin (python "${CLAUDE_PLUGIN_ROOT}/gitskin.py" ...). Your files —
profile.json, themes/, backups/ — stay in the folder you run it from (GITSKIN_HOME), never
inside the plugin, so plugin updates can't touch them. Inside this repo it's the same as
`python -m gitskin`.
"""

import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
os.environ.setdefault("GITSKIN_HOME", os.getcwd())

from gitskin.__main__ import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
