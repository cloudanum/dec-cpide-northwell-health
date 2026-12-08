#!/usr/bin/env python3
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parent
builder = root.parent / "_shared" / "build_nextlevel_video.py"
if not builder.is_file():
    raise SystemExit(f"Next-level walkthrough video builder not found: {builder}")
sys.exit(subprocess.call([sys.executable, str(builder), str(root)]))
