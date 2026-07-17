# eSIM Profile File System — Hierarchical Index

Generated from PI V3.4.1 Annex A templates (see Excel `File_Catalog` for full attributes).

## MF (`3F00`)

- `2F05` EF_PL  
- `2FE2` EF_ICCID  
- `2F00` EF_DIR  
- `2F06` EF_ARR  
- `2F08` EF_UMPC  
- `7F11` DF_CD → LAUNCHPAD, ICON  
- `7F10` DF_TELECOM → ARR, RMA, SUME, ICE_*, PSISMSC, GRAPHICS, PHONEBOOK, MULTIMEDIA, MMSS, MCS, V2X, A2X  
- `ADF_USIM` (temporary FID)  
- `ADF_ISIM`  
- `ADF_CSIM`  
- `ADF_SSIM`  
- `DF_EAP`  

## ADF_USIM (mandatory PE-USIM)

IMSI, ARR, KEYS, KEYSPS, HPPLMN, UST, FDN, SMS, SMSP, SMSS, SPN, EST, START-HFN, THRESHOLD, PSLOCI, ACC, FPLMN, LOCI, AD, ECC, NETPAR, EPSLOCI, EPSNSC  

Plus OPT-USIM (~89 EFs), DF_PHONEBOOK, DF_GSM-ACCESS (`5F3B`), DF_5GS (`5FC0`), DF_SAIP (`5FD0`), DF_SNPN (`5FE0`), DF_5G_ProSe (`5FF0`).

## ADF_ISIM

IMPI, IMPU, Domain, IST, AD, ARR + optional SMS/GBA/IMS config EFs  

## ADF_CSIM

CDMA NAA mandatory set (~35) + optional (~67)  

## IoT Minimal

Reduced MF + fixed ADF `7FF1` USIM subset + optional 5GS/SAIP  

## Full detail

Open `eSIM_Profile_File_System_Catalog.xlsx` → sheet **File_Catalog**.
Regenerate: `py -3 scripts/build_excel.py`  
