#!/usr/bin/env python3
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parent
builder = root.parent / "_shared" / "build_nextlevel_video.py"
cmd = [sys.executable, str(builder), str(root)] + sys.argv[1:]
subprocess.run(cmd, check=True)
