#!/usr/bin/env python3
"""Run ZENITH Novel from the skill folder: no installation or third-party package needed."""
import os
from pathlib import Path
import sys

if sys.version_info < (3, 10):
    raise SystemExit("zenith-novel: Python 3.10 or newer is required")
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
for stream in (sys.stdout, sys.stderr):
    if hasattr(stream, "reconfigure"):
        stream.reconfigure(encoding="utf-8")

from zenith_novel.cli import main  # noqa: E402

if __name__ == "__main__":
    try:
        code = main()
        sys.stdout.flush()
    except BrokenPipeError:
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        code = 0
    raise SystemExit(code)
