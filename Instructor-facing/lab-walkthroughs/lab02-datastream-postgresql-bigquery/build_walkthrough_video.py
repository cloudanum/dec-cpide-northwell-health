#!/usr/bin/env python3
from pathlib import Path
import runpy
import sys

root = Path(__file__).resolve().parent
builder = str((root.parent / "_shared" / "build_nextlevel_video.py").resolve())
sys.argv = [builder, str(root)]
runpy.run_path(builder, run_name="__main__")
