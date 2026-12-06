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
    0x88: "AUTHENTICATE",
    0x84: "GET CHALLENGE",
    0xC0: "GET RESPONSE",
    0x70: "MANAGE CHANNEL",
    0xCA: "GET DATA",
    0xE2: "STORE DATA",
    0xF2: "STATUS",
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
        "/api/coverage /api/arr /api/isdr /api/isdr/demo /api/isdr/read"
    )
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
