#!/usr/bin/env python3
"""Generate hierarchical Markdown index from expanded catalog rows."""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path


def _node_label(row: dict) -> str:
    fid = row.get("FID", "")
    name = row.get("File_Name", "")
    ftype = row.get("File_Type", "")
    base = f"`{fid}` {name}".strip()
    if ftype in ("MF", "DF", "ADF"):
        return f"**{base}** ({ftype})"
    return f"{base} — {ftype}"


def build_tree(rows: list[dict], family: str = "Full") -> dict:
    """Build nested dict keyed by path segments for one profile family."""
    root: dict = {}
    for r in rows:
        if r.get("Profile_Family") != family:
            continue
        mapping = r.get("File_Mapping") or ""
        if not mapping:
            continue
        parts = mapping.split("/")
        node = root
        for part in parts[:-1]:
            node = node.setdefault(part, {"__children__": {}, "__rows__": []})
            node = node["__children__"]
        leaf_key = parts[-1]
        leaf = node.setdefault(leaf_key, {"__children__": {}, "__rows__": []})
        leaf["__rows__"].append(r)
    return root


def _render_node(key: str, node: dict, lines: list[str], depth: int) -> None:
    rows = node.get("__rows__", [])
    children = node.get("__children__", {})
    indent = "  " * depth

    if rows:
        # Prefer DF/ADF/MF label if present among duplicates (shouldn't happen)
        label_row = rows[0]
        for r in rows:
            if r.get("File_Category") in ("MF", "DF", "ADF"):
                label_row = r
                break
        lines.append(f"{indent}- {_node_label(label_row)}")
        # EF siblings listed only when this node is a container with children,
        # or when listing leaf EFs under a parent (handled via children walk).
        if not children and label_row.get("File_Category") == "EF":
            return
        # Additional non-container rows with same key (rare)
        for r in rows[1:]:
            if r is label_row:
                continue
            lines.append(f"{indent}  - {_node_label(r)}")
    else:
        lines.append(f"{indent}- `{key}`")

    # FID / path-segment order; keep non-hex ADF labels after numeric FIDs.
    def sort_key(item):
        k, _n = item
        hexish = all(c in "0123456789abcdefABCDEF-" for c in k)
        return (0 if hexish else 1, k)

    for child_key, child in sorted(children.items(), key=sort_key):
        _render_node(child_key, child, lines, depth + 1)


def render_markdown(rows: list[dict]) -> str:
    lines = [
        "# eSIM Profile File System — Hierarchical Index",
        "",
        "Auto-generated from PI V3.4.1 Annex A templates (see Excel `File_Catalog` for full attributes).",
        "",
        "Regenerate: `python3 scripts/build_excel.py`",
        "",
    ]

    # Full profile tree rooted at MF
    lines.append("## Full profile (`Profile_Family = Full`)")
    lines.append("")
    tree = build_tree(rows, "Full")
    if "3F00" in tree:
        _render_node("3F00", tree["3F00"], lines, 0)
    else:
        for key, node in sorted(tree.items()):
            _render_node(key, node, lines, 0)

    lines.append("")
    lines.append("## IoT Minimal")
    lines.append("")
    iot = build_tree(rows, "IoT Minimal")
    if iot:
        for key, node in sorted(iot.items()):
            _render_node(key, node, lines, 0)
    else:
        lines.append("_No IoT Minimal rows._")

    lines.append("")
    lines.append("## Counts by template")
    lines.append("")
    by_tmpl: dict[str, int] = defaultdict(int)
    for r in rows:
        by_tmpl[f"{r.get('Profile_Family')} / {r.get('Template_Name')}"] += 1
    lines.append("| Profile family / Template | Files |")
    lines.append("|---------------------------|------:|")
    for k in sorted(by_tmpl):
        lines.append(f"| {k} | {by_tmpl[k]} |")
    lines.append("")
    lines.append("## Full detail")
    lines.append("")
    lines.append("Open `eSIM_Profile_File_System_Catalog.xlsx` → sheet **File_Catalog**,")
    lines.append("or browse `viewer/index.html`.")
    lines.append("")
    return "\n".join(lines)


def write_hierarchy(rows: list[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_markdown(rows), encoding="utf-8")
