#!/usr/bin/env python3
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parent
builder = root.parent / "_shared" / "build_nextlevel_video.py"
subprocess.run([sys.executable, str(builder), str(root), *sys.argv[1:]], check=True)
