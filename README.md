# eUICC Profile Workbench

COMPRION-workshop-style lab tool for eSIM / UICC profiles — mirroring **ePC / ePM / eSIM Tracer** view layout from the WS2026 Shenzhen decks.

Built from the PI V3.4.1 Annex A catalog, combined with TS.48 reference data and WS2026 standardization status pins. See [`docs/COMBINED_PROJECTS.md`](docs/COMBINED_PROJECTS.md).

## Specs

| Spec | Role |
|------|------|
| **TCA Profile Package Interoperable Format V3.4.1** | Annex A templates, PE definitions, default fill, access rules |
| **ETSI TS 102 221 / 102 222** | UICC file system framework, FCP, access conditions |
| **3GPP TS 31.102 / 31.103** | USIM/ISIM EF semantics; core byte layouts |
| **GSMA TS.48 v7.0** | Concrete test-profile example / GTP reference |
| **GSMA SGP.xx / TCA** | RSP & profile package status (workshop pin list) |

## Workbench (browser)

```bash
python3 -m http.server 8000 --directory viewer
# open http://127.0.0.1:8000/
```

Ribbon modules aligned with the COMPRION deck feature lists:

| View | PPT source | What you get |
|------|------------|----------------|
| **Profile Elements** | ePC PE View | PE list, ASN.1 fields, mapped files |
| **File System** | ePC / ePM Explorer | MF→DF/ADF tree, ARR, interpretation, Details pane |
| **Applications** | ePC Application View | ISD-R / USIM / ISIM / CSIM / SSIM / IoT |
| **Validation** | ePC Validation | Catalog integrity errors / warnings |
| **Personalization** | ePC Personalization | Variable Editor + `SwapNibbles` / `EncodeEfImsi` |
| **Compare** | ePC FS compare | Full vs IoT Minimal marks |
| **APDU Trace** | eSIM Tracer Info View | Sample log, status colors, decode + catalog link |
| **TS.48 / Spec Status** | GTP + WS2026 status | Reference apps/files + SGP.xx pins |

## Excel / CSV catalog

| Artifact | Description |
|----------|-------------|
| `eSIM_Profile_File_System_Catalog.xlsx` | Multi-sheet workbook (Overview, Summary, File_Catalog, …) |
| `docs/FILE_SYSTEM_LIST.md` | Auto-generated hierarchy |
| `data/*.csv` | Machine-readable exports |
| `viewer/catalog.json` | Explorer payload (tree + layouts + TS.48 + specs) |

### Primary File_Catalog columns

| Column | Meaning |
|--------|---------|
| **File** | FID + file name |
| **File_Type** | MF / DF / ADF / Transparent / Linear Fixed / Cyclic / BER-TLV |
| **Number_of_Records** | Number of records (LF/CY) |
| **Record_Length** | Record length for LF/CY; N/A for TR |
| **File_Length** | File body size (TR size or NB_Rec × Rec_Size) |
| **AC_Deactivate** / **AC_Activate** | Access conditions |
| **File_Mapping** | Hierarchical path (e.g. `3F00/ADF_USIM/6F07`) |
| **Phonebook_File_Type** | PBR object class when applicable |

## Regenerate

```bash
python3 -m pip install -r requirements.txt
python3 scripts/validate_catalog.py
python3 scripts/build_excel.py
```

### TS.48 workbook

Resolution order:

1. `ESIM_TS48_XLSX` / `TS48_XLSX`  
2. `vendor/TS.48 v7.0 eSIM_GTP_Profile_Structure.xlsx` (vendored)  
3. Sibling `eSIM_DER_parsing` checkout  
4. Committed `data/ts48_files.csv` fallback  

## Source layout

| Path | Description |
|------|-------------|
| `scripts/catalog_definitions.py` | Annex A file catalog |
| `scripts/access_rules.py` | ARR tables |
| `scripts/content_layout_core.py` | Core EF field layouts |
| `scripts/build_excel.py` | Excel + CSV + docs + explorer JSON |
| `scripts/validate_catalog.py` | Integrity checks |
| `scripts/hierarchy_docs.py` | Markdown tree |
| `scripts/uicc_names.py` | Shared UICC path/name helpers (from inspector) |
| `data/reference/` | TS.48 reference + curated spec status |
| `docs/workshop/` | Extracted workshop notes (reference) |

## Scope notes

- Multi-version templates use the **latest** complete set (TELECOM v3, OPT-USIM v4, DF-5GS v4, …).
- Content layouts cover high-value EFs only — not every optional EF.
- FID ranges appear as a single range row; ADF FIDs `XXXX` are temporary install FIDs.

## Related projects

- `eSIM_DER_parsing` — SAIP/DER profile converter  
- `ts48-esim-inspector` — live card / dump compare against TS.48  
- `eSIM_simulator` — runtime eSIM simulator  
