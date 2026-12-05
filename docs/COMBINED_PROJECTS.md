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

## Workshop-inspired modes

Inspired by COMPRION ePM / ePC / eSIM Tracer presentations (not a clone of their products):

1. **File System** — hierarchical MF/DF/ADF tree, attributes, ARR, core byte layouts  
2. **TS.48** — GTP applications & critical files  
3. **Spec Status** — SGP.xx / TCA / SAS version pins from WS2026 status slides  
4. **Glossary** — RSP / UICC terms  

## Roadmap (from sibling tools)

- APDU log decode against catalog paths (eSIM Tracer–style offline analysis)  
- SAIP/DER package open via `eSIM_DER_parsing` engine  
- Live card compare via `ts48-esim-inspector` transports (read-only)
