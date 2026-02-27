"""Configuration for commitment tracker."""

import os
from pathlib import Path

DATA_DIR = Path(os.path.expanduser("~/.commitctl"))
DB_PATH = DATA_DIR / "tracker.db"
