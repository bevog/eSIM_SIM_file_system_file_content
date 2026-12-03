# eSIM / UICC Profile File System & Content Catalog

Exhaustive catalog of the **eUICC profile file system and file content** based on:

| Spec | Role |
|------|------|
| **TCA Profile Package Interoperable Format V3.4.1** | Annex A templates, PE definitions, default fill, access rules |
| **ETSI TS 102 221 / 102 222** | UICC file system framework, FCP, access conditions |
| **3GPP TS 31.102 / 31.103** | USIM/ISIM EF semantics; core byte layouts |
| **GSMA TS.48 v7.0** | Concrete test-profile example content |

## Deliverables

| Artifact | Description |
|----------|-------------|
| **`eSIM_Profile_File_System_Catalog.xlsx`** | Full multi-sheet workbook |
| **`viewer/index.html`** | Searchable browser UI (loads `viewer/catalog.json`) |
| **`docs/FILE_SYSTEM_LIST.md`** | Auto-generated hierarchical index |
| **`data/*.csv`** | Machine-readable exports |

### Excel sheets

| Sheet | Content |
|-------|---------|
| Overview | Spec pins and column legend |
| **Summary** | Counts by family, type, and template |
| **File_Catalog** | Full Annex A file list (sorted by path) |
| Access_Rules | PI section 9.9 + IoT section 9.10.3 ARR |
| Content_Layout_Core | Byte-level fields for core EFs + FCP tags |
| FCP_ETSI_102221 | File control parameter reference |
| Template_Index | Template OIDs / PE / counts |
| PE_ASN1_Map | ASN.1 PE field inventory |
| TS48_Example_Files | GSMA TS.48 v7.0 Files Definition |
| TS48_Codes_NAA_RFM | TS.48 codes / NAA / RFM-SD (when workbook present) |
| Sources_Traceability | Row to clause mapping |

### Primary columns (File_Catalog, left to right)

| Column | Meaning |
|--------|---------|
| **File** | FID + file name |
| **File_Type** | MF / DF / ADF / Transparent / Linear Fixed / Cyclic / BER-TLV |
| **Number_of_Records** | Number of records (LF/CY) |
| **Record_Length** | Record length for LF/CY; N/A for TR |
| **File_Length** | File body size (TR size or NB_Rec × Rec_Size) |
| **AC_Deactivate** | Deactivate access condition |
| **AC_Activate** | Activate access condition |
| **File_Mapping** | Hierarchical path (e.g. `3F00/ADF_USIM/6F07`) |
| **Phonebook_File_Type** | Phonebook PBR type (ADN, ANR, EMAIL, ...); empty otherwise |

Additional columns cover SFI, ARR rule number, full AC set, default fill, UST services, PE/template OID, high-update flag, standard source, notes, etc.

## Browse in a browser

```bash
python3 -m http.server 8000 --directory viewer
# open http://127.0.0.1:8000/
```

Filter by profile family, file type, or template; search FID / path / PE; inspect access conditions and core layouts.

## Regenerate

```bash
python3 -m pip install -r requirements.txt
python3 scripts/validate_catalog.py
python3 scripts/build_excel.py
```

### TS.48 workbook (optional)

The builder prefers a live GSMA TS.48 workbook, then falls back to the committed `data/ts48_files.csv`.

Resolution order:

1. `ESIM_TS48_XLSX` (or `TS48_XLSX`) environment variable  
2. `vendor/TS.48 v7.0 eSIM_GTP_Profile_Structure.xlsx`  
3. Sibling repo `../eSIM_DER_parsing/…`  
4. `~/git_projects/eSIM_DER_parsing/…`  
5. Legacy `F:\git_projects\eSIM_DER_parsing\…`

Example:

```bash
export ESIM_TS48_XLSX="/path/to/TS.48 v7.0 eSIM_GTP_Profile_Structure.xlsx"
python3 scripts/build_excel.py
```

## Source data

| Path | Description |
|------|-------------|
| `scripts/catalog_definitions.py` | Annex A file catalog (all templates) |
| `scripts/access_rules.py` | Access rule tables |
| `scripts/content_layout_core.py` | Core EF field layouts |
| `scripts/build_excel.py` | Excel + CSV + docs + viewer JSON builder |
| `scripts/validate_catalog.py` | Integrity checks |
| `scripts/hierarchy_docs.py` | Markdown tree generator |
| `data/file_catalog.csv` | Generated catalog CSV (UTF-8 BOM for Excel) |
| `data/asn1_pe_files.json` | ASN.1 PE field inventory |

## Scope notes

- Multi-version templates use the **latest** complete set (e.g. TELECOM v3, OPT-USIM v4, DF-5GS v4).
- **Content_Layout_Core** covers high-value EFs only (ICCID, IMSI, UST, LOCI family, keys, 5GS, ISIM core, FCP tags)—not every optional EF.
- FID ranges (e.g. ICON, phonebook multi-instance) appear as a single range row.
- ADF FIDs shown as `XXXX` are temporary FIDs assigned at profile install.

## Related projects

- `eSIM_DER_parsing` — PI PDF/ASN.1, TS.48, profile converter
- `eSIM_simulator` — runtime eSIM simulator
