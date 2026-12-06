#!/usr/bin/env python3
"""Serve the Profile Workbench with local APIs.

Delegates to ``workbench_server`` (DER convert, APDU decode, ARR, coverage).
"""

from __future__ import annotations

import runpy
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main() -> int:
    runpy.run_path(str(HERE / "workbench_server.py"), run_name="__main__")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
