#!/usr/bin/env python3
"""Build eSIM Profile File System Catalog Excel from PI V3.4.1 definitions + TS.48."""

from __future__ import annotations

import csv
import json
import os
import sys
from collections import Counter
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill, Border, Side
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from access_rules import FULL_RULES, IOT_RULES, expand_rule  # noqa: E402
from catalog_definitions import CATALOG  # noqa: E402
from content_layout_core import LAYOUTS, COLUMNS as LAYOUT_COLS  # noqa: E402
from hierarchy_docs import write_hierarchy  # noqa: E402
from validate_catalog import validate_raw  # noqa: E402

OUT_XLSX = ROOT / "eSIM_Profile_File_System_Catalog.xlsx"
DATA = ROOT / "data"
DOCS = ROOT / "docs"
VIEWER = ROOT / "viewer"
ASN1_JSON = DATA / "asn1_pe_files.json"
TS48_CSV = DATA / "ts48_files.csv"
TS48_FILENAME = "TS.48 v7.0 eSIM_GTP_Profile_Structure.xlsx"


def resolve_ts48_path() -> Path | None:
    """Locate the TS.48 workbook via env, sibling repos, or legacy Windows path."""
    candidates: list[Path] = []
    env = os.environ.get("ESIM_TS48_XLSX") or os.environ.get("TS48_XLSX")
    if env:
        candidates.append(Path(env))
    candidates.extend(
        [
            ROOT / "vendor" / TS48_FILENAME,
            Path("/tmp/sibling/eSIM_DER_parsing") / TS48_FILENAME,
            ROOT.parent / "eSIM_DER_parsing" / TS48_FILENAME,
            Path.home() / "git_projects" / "eSIM_DER_parsing" / TS48_FILENAME,
            Path(r"F:\git_projects\eSIM_DER_parsing") / TS48_FILENAME,
        ]
    )
    for p in candidates:
        try:
            if p.is_file():
                return p
        except OSError:
            continue
    return None


TS48_PATH = resolve_ts48_path()

HEADER_FILL = PatternFill("solid", fgColor="1F4E79")
HEADER_FONT = Font(color="FFFFFF", bold=True, name="Calibri", size=11)
THIN = Border(
    left=Side(style="thin", color="B0B0B0"),
    right=Side(style="thin", color="B0B0B0"),
    top=Side(style="thin", color="B0B0B0"),
    bottom=Side(style="thin", color="B0B0B0"),
)
Y_FILL = PatternFill("solid", fgColor="C6EFCE")
N_FILL = PatternFill("solid", fgColor="FFC7CE")
OPT_FILL = PatternFill("solid", fgColor="FFEB9C")


def _ftype_cn(ft: str) -> str:
    m = {
        "MF": "MF",
        "DF": "DF",
        "ADF": "ADF",
        "TR": "Transparent",
        "LF": "Linear Fixed",
        "CY": "Cyclic",
        "BER-TLV": "BER-TLV",
    }
    return m.get(ft, ft)


def _tag_len(e: dict) -> str:
    ft = e.get("ftype", "")
    if ft in ("LF", "CY"):
        return str(e.get("rec_size") or "")
    if ft == "BER-TLV":
        return "N/A"
    if ft == "TR":
        return "N/A"
    return ""


def _file_len(e: dict) -> str:
    ft = e.get("ftype", "")
    if ft in ("MF", "DF", "ADF"):
        return ""
    if ft in ("TR", "BER-TLV"):
        return str(e.get("file_size") or "")
    if ft in ("LF", "CY"):
        nb, rs = e.get("nb_rec"), e.get("rec_size")
        try:
            if nb not in (None, "", "X", "N/A", "See NOTE") and rs not in (
                None,
                "",
                "X",
                "N/A",
            ):
                return str(int(nb) * int(rs))
        except (TypeError, ValueError):
            pass
        if e.get("file_size"):
            return str(e["file_size"])
        return ""
    return str(e.get("file_size") or "")


def _file_display(e: dict) -> str:
    return f"{e.get('fid', '')} {e.get('name', '')}".strip()


PRIMARY = [
    "File",
    "File_Type",
    "Number_of_Records",
    "Record_Length",
    "File_Length",
    "AC_Deactivate",
    "AC_Activate",
    "File_Mapping",
    "Phonebook_File_Type",
]

EXTRA = [
    "FID",
    "File_Name",
    "ASN1_Field",
    "Parent_Path",
    "File_Category",
    "SFI",
    "Shareable",
    "Rec_Size",
    "Body_Size",
    "Access_Rule_No",
    "AC_Read",
    "AC_Update",
    "AC_Increase",
    "AC_Delete",
    "AC_Resize",
    "Content_Required",
    "Default_Value",
    "Default_Pattern_Type",
    "High_Update_Activity",
    "Not_RW_When_Deactivated",
    "Associated_Service",
    "Template_Name",
    "Template_OID",
    "Template_Version",
    "Created_By_Default",
    "PE_Type",
    "Parameters_Required",
    "LCSI_Default",
    "Security_Attr_Ref",
    "Standard_Source",
    "Content_Notes",
    "Has_Core_Layout",
    "Profile_Family",
]


def expand_entry(e: dict, core_fids: set[str]) -> dict:
    family = e.get("family", "Full")
    rule = expand_rule(e.get("ar"), family if family == "IoT Minimal" else "Full")
    ft = e.get("ftype", "")
    cat = "EF"
    if ft in ("MF", "DF", "ADF"):
        cat = ft
    tag_len = _tag_len(e)
    file_len = _file_len(e)
    deact = rule.get("deactivate", "")
    act = rule.get("activate", "")
    # DF rule 14: use deactivate/activate from DF rule
    if ft in ("MF", "DF", "ADF") and e.get("ar") in (14, 7):
        deact = rule.get("deactivate", deact)
        act = rule.get("activate", act)

    pattern = ""
    dflt = e.get("default") or ""
    if "Repeat" in dflt:
        pattern = "repeat"
    elif dflt in ("",) and e.get("content_req") == "Y":
        pattern = "non-pattern / profile-specific"
    elif "platform" in dflt.lower() if dflt else False:
        pattern = "platform-dependent"
    elif "Header" in dflt or "header" in dflt:
        pattern = "header-derived"
    elif dflt:
        pattern = "pattern"
    else:
        pattern = ""

    sec_ref = ""
    if cat == "EF":
        if e.get("mapping", "").startswith("3F00/") and e.get("mapping", "").count("/") == 1:
            sec_ref = "2F06 + ARR record"
        elif "ADF" in e.get("mapping", "") or "7FF1" in e.get("mapping", ""):
            sec_ref = "6F06 (or link) + ARR record"
        else:
            sec_ref = "parent ARR + record"

    fid_key = str(e.get("fid", "")).split("-")[0]
    has_layout = "Y" if fid_key in core_fids or e.get("name", "") in {
        x[1] for x in LAYOUTS
    } else "N"

    return {
        "File": _file_display(e),
        "File_Type": _ftype_cn(ft),
        "Number_of_Records": e.get("nb_rec", ""),
        "Record_Length": tag_len,
        "File_Length": file_len,
        "AC_Deactivate": deact,
        "AC_Activate": act,
        "File_Mapping": e.get("mapping", ""),
        "Phonebook_File_Type": e.get("pb_type", ""),
        "FID": e.get("fid", ""),
        "File_Name": e.get("name", ""),
        "ASN1_Field": e.get("asn1", ""),
        "Parent_Path": "/".join(e.get("mapping", "").split("/")[:-1])
        if "/" in e.get("mapping", "")
        else "",
        "File_Category": cat,
        "SFI": e.get("sfi", ""),
        "Shareable": "Y",
        "Rec_Size": e.get("rec_size", "") if ft in ("LF", "CY") else "",
        "Body_Size": file_len,
        "Access_Rule_No": e.get("ar", ""),
        "AC_Read": rule.get("read", ""),
        "AC_Update": rule.get("update", ""),
        "AC_Increase": rule.get("increase", ""),
        "AC_Delete": rule.get("delete", ""),
        "AC_Resize": "",
        "Content_Required": e.get("content_req", ""),
        "Default_Value": dflt,
        "Default_Pattern_Type": pattern,
        "High_Update_Activity": e.get("high_upd", "N"),
        "Not_RW_When_Deactivated": "Y",
        "Associated_Service": e.get("svc", ""),
        "Template_Name": e.get("template", ""),
        "Template_OID": e.get("oid", ""),
        "Template_Version": e.get("tmpl_ver", ""),
        "Created_By_Default": e.get("created", ""),
        "PE_Type": e.get("pe", ""),
        "Parameters_Required": e.get("params", ""),
        "LCSI_Default": "05 (activated)",
        "Security_Attr_Ref": sec_ref,
        "Standard_Source": e.get("source", ""),
        "Content_Notes": e.get("notes", ""),
        "Has_Core_Layout": has_layout,
        "Profile_Family": family,
    }


def style_header(ws, ncols: int):
    for col in range(1, ncols + 1):
        cell = ws.cell(1, col)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
        cell.border = THIN
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions


def autosize(ws, max_width=48):
    for col in ws.columns:
        letter = get_column_letter(col[0].column)
        length = 0
        for cell in col[:80]:
            if cell.value is not None:
                length = max(length, min(len(str(cell.value)), max_width))
        ws.column_dimensions[letter].width = max(10, length + 2)


def write_sheet(wb, title, headers, rows, color_cols=None):
    ws = wb.create_sheet(title)
    for i, h in enumerate(headers, 1):
        ws.cell(1, i, h)
    style_header(ws, len(headers))
    for ri, row in enumerate(rows, 2):
        for ci, h in enumerate(headers, 1):
            val = row.get(h, "") if isinstance(row, dict) else (row[ci - 1] if ci - 1 < len(row) else "")
            cell = ws.cell(ri, ci, val)
            cell.border = THIN
            cell.alignment = Alignment(wrap_text=False, vertical="center")
            if color_cols and h in color_cols and str(val).upper() in ("Y", "N"):
                cell.fill = Y_FILL if str(val).upper() == "Y" else N_FILL
    autosize(ws)
    return ws


def build_catalog_rows():
    core_fids = {str(x[0]) for x in LAYOUTS}
    return [expand_entry(e, core_fids) for e in CATALOG]


def build_access_rows():
    rows = []
    for family, table in (("Full", FULL_RULES), ("IoT Minimal", IOT_RULES)):
        for no, r in sorted(table.items()):
            rows.append(
                {
                    "Rule_No": no,
                    "Profile_Family": family,
                    "Read": r.get("read", ""),
                    "Update": r.get("update", ""),
                    "Increase": r.get("increase", ""),
                    "Activate": r.get("activate", ""),
                    "Deactivate": r.get("deactivate", ""),
                    "Delete": r.get("delete", ""),
                    "Delete_Self": r.get("delete_self", ""),
                    "Terminate": r.get("terminate", ""),
                    "Create_DF": r.get("create_df", ""),
                    "Create_EF": r.get("create_ef", ""),
                    "ARR_Record_Hex": r.get("arr_hex", ""),
                    "Notes": r.get("notes", ""),
                }
            )
    return rows


def build_layout_rows():
    rows = []
    for t in LAYOUTS:
        rows.append(dict(zip(LAYOUT_COLS, t)))
    return rows


def build_fcp_rows():
    return [
        {"Topic": "File structures", "Detail": "Transparent, Linear fixed, Cyclic, BER-TLV, DF, MF, ADF", "Source": "ETSI TS 102 221"},
        {"Topic": "File Descriptor byte", "Detail": "Coding of structure, shareable bit, record length indication — encoded per TS 102 222 in PI Fcp.fileDescriptor", "Source": "TS 102 221 / 102 222"},
        {"Topic": "Shareable default (PI templates)", "Detail": "All template files shareable by default", "Source": "PI 3.4.1 §9.1"},
        {"Topic": "Update activity default", "Detail": "Low unless listed as high-update in Annex A notes", "Source": "PI 3.4.1 §9.1"},
        {"Topic": "Not RW when deactivated", "Detail": "Default Special File Information attribute set for all template files", "Source": "PI 3.4.1 §9.1"},
        {"Topic": "LCSI default", "Detail": "05'H activated", "Source": "PI ASN.1 Fcp.lcsi"},
        {"Topic": "ARR under MF/ADF", "Detail": "2F06 for MF-level; 6F06 under ADF (or linkPath)", "Source": "PI Fcp notes"},
        {"Topic": "SFI", "Detail": "If template has no SFI, eUICC sets SFI not supported; GFM may derive from FID", "Source": "PI §9.1 / Fcp.shortEFID"},
        {"Topic": "File type CHOICE", "Detail": "doNotCreate | fileDescriptor + fillFileOffset + fillFileContent", "Source": "PI ASN.1 File"},
        {"Topic": "FCP tag 82", "Detail": "fileDescriptor", "Source": "TS 102 221"},
        {"Topic": "FCP tag 83", "Detail": "fileID (2 bytes); temporary FID for ADF during install", "Source": "TS 102 221 / PI"},
        {"Topic": "FCP tag 84", "Detail": "dfName / AID for ADF", "Source": "TS 102 221"},
        {"Topic": "FCP tag 8A", "Detail": "life cycle status integer (lcsi)", "Source": "TS 102 221"},
        {"Topic": "FCP tag 8B", "Detail": "security attributes referenced (ARR)", "Source": "TS 102 221"},
        {"Topic": "FCP tag 80", "Detail": "efFileSize", "Source": "TS 102 221"},
        {"Topic": "FCP tag 88", "Detail": "shortEFID / SFI", "Source": "TS 102 221"},
        {"Topic": "PIN status template", "Detail": "Mandatory for DF/ADF in PI templates", "Source": "PI Fcp.pinStatusTemplateDO"},
        {"Topic": "Generic File Management", "Detail": "PE-GenericFileManagement: filePath + createFCP + fill", "Source": "PI §8.3.5"},
    ]


def build_template_index(catalog_rows):
    seen = {}
    for r in catalog_rows:
        key = (r["Template_Name"], r["Template_OID"], r["PE_Type"], r["Created_By_Default"], r["Profile_Family"])
        seen[key] = seen.get(key, 0) + 1
    rows = []
    for (name, oid, pe, created, family), cnt in sorted(seen.items(), key=lambda x: x[0][0]):
        rows.append(
            {
                "Template": name,
                "OID": oid,
                "Created_By_Default": created,
                "PE": pe,
                "Profile_Family": family,
                "File_Count": cnt,
            }
        )
    return rows


def build_pe_asn1_map():
    if not ASN1_JSON.exists():
        return []
    data = json.loads(ASN1_JSON.read_text(encoding="utf-8"))
    rows = []
    for pe, files in data.items():
        if pe in ("PE-GenericFileManagement", "PE-PINCodes"):
            continue
        for f in files:
            rows.append(
                {
                    "PE_Type": pe,
                    "ASN1_Field": f["field"],
                    "Optional": "Y" if f.get("optional") else "N",
                }
            )
    return rows


def _load_ts48_from_csv() -> list[dict]:
    if not TS48_CSV.exists():
        return []
    with TS48_CSV.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def import_ts48():
    """Import TS.48 example files. Prefer live workbook; fall back to committed CSV."""
    if TS48_PATH is None:
        rows = _load_ts48_from_csv()
        if rows:
            print(f"TS.48 workbook not found — using cached {TS48_CSV.name} ({len(rows)} rows)")
        else:
            print("TS.48 workbook not found and no cached CSV — skipping TS48 sheets")
        return rows, []

    from openpyxl import load_workbook

    print(f"Loading TS.48 from {TS48_PATH}")
    wb = load_workbook(TS48_PATH, data_only=True)
    files_ws = wb["Files Definition"]
    headers = [c.value for c in files_ws[3]]
    # normalize headers
    headers = [h if h else f"Col{i}" for i, h in enumerate(headers, 1)]
    rows = []
    last_fid = ""
    for row in files_ws.iter_rows(min_row=5, values_only=True):
        if not any(row):
            continue
        d = {}
        for i, h in enumerate(headers):
            d[h] = row[i] if i < len(row) else None
        if d.get("File Id"):
            last_fid = str(d["File Id"])
        d["Matches_Catalog_FID"] = last_fid
        rows.append(d)

    extra = []
    for sheet_name in ("Codes Definition", "NAAs Auth. Parameters ", "RFM-RAM-SD Definition"):
        if sheet_name not in wb.sheetnames:
            continue
        ws = wb[sheet_name]
        data = list(ws.iter_rows(values_only=True))
        if not data:
            continue
        max_c = max(len(r) for r in data)
        hdr = [f"C{i}" for i in range(1, max_c + 1)]
        for r in data:
            extra.append({"Sheet": sheet_name, **{hdr[i]: (r[i] if i < len(r) else None) for i in range(max_c)}})
    return rows, extra


def build_summary_rows(catalog_rows: list[dict]) -> list[dict]:
    by_family = Counter(r["Profile_Family"] for r in catalog_rows)
    by_type = Counter(r["File_Type"] for r in catalog_rows)
    by_tmpl = Counter(
        (r["Profile_Family"], r["Template_Name"], r["PE_Type"]) for r in catalog_rows
    )
    layout_y = sum(1 for r in catalog_rows if r.get("Has_Core_Layout") == "Y")
    rows = [
        {"Metric": "Total files", "Value": len(catalog_rows), "Detail": ""},
        {
            "Metric": "With core byte layout",
            "Value": layout_y,
            "Detail": f"{layout_y}/{len(catalog_rows)}",
        },
    ]
    for fam, n in sorted(by_family.items()):
        rows.append({"Metric": f"Family: {fam}", "Value": n, "Detail": ""})
    for ft, n in sorted(by_type.items(), key=lambda x: (-x[1], x[0])):
        rows.append({"Metric": f"Type: {ft}", "Value": n, "Detail": ""})
    for (fam, tmpl, pe), n in sorted(by_tmpl.items()):
        rows.append(
            {
                "Metric": f"Template: {tmpl}",
                "Value": n,
                "Detail": f"{fam} / {pe}",
            }
        )
    return rows


def build_fs_tree(catalog_rows: list[dict], family: str = "Full") -> dict:
    """Nested tree for Profile Explorer (COMPRION-style File System View)."""
    root: dict = {"id": "root", "label": family, "children": {}}

    def ensure(node: dict, key: str, row: dict | None = None) -> dict:
        children = node.setdefault("children", {})
        if key not in children:
            children[key] = {
                "id": key,
                "label": key,
                "row": None,
                "children": {},
            }
        if row is not None:
            children[key]["row"] = row
            children[key]["label"] = f"{row.get('FID', key)} {row.get('File_Name', '')}".strip()
            children[key]["category"] = row.get("File_Category", "")
            children[key]["ftype"] = row.get("File_Type", "")
        return children[key]

    for r in catalog_rows:
        if r.get("Profile_Family") != family:
            continue
        mapping = r.get("File_Mapping") or ""
        if not mapping:
            continue
        parts = mapping.split("/")
        node = root
        for part in parts[:-1]:
            node = ensure(node, part)
        ensure(node, parts[-1], r)

    def freeze(node: dict) -> dict:
        kids = node.get("children") or {}

        def kid_sort(item):
            k, n = item
            hexish = all(c in "0123456789abcdefABCDEF-" for c in k)
            return (0 if hexish else 1, k)

        return {
            "id": node.get("id"),
            "label": node.get("label"),
            "category": node.get("category", ""),
            "ftype": node.get("ftype", ""),
            "row": node.get("row"),
            "children": [freeze(kids[k]) for k, _ in sorted(kids.items(), key=kid_sort)],
        }

    return freeze(root)


def build_pe_view(catalog_rows: list[dict]) -> list[dict]:
    """Profile Element View: group catalog files by PE (ePC-style)."""
    asn = {}
    if ASN1_JSON.exists():
        asn = json.loads(ASN1_JSON.read_text(encoding="utf-8"))

    by_pe: dict[str, list[dict]] = {}
    for r in catalog_rows:
        pe = r.get("PE_Type") or "Unknown"
        by_pe.setdefault(pe, []).append(r)

    rows = []
    for pe in sorted(by_pe):
        files = by_pe[pe]
        asn_fields = asn.get(pe, []) if pe in asn else []
        # also try PE without PE- prefix variants already exact
        templates = sorted({f.get("Template_Name", "") for f in files if f.get("Template_Name")})
        families = sorted({f.get("Profile_Family", "") for f in files})
        created = sum(1 for f in files if f.get("Created_By_Default") == "Y")
        content_req = sum(1 for f in files if f.get("Content_Required") == "Y")
        rows.append(
            {
                "pe": pe,
                "file_count": len(files),
                "templates": templates,
                "families": families,
                "created_by_default": created,
                "content_required": content_req,
                "asn1_fields": asn_fields,
                "oid": next((f.get("Template_OID") for f in files if f.get("Template_OID")), ""),
                "files": [
                    {
                        "FID": f.get("FID"),
                        "File_Name": f.get("File_Name"),
                        "File_Mapping": f.get("File_Mapping"),
                        "File_Type": f.get("File_Type"),
                        "ASN1_Field": f.get("ASN1_Field"),
                        "Created_By_Default": f.get("Created_By_Default"),
                        "Content_Required": f.get("Content_Required"),
                        "Profile_Family": f.get("Profile_Family"),
                    }
                    for f in files
                ],
            }
        )
    return rows


def build_application_view(catalog_rows: list[dict], ts48_ref: dict) -> list[dict]:
    """Application View: NAA / ADF summary (ePC-style)."""
    apps_ref = (ts48_ref or {}).get("applications") or {}
    mapping = {
        "USIM": {"pe_prefix": "PE-USIM", "adf": "ADF_USIM", "aid_key": "USIM"},
        "ISIM": {"pe_prefix": "PE-ISIM", "adf": "ADF_ISIM", "aid_key": "ISIM"},
        "CSIM": {"pe_prefix": "PE-CSIM", "adf": "ADF_CSIM", "aid_key": "CSIM"},
        "SSIM": {"pe_prefix": "PE-SSIM", "adf": "ADF_SSIM", "aid_key": None},
        "IoT USIM": {"pe_prefix": "PE-IoT", "adf": "7FF1", "aid_key": "USIM"},
    }
    out = []
    for name, meta in mapping.items():
        files = [
            f
            for f in catalog_rows
            if f.get("PE_Type", "").startswith(meta["pe_prefix"])
            or meta["adf"] in (f.get("File_Mapping") or "")
            or f.get("File_Name") == meta["adf"]
        ]
        ref = apps_ref.get(meta["aid_key"] or "", {}) if meta["aid_key"] else {}
        out.append(
            {
                "name": name,
                "adf": meta["adf"],
                "pe_family": meta["pe_prefix"],
                "aid": ref.get("aid") or ref.get("aid_prefix") or "",
                "file_id": ref.get("file_id") or "",
                "description": ref.get("description") or name,
                "file_count": len(files),
                "mandatory": sum(1 for f in files if "OPT" not in (f.get("PE_Type") or "") and "Optional" not in (f.get("Template_Name") or "")),
                "optional": sum(1 for f in files if "OPT" in (f.get("PE_Type") or "") or "Optional" in (f.get("Template_Name") or "")),
                "sample_files": [
                    f"{f.get('FID')} {f.get('File_Name')}" for f in files[:12]
                ],
            }
        )
    # ISD-R synthetic row for Application View completeness
    out.insert(
        0,
        {
            "name": "ISD-R",
            "adf": "ISD-R",
            "pe_family": "eUICC OS",
            "aid": "A0000005591010FFFFFFFF8900000100",
            "file_id": "",
            "description": "Issuer Security Domain – Root (profile management)",
            "file_count": 0,
            "mandatory": 0,
            "optional": 0,
            "sample_files": [],
        },
    )
    return out


def sample_apdu_log() -> list[dict]:
    """Demo APDU Info View entries (eSIM Tracer–style offline sample)."""
    return [
        {
            "n": 1,
            "time": "14:17:31.012",
            "source": "Slot 0.0",
            "status": "9000",
            "ok": True,
            "command": "SELECT MF",
            "command_hex": "00A40004023F00",
            "response_hex": "620A8202782183023F008A0105",
            "decode": "SELECT (MF 3F00) → FCP",
        },
        {
            "n": 2,
            "time": "14:17:31.018",
            "source": "Slot 0.0",
            "status": "9000",
            "ok": True,
            "command": "SELECT EF_ICCID",
            "command_hex": "00A40004022FE2",
            "response_hex": "620882012183022FE2",
            "decode": "SELECT (3F00/2FE2 EF_ICCID)",
        },
        {
            "n": 3,
            "time": "14:17:31.024",
            "source": "Slot 0.0",
            "status": "9000",
            "ok": True,
            "command": "READ BINARY",
            "command_hex": "00B000000A",
            "response_hex": "98440123456789012345",
            "decode": "READ BINARY EF_ICCID (10 bytes, BCD nibble-swapped)",
            "path": "3F00/2FE2",
        },
        {
            "n": 4,
            "time": "14:17:31.040",
            "source": "Slot 0.0",
            "status": "9000",
            "ok": True,
            "command": "SELECT AID USIM",
            "command_hex": "00A404000C A0000000871002FF49FF0589",
            "response_hex": "6F10840CA0000000871002FF49FF0589",
            "decode": "SELECT ADF_USIM by AID",
        },
        {
            "n": 5,
            "time": "14:17:31.048",
            "source": "Slot 0.0",
            "status": "9000",
            "ok": True,
            "command": "SELECT EF_IMSI",
            "command_hex": "00A40004026F07",
            "response_hex": "620882012183026F07",
            "decode": "SELECT (ADF_USIM/6F07 EF_IMSI)",
            "path": "3F00/ADF_USIM/6F07",
        },
        {
            "n": 6,
            "time": "14:17:31.055",
            "source": "Slot 0.0",
            "status": "6982",
            "ok": False,
            "command": "READ BINARY",
            "command_hex": "00B0000009",
            "response_hex": "6982",
            "decode": "Security status not satisfied (PIN1 required)",
            "path": "3F00/ADF_USIM/6F07",
        },
        {
            "n": 7,
            "time": "14:17:31.080",
            "source": "Slot 0.0",
            "status": "9000",
            "ok": True,
            "command": "VERIFY PIN1",
            "command_hex": "0020000108FFFFFFFFFFFFFFFF",
            "response_hex": "9000",
            "decode": "VERIFY CHV1 (PIN redacted in demo)",
        },
        {
            "n": 8,
            "time": "14:17:31.090",
            "source": "Slot 0.0",
            "status": "9000",
            "ok": True,
            "command": "READ BINARY",
            "command_hex": "00B0000009",
            "response_hex": "082943101032547698",
            "decode": "READ BINARY EF_IMSI after VERIFY",
            "path": "3F00/ADF_USIM/6F07",
        },
        {
            "n": 9,
            "time": "14:17:31.110",
            "source": "Slot 0.0",
            "status": "6A82",
            "ok": False,
            "command": "SELECT EF",
            "command_hex": "00A40004026F99",
            "response_hex": "6A82",
            "decode": "File not found (demo error row)",
        },
        {
            "n": 10,
            "time": "14:17:31.130",
            "source": "Slot 0.0",
            "status": "9000",
            "ok": True,
            "command": "SELECT ISD-R",
            "command_hex": "00A4040010A0000005591010FFFFFFFF8900000100",
            "response_hex": "6F0A8410A0000005591010FFFFFFFF8900000100",
            "decode": "SELECT AID_ISD_R (eUICC profile mgmt)",
        },
    ]


def personalization_demo() -> dict:
    """Variable Editor demo (ePC Profile Personalization)."""
    return {
        "variables": [
            {"name": "ICCID", "default": "8944012345678901234", "note": "19–20 digits"},
            {"name": "IMSI", "default": "001010123456789", "note": "MCC+MNC+MSIN"},
            {"name": "SPN", "default": "DemoMNO", "note": "Service Provider Name"},
        ],
        "functions": [
            {
                "name": "SwapNibbles",
                "example": "SwapNibbles(ICCID)",
                "description": "BCD nibble-swap for EF_ICCID packing",
            },
            {
                "name": "EncodeEfImsi",
                "example": "EncodeEfImsi(IMSI)",
                "description": "Length byte + parity nibble + BCD IMSI for EF_IMSI",
            },
        ],
    }


def export_viewer_json(catalog_rows: list[dict], access_rows: list[dict], layout_rows: list[dict]) -> None:
    VIEWER.mkdir(parents=True, exist_ok=True)
    ref_dir = DATA / "reference"
    ts48_ref = {}
    spec_status = {}
    isd_r = {}
    scp_javacard = {}
    ts48_path = ref_dir / "ts48_v7_reference.json"
    spec_path = ref_dir / "spec_status.json"
    isd_r_path = ref_dir / "isd_r.json"
    scp_path = ref_dir / "scp_javacard.json"
    if ts48_path.exists():
        ts48_ref = json.loads(ts48_path.read_text(encoding="utf-8"))
    if spec_path.exists():
        spec_status = json.loads(spec_path.read_text(encoding="utf-8"))
    if isd_r_path.exists():
        isd_r = json.loads(isd_r_path.read_text(encoding="utf-8"))
    if scp_path.exists():
        scp_javacard = json.loads(scp_path.read_text(encoding="utf-8"))

    pe_view = build_pe_view(catalog_rows)
    apps = build_application_view(catalog_rows, ts48_ref)
    issues = [{"level": "error" if "missing" in m or "not in" in m else "warning", "message": m} for m in validate_raw()]

    payload = {
        "generated_by": "scripts/build_excel.py",
        "product": "eUICC Profile Workbench",
        "inspired_by": [
            "COMPRION eUICC Profile Creator (PE / File System / Application / Validation / Personalization views)",
            "COMPRION eUICC Profile Manager (Profile Explorer)",
            "COMPRION eSIM Tracer (APDU Info View)",
        ],
        "spec": "TCA Profile Package Interoperable Format V3.4.1",
        "file_count": len(catalog_rows),
        "files": catalog_rows,
        "access_rules": access_rows,
        "content_layouts": layout_rows,
        "trees": {
            "Full": build_fs_tree(catalog_rows, "Full"),
            "IoT Minimal": build_fs_tree(catalog_rows, "IoT Minimal"),
        },
        "profile_elements": pe_view,
        "applications": apps,
        "validation": {"issue_count": len(issues), "issues": issues},
        "apdu_sample": sample_apdu_log(),
        "personalization": personalization_demo(),
        "ts48_reference": ts48_ref,
        "spec_status": spec_status,
        "isd_r": isd_r,
        "scp_javacard": scp_javacard,
        "pe_asn1_map": build_pe_asn1_map(),
    }
    (VIEWER / "catalog.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def write_csv(path: Path, headers, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(
            f, fieldnames=headers, extrasaction="ignore", lineterminator="\n"
        )
        w.writeheader()
        for r in rows:
            w.writerow(r if isinstance(r, dict) else dict(zip(headers, r)))


def build_overview_rows(n_files: int, ts48_source: str):
    return [
        ["Item", "Value"],
        ["Workbook", "eSIM Profile File System & Content Catalog"],
        ["Primary spec", "TCA eUICC Profile Package Interoperable Format V3.4.1 (2025-04-15)"],
        ["FS framework", "ETSI TS 102 221 / ETSI TS 102 222"],
        ["Application EFs", "3GPP TS 31.102 (USIM), 31.103 (ISIM), C.S0065 (CSIM) via PI templates"],
        ["Example profile", "GSMA TS.48 v7.0 eSIM GTP Profile Structure"],
        ["TS.48 source", ts48_source],
        ["Catalog file rows", str(n_files)],
        ["Primary columns", "File | File_Type | Number_of_Records | Record_Length | File_Length | AC_Deactivate | AC_Activate | File_Mapping | Phonebook_File_Type"],
        ["Record_Length meaning", "LF/CY = record length (bytes); TR/BER-TLV = N/A (see File_Length)"],
        ["File_Mapping meaning", "Hierarchical path e.g. 3F00/ADF_USIM/6F07"],
        ["Phonebook_File_Type", "PBR object class for DF_PHONEBOOK EFs only (ADN, ANR, EMAIL, ...)"],
        ["Created_By_Default Y", "Template creates file by default at install"],
        ["Content_Required Y", "No standard default pattern; profile must personalize (else FF...FF)"],
        ["High_Update_Activity", "Special File Information high-update bit per PI Annex A notes"],
        ["HTML viewer", "viewer/index.html (searchable; uses viewer/catalog.json)"],
        ["Hierarchy doc", "docs/FILE_SYSTEM_LIST.md (auto-generated)"],
        ["Regenerate", "python3 scripts/build_excel.py"],
        ["Validate", "python3 scripts/validate_catalog.py"],
        ["TS.48 path override", "ESIM_TS48_XLSX=/path/to/TS.48....xlsx"],
        ["Scope", "Full PI Annex A templates + core EF byte layouts + TS.48 example"],
    ]


def main():
    issues = validate_raw()
    if issues:
        print(f"WARNING: {len(issues)} catalog validation issue(s):")
        for msg in issues[:30]:
            print(f"  - {msg}")
        if len(issues) > 30:
            print(f"  … {len(issues) - 30} more")

    DATA.mkdir(parents=True, exist_ok=True)
    DOCS.mkdir(parents=True, exist_ok=True)

    catalog_rows = build_catalog_rows()
    catalog_rows.sort(
        key=lambda r: (
            0 if r.get("Profile_Family") == "Full" else 1,
            r.get("File_Mapping", ""),
            r.get("FID", ""),
            r.get("File_Name", ""),
        )
    )
    access_rows = build_access_rows()
    layout_rows = build_layout_rows()
    fcp_rows = build_fcp_rows()
    tmpl_rows = build_template_index(catalog_rows)
    pe_rows = build_pe_asn1_map()
    ts48_rows, ts48_extra = import_ts48()
    summary_rows = build_summary_rows(catalog_rows)

    if TS48_PATH is not None:
        ts48_source = str(TS48_PATH)
    elif ts48_rows:
        ts48_source = f"cached CSV ({TS48_CSV})"
    else:
        ts48_source = "(not available)"

    # CSVs
    cat_headers = PRIMARY + EXTRA
    write_csv(DATA / "file_catalog.csv", cat_headers, catalog_rows)
    write_csv(
        DATA / "access_rules.csv",
        list(access_rows[0].keys()) if access_rows else [],
        access_rows,
    )
    write_csv(DATA / "content_layout_core.csv", LAYOUT_COLS, layout_rows)
    # Only overwrite TS48 CSV when we loaded from the live workbook
    if ts48_rows and TS48_PATH is not None:
        write_csv(DATA / "ts48_files.csv", list(ts48_rows[0].keys()), ts48_rows)

    write_hierarchy(catalog_rows, DOCS / "FILE_SYSTEM_LIST.md")
    export_viewer_json(catalog_rows, access_rows, layout_rows)

    wb = Workbook()
    # Overview
    ws = wb.active
    ws.title = "Overview"
    for r in build_overview_rows(len(catalog_rows), ts48_source):
        ws.append(r)
    ws["A1"].font = Font(bold=True)
    ws["B1"].font = Font(bold=True)
    for col in ("A", "B"):
        ws.column_dimensions[col].width = 55
    # legend block
    ws.append([])
    ws.append(["Column", "Meaning"])
    legend = [
        ("File", "File display: FID + name"),
        ("File_Type", "MF/DF/ADF/Transparent/Linear Fixed/Cyclic/BER-TLV"),
        ("Number_of_Records", "Number of records (LF/CY); N/A for TR"),
        ("Record_Length", "Record length for LF/CY files"),
        ("File_Length", "Transparent size or NB_Rec x Rec_Size"),
        ("AC_Deactivate", "Deactivate access condition"),
        ("AC_Activate", "Activate access condition"),
        ("File_Mapping", "Full hierarchical file path mapping"),
        ("Phonebook_File_Type", "Phonebook PBR type (ADN/ANR/...); empty if N/A"),
    ]
    for a, b in legend:
        ws.append([a, b])

    write_sheet(wb, "Summary", ["Metric", "Value", "Detail"], summary_rows)
    write_sheet(
        wb,
        "File_Catalog",
        cat_headers,
        catalog_rows,
        color_cols={"Created_By_Default", "Content_Required", "High_Update_Activity", "Has_Core_Layout"},
    )
    write_sheet(wb, "Access_Rules", list(access_rows[0].keys()), access_rows)
    write_sheet(wb, "Content_Layout_Core", LAYOUT_COLS, layout_rows)
    write_sheet(wb, "FCP_ETSI_102221", ["Topic", "Detail", "Source"], fcp_rows)
    write_sheet(
        wb,
        "Template_Index",
        ["Template", "OID", "Created_By_Default", "PE", "Profile_Family", "File_Count"],
        tmpl_rows,
        color_cols={"Created_By_Default"},
    )
    if pe_rows:
        write_sheet(wb, "PE_ASN1_Map", ["PE_Type", "ASN1_Field", "Optional"], pe_rows)

    if ts48_rows:
        keys = list(ts48_rows[0].keys())
        write_sheet(wb, "TS48_Example_Files", keys, ts48_rows)
    if ts48_extra:
        keys = list(ts48_extra[0].keys())
        write_sheet(wb, "TS48_Codes_NAA_RFM", keys, ts48_extra)

    # Sources traceability (compact)
    trace = [
        {
            "Catalog_Key": r["File"],
            "Template": r["Template_Name"],
            "PE": r["PE_Type"],
            "Standard_Source": r["Standard_Source"],
            "ASN1_Field": r["ASN1_Field"],
        }
        for r in catalog_rows
    ]
    write_sheet(
        wb,
        "Sources_Traceability",
        ["Catalog_Key", "Template", "PE", "Standard_Source", "ASN1_Field"],
        trace,
    )

    wb.save(OUT_XLSX)
    print(f"Wrote {OUT_XLSX}")
    print(f"Wrote {DOCS / 'FILE_SYSTEM_LIST.md'}")
    print(f"Wrote {VIEWER / 'catalog.json'}")
    print(f"File_Catalog rows: {len(catalog_rows)}")
    print(f"Access rules: {len(access_rows)}")
    print(f"Content layout rows: {len(layout_rows)}")
    print(f"TS.48 file rows: {len(ts48_rows)}")
    print(f"Templates: {len(tmpl_rows)}")


if __name__ == "__main__":
    main()
