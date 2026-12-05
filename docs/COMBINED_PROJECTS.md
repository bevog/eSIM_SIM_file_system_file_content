# Combined eSIM workbench

This repository is the home for a **COMPRION-workshop-style eUICC Profile Explorer**, folding related local projects into one place.

## Sources folded in

| Project | What we took | Role here |
|---------|--------------|-----------|
| **eSIM_SIM_file_system_file_content** (this repo) | PI V3.4.1 Annex A catalog, layouts, ARR, Excel builder | Canonical file-system & content catalog |
| **ts48-esim-inspector** | `ts48_v7_reference.json`, `uicc_names.py`, explorer UX patterns | TS.48 reference view + naming helpers |
| **eSIM_DER_parsing** | Vendored `TS.48 v7.0 eSIM_GTP_Profile_Structure.xlsx` | Live TS.48 workbook for rebuilds |
| **WS2026 Shenzhen / COMPRION slides** | Spec pins + glossary (curated JSON) | Spec Status / Glossary modes |

Sibling repos remain the place for heavy runtime features (PC/SC card I/O, Go DER engine). This workbench focuses on **browse / interpret / reference**, matching the Profile Explorer / File System View role in lab tooling decks.

## Workshop-inspired workbench (ribbon)

Inspired by COMPRION ePM / ePC / eSIM Tracer presentations (not a clone of their products):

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

## Roadmap (from sibling tools)

- APDU log decode against catalog paths (eSIM Tracer–style offline analysis)  
- SAIP/DER package open via `eSIM_DER_parsing` engine  
- Live card compare via `ts48-esim-inspector` transports (read-only)
