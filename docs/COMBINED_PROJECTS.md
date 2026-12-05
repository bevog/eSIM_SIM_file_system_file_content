# Combined eSIM monorepo

This repository is the **home** for three formerly separate projects plus the COMPRION-workshop-style workbench.

## Layout

| Path | Former project | Role |
|------|----------------|------|
| `viewer/` + `scripts/` + `data/` | **eSIM_SIM_file_system_file_content** | PI V3.4.1 catalog, Excel builder, Profile Workbench UI |
| `inspector/` | **ts48-esim-inspector** | Live/offline TS.48 profile read & compare (CLI / GUI / web) |
| `der/` | **eSIM_DER_parsing** | SAIP/DER profile package converter (Go) |
| `vendor/` | (shared) | TS.48 v7 workbook used by catalog rebuilds |
| `docs/workshop/` | WS2026 Shenzhen decks | Curated status extracts |

Sibling GitHub repos may still exist for history; **new work belongs here**.

## Workshop-inspired workbench (ribbon)

| Ribbon view | PPT feature |
|-------------|-------------|
| **Profile Elements** | ePC Profile Element View |
| **File System** | ePC File System View / ePM Profile Explorer |
| **Applications** | ePC Application View (SDs / NAAs) |
| **Validation** | ePC Profile Validation |
| **Personalization** | ePC Variable Editor (`SwapNibbles`, `EncodeEfImsi`) |
| **Compare** | ePC compare two file systems |
| **APDU Trace** | eSIM Tracer Info View (offline sample log) |
| **TS.48 / Spec Status** | GTP reference + WS2026 status slides |

## How to run each piece

### Profile Workbench (browser)

```bash
python3 scripts/serve_workbench.py
# http://127.0.0.1:8000/
```

### Catalog rebuild

```bash
python3 -m pip install -r requirements.txt
python3 scripts/validate_catalog.py
python3 scripts/build_excel.py
```

### TS.48 inspector

```bash
python3 -m pip install -r requirements.txt
python3 scripts/run_inspector.py --help
# or: PYTHONPATH=inspector/src python3 -m cli --help
cd inspector && pytest -q
```

### DER / SAIP converter

```bash
# needs Go + libpcsclite-dev
sudo apt-get install -y libpcsclite-dev pkg-config   # Debian/Ubuntu
chmod +x der/build.sh && ./der/build.sh
./der/bin/esim_profile_converter -cli \
  -i der/samples/TS48_BERTLV_SUCI.der \
  -o /tmp/out.json -mode export -format json
```

## Licenses

- Catalog / workbench: see repo root  
- `inspector/`: MIT (see `inspector/LICENSE`)  
- `der/`: Apache-2.0 + MIT `third_party/sim_reader` (see `der/NOTICE.md`)  

## Roadmap

- Workbench “Open” → call `der` converter on uploaded `.der` and show PE/FS views  
- Workbench “Compare” → call `inspector` compare against TS.48 baseline  
- Optional submodule deprecation notices on the old repos  
