#!/usr/bin/env python3
"""Build Lab 04 Next-Level 1920x980 @ 30fps Walkthrough Video."""
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parent
builder = root.parent / "_shared" / "build_nextlevel_video.py"
sys.exit(subprocess.call([sys.executable, str(builder), str(root)]))
