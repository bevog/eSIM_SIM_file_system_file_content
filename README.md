# eUICC Profile Workbench (combined)

Monorepo for eSIM / UICC **catalog**, **TS.48 inspection**, and **DER/SAIP conversion**, with a COMPRION-workshop-style browser workbench.

See [`docs/COMBINED_PROJECTS.md`](docs/COMBINED_PROJECTS.md) and [`NOTICE.md`](NOTICE.md).

## Quick start

```bash
python3 -m pip install -r requirements.txt
python3 scripts/build_excel.py          # regenerate catalog + viewer/catalog.json
./der/build.sh                          # optional — enables Open DER in the workbench
python3 scripts/serve_workbench.py      # http://127.0.0.1:8000/ (+ /api/*)
```

| Command | What |
|---------|------|
| `python3 scripts/serve_workbench.py` | Workbench UI + APIs (convert, APDU decode, ARR, coverage) |
| `python3 scripts/run_inspector.py --help` | TS.48 inspector CLI |
| `./der/build.sh` then `der/bin/esim_profile_converter …` | DER → JSON/TLV/Annex |
| `python3 scripts/validate_catalog.py` | Catalog integrity |

Workbench APIs (same process as the UI):

| Endpoint | Purpose |
|----------|---------|
| `GET /api/health` | Converter / sample readiness |
| `GET /api/sample-profile` | Load TS.48 BERTLV SUCI sample |
| `POST /api/convert` | DER/bin → profile JSON |
| `POST /api/apdu/decode` | Decode APDU + catalog/TS.48 hits |
| `GET /api/arr` · `/api/arr/<family>/<no>` | Access-rule browser data |
| `GET /api/coverage` | Catalog ↔ TS.48 critical-file coverage |
| `GET /api/isdr` · `/demo` · `/readers` | ISD-R AID + ES10 catalog / synthetic / PC/SC |
| `POST /api/isdr/decode` · `/read` | Decode ES10 response · live allow-listed ISD-R reads |
| `GET /api/scp` · `POST /api/scp/check` | SCP/JavaCard reference · package SD/key audit |
| `POST /api/scp/decode-init-update` | Detect SCP02 vs SCP03 from INIT UPDATE response |
| `POST /api/scan/inventory` · `/coverage` | Package FID inventory vs catalog / TS.48 |

## Specs

| Spec | Role |
|------|------|
| **TCA PI V3.4.1** | Annex A templates, PE, ARR, default fill |
| **ETSI TS 102 221 / 102 222** | UICC FS / FCP |
| **3GPP TS 31.102 / 31.103** | USIM/ISIM layouts |
| **GSMA TS.48 v7** | Generic test profile |
| **GSMA SGP.xx** | RSP status pins (workshop) |

## Repository map

```text
viewer/          Profile Workbench (ePC / ePM / Tracer–style ribbon)
scripts/         Catalog builder, validators, launchers
data/            CSV + reference JSON
inspector/       ← merged ts48-esim-inspector (read/compare card or dump)
der/             ← merged eSIM_DER_parsing (Go SAIP/DER converter)
vendor/          Shared TS.48 workbook
docs/            Hierarchy, combine notes, workshop extracts
```

## Workbench views

| View | PPT source |
|------|------------|
| Profile Elements | ePC PE View |
| File System | ePC FS / ePM Explorer |
| Applications | ePC Application View |
| Validation | ePC Validation |
| Personalization | Variable Editor |
| Opened Package | DER/JSON PE values from converter |
| Compare | Full vs IoT Minimal |
| APDU Trace + live decode | eSIM Tracer Info View |
| ISD-R | Select AID + ES10 reads (EID, profiles, Info1/2, addresses) |
| SCP / JavaCard | SCP02/03/11 catalog, PI services, SD key audit |
| Scan / Inventory | Package FID extract vs catalog (not a live full sweep) |
| ARR Browser | Access-rule hex + referencing files |
| TS.48 Coverage | GTP critical files vs catalog |
| TS.48 / Spec Status | GTP + WS2026 pins |

## Inspector & DER

```bash
# Inspector tests
cd inspector && PYTHONPATH=src pytest -q

# DER converter (Go + libpcsclite-dev)
./der/build.sh
./der/bin/esim_profile_converter -cli \
  -i der/samples/TS48_BERTLV_SUCI.der \
  -o /tmp/out.json -mode export -format json
```

## Scope notes

- Catalog templates use the **latest** PI Annex A sets.
- Content layouts cover high-value EFs only.
- ADF FIDs shown as `XXXX` are temporary install FIDs.
