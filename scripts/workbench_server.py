#!/usr/bin/env python3
"""Profile Workbench HTTP server with local APIs.

Serves ``viewer/`` and exposes:
  GET  /api/health
  GET  /api/sample-profile
  POST /api/convert          (multipart file=*.der|*.bin|*.upp)
  POST /api/apdu/decode      (JSON {\"hex\": \"...\"})
  GET  /api/arr/<family>/<no>
  GET  /api/coverage         (catalog vs TS.48 reference)
  GET  /api/isdr             (ISD-R reference + ES10 catalog)
  GET  /api/isdr/demo        (synthetic ES10 decode — no card)
  GET  /api/isdr/readers     (PC/SC readers if pyscard present)
  POST /api/isdr/decode      (decode ES10 response hex)
  POST /api/isdr/read        (live PC/SC ISD-R ES10 reads, allow-listed)
  GET  /api/scp              (SCP / JavaCard reference)
  POST /api/scp/check        (audit package services + SecurityDomain keys)
  POST /api/scp/decode-init-update (parse INITIALIZE UPDATE response)
  POST /api/scan/inventory   (extract FIDs/PEs from opened package)
  POST /api/scan/coverage    (package FIDs ↔ catalog / TS.48)
"""

from __future__ import annotations

import csv
import json
import mimetypes
import re
import subprocess
import sys
import tempfile
import traceback
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
VIEWER = ROOT / "viewer"
DATA = ROOT / "data"
DER = ROOT / "der"
INSPECTOR_SRC = ROOT / "inspector" / "src"
CONVERTER = DER / "bin" / "esim_profile_converter"
SAMPLE_JSON = DER / "samples" / "TS48_BERTLV_SUCI.json"
SAMPLE_DER = DER / "samples" / "TS48_BERTLV_SUCI.der"
TS48_REF = DATA / "reference" / "ts48_v7_reference.json"
ISD_R_REF = DATA / "reference" / "isd_r.json"
SCP_REF = DATA / "reference" / "scp_javacard.json"
CATALOG_CSV = DATA / "file_catalog.csv"
ARR_CSV = DATA / "access_rules.csv"

ISD_R_AID = "A0000005591010FFFFFFFF8900000100"

INS_MAP = {
    0xA4: "SELECT",
    0xB0: "READ BINARY",
    0xB2: "READ RECORD",
    0xD6: "UPDATE BINARY",
    0xDC: "UPDATE RECORD",
    0x20: "VERIFY",
    0x50: "INITIALIZE UPDATE",
    0x82: "EXTERNAL AUTHENTICATE",
    0x88: "AUTHENTICATE",
    0x84: "GET CHALLENGE",
    0xC0: "GET RESPONSE",
    0x70: "MANAGE CHANNEL",
    0xCA: "GET DATA",
    0xD8: "PUT KEY",
    0xE2: "STORE DATA",
    0xE4: "DELETE",
    0xE6: "INSTALL",
    0xE8: "LOAD",
    0xF2: "GET STATUS",
}

KEY_TYPE_NAMES = {
    0x80: "DES",
    0x81: "Triple-DES (16)",
    0x82: "Triple-DES (24)",
    0x88: "AES",
}


def _hex_bytes(s: str) -> bytes:
    clean = re.sub(r"[^0-9A-Fa-f]", "", s or "")
    if len(clean) % 2:
        raise ValueError("odd number of hex digits")
    return bytes.fromhex(clean)


def load_catalog_index() -> dict:
    by_fid: dict[str, list[dict]] = {}
    by_path: dict[str, dict] = {}
    if not CATALOG_CSV.exists():
        return {"by_fid": {}, "by_path": {}}
    with CATALOG_CSV.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            fid = (row.get("FID") or "").split("-")[0]
            by_fid.setdefault(fid, []).append(row)
            mapping = row.get("File_Mapping") or ""
            if mapping:
                by_path[f"{row.get('Profile_Family')}|{mapping}"] = row
    return {"by_fid": by_fid, "by_path": by_path}


def load_arr_table() -> dict[tuple[str, str], dict]:
    out = {}
    if not ARR_CSV.exists():
        return out
    with ARR_CSV.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            out[(row.get("Profile_Family", ""), str(row.get("Rule_No", "")))] = row
    return out


def decode_apdu(hex_str: str, catalog=None) -> dict:
    catalog = catalog or load_catalog_index()
    raw = _hex_bytes(hex_str)
    if len(raw) < 4:
        raise ValueError("APDU too short (need CLA INS P1 P2)")
    cla, ins, p1, p2 = raw[0], raw[1], raw[2], raw[3]
    i = 4
    data = b""
    le = None
    if len(raw) == 4:
        pass
    elif len(raw) == 5:
        le = raw[4]
    else:
        lc = raw[4]
        if 5 + lc <= len(raw):
            data = raw[5 : 5 + lc]
            rest = raw[5 + lc :]
            if len(rest) == 1:
                le = rest[0]
            elif len(rest) > 1:
                # treat remainder as data continuation / ignore trailing
                data = raw[5:]
        else:
            data = raw[4:]

    name = INS_MAP.get(ins, f"INS_{ins:02X}")
    decode = {
        "cla": f"{cla:02X}",
        "ins": f"{ins:02X}",
        "p1": f"{p1:02X}",
        "p2": f"{p2:02X}",
        "name": name,
        "data_hex": data.hex().upper(),
        "le": None if le is None else int(le),
        "catalog_hits": [],
        "notes": [],
    }

    if ins == 0xA4:
        if len(data) == 2:
            fid = data.hex().upper()
            decode["fid"] = fid
            decode["notes"].append(f"SELECT by FID {fid}")
            for row in catalog["by_fid"].get(fid, [])[:8]:
                decode["catalog_hits"].append(
                    {
                        "File": row.get("File"),
                        "File_Mapping": row.get("File_Mapping"),
                        "PE_Type": row.get("PE_Type"),
                        "Profile_Family": row.get("Profile_Family"),
                        "AC_Read": row.get("AC_Read"),
                    }
                )
        elif len(data) >= 5:
            aid = data.hex().upper()
            decode["aid"] = aid
            decode["notes"].append(f"SELECT by AID ({len(data)} bytes)")
            if aid == ISD_R_AID or aid.startswith("A0000005591010"):
                decode["application"] = "ISD-R"
                decode["notes"].append("Matches GSMA ISD-R (eUICC profile management)")
            ref = {}
            if TS48_REF.exists():
                ref = json.loads(TS48_REF.read_text(encoding="utf-8")).get("applications") or {}
            for app, meta in ref.items():
                prefix = (meta.get("aid") or meta.get("aid_prefix") or "").replace(" ", "").upper()
                if prefix and aid.startswith(prefix):
                    decode["notes"].append(f"Matches TS.48 application {app}")
                    decode["application"] = app
        else:
            decode["notes"].append("SELECT (empty / MF path)")
    elif ins == 0x50:
        decode["notes"].append(f"GP INITIALIZE UPDATE KVN={p1:02X} hostChallenge={data.hex().upper()}")
        decode["gp"] = "INITIALIZE UPDATE"
        if len(data) in (8, 16):
            decode["notes"].append("Challenge length suggests SCP03 S8 (8) or S16 (16) / SCP02 (8)")
    elif ins == 0x82:
        decode["notes"].append(f"GP EXTERNAL AUTHENTICATE secLevel={p1:02X}")
        decode["gp"] = "EXTERNAL AUTHENTICATE"
        decode["data_hex"] = "FF" * len(data) if data else ""
        decode["notes"].append("Host cryptogram redacted")
    elif ins == 0xE4:
        decode["notes"].append("GP DELETE (destructive — not executed by workbench)")
        decode["gp"] = "DELETE"
    elif ins == 0xE6:
        decode["notes"].append("GP INSTALL")
        decode["gp"] = "INSTALL"
    elif ins == 0xE8:
        decode["notes"].append("GP LOAD (CAP block)")
        decode["gp"] = "LOAD"
    elif ins == 0xD8:
        decode["notes"].append("GP PUT KEY (dangerous — not executed by workbench)")
        decode["gp"] = "PUT KEY"
        decode["data_hex"] = "FF" * len(data) if data else ""
    elif ins == 0xF2:
        decode["notes"].append(f"GP GET STATUS P1={p1:02X} P2={p2:02X}")
        decode["gp"] = "GET STATUS"
    elif ins == 0xE2:
        decode["notes"].append(f"STORE DATA (GlobalPlatform) P1={p1:02X} seq={p2}")
        payload = data.hex().upper()
        es10 = {
            "BF2000": "GetEuiccInfo1",
            "BF2200": "GetEuiccInfo2",
            "BF3E035C015A": "GetEuiccData (EID)",
            "BF2D00": "ProfileInfoListRequest",
            "BF3C00": "EuiccConfiguredAddresses",
        }
        if payload in es10:
            decode["es10"] = es10[payload]
            decode["notes"].append(f"ES10 allow-listed read: {es10[payload]}")
        elif payload.startswith("BF"):
            decode["notes"].append("ES10-looking payload — only allow-listed reads are executed by /api/isdr/read")
    elif ins == 0xB0:
        decode["notes"].append(f"READ BINARY offset={(p1 << 8) | p2} le={decode['le']}")
    elif ins == 0xB2:
        decode["notes"].append(f"READ RECORD rec={p1} mode={p2:02X}")
    elif ins == 0x20:
        decode["notes"].append("VERIFY (PIN/CHV) — do not log real PIN values")
        decode["data_hex"] = "FF" * len(data) if data else ""
    return decode


def load_isdr_ref() -> dict:
    if ISD_R_REF.exists():
        return json.loads(ISD_R_REF.read_text(encoding="utf-8"))
    return {"aid": ISD_R_AID, "es10_reads": []}


def load_scp_ref() -> dict:
    if SCP_REF.exists():
        return json.loads(SCP_REF.read_text(encoding="utf-8"))
    return {"protocols": [], "pi_services": []}


def decode_initialize_update(response_hex: str) -> dict:
    raw = _hex_bytes(response_hex)
    if len(raw) < 12:
        raise ValueError("INITIALIZE UPDATE response too short")
    # Common layouts:
    # SCP02: key_div(10) + kvn(1) + scp_id(1) + i(1) + card_chal(6) + card_crypt(8) = 28
    # SCP03: key_div(10?) + ... scp_id at offset varies; GP often:
    #   28-byte S8 or longer for S16
    out: dict = {"length": len(raw), "raw_hex": raw.hex().upper()}
    # Heuristic used by sim_reader: look for scp_id byte
    # For classic 28-byte SCP02 response:
    if len(raw) >= 28:
        out["key_diversification_data"] = raw[0:10].hex().upper()
        out["key_version_number"] = raw[10]
        scp_id = raw[11]
        out["scp_id"] = f"{scp_id:02X}"
        out["i_param"] = f"{raw[12]:02X}"
        if scp_id == 0x02:
            out["protocol"] = "SCP02"
            out["card_challenge"] = raw[13:19].hex().upper()
            out["card_cryptogram"] = raw[19:27].hex().upper()
        elif scp_id == 0x03:
            out["protocol"] = "SCP03"
            # SCP03 often: after i_param, card challenge 8 or 16, cryptogram 8 or 16
            rest = raw[13:]
            if len(rest) >= 24:
                out["card_challenge"] = rest[0:16].hex().upper()
                out["card_cryptogram"] = rest[16:32].hex().upper() if len(rest) >= 32 else rest[16:].hex().upper()
                out["mode"] = "S16-like"
            elif len(rest) >= 16:
                out["card_challenge"] = rest[0:8].hex().upper()
                out["card_cryptogram"] = rest[8:16].hex().upper()
                out["mode"] = "S8-like"
        else:
            out["protocol"] = f"unknown/scp_id={scp_id:02X}"
    else:
        # Try find 0x02/0x03 near start
        for i in range(min(16, len(raw) - 1)):
            if raw[i] in (0x02, 0x03):
                out["scp_id_offset"] = i
                out["scp_id"] = f"{raw[i]:02X}"
                out["protocol"] = "SCP02" if raw[i] == 0x02 else "SCP03"
                break
        out.setdefault("protocol", "unrecognized layout")
    out["notes"] = [
        "Decode is structural only — cryptograms are not verified without static keys.",
        "Use der/third_party/sim_reader gp probe for key verification on lab cards.",
    ]
    return out


def check_scp_javacard(package: dict | None = None) -> dict:
    """Audit mandatory services + PE-SecurityDomain key metadata (keys redacted)."""
    ref = load_scp_ref()
    summary = (package or {}).get("summary") or {}
    services = summary.get("mandatoryServices") or summary.get("MandatoryServices") or {}
    # normalize keys
    if not services and package:
        for el in package.get("elements") or []:
            if el.get("name") == "header":
                val = el.get("value") or {}
                services = val.get("MandatoryServices") or {}
                break

    watched = ["JavaCard", "Multos", "Contactless", "SCP11ac", "SCP11cAuth", "S16Mode"]
    service_rows = []
    for name in watched:
        present = None
        for k, v in services.items():
            if k.lower() == name.lower():
                present = bool(v)
                break
        service_rows.append({"service": name, "present": present, "status": "set" if present is not None else "missing"})

    findings = []
    jc = next((r for r in service_rows if r["service"] == "JavaCard"), None)
    if jc and jc["present"] is False:
        findings.append({"level": "info", "message": "JavaCard mandatory service is false — CAP/runtime applets beyond fixed NAAs not advertised."})
    if jc and jc["present"] is True:
        findings.append({"level": "ok", "message": "JavaCard service advertised."})
    for sid in ("SCP11ac", "SCP11cAuth", "S16Mode"):
        row = next((r for r in service_rows if r["service"] == sid), None)
        if row and row["present"]:
            findings.append({"level": "ok", "message": f"{sid} advertised in eUICC-Mandatory-services."})

    sd_keys = []
    sd_instances = []
    for el in (package or {}).get("elements") or []:
        if el.get("name") != "securityDomain":
            continue
        val = el.get("value") or {}
        inst = val.get("Instance") or {}
        if inst:
            sd_instances.append(
                {
                    "instance_aid": (inst.get("InstanceAID") or "").upper(),
                    "package_aid": (inst.get("ApplicationLoadPackageAID") or "").upper(),
                    "class_aid": (inst.get("ClassAID") or "").upper(),
                    "privileges": inst.get("ApplicationPrivileges") or "",
                    "lifecycle": inst.get("LifeCycleState"),
                }
            )
        for key in val.get("KeyList") or []:
            comps = []
            for c in key.get("KeyComponents") or []:
                kt = c.get("KeyType")
                try:
                    kt_i = int(kt)
                except (TypeError, ValueError):
                    kt_i = None
                comps.append(
                    {
                        "key_type": kt_i,
                        "key_type_name": KEY_TYPE_NAMES.get(kt_i, f"type_{kt}"),
                        "mac_length": c.get("MACLength"),
                        "key_data": "[redacted]",
                    }
                )
            sd_keys.append(
                {
                    "kvn": key.get("KeyVersionNumber"),
                    "key_id": key.get("KeyIdentifier"),
                    "usage_qualifier": key.get("KeyUsageQualifier"),
                    "components": comps,
                }
            )

    scp_hints = set()
    for k in sd_keys:
        for c in k["components"]:
            if c["key_type"] in (0x80, 0x81, 0x82):
                scp_hints.add("SCP02 (3DES key type)")
            if c["key_type"] == 0x88:
                scp_hints.add("SCP03 (AES key type)")
    if scp_hints:
        findings.append({"level": "ok", "message": "SecurityDomain key types suggest: " + ", ".join(sorted(scp_hints))})
    if not package:
        findings.append({"level": "warn", "message": "No package supplied — open a DER/JSON package or POST summary+elements."})
    elif not sd_keys:
        findings.append({"level": "warn", "message": "No PE-SecurityDomain KeyList found in package."})

    return {
        "title": ref.get("title") or "SCP / JavaCard check",
        "services": service_rows,
        "security_domains": sd_instances,
        "keys": sd_keys,
        "scp_hints": sorted(scp_hints),
        "findings": findings,
        "protocols": ref.get("protocols") or [],
        "pi_services_ref": ref.get("pi_services") or [],
    }


def _ensure_inspector_path() -> None:
    path = str(INSPECTOR_SRC)
    if path not in sys.path:
        sys.path.insert(0, path)


def isdr_demo() -> dict:
    """Synthetic ES10 responses (no card) using inspector decoders + test vectors."""
    _ensure_inspector_path()
    from euicc import (  # type: ignore
        decode_addresses,
        decode_eid,
        decode_euicc_info1,
        decode_euicc_info2,
        decode_profiles,
    )

    # Minimal synthetic TLVs (aligned with inspector/tests/synthetic.py)
    eid_inner = bytes.fromhex("5A1089049032123451234512345678901235")
    eid_raw = bytes([0xBF, 0x3E, len(eid_inner)]) + eid_inner
    info1_body = bytes.fromhex("820302020004")
    info1_raw = bytes([0xBF, 0x20, len(info1_body)]) + info1_body
    info2_body = bytes.fromhex("81030203008203020200048303010000840100")
    info2_raw = bytes([0xBF, 0x22, len(info2_body)]) + info2_body
    iccid = bytes.fromhex("5A0A98001032547698103214")
    state = bytes.fromhex("9F700101")
    name = b"TS48 test"
    entry = iccid + state + bytes([0x92, len(name)]) + name
    e3 = bytes([0xE3, len(entry)]) + entry
    a0 = bytes([0xA0, len(e3)]) + e3
    profiles_raw = bytes([0xBF, 0x2D, len(a0)]) + a0
    addr_body = b"\x80\x0esmdp.example.com\x81\x0esmds.example.com"
    addresses_raw = bytes([0xBF, 0x3C, len(addr_body)]) + addr_body

    return {
        "mode": "demo",
        "status": "demo",
        "isd_r_aid": ISD_R_AID,
        "eid": decode_eid(eid_raw),
        "eid_raw": eid_raw.hex().upper(),
        "euicc_info1": decode_euicc_info1(info1_raw),
        "euicc_info1_raw": info1_raw.hex().upper(),
        "euicc_info2": decode_euicc_info2(info2_raw),
        "euicc_info2_raw": info2_raw.hex().upper(),
        "profiles": decode_profiles(profiles_raw),
        "profiles_raw": profiles_raw.hex().upper(),
        "addresses": decode_addresses(addresses_raw),
        "addresses_raw": addresses_raw.hex().upper(),
        "note": "Synthetic vectors — not from a physical eUICC. Use POST /api/isdr/read for a live PC/SC card.",
    }


def isdr_decode_response(command_id: str, response_hex: str) -> dict:
    _ensure_inspector_path()
    from euicc import (  # type: ignore
        decode_addresses,
        decode_eid,
        decode_euicc_info1,
        decode_euicc_info2,
        decode_profiles,
    )

    raw = _hex_bytes(response_hex)
    decoders = {
        "euicc_info1": decode_euicc_info1,
        "euicc_info2": decode_euicc_info2,
        "eid": decode_eid,
        "profiles": decode_profiles,
        "addresses": decode_addresses,
    }
    # Auto-detect by outer tag when id omitted
    if not command_id and raw:
        tag = raw[0]
        if tag == 0xBF and len(raw) > 1:
            t2 = raw[1]
            command_id = {
                0x20: "euicc_info1",
                0x22: "euicc_info2",
                0x3E: "eid",
                0x2D: "profiles",
                0x3C: "addresses",
            }.get(t2, "")
    if command_id not in decoders:
        raise ValueError(f"unknown command_id {command_id!r} — use one of {sorted(decoders)}")
    value = decoders[command_id](raw)
    return {"command_id": command_id, "decoded": value, "raw_hex": raw.hex().upper()}


def list_isdr_readers() -> dict:
    try:
        from smartcard.System import readers as pcsc_readers  # type: ignore
    except ImportError:
        return {
            "available": False,
            "readers": [],
            "detail": "pyscard not installed (pip install pyscard). Demo mode still works.",
        }
    names = [str(r) for r in pcsc_readers()]
    return {"available": True, "readers": names, "detail": f"{len(names)} reader(s)"}


def isdr_live_read(reader_name: str | None = None) -> dict:
    """Select ISD-R and run allow-listed ES10 reads via inspector card stack."""
    _ensure_inspector_path()
    try:
        from card_reader import read_from_pcsc  # type: ignore
    except ImportError as exc:
        raise RuntimeError(f"inspector card_reader unavailable: {exc}") from exc
    try:
        from smartcard.System import readers as pcsc_readers  # type: ignore
    except ImportError as exc:
        raise RuntimeError("pyscard not installed (pip install pyscard)") from exc
    if not list(pcsc_readers()):
        raise RuntimeError("no PC/SC readers — plug in a reader or use /api/isdr/demo")
    # depth catalog is enough; include_euicc True selects ISD-R
    profile = read_from_pcsc(reader_name=reader_name, depth="catalog", include_euicc=True)
    euicc = getattr(profile, "euicc", None) or {}
    if not euicc:
        # Some paths stash on dict-like
        euicc = (getattr(profile, "to_dict", lambda: {})() or {}).get("euicc") or {}
    if isinstance(euicc, dict) and euicc:
        out = dict(euicc)
        out["mode"] = "live"
        out.setdefault("isd_r_aid", ISD_R_AID)
        return out
    raise RuntimeError("card read completed but no eUICC/ISD-R information was returned")


def extract_package_fids(package: dict | None) -> dict:
    """Walk converter JSON for Descriptor FileID values (no secrets)."""
    if not package:
        return {"fids": [], "by_pe": {}, "pe_names": [], "limits": []}

    hits: list[dict] = []

    def walk(obj, pe: str | None) -> None:
        if isinstance(obj, dict):
            fid = obj.get("FileID") or obj.get("file_id") or obj.get("FileId")
            if isinstance(fid, str) and re.fullmatch(r"[0-9A-Fa-f]{4}", fid):
                hits.append({"fid": fid.upper(), "pe": pe or ""})
            for key, value in obj.items():
                if key in (
                    "rawHex",
                    "RawBytes",
                    "asn1ValueNotation",
                    "KeyData",
                    "FillContents",
                    "Raw",
                    "ki",
                    "opc",
                    "pin1",
                    "pin2",
                    "puk1",
                    "adm1",
                ):
                    continue
                walk(value, pe)
        elif isinstance(obj, list):
            for item in obj:
                walk(item, pe)

    pe_names = []
    for el in package.get("elements") or []:
        name = el.get("name") or ""
        pe_names.append(name)
        walk(el.get("value"), name)

    seen: set[tuple[str, str]] = set()
    uniq: list[dict] = []
    by_pe: dict[str, list[str]] = {}
    for hit in hits:
        key = (hit["fid"], hit["pe"])
        if key in seen:
            continue
        seen.add(key)
        uniq.append(hit)
        by_pe.setdefault(hit["pe"], []).append(hit["fid"])

    fids = sorted({h["fid"] for h in uniq})
    return {
        "fid_count": len(fids),
        "occurrence_count": len(uniq),
        "fids": fids,
        "occurrences": uniq,
        "by_pe": {k: sorted(set(v)) for k, v in sorted(by_pe.items())},
        "pe_names": pe_names,
        "summary": package.get("summary") or {},
        "limits": [
            "Inventory reflects FIDs encoded in the profile package PEs — not a live card sweep.",
            "Proprietary FIDs never written into the package will not appear.",
            "For live cards use inspector: python3 scripts/run_inspector.py scan --depth full",
            "depth=catalog tries known FIDs; depth=full probes standard FID ranges under each DF.",
        ],
    }


def package_scan_coverage(package: dict | None, family: str = "Full") -> dict:
    """Compare package FID inventory to PI catalog + TS.48 critical files."""
    inv = extract_package_fids(package)
    pkg_fids = set(inv["fids"])
    catalog = load_catalog_index()
    # Catalog FIDs for family (prefer Created_By_Default when available)
    family_rows = []
    for fid, rows in catalog["by_fid"].items():
        for row in rows:
            if (row.get("Profile_Family") or "") != family:
                continue
            if not re.fullmatch(r"[0-9A-Fa-f]{4}", str(fid)):
                continue
            family_rows.append(row)
    catalog_fids = set()
    default_fids = set()
    for row in family_rows:
        fid = str(row.get("FID") or "").split("-")[0].upper()
        if re.fullmatch(r"[0-9A-Fa-f]{4}", fid):
            catalog_fids.add(fid)
            if (row.get("Created_By_Default") or "").upper() == "Y":
                default_fids.add(fid)

    in_both = sorted(pkg_fids & catalog_fids)
    only_pkg = sorted(pkg_fids - catalog_fids)
    only_catalog = sorted(catalog_fids - pkg_fids)
    missing_defaults = sorted(default_fids - pkg_fids)

    # TS.48 critical
    ts48 = coverage_report()
    ts48_rows = []
    for row in ts48.get("rows") or []:
        variants = [v.strip().upper() for v in str(row.get("fid") or "").split("/") if v.strip()]
        present = any(v in pkg_fids for v in variants)
        ts48_rows.append(
            {
                "ts48_name": row["ts48_name"],
                "fid": row["fid"],
                "in_package": present,
                "in_catalog": row["in_catalog"],
            }
        )
    ts48_hit = sum(1 for r in ts48_rows if r["in_package"])

    rows = []
    for fid in sorted(pkg_fids | catalog_fids):
        cat_hits = [
            r
            for r in catalog["by_fid"].get(fid, [])
            if (r.get("Profile_Family") or "") == family
        ][:4]
        rows.append(
            {
                "fid": fid,
                "in_package": fid in pkg_fids,
                "in_catalog": fid in catalog_fids,
                "created_by_default": fid in default_fids,
                "package_pes": [h["pe"] for h in inv["occurrences"] if h["fid"] == fid][:6],
                "catalog_names": [r.get("File") or r.get("File_Name") for r in cat_hits],
                "select_apdu": f"00A4000402{fid}",
            }
        )

    return {
        "family": family,
        "inventory": inv,
        "stats": {
            "package_fids": len(pkg_fids),
            "catalog_fids": len(catalog_fids),
            "in_both": len(in_both),
            "only_package": len(only_pkg),
            "only_catalog": len(only_catalog),
            "missing_created_by_default": len(missing_defaults),
            "ts48_critical": len(ts48_rows),
            "ts48_in_package": ts48_hit,
        },
        "only_package": only_pkg,
        "only_catalog_sample": only_catalog[:80],
        "missing_defaults": missing_defaults[:80],
        "ts48": ts48_rows,
        "rows": rows,
        "guarantee": {
            "complete": False,
            "mode": "package-inventory",
            "note": "This is package FID inventory vs catalog — not a guarantee of every file on a live eUICC.",
            "live_full_scan": "python3 scripts/run_inspector.py scan --interface pcsc --depth full",
        },
    }


def coverage_report() -> dict:
    ref = json.loads(TS48_REF.read_text(encoding="utf-8")) if TS48_REF.exists() else {}
    ref_files = ref.get("files") or {}
    catalog = load_catalog_index()
    rows = []
    for name, meta in sorted(ref_files.items()):
        fid = str(meta.get("file_id") or "")
        variants = meta.get("file_id_variants") or ([fid] if fid else [])
        hits = []
        for v in variants:
            hits.extend(catalog["by_fid"].get(str(v).upper(), []) or catalog["by_fid"].get(str(v), []))
        # unique by mapping
        seen = set()
        uniq = []
        for h in hits:
            k = h.get("File_Mapping")
            if k in seen:
                continue
            seen.add(k)
            uniq.append(h)
        rows.append(
            {
                "ts48_name": name,
                "fid": "/".join(str(x) for x in variants if x),
                "structure": meta.get("structure") or meta.get("type") or "",
                "description": meta.get("description") or "",
                "in_catalog": bool(uniq),
                "catalog_count": len(uniq),
                "catalog_paths": [h.get("File_Mapping") for h in uniq[:6]],
            }
        )
    covered = sum(1 for r in rows if r["in_catalog"])
    return {
        "ts48_file_count": len(rows),
        "covered": covered,
        "missing": len(rows) - covered,
        "rows": rows,
    }


def ensure_converter() -> Path | None:
    if CONVERTER.exists():
        return CONVERTER
    build = DER / "build.sh"
    if build.exists():
        try:
            subprocess.run(["bash", str(build)], cwd=str(DER), check=True, capture_output=True, text=True)
        except subprocess.CalledProcessError:
            return None
    return CONVERTER if CONVERTER.exists() else None


def convert_der_bytes(data: bytes, filename: str = "upload.der") -> dict:
    conv = ensure_converter()
    if not conv:
        raise RuntimeError("DER converter not built — run ./der/build.sh")
    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        src = td_path / filename
        out = td_path / "out.json"
        src.write_bytes(data)
        proc = subprocess.run(
            [str(conv), "-cli", "-i", str(src), "-o", str(out), "-mode", "export", "-format", "json"],
            capture_output=True,
            text=True,
        )
        if proc.returncode != 0 or not out.exists():
            raise RuntimeError(proc.stderr or proc.stdout or "converter failed")
        payload = json.loads(out.read_text(encoding="utf-8"))
        # Drop huge ASN.1 text for API responses unless small
        if isinstance(payload, dict) and len(json.dumps(payload.get("asn1ValueNotation", ""))) > 200_000:
            payload = dict(payload)
            payload["asn1ValueNotation"] = "(omitted in API response — use CLI for full dump)"
        return payload


class WorkbenchHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(VIEWER), **kwargs)

    def _json(self, code: int, obj) -> None:
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _read_body(self) -> bytes:
        n = int(self.headers.get("Content-Length") or 0)
        return self.rfile.read(n) if n else b""

    def do_GET(self):  # noqa: N802
        parsed = urlparse(self.path)
        path = parsed.path
        try:
            if path == "/api/health":
                readers = list_isdr_readers()
                self._json(
                    200,
                    {
                        "ok": True,
                        "converter": CONVERTER.exists(),
                        "sample_json": SAMPLE_JSON.exists(),
                        "sample_der": SAMPLE_DER.exists(),
                        "isd_r": True,
                        "pcsc": readers.get("available"),
                        "readers": readers.get("readers") or [],
                    },
                )
                return
            if path == "/api/sample-profile":
                if not SAMPLE_JSON.exists():
                    self._json(404, {"error": "sample not found"})
                    return
                data = json.loads(SAMPLE_JSON.read_text(encoding="utf-8"))
                if "asn1ValueNotation" in data:
                    data = dict(data)
                    data["asn1ValueNotation"] = "(omitted — open der/samples for full text)"
                self._json(200, data)
                return
            if path == "/api/coverage":
                self._json(200, coverage_report())
                return
            if path in ("/api/isdr", "/api/isdr/"):
                self._json(200, load_isdr_ref())
                return
            if path == "/api/isdr/demo":
                self._json(200, isdr_demo())
                return
            if path == "/api/isdr/readers":
                self._json(200, list_isdr_readers())
                return
            if path in ("/api/scp", "/api/scp/"):
                self._json(200, load_scp_ref())
                return
            if path == "/api/arr" or path == "/api/arr/":
                rows = list(load_arr_table().values())
                rows.sort(key=lambda r: (r.get("Profile_Family") or "", int(r.get("Rule_No") or 0)))
                self._json(200, {"count": len(rows), "rules": rows})
                return
            m = re.match(r"^/api/arr/([^/]+)/([^/]+)$", path)
            if m:
                family, no = m.group(1), m.group(2)
                row = load_arr_table().get((family, no))
                if not row:
                    self._json(404, {"error": "rule not found"})
                    return
                self._json(200, row)
                return
        except Exception as exc:  # noqa: BLE001
            self._json(500, {"error": str(exc), "trace": traceback.format_exc()})
            return
        super().do_GET()

    def do_POST(self):  # noqa: N802
        parsed = urlparse(self.path)
        path = parsed.path
        try:
            if path == "/api/apdu/decode":
                body = json.loads(self._read_body().decode("utf-8") or "{}")
                result = decode_apdu(body.get("hex") or body.get("command") or "")
                self._json(200, result)
                return
            if path == "/api/isdr/decode":
                body = json.loads(self._read_body().decode("utf-8") or "{}")
                result = isdr_decode_response(
                    body.get("command_id") or body.get("id") or "",
                    body.get("hex") or body.get("response") or "",
                )
                self._json(200, result)
                return
            if path == "/api/isdr/read":
                body = json.loads(self._read_body().decode("utf-8") or "{}")
                if body.get("demo"):
                    self._json(200, isdr_demo())
                    return
                result = isdr_live_read(reader_name=body.get("reader") or None)
                self._json(200, result)
                return
            if path == "/api/scp/check":
                body = json.loads(self._read_body().decode("utf-8") or "{}")
                pkg = body.get("package") or body
                if "elements" not in pkg and "summary" not in pkg:
                    # allow empty → findings warn
                    pkg = body if body else None
                self._json(200, check_scp_javacard(pkg if isinstance(pkg, dict) else None))
                return
            if path == "/api/scp/decode-init-update":
                body = json.loads(self._read_body().decode("utf-8") or "{}")
                self._json(200, decode_initialize_update(body.get("hex") or body.get("response") or ""))
                return
            if path == "/api/scan/inventory":
                body = json.loads(self._read_body().decode("utf-8") or "{}")
                pkg = body.get("package") or body
                if not isinstance(pkg, dict) or ("elements" not in pkg and "summary" not in pkg):
                    pkg = None
                self._json(200, extract_package_fids(pkg))
                return
            if path == "/api/scan/coverage":
                body = json.loads(self._read_body().decode("utf-8") or "{}")
                family = body.get("family") or "Full"
                pkg = body.get("package")
                if pkg is None and ("elements" in body or "summary" in body):
                    pkg = body
                if not isinstance(pkg, dict):
                    pkg = None
                self._json(200, package_scan_coverage(pkg, family=family))
                return
            if path == "/api/convert":
                ctype = self.headers.get("Content-Type", "")
                raw = self._read_body()
                filename = self.headers.get("X-Filename") or "upload.der"
                data = b""
                if "application/json" in ctype:
                    body = json.loads(raw.decode("utf-8") or "{}")
                    if body.get("hex"):
                        data = _hex_bytes(body["hex"])
                    elif body.get("base64"):
                        import base64

                        data = base64.b64decode(body["base64"])
                    filename = body.get("filename") or filename
                elif "multipart/form-data" in ctype:
                    m = re.search(rb'filename="([^"]+)"', raw)
                    if m:
                        filename = m.group(1).decode("utf-8", "replace")
                    parts = raw.split(b"\r\n\r\n", 1)
                    if len(parts) == 2:
                        data = parts[1]
                        idx = data.rfind(b"\r\n--")
                        if idx != -1:
                            data = data[:idx]
                else:
                    data = raw
                if not data:
                    self._json(400, {"error": "empty body — send DER bytes, multipart file, or JSON {hex|base64}"})
                    return
                payload = convert_der_bytes(data, filename=filename)
                self._json(200, payload)
                return
            self._json(404, {"error": "unknown endpoint"})
        except Exception as exc:  # noqa: BLE001
            self._json(500, {"error": str(exc)})

    def log_message(self, fmt: str, *args) -> None:
        sys_stderr = __import__("sys").stderr
        sys_stderr.write("%s - %s\n" % (self.address_string(), fmt % args))


def main() -> int:
    import argparse

    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8000)
    args = ap.parse_args()
    mimetypes.add_type("application/json", ".json")
    httpd = ThreadingHTTPServer((args.host, args.port), WorkbenchHandler)
    print(f"Profile Workbench + API: http://{args.host}:{args.port}/")
    print(
        "API: /api/health /api/sample-profile /api/convert /api/apdu/decode "
        "/api/coverage /api/arr /api/isdr /api/scp /api/scan/inventory /api/scan/coverage"
    )
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
