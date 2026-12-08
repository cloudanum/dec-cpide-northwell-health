#!/usr/bin/env python3
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
BUILDER = (ROOT.parent / "_shared" / "build_nextlevel_video.py").resolve()

if not BUILDER.is_file():
    raise SystemExit(f"Next-level walkthrough builder not found: {BUILDER}")

args = [sys.executable, str(BUILDER), str(ROOT), *sys.argv[1:]]
subprocess.run(args, check=True)
