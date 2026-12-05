#!/usr/bin/env python3
"""Launcher for the merged TS.48 eSIM Profile Inspector CLI."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "inspector" / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from cli import cli  # noqa: E402


if __name__ == "__main__":
    cli()
