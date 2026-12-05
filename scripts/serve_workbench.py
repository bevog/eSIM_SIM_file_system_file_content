#!/usr/bin/env python3
"""Serve the Profile Workbench (viewer/) on http://127.0.0.1:8000/."""

from __future__ import annotations

import argparse
import functools
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VIEWER = ROOT / "viewer"


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=8000)
    args = p.parse_args()
    handler = functools.partial(SimpleHTTPRequestHandler, directory=str(VIEWER))
    httpd = ThreadingHTTPServer((args.host, args.port), handler)
    print(f"Profile Workbench: http://{args.host}:{args.port}/")
    print(f"Serving {VIEWER}")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
