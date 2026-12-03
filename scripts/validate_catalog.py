#!/usr/bin/env python3
"""Integrity checks for PI Annex A catalog definitions and expanded rows."""

from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from access_rules import FULL_RULES, IOT_RULES  # noqa: E402
from catalog_definitions import CATALOG  # noqa: E402
from content_layout_core import LAYOUTS  # noqa: E402


REQUIRED_KEYS = {
    "fid",
    "name",
    "mapping",
    "ftype",
    "ar",
    "template",
    "pe",
    "created",
    "source",
    "family",
}


def validate_raw(catalog=CATALOG) -> list[str]:
    issues: list[str] = []
    seen_keys: Counter[tuple] = Counter()

    for i, e in enumerate(catalog):
        missing = REQUIRED_KEYS - set(e)
        if missing:
            issues.append(f"row[{i}] {e.get('fid','?')} missing keys: {sorted(missing)}")

        family = e.get("family", "Full")
        ar = e.get("ar")
        table = IOT_RULES if family == "IoT Minimal" else FULL_RULES
        if ar not in table:
            issues.append(
                f"{e.get('mapping')} ({e.get('name')}): access rule {ar} not in {family} table"
            )

        ft = e.get("ftype", "")
        if ft in ("LF", "CY"):
            if not e.get("nb_rec"):
                issues.append(f"{e.get('mapping')}: {ft} missing nb_rec")
            if not e.get("rec_size"):
                issues.append(f"{e.get('mapping')}: {ft} missing rec_size")
        if ft == "TR" and e.get("file_size") in (None, ""):
            issues.append(f"{e.get('mapping')}: TR missing file_size")

        key = (family, e.get("mapping"), e.get("name"))
        seen_keys[key] += 1

    for key, n in sorted(seen_keys.items()):
        if n > 1:
            issues.append(f"duplicate mapping/name {key}: {n} times")

    return issues


def validate_layouts() -> list[str]:
    issues: list[str] = []
    catalog_fids = {str(e.get("fid", "")).split("-")[0] for e in CATALOG}
    # Reference rows (FCP tag glossary) are intentionally not file entries.
    allowlist = {"FCP"}
    for fid, name, *_rest in LAYOUTS:
        if fid in allowlist:
            continue
        if fid not in catalog_fids and not any(
            e.get("name") == name for e in CATALOG
        ):
            if not any(str(e.get("fid", "")).startswith(fid) for e in CATALOG):
                issues.append(f"layout orphan: {fid} {name} not found in catalog FIDs")
    return issues


def main() -> int:
    issues = validate_raw() + validate_layouts()
    if not issues:
        print(f"OK — {len(CATALOG)} catalog entries, {len(LAYOUTS)} layout rows")
        return 0
    print(f"{len(issues)} issue(s):")
    for msg in issues:
        print(f"  - {msg}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
