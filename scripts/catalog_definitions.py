"""
PI V3.4.1 Annex A file catalog definitions (latest template versions).
Each entry is a dict with template metadata; builder expands primary columns + AC.
"""

# Field keys used below:
# fid, name, asn1, mapping, ftype, sfi, nb_rec, rec_size, file_size,
# ar, content_req, default, params, svc, high_upd, template, pe, created,
# source, notes, pb_type, tmpl_ver, family

def _e(**kw):
    return kw


def _rows():
    r = []

    # ===================== MF =====================
    T, PE, SRC = "MF", "PE-MF", "PI 3.4.1 §9.2"
    OID = "{2 23 143 1 2 1}"
    r += [
        _e(fid="3F00", name="MF", asn1="mf", mapping="3F00", ftype="MF",
           sfi="", nb_rec="", rec_size="", file_size="", ar=14, content_req="N",
           default="", params="pinStatusTemplateDO", svc="", high_upd="N",
           template=T, pe=PE, created="Y", source=SRC, notes="Master File",
           pb_type="", tmpl_ver="1", family="Full", oid=OID),
        _e(fid="2F05", name="EF_PL", asn1="ef-pl", mapping="3F00/2F05", ftype="TR",
           sfi="05", nb_rec="N/A", rec_size="N/A", file_size="2", ar=1, content_req="N",
           default="FF...FF", params="", svc="", high_upd="N",
           template=T, pe=PE, created="Y", source=SRC, notes="Preferred Languages",
           pb_type="", tmpl_ver="1", family="Full", oid=OID),
        _e(fid="2FE2", name="EF_ICCID", asn1="ef-iccid", mapping="3F00/2FE2", ftype="TR",
           sfi="", nb_rec="N/A", rec_size="N/A", file_size="10", ar=11, content_req="Y",
           default="from Profile Header", params="", svc="", high_upd="N",
           template=T, pe=PE, created="Y", source=SRC, notes="ICCID; content from header",
           pb_type="", tmpl_ver="1", family="Full", oid=OID),
        _e(fid="2F00", name="EF_DIR", asn1="ef-dir", mapping="3F00/2F00", ftype="LF",
           sfi="1E", nb_rec="X", rec_size="X", file_size="", ar=10, content_req="Y",
           default="", params="Record size, File size", svc="", high_upd="N",
           template=T, pe=PE, created="Y", source=SRC, notes="Application Directory",
           pb_type="", tmpl_ver="1", family="Full", oid=OID),
        _e(fid="2F06", name="EF_ARR", asn1="ef-arr", mapping="3F00/2F06", ftype="LF",
           sfi="", nb_rec="X", rec_size="X", file_size="", ar=10, content_req="Y",
           default="", params="Record size, File size", svc="", high_upd="N",
           template=T, pe=PE, created="Y", source=SRC, notes="Access Rule Reference under MF",
           pb_type="", tmpl_ver="1", family="Full", oid=OID),
        _e(fid="2F08", name="EF_UMPC", asn1="ef-umpc", mapping="3F00/2F08", ftype="TR",
           sfi="08", nb_rec="N/A", rec_size="N/A", file_size="5", ar=10, content_req="N",
           default="eUICC platform dependent", params="See Note (byte 2)", svc="", high_upd="N",
           template=T, pe=PE, created="Y", source=SRC,
           notes="UICC Maximum Power Consumption; eUICC may ignore most modifications",
           pb_type="", tmpl_ver="1", family="Full", oid=OID),
    ]

    # ===================== DF CD =====================
    T, PE, SRC = "DF_CD", "PE-CD", "PI 3.4.1 §9.3"
    OID = "{2 23 143 1 2 2}"
    r += [
        _e(fid="7F11", name="DF_CD", asn1="df-cd", mapping="3F00/7F11", ftype="DF",
           sfi="", nb_rec="", rec_size="", file_size="", ar=14, content_req="N",
           default="", params="pinStatusTemplateDO", svc="", high_upd="N",
           template=T, pe=PE, created="N", source=SRC, notes="Capability Directory",
           pb_type="", tmpl_ver="1", family="Full", oid=OID),
        _e(fid="6F01", name="EF_LAUNCHPAD", asn1="ef-launchpad", mapping="3F00/7F11/6F01", ftype="TR",
           sfi="", nb_rec="N/A", rec_size="N/A", file_size="X", ar=2, content_req="Y",
           default="", params="File size", svc="", high_upd="N",
           template=T, pe=PE, created="N", source=SRC, notes="",
           pb_type="", tmpl_ver="1", family="Full", oid=OID),
        _e(fid="6F40-6F7F", name="EF_ICON", asn1="ef-icon", mapping="3F00/7F11/6F40-6F7F", ftype="TR",
           sfi="", nb_rec="N/A", rec_size="N/A", file_size="X", ar=2, content_req="Y",
           default="", params="File size", svc="", high_upd="N",
           template=T, pe=PE, created="N", source=SRC, notes="Multi-instance FID range",
           pb_type="", tmpl_ver="1", family="Full", oid=OID),
    ]

    # ===================== DF TELECOM v3 =====================
    T, PE, SRC = "DF_TELECOM", "PE-TELECOM", "PI 3.4.1 §9.4.2 v3"
    OID = "{2 23 143 1 2 3 3}"
    def tel(fid, name, asn1, path, ftype, sfi, nb, rs, fs, ar, cr, dflt, params, svc="", hu="N", pb="", notes=""):
        return _e(fid=fid, name=name, asn1=asn1, mapping=path, ftype=ftype, sfi=sfi,
                  nb_rec=nb, rec_size=rs, file_size=fs, ar=ar, content_req=cr, default=dflt,
                  params=params, svc=svc, high_upd=hu, template=T, pe=PE, created="N",
                  source=SRC, notes=notes, pb_type=pb, tmpl_ver="3", family="Full", oid=OID)

    r += [
        tel("7F10", "DF_TELECOM", "df-telecom", "3F00/7F10", "DF", "", "", "", "", 14, "N", "", "pinStatusTemplateDO"),
        tel("6F06", "EF_ARR", "ef-arr", "3F00/7F10/6F06", "LF", "", "X", "X", "", 10, "Y", "", "Record size, File size"),
        tel("6F53", "EF_RMA", "ef-rma", "3F00/7F10/6F53", "LF", "", "X", "X", "", 3, "Y", "", "Record size, File size"),
        tel("6F54", "EF_SUME", "ef-sume", "3F00/7F10/6F54", "TR", "", "N/A", "N/A", "22", 3, "Y", "", ""),
        tel("6FE0", "EF_ICE_DN", "ef-ice-dn", "3F00/7F10/6FE0", "LF", "", "50", "24", "1200", 9, "N", "FF…FF", ""),
        tel("6FE1", "EF_ICE_FF", "ef-ice-ff", "3F00/7F10/6FE1", "LF", "", "X", "X", "", 9, "N", "FF…FF", "Record size, File size"),
        tel("6FE5", "EF_PSISMSC", "ef-psismsc", "3F00/7F10/6FE5", "LF", "", "X", "X", "", 5, "Y", "-", "Record size, File size", "12 and 91"),
        tel("5F50", "DF_GRAPHICS", "df-graphics", "3F00/7F10/5F50", "DF", "", "", "", "", 14, "N", "", "pinStatusTemplateDO"),
        tel("4F20", "EF_IMG", "ef-img", "3F00/7F10/5F50/4F20", "LF", "", "X", "X", "", 2, "N", "00 FF...FF", "Record size, File size"),
        tel("4F40-4F7F", "EF_IIDF", "ef-iidf", "3F00/7F10/5F50/4F40-4F7F", "TR", "", "N/A", "N/A", "X", 2, "N", "FF…FF", "File size", notes="Multi-instance"),
        tel("4F21", "EF_ICE_GRAPHICS", "ef-ice-graphics", "3F00/7F10/5F50/4F21", "BER-TLV", "", "N/A", "N/A", "X", 9, "N", "No TLV", "File size"),
        tel("4F01", "EF_LAUNCH_SCWS", "ef-launch-scws", "3F00/7F10/5F50/4F01", "TR", "", "N/A", "N/A", "X", 10, "Y", "", "File size"),
        tel("4F80-4FBF", "EF_ICON", "ef-icon", "3F00/7F10/5F50/4F80-4FBF", "TR", "", "N/A", "N/A", "X", 10, "Y", "", "File size", notes="Multi-instance"),
        tel("5F3A", "DF_PHONEBOOK", "df-phonebook", "3F00/7F10/5F3A", "DF", "", "", "", "", 14, "N", "", "pinStatusTemplateDO"),
        tel("4F30", "EF_PBR", "ef-pbr", "3F00/7F10/5F3A/4F30", "LF", "", "X", "X", "", 2, "Y", "", "Record size, File size", pb="PBR"),
        tel("4F38-4F3F", "EF_EXT1", "ef-ext1", "3F00/7F10/5F3A/4F38-4F3F", "LF", "", "X", "13", "", 5, "N", "00 FF…FF", "File size, SFI", pb="EXT1"),
        tel("4F40-4F47", "EF_AAS", "ef-aas", "3F00/7F10/5F3A/4F40-4F47", "LF", "", "X", "X", "", 5, "N", "FF…FF", "Record size, File size", pb="AAS"),
        tel("4F48-4F4F", "EF_GAS", "ef-gas", "3F00/7F10/5F3A/4F48-4F4F", "LF", "", "X", "X", "", 5, "N", "FF…FF", "Record size, File size", pb="GAS"),
        tel("4F22", "EF_PSC", "ef-psc", "3F00/7F10/5F3A/4F22", "TR", "", "N/A", "N/A", "4", 5, "N", "00 00 00 00", "SFI", pb="PSC"),
        tel("4F23", "EF_CC", "ef-cc", "3F00/7F10/5F3A/4F23", "TR", "", "N/A", "N/A", "2", 5, "N", "00 00", "SFI", hu="Y", pb="CC"),
        tel("4F24", "EF_PUID", "ef-puid", "3F00/7F10/5F3A/4F24", "TR", "", "N/A", "N/A", "2", 5, "N", "00 00", "SFI", hu="Y", pb="PUID"),
        tel("4F50-4F57", "EF_IAP", "ef-iap", "3F00/7F10/5F3A/4F50-4F57", "LF", "", "X", "X", "", 5, "N", "FF…FF", "Record size, File size, SFI", pb="IAP"),
        tel("4F58-4F5F", "EF_ADN", "ef-adn", "3F00/7F10/5F3A/4F58-4F5F", "LF", "", "X", "X", "", 5, "N", "FF…FF", "Record size, File size, SFI", pb="ADN"),
        tel("4F60-4F67", "EF_PBC", "ef-pbc", "3F00/7F10/5F3A/4F60-4F67", "LF", "", "X", "2", "", 5, "N", "00…00", "File size, SFI", pb="PBC"),
        tel("4F68-4F6F", "EF_ANR", "ef-anr", "3F00/7F10/5F3A/4F68-4F6F", "LF", "", "X", "X", "", 5, "N", "FF…FF", "Record size, File size, SFI", pb="ANR"),
        tel("4F70-4F77", "EF_PURI", "ef-puri", "3F00/7F10/5F3A/4F70-4F77", "LF", "", "X", "X", "", 5, "Y", "", "Record size, File size, SFI", pb="PURI"),
        tel("4F78-4F7F", "EF_EMAIL", "ef-email", "3F00/7F10/5F3A/4F78-4F7F", "LF", "", "X", "X", "", 5, "N", "FF…FF", "Record size, File size, SFI", pb="EMAIL"),
        tel("4F80-4F87", "EF_SNE", "ef-sne", "3F00/7F10/5F3A/4F80-4F87", "LF", "", "X", "X", "", 5, "N", "FF…FF", "Record size, File size, SFI", pb="SNE"),
        tel("4F88-4F8F", "EF_UID", "ef-uid", "3F00/7F10/5F3A/4F88-4F8F", "LF", "", "X", "2", "", 5, "N", "00 00", "File size, SFI", pb="UID"),
        tel("4F90-4F97", "EF_GRP", "ef-grp", "3F00/7F10/5F3A/4F90-4F97", "LF", "", "X", "X", "", 5, "N", "00…00", "Record size, File size, SFI", pb="GRP"),
        tel("4F98-4F9F", "EF_CCP1", "ef-ccp1", "3F00/7F10/5F3A/4F98-4F9F", "LF", "", "X", "X", "", 5, "N", "FF…FF", "Record size, File size, SFI", pb="CCP1"),
        tel("5F3B", "DF_MULTIMEDIA", "df-multimedia", "3F00/7F10/5F3B", "DF", "", "", "", "", 14, "N", "", "pinStatusTemplateDO"),
        tel("4F47", "EF_MML", "ef-mml", "3F00/7F10/5F3B/4F47", "BER-TLV", "", "N/A", "N/A", "X", 5, "N", "No TLV", "File size", "67"),
        tel("4F48", "EF_MMDF", "ef-mmdf", "3F00/7F10/5F3B/4F48", "BER-TLV", "", "N/A", "N/A", "X", 5, "N", "No TLV", "File size", "67"),
        tel("5F3C", "DF_MMSS", "df-mmss", "3F00/7F10/5F3C", "DF", "", "", "", "", 14, "N", "", "pinStatusTemplateDO"),
        tel("4F20", "EF_MLPL", "ef-mlpl", "3F00/7F10/5F3C/4F20", "TR", "01", "N/A", "N/A", "X", 2, "Y", "", "File size"),
        tel("4F21", "EF_MSPL", "ef-mspl", "3F00/7F10/5F3C/4F21", "TR", "02", "N/A", "N/A", "X", 2, "Y", "", "File size"),
        tel("4F22", "EF_MMSSMODE", "ef-mmssmode", "3F00/7F10/5F3C/4F22", "TR", "03", "N/A", "N/A", "1", 2, "Y", "", ""),
        tel("5F3D", "DF_MCS", "df-mcs", "3F00/7F10/5F3D", "DF", "", "", "", "", 14, "N", "", "pinStatusTemplateDO"),
        tel("4F01", "EF_MST", "ef-mst", "3F00/7F10/5F3D/4F01", "TR", "01", "N/A", "N/A", "X", 2, "Y", "", "File size", "109 USIM / 15 ISIM"),
        tel("4F02", "EF_MCSCONFIG", "ef-mcs-config", "3F00/7F10/5F3D/4F02", "BER-TLV", "02", "N/A", "N/A", "X", 2, "Y", "", "File size", "109 USIM / 15 ISIM"),
        tel("5F3E", "DF_V2X", "df-v2x", "3F00/7F10/5F3E", "DF", "", "", "", "", 14, "N", "", "pinStatusTemplateDO"),
        tel("4F01", "EF_VST", "ef-vst", "3F00/7F10/5F3E/4F01", "TR", "01", "N/A", "N/A", "X", 2, "Y", "", "File size", "119"),
        tel("4F02", "EF_V2X_CONFIG", "ef-v2x-config", "3F00/7F10/5F3E/4F02", "BER-TLV", "02", "N/A", "N/A", "X", 2, "Y", "", "File size", "119"),
        tel("4F03", "EF_V2XP_PC5", "ef-v2xp-pc5", "3F00/7F10/5F3E/4F03", "TR", "", "N/A", "N/A", "X", 2, "Y", "", "File size", "119 UST / 2 VST"),
        tel("4F04", "EF_V2XP_Uu", "ef-v2xp-Uu", "3F00/7F10/5F3E/4F04", "TR", "", "N/A", "N/A", "X", 2, "Y", "", "File size", "119 UST / 3 VST"),
        tel("5F3F", "DF_A2X", "df-a2x", "3F00/7F10/5F3F", "DF", "", "", "", "", 14, "N", "", "pinStatusTemplateDO", notes="Introduced in TELECOM template v3"),
        tel("4F01", "EF_AST", "ef-ast", "3F00/7F10/5F3F/4F01", "TR", "01", "N/A", "N/A", "X", 2, "Y", "", "File size", "149"),
        tel("4F02", "EF_A2X_CONFIG", "ef-a2x-config", "3F00/7F10/5F3F/4F02", "TR", "02", "N/A", "N/A", "X", 2, "Y", "", "File size", "149 UST / 1 AST"),
        tel("4F03", "EF_A2XP_PC5", "ef-a2xp-pc5", "3F00/7F10/5F3F/4F03", "TR", "03", "N/A", "N/A", "X", 2, "Y", "", "File size", "149 UST / 2 AST"),
        tel("4F04", "EF_A2X_DDAAP_PC5", "ef-a2x-ddaap-pc5", "3F00/7F10/5F3F/4F04", "TR", "04", "N/A", "N/A", "X", 2, "Y", "", "File size", "149 UST / 3 AST"),
        tel("4F05", "EF_A2X_DC2P_PC5", "ef-a2x-dc2p-pc5", "3F00/7F10/5F3F/4F05", "TR", "05", "N/A", "N/A", "X", 2, "Y", "", "File size", "149 UST / 4 AST"),
        tel("4F06", "EF_A2XP_Uu", "ef-a2xp-Uu", "3F00/7F10/5F3F/4F06", "TR", "06", "N/A", "N/A", "X", 2, "Y", "", "File size", "149 UST / 5 AST"),
    ]

    # ===================== USIM mandatory =====================
    T, PE, SRC = "USIM_Mandatory", "PE-USIM", "PI 3.4.1 §9.5.1"
    OID = "{2 23 143 1 2 4 2}"
    base = "3F00/ADF_USIM"

    def us(fid, name, asn1, ftype, sfi, nb, rs, fs, ar, cr, dflt, params="", svc="", hu="N", notes=""):
        return _e(fid=fid, name=name, asn1=asn1, mapping=f"{base}/{fid}" if fid != "XXXX" else base,
                  ftype=ftype, sfi=sfi, nb_rec=nb, rec_size=rs, file_size=fs, ar=ar,
                  content_req=cr, default=dflt, params=params, svc=svc, high_upd=hu,
                  template=T, pe=PE, created="Y", source=SRC, notes=notes, pb_type="",
                  tmpl_ver="2", family="Full", oid=OID)

    r += [
        us("XXXX", "ADF_USIM", "adf-usim", "ADF", "", "", "", "", 14, "N", "", "AID, Temporary FID, pinStatusTemplateDO"),
        us("6F07", "EF_IMSI", "ef-imsi", "TR", "07", "N/A", "N/A", "9", 2, "Y", ""),
        us("6F06", "EF_ARR", "ef-arr", "LF", "17", "X", "X", "", 10, "Y", "", "Record size, File size"),
        us("6F08", "EF_KEYS", "ef-keys", "TR", "08", "N/A", "N/A", "33", 5, "N", "07FF…FF", hu="Y"),
        us("6F09", "EF_KEYSPS", "ef-keysPS", "TR", "09", "N/A", "N/A", "33", 5, "N", "07FF…FF", hu="Y"),
        us("6F31", "EF_HPPLMN", "ef-hpplmn", "TR", "12", "N/A", "N/A", "1", 2, "N", "0A"),
        us("6F38", "EF_UST", "ef-ust", "TR", "04", "N/A", "N/A", "See NOTE", 2, "Y", "", notes="eUICC rewrites unsupported service bits; size may not cover all Rel-17 services"),
        us("6F3B", "EF_FDN", "ef-fdn", "LF", "", "20", "26", "520", 8, "N", "FF…FF", svc="2 or 89"),
        us("6F3C", "EF_SMS", "ef-sms", "LF", "", "10", "176", "1760", 5, "N", "00 FF…FF", svc="10"),
        us("6F42", "EF_SMSP", "ef-smsp", "LF", "", "1", "38", "38", 5, "N", "FF...FF", svc="12"),
        us("6F43", "EF_SMSS", "ef-smss", "TR", "", "N/A", "N/A", "2", 5, "N", "FF FF", svc="10"),
        us("6F46", "EF_SPN", "ef-spn", "TR", "10", "N/A", "N/A", "17", 10, "Y", "", svc="19"),
        us("6F56", "EF_EST", "ef-est", "TR", "05", "N/A", "N/A", "1", 8, "Y", "", svc="2,6,34 or 35"),
        us("6F5B", "EF_START_HFN", "ef-start-hfn", "TR", "0F", "N/A", "N/A", "6", 5, "N", "F00000 F00000", hu="Y"),
        us("6F5C", "EF_THRESHOLD", "ef-threshold", "TR", "10", "N/A", "N/A", "3", 2, "N", "FF FF FF"),
        us("6F73", "EF_PSLOCI", "ef-psloci", "TR", "0C", "N/A", "N/A", "14", 5, "N", "FF…FF 00 00 FF 01", hu="Y"),
        us("6F78", "EF_ACC", "ef-acc", "TR", "06", "N/A", "N/A", "2", 2, "Y", ""),
        us("6F7B", "EF_FPLMN", "ef-fplmn", "TR", "0D", "N/A", "N/A", "12", 5, "N", "FF…FF"),
        us("6F7E", "EF_LOCI", "ef-loci", "TR", "0B", "N/A", "N/A", "11", 5, "N", "FFFFFFFFFFFFFF0000 FF 01", hu="Y"),
        us("6FAD", "EF_AD", "ef-ad", "TR", "03", "N/A", "N/A", "4", 10, "N", "00 00 00 02"),
        us("6FB7", "EF_ECC", "ef-ecc", "LF", "01", "1", "4", "4", 10, "Y", ""),
        us("6FC4", "EF_NETPAR", "ef-netpar", "TR", "", "N/A", "N/A", "128", 5, "N", "FF…FF", hu="Y"),
        us("6FE3", "EF_EPSLOCI", "ef-epsloci", "TR", "1E", "N/A", "N/A", "18", 5, "N", "FF…FFFFFF0000 01", svc="85", hu="Y"),
        us("6FE4", "EF_EPSNSC", "ef-epsnsc", "LF", "18", "1", "80", "80", 5, "N", "FF…FF", svc="85", hu="Y"),
    ]

    # ===================== OPT-USIM v4 (latest) =====================
    T, PE, SRC = "OPT_USIM", "PE-OPT-USIM", "PI 3.4.1 §9.5.2.4 v4"
    OID = "{2 23 143 1 2 5 4}"

    def ou(fid, name, asn1, ftype, sfi, nb, rs, fs, ar, cr, dflt, params="", svc="", hu="N", ver="2", notes=""):
        return _e(fid=fid, name=name, asn1=asn1, mapping=f"{base}/{fid}",
                  ftype=ftype, sfi=sfi, nb_rec=nb, rec_size=rs, file_size=fs, ar=ar,
                  content_req=cr, default=dflt, params=params, svc=str(svc), high_upd=hu,
                  template=T, pe=PE, created="N", source=SRC, notes=notes, pb_type="",
                  tmpl_ver=ver, family="Full", oid=OID)

    opt_usim = [
        ("6F05", "EF_LI", "ef-li", "TR", "02", "N/A", "N/A", "6", 1, "N", "FF...FF"),
        ("6F37", "EF_ACMmax", "ef-acmax", "TR", "", "N/A", "N/A", "3", 5, "N", "000000", "", "13"),
        ("6F39", "EF_ACM", "ef-acm", "CY", "", "1", "3", "3", 7, "N", "000000", "", "13", "Y"),
        ("6F3E", "EF_GID1", "ef-gid1", "TR", "", "N/A", "N/A", "8", 2, "Y", "", "", "17"),
        ("6F3F", "EF_GID2", "ef-gid2", "TR", "", "N/A", "N/A", "8", 2, "Y", "", "", "18"),
        ("6F40", "EF_MSISDN", "ef-msisdn", "LF", "", "1", "24", "24", 2, "N", "FF...FF", "", "21"),
        ("6F41", "EF_PUCT", "ef-puct", "TR", "", "N/A", "N/A", "5", 5, "N", "FFFFFF0000", "", "13"),
        ("6F45", "EF_CBMI", "ef-cbmi", "TR", "", "N/A", "N/A", "10", 5, "N", "FF...FF", "", "15"),
        ("6F48", "EF_CBMID", "ef-cbmid", "TR", "0E", "N/A", "N/A", "10", 2, "N", "FF...FF", "", "19"),
        ("6F49", "EF_SDN", "ef-sdn", "LF", "", "10", "24", "240", 2, "N", "FF...FF", "", "4 or 89"),
        ("6F4B", "EF_EXT2", "ef-ext2", "LF", "", "10", "13", "130", 8, "N", "00 FF...FF", "", "3"),
        ("6F4C", "EF_EXT3", "ef-ext3", "LF", "", "10", "13", "130", 2, "N", "00 FF...FF", "", "5"),
        ("6F50", "EF_CBMIR", "ef-cbmir", "TR", "", "N/A", "N/A", "20", 5, "N", "FF...FF", "", "16"),
        ("6F60", "EF_PLMNwAct", "ef-plmnwact", "TR", "0A", "N/A", "N/A", "40", 5, "N", "Repeat FFFFFF0000", "", "20"),
        ("6F61", "EF_OPLMNwAcT", "ef-oplmnwact", "TR", "11", "N/A", "N/A", "40", 2, "N", "Repeat FFFFFF0000", "", "42"),
        ("6F62", "EF_HPLMNwAcT", "ef-hplmnwact", "TR", "13", "N/A", "N/A", "5", 2, "N", "Repeat FFFFFF0000", "", "43"),
        ("6F2C", "EF_DCK", "ef-dck", "TR", "", "N/A", "N/A", "16", 5, "N", "FF...FF", "", "36"),
        ("6F32", "EF_CNL", "ef-cnl", "TR", "", "N/A", "N/A", "30", 2, "N", "FF...FF", "", "37"),
        ("6F47", "EF_SMSR", "ef-smsr", "LF", "", "10", "30", "300", 5, "N", "00 FF...FF", "", "11"),
        ("6F4D", "EF_BDN", "ef-bdn", "LF", "", "10", "25", "250", 8, "N", "FF...FF", "", "6"),
        ("6F4E", "EF_EXT5", "ef-ext5", "LF", "", "10", "13", "130", 5, "N", "00 FF...FF", "", "44"),
        ("6F4F", "EF_CCP2", "ef-ccp2", "LF", "16", "5", "15", "75", 5, "N", "FF...FF", "", "14"),
        ("6F55", "EF_EXT4", "ef-ext4", "LF", "", "10", "13", "130", 8, "N", "00 FF...FF", "", "7"),
        ("6F57", "EF_ACL", "ef-acl", "TR", "", "N/A", "N/A", "101", 8, "N", "00 FF…FF", "", "35"),
        ("6F58", "EF_CMI", "ef-cmi", "LF", "", "10", "11", "110", 2, "N", "FF...FF", "", "6"),
        ("6F80", "EF_ICI", "ef-ici", "CY", "14", "20", "38", "760", 5, "N", "FF…FF 000000 00 01FFFF", "", "9", "Y"),
        ("6F81", "EF_OCI", "ef-oci", "CY", "15", "20", "37", "740", 5, "N", "FF…FF 000000 01FFFF", "", "8", "Y"),
        ("6F82", "EF_ICT", "ef-ict", "CY", "", "1", "3", "3", 7, "N", "000000", "", "9", "Y"),
        ("6F83", "EF_OCT", "ef-oct", "CY", "", "1", "3", "3", 7, "N", "000000", "", "8", "Y"),
        ("6FB1", "EF_VGCS", "ef-vgcs", "TR", "", "N/A", "N/A", "20", 2, "Y", "", "", "57"),
        ("6FB2", "EF_VGCSS", "ef-vgcss", "TR", "", "N/A", "N/A", "7", 5, "Y", "", "", "57"),
        ("6FB3", "EF_VBS", "ef-vbs", "TR", "", "N/A", "N/A", "20", 2, "Y", "", "", "58"),
        ("6FB4", "EF_VBSS", "ef-vbss", "TR", "", "N/A", "N/A", "7", 2, "Y", "", "", "58"),
        ("6FB5", "EF_eMLPP", "ef-emlpp", "TR", "", "N/A", "N/A", "2", 2, "Y", "", "", "24"),
        ("6FB6", "EF_AaeM", "ef-aaem", "TR", "", "N/A", "N/A", "1", 5, "N", "00", "", "25"),
        ("6FC3", "EF_HiddenKey", "ef-hiddenkey", "TR", "", "N/A", "N/A", "4", 5, "N", "FF…FF"),
        ("6FC5", "EF_PNN", "ef-pnn", "LF", "19", "10", "16", "160", 10, "Y", "", "", "45"),
        ("6FC6", "EF_OPL", "ef-opl", "LF", "1A", "5", "8", "40", 10, "Y", "", "", "46"),
        ("6FC7", "EF_MBDN", "ef-mbdn", "LF", "", "3", "24", "72", 5, "Y", "", "", "47"),
        ("6FC8", "EF_EXT6", "ef-ext6", "LF", "", "10", "13", "130", 5, "N", "00 FF...FF", "", "47"),
        ("6FC9", "EF_MBI", "ef-mbi", "LF", "", "10", "5", "50", 5, "Y", "", "", "47"),
        ("6FCA", "EF_MWIS", "ef-mwis", "LF", "", "10", "6", "60", 5, "N", "00 00 00 00 00", "", "48", "Y"),
        ("6FCB", "EF_CFIS", "ef-cfis", "LF", "", "10", "16", "160", 5, "N", "01 00 FF...FF", "", "49"),
        ("6FCC", "EF_EXT7", "ef-ext7", "LF", "", "10", "13", "130", 5, "N", "00 FF...FF", "", "49"),
        ("6FCD", "EF_SPDI", "ef-spdi", "TR", "1B", "N/A", "N/A", "17", 2, "Y", "", "", "51"),
        ("6FCE", "EF_MMSN", "ef-mmsn", "LF", "", "10", "6", "60", 5, "N", "00 00 00 FF…FF", "", "52"),
        ("6FCF", "EF_EXT8", "ef-ext8", "LF", "", "10", "13", "130", 5, "N", "00 FF...FF", "", "53"),
        ("6FD0", "EF_MMSICP", "ef-mmsicp", "TR", "", "N/A", "N/A", "100", 2, "N", "FF…FF", "", "52"),
        ("6FD1", "EF_MMSUP", "ef-mmsup", "LF", "", "X", "X", "", 5, "N", "FF…FF", "Record size, File size", "52"),
        ("6FD2", "EF_MMSUCP", "ef-mmsucp", "TR", "", "N/A", "N/A", "100", 5, "N", "FF…FF", "", "52 or 55"),
        ("6FD3", "EF_NIA", "ef-nia", "LF", "", "5", "11", "55", 2, "N", "FF...FF", "", "56"),
        ("6FD4", "EF_VGCSCA", "ef-vgcsca", "TR", "", "N/A", "N/A", "X", 2, "N", "00…00", "File size", "64"),
        ("6FD5", "EF_VBSCA", "ef-vbsca", "TR", "", "N/A", "N/A", "X", 2, "N", "00…00", "File size", "65"),
        ("6FD6", "EF_GBABP", "ef-gbabp", "TR", "", "N/A", "N/A", "X", 5, "N", "FF…FF", "File size", "68", "N", "2", "Skip if eUICC OS lacks GBA"),
        ("6FD7", "EF_MSK", "ef-msk", "LF", "", "X", "X", "", 2, "N", "FF...FF", "Record size, File size", "69", "Y", "2", "Skip if eUICC OS lacks MBMS"),
        ("6FD8", "EF_MUK", "ef-muk", "LF", "", "X", "X", "", 2, "N", "FF...FF", "Record size, File size", "69", "N", "2", "Skip if eUICC OS lacks MBMS"),
        ("6FD9", "EF_EHPLMN", "ef-ehplmn", "TR", "1D", "N/A", "N/A", "15", 2, "N", "FF…FF", "", "71"),
        ("6FDA", "EF_GBANL", "ef-gbanl", "LF", "", "X", "X", "", 2, "N", "FF...FF", "Record size, File size", "68", "N", "2", "Skip if no GBA"),
        ("6FDB", "EF_EHPLMNPI", "ef-ehplmnpi", "TR", "", "N/A", "N/A", "1", 2, "N", "00", "", "71 or 73"),
        ("6FDC", "EF_LRPLMNSI", "ef-lrplmnsi", "TR", "", "N/A", "N/A", "1", 2, "N", "00", "", "74"),
        ("6FDD", "EF_NAFKCA", "ef-nafkca", "LF", "", "X", "X", "", 2, "N", "FF…FF", "Record size, File size", "68 or 76", "N", "2", "Skip if no GBA"),
        ("6FDE", "EF_SPNI", "ef-spni", "TR", "", "N/A", "N/A", "X", 10, "N", "00 FF…FF", "File size", "78"),
        ("6FDF", "EF_PNNI", "ef-pnni", "LF", "", "X", "X", "", 10, "N", "00 FF…FF", "Record size, File size", "79"),
        ("6FE2", "EF_NCP_IP", "ef-ncp-ip", "LF", "", "X", "X", "", 2, "Y", "", "Record size, File size", "80"),
        ("6FE6", "EF_UFC", "ef-ufc", "TR", "", "N/A", "N/A", "30", 10, "N", "80 1E 60 C0 1E 90 00 80 04 00 00 00 …", ""),
        ("6FE8", "EF_NASCONFIG", "ef-nasconfig", "TR", "", "N/A", "N/A", "18", 2, "Y", "", "", "96"),
        ("6FE7", "EF_UICCIARI", "ef-uicciari", "LF", "", "X", "X", "", 2, "Y", "", "Record size, File size", "95", "N", "2", "Prefer ISIM if present"),
        ("6FEC", "EF_PWS", "ef-pws", "TR", "", "N/A", "N/A", "X", 10, "Y", "", "File size", "97"),
        ("6FED", "EF_FDNURI", "ef-fdnuri", "LF", "", "X", "X", "", 8, "N", "FF…FF", "Record size, File size", "2 or 99"),
        ("6FEE", "EF_BDNURI", "ef-bdnuri", "LF", "", "X", "X", "", 8, "N", "FF…FF", "Record size, File size", "6 or 99"),
        ("6FEF", "EF_SDNURI", "ef-sdnuri", "LF", "", "X", "X", "", 2, "N", "FF…FF", "Record size, File size", "4 or 99"),
        ("6FF0", "EF_IAL", "ef-ial", "LF", "", "X", "X", "", 3, "Y", "", "Record size, File size", "10.2"),
        ("6FF1", "EF_IPS", "ef-ips", "CY", "10", "X", "4", "", 10, "N", "FF…FF", "File size", "10.2", "Y"),
        ("6FF2", "EF_IPD", "ef-ipd", "LF", "", "X", "X", "", 3, "N", "FF…FF", "Record size, File size", "10.2", "Y"),
        ("6FF3", "EF_ePDGId", "ef-epdgid", "TR", "", "N/A", "N/A", "X", 2, "Y", "", "File size", "106 and 107", "N", "2"),
        ("6FF4", "EF_ePDGSelection", "ef-epdgselection", "TR", "", "N/A", "N/A", "X", 2, "Y", "", "File size", "106 and 107", "N", "2"),
        ("6FF5", "EF_ePDGIdEm", "ef-epdgidem", "TR", "", "N/A", "N/A", "X", 2, "Y", "", "File size", "110 and 111", "N", "2"),
        ("6FF6", "EF_ePDGSelectionEm", "ef-epdgselectionem", "TR", "", "N/A", "N/A", "X", 2, "Y", "", "File size", "110 and 111", "N", "2"),
        ("6FF7", "EF_FromPreferred", "ef-frompreferred", "TR", "", "N/A", "N/A", "1", 2, "N", "00", "", "114", "N", "2", "Prefer ISIM if present"),
        ("6FF8", "EF_IMSConfigData", "ef-imsconfigdata", "BER-TLV", "", "N/A", "N/A", "X", 2, "Y", "", "File size", "115", "N", "2", "Prefer ISIM if present"),
        ("6FF9", "EF_3GPPPSDATAOFF", "ef-3gpppsdataoff", "TR", "", "N/A", "N/A", "4", 2, "Y", "", "", "117", "N", "2"),
        ("6FFA", "EF_3GPPPSDATAOFFservicelist", "ef-3gpppsdataoffservicelist", "LF", "", "X", "X", "", 2, "Y", "", "Record size, File size", "118", "N", "2"),
        ("6FFC", "EF_XCAPConfigData", "ef-xcapconfigdata", "BER-TLV", "", "N/A", "N/A", "X", 2, "Y", "", "File size", "120", "N", "2", "Prefer ISIM if present"),
        ("6FFD", "EF_EARFCNList", "ef-earfcnlist", "TR", "", "N/A", "N/A", "X", 10, "Y", "", "File size", "121", "N", "2"),
        ("6FFE", "EF_MuDMiDConfigData", "ef-mudmidconfigdata", "BER-TLV", "", "N/A", "N/A", "X", 2, "Y", "", "File size", "134", "N", "2", "Prefer ISIM if present"),
        ("6F01", "EF_eAKA", "ef-eaka", "TR", "", "N/A", "N/A", "1", 3, "Y", "", "", "", "N", "3"),
        ("6F02", "EF_OCST", "ef-ocst", "TR", "", "N/A", "N/A", "X", 2, "Y", "", "File size", "148", "N", "4"),
        ("6F0A", "EF_AC_GBAUAPI", "ef-ac-gbauapi", "LF", "", "X", "X", "", 3, "Y", "", "Record size, File size", "68", "N", "4", "Prefer ISIM if present"),
        ("6F0B", "EF_IMSDCI", "ef-imsdci", "TR", "", "N/A", "N/A", "1", 2, "Y", "", "", "150", "N", "4", "Prefer ISIM if present"),
    ]
    for row in opt_usim:
        # unpack flexible tuple lengths
        fid, name, asn1, ftype, sfi, nb, rs, fs, ar, cr, dflt = row[:11]
        params = row[11] if len(row) > 11 else ""
        svc = row[12] if len(row) > 12 else ""
        hu = row[13] if len(row) > 13 else "N"
        ver = row[14] if len(row) > 14 else "2"
        notes = row[15] if len(row) > 15 else ""
        r.append(ou(fid, name, asn1, ftype, sfi, nb, rs, fs, ar, cr, dflt, params, svc, hu, ver, notes))

    # ===================== PE-PHONEBOOK (USIM-level, same as TELECOM phonebook) =====================
    T, PE, SRC = "DF_PHONEBOOK_USIM", "PE-PHONEBOOK", "PI 3.4.1 §9.5.3"
    OID = "{2 23 143 1 2 6}"
    pb_base = "3F00/ADF_USIM/5F3A"
    for e in list(r):
        if e.get("mapping", "").startswith("3F00/7F10/5F3A"):
            m = e["mapping"].replace("3F00/7F10/5F3A", pb_base)
            r.append({**e, "mapping": m, "template": T, "pe": PE, "source": SRC, "oid": OID,
                      "asn1": e["asn1"], "notes": (e.get("notes") or "") + " USIM-level phonebook PE"})

    # ===================== GSM-ACCESS =====================
    T, PE, SRC = "DF_GSM_ACCESS", "PE-GSM-ACCESS", "PI 3.4.1 §9.5.4"
    OID = "{2 23 143 1 2 7}"
    ga = "3F00/ADF_USIM/5F3B"

    def g(fid, name, asn1, ftype, sfi, nb, rs, fs, ar, cr, dflt, svc="", hu="N"):
        return _e(fid=fid, name=name, asn1=asn1, mapping=f"{ga}/{fid}" if fid != "5F3B" else ga,
                  ftype=ftype, sfi=sfi, nb_rec=nb, rec_size=rs, file_size=fs, ar=ar,
                  content_req=cr, default=dflt, params="", svc=svc, high_upd=hu,
                  template=T, pe=PE, created="N", source=SRC, notes="", pb_type="",
                  tmpl_ver="1", family="Full", oid=OID)

    r += [
        _e(fid="5F3B", name="DF_GSM_ACCESS", asn1="df-gsm-access", mapping=ga, ftype="DF",
           sfi="", nb_rec="", rec_size="", file_size="", ar=14, content_req="N", default="",
           params="pinStatusTemplateDO", svc="", high_upd="N", template=T, pe=PE, created="N",
           source=SRC, notes="", pb_type="", tmpl_ver="1", family="Full", oid=OID),
        g("4F20", "EF_Kc", "ef-kc", "TR", "01", "N/A", "N/A", "9", 5, "N", "FF FF FF FF FF FF FF FF 07", "27", "Y"),
        g("4F52", "EF_KcGPRS", "ef-kcgprs", "TR", "02", "N/A", "N/A", "9", 5, "N", "FF FF FF FF FF FF FF FF 07", "27", "Y"),
        g("4F63", "EF_CPBCCH", "ef-cpbcch", "TR", "", "N/A", "N/A", "10", 5, "N", "FF..FF", "39", "Y"),
        g("4F64", "EF_InvScan", "ef-invscan", "TR", "", "N/A", "N/A", "1", 2, "N", "00", "40"),
    ]

    # ===================== DF 5GS v4 =====================
    T, PE, SRC = "DF_5GS", "PE-DF-5GS", "PI 3.4.1 §9.5.11.4 v4"
    OID = "{2 23 143 1 2 13 4}"
    b5 = "3F00/ADF_USIM/5FC0"

    def f5(fid, name, asn1, ftype, sfi, nb, rs, fs, ar, cr, dflt, params="", svc="", hu="N", ver="4", notes=""):
        return _e(fid=fid, name=name, asn1=asn1, mapping=f"{b5}/{fid}" if fid != "5FC0" else b5,
                  ftype=ftype, sfi=sfi, nb_rec=nb, rec_size=rs, file_size=fs, ar=ar,
                  content_req=cr, default=dflt, params=params, svc=str(svc), high_upd=hu,
                  template=T, pe=PE, created="N", source=SRC, notes=notes, pb_type="",
                  tmpl_ver=ver, family="Full", oid=OID)

    r += [
        f5("5FC0", "DF_5GS", "df-df-5gs", "DF", "", "", "", "", 14, "N", "", "pinStatusTemplateDO"),
        f5("4F01", "EF_5GS3GPPLOCI", "ef-5gs3gpploci", "TR", "01", "N/A", "N/A", "20", 5, "N",
           "FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF00000001", "", "122", "Y"),
        f5("4F02", "EF_5GSN3GPPLOCI", "ef-5gsn3gpploci", "TR", "02", "N/A", "N/A", "20", 5, "N",
           "FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF00000001", "", "122", "Y"),
        f5("4F03", "EF_5GS3GPPNSC", "ef-5gs3gppnsc", "LF", "03", "2", "62", "124", 5, "N", "FF..FF",
           "", "122 and 136", "Y", "3", "If UST svc 136 unavailable: 1 record"),
        f5("4F04", "EF_5GSN3GPPNSC", "ef-5gsn3gppnsc", "LF", "04", "2", "62", "124", 5, "N", "FF..FF",
           "", "122 and 136", "Y", "3", "If UST svc 136 unavailable: 1 record"),
        f5("4F05", "EF_5GAUTHKEYS", "ef-5gauthkeys", "TR", "05", "N/A", "N/A", "110", 5, "N", "FF..FF", "", "123", "Y"),
        f5("4F06", "EF_UAC_AIC", "ef-uac-aic", "TR", "06", "N/A", "N/A", "4", 2, "Y", "", "", "126"),
        f5("4F07", "EF_SUCI_Calc_Info", "ef-suci-calc-info", "TR", "07", "N/A", "N/A", "X", 2, "N", "FF..FF", "File size", "124"),
        f5("4F08", "EF_OPL5G", "ef-opl5g", "LF", "08", "X", "10", "", 10, "N", "FF..FF", "File size", "129"),
        f5("4F09", "EF_SUPINAI", "ef-supinai", "TR", "09", "N/A", "N/A", "X", 2, "Y", "", "File size", "130"),
        f5("4F0A", "EF_Routing_Indicator", "ef-routing-indicator", "TR", "0A", "N/A", "N/A", "4", 2, "N", "F0FF0000", "", "124", "N", "4"),
        f5("4F0B", "EF_URSP", "ef-ursp", "BER-TLV", "", "N/A", "N/A", "X", 2, "N", "No TLV", "File size", "132", "N", "2"),
        f5("4F0C", "EF_TN3GPPSNN", "ef-tn3gppsnn", "TR", "0C", "N/A", "N/A", "1", 2, "N", "00", "", "135", "N", "2"),
        f5("4F0D", "EF_CAG", "ef-cag", "TR", "0D", "N/A", "N/A", "2", 2, "Y", "", "", "137", "N", "4"),
        f5("4F0E", "EF_SOR_CMCI", "ef-sor-cmci", "TR", "0E", "N/A", "N/A", "X", 2, "Y", "", "File size", "138", "N", "4"),
        f5("4F0F", "EF_DRI", "ef-dri", "TR", "0F", "N/A", "N/A", "7", 2, "Y", "", "", "140", "N", "4"),
        f5("4F10", "EF_5GSEDRX", "ef-5gsedrx", "TR", "10", "N/A", "N/A", "2", 2, "Y", "", "", "141", "N", "4"),
        f5("4F11", "EF_5GNSWO_CONF", "ef-5gnswo-conf", "TR", "11", "N/A", "N/A", "1", 2, "Y", "", "", "142", "N", "4"),
        f5("4F15", "EF_MCHPPLMN", "ef-mchpplmn", "TR", "15", "N/A", "N/A", "1", 2, "Y", "", "", "144", "N", "4"),
        f5("4F16", "EF_KAUSF_DERIVATION", "ef-kausf-derivation", "TR", "16", "N/A", "N/A", "1", 2, "Y", "", "", "145", "N", "4"),
    ]

    # ===================== DF SAIP =====================
    T, PE, SRC = "DF_SAIP", "PE-DF-SAIP", "PI 3.4.1 §9.5.12"
    OID = "{2 23 143 1 2 14}"
    r += [
        _e(fid="5FD0", name="DF_SAIP", asn1="df-df-saip", mapping="3F00/ADF_USIM/5FD0", ftype="DF",
           sfi="", nb_rec="", rec_size="", file_size="", ar=14, content_req="N", default="",
           params="pinStatusTemplateDO", svc="", high_upd="N", template=T, pe=PE, created="N",
           source=SRC, notes="", pb_type="", tmpl_ver="1", family="Full", oid=OID),
        _e(fid="4F01", name="EF_SUCI_Calc_Info_USIM", asn1="ef-suci-calc-info-usim",
           mapping="3F00/ADF_USIM/5FD0/4F01", ftype="TR", sfi="", nb_rec="N/A", rec_size="N/A",
           file_size="X", ar=3, content_req="N", default="FF..FF", params="File size", svc="125",
           high_upd="N", template=T, pe=PE, created="N", source=SRC, notes="", pb_type="",
           tmpl_ver="1", family="Full", oid=OID),
    ]

    # ===================== DF SNPN v2 =====================
    T, PE, SRC = "DF_SNPN", "PE-DF-SNPN", "PI 3.4.1 §9.5.13 v2"
    OID = "{2 23 143 1 2 15 2}"
    r += [
        _e(fid="5FE0", name="DF_SNPN", asn1="df-df-snpn", mapping="3F00/ADF_USIM/5FE0", ftype="DF",
           sfi="", nb_rec="", rec_size="", file_size="", ar=14, content_req="N", default="",
           params="pinStatusTemplateDO", svc="", high_upd="N", template=T, pe=PE, created="N",
           source=SRC, notes="", pb_type="", tmpl_ver="2", family="Full", oid=OID),
        _e(fid="4F01", name="EF_PWS_SNPN", asn1="ef-pws-snpn", mapping="3F00/ADF_USIM/5FE0/4F01",
           ftype="TR", sfi="01", nb_rec="N/A", rec_size="N/A", file_size="1", ar=10, content_req="Y",
           default="", params="", svc="143", high_upd="N", template=T, pe=PE, created="N",
           source=SRC, notes="", pb_type="", tmpl_ver="2", family="Full", oid=OID),
        _e(fid="4F02", name="EF_NID", asn1="ef-nid", mapping="3F00/ADF_USIM/5FE0/4F02",
           ftype="LF", sfi="02", nb_rec="X", rec_size="6", file_size="", ar=10, content_req="Y",
           default="", params="File size", svc="146", high_upd="N", template=T, pe=PE, created="N",
           source=SRC, notes="", pb_type="", tmpl_ver="2", family="Full", oid=OID),
    ]

    # ===================== DF 5G ProSe v2 =====================
    T, PE, SRC = "DF_5G_ProSe", "PE-DF-5GPROSE", "PI 3.4.1 §9.5.14.3 v2"
    OID = "{2 23 143 1 2 16 2}"
    bp = "3F00/ADF_USIM/5FF0"
    prose = [
        ("5FF0", "DF_5G_ProSe", "df-df-5g-prose", "DF", "", "", "", "", 14, "N", "", "", ""),
        ("4F01", "EF_5G_PROSE_ST", "ef-5g-prose-st", "TR", "01", "N/A", "N/A", "1", 2, "Y", "", "139"),
        ("4F02", "EF_5G_PROSE_DD", "ef-5g-prose-dd", "TR", "02", "N/A", "N/A", "26", 2, "Y", "", "139 and 1*"),
        ("4F03", "EF_5G_PROSE_DC", "ef-5g-prose-dc", "TR", "03", "N/A", "N/A", "12", 2, "Y", "", "139 and 2*"),
        ("4F04", "EF_5G_PROSE_U2NRU", "ef-5g-prose-u2nru", "TR", "04", "N/A", "N/A", "32", 2, "Y", "", "139 and 3*"),
        ("4F05", "EF_5G_PROSE_RU", "ef-5g-prose-ru", "TR", "05", "N/A", "N/A", "29", 2, "Y", "", "139 and 4*"),
        ("4F06", "EF_5G_PROSE_UIR", "ef-5g-prose-uir", "TR", "06", "N/A", "N/A", "32", 2, "Y", "", "139 and 5*"),
        ("4F07", "EF_5G_PROSE_U2URU", "ef-5g-prose-u2uru", "TR", "07", "N/A", "N/A", "46", 2, "Y", "", "139 and 6*", "2"),
        ("4F08", "EF_5G_PROSE_EU", "ef-5g-prose-eu", "TR", "08", "N/A", "N/A", "46", 2, "Y", "", "139 and 7*", "2"),
    ]
    for item in prose:
        fid, name, asn1, ftype, sfi, nb, rs, fs, ar, cr, dflt = item[:11]
        svc = item[11] if len(item) > 11 else ""
        ver = item[12] if len(item) > 12 else "2"
        r.append(_e(fid=fid, name=name, asn1=asn1,
                    mapping=bp if fid == "5FF0" else f"{bp}/{fid}",
                    ftype=ftype, sfi=sfi, nb_rec=nb, rec_size=rs, file_size=fs, ar=ar,
                    content_req=cr, default=dflt, params="pinStatusTemplateDO" if ftype == "DF" else "",
                    svc=svc, high_upd="N", template=T, pe=PE, created="N", source=SRC,
                    notes="* = service bit in EF_5G_PROSE_ST", pb_type="", tmpl_ver=ver,
                    family="Full", oid=OID))

    # ===================== ISIM mandatory =====================
    T, PE, SRC = "ISIM_Mandatory", "PE-ISIM", "PI 3.4.1 §9.6.1"
    OID = "{2 23 143 1 2 8}"
    bi = "3F00/ADF_ISIM"
    r += [
        _e(fid="XXXX", name="ADF_ISIM", asn1="adf-isim", mapping=bi, ftype="ADF", sfi="",
           nb_rec="", rec_size="", file_size="", ar=14, content_req="N", default="",
           params="AID, Temporary FID, pinStatusTemplateDO", svc="", high_upd="N",
           template=T, pe=PE, created="Y", source=SRC, notes="", pb_type="", tmpl_ver="1",
           family="Full", oid=OID),
        _e(fid="6F02", name="EF_IMPI", asn1="ef-impi", mapping=f"{bi}/6F02", ftype="TR", sfi="02",
           nb_rec="N/A", rec_size="N/A", file_size="X", ar=2, content_req="Y", default="",
           params="File size", svc="", high_upd="N", template=T, pe=PE, created="Y", source=SRC,
           notes="", pb_type="", tmpl_ver="1", family="Full", oid=OID),
        _e(fid="6F04", name="EF_IMPU", asn1="ef-impu", mapping=f"{bi}/6F04", ftype="LF", sfi="04",
           nb_rec="1", rec_size="X", file_size="", ar=2, content_req="Y", default="",
           params="Record size", svc="", high_upd="N", template=T, pe=PE, created="Y", source=SRC,
           notes="", pb_type="", tmpl_ver="1", family="Full", oid=OID),
        _e(fid="6F03", name="EF_Domain", asn1="ef-domain", mapping=f"{bi}/6F03", ftype="TR", sfi="05",
           nb_rec="N/A", rec_size="N/A", file_size="X", ar=2, content_req="Y", default="",
           params="File size", svc="", high_upd="N", template=T, pe=PE, created="Y", source=SRC,
           notes="", pb_type="", tmpl_ver="1", family="Full", oid=OID),
        _e(fid="6F07", name="EF_IST", asn1="ef-ist", mapping=f"{bi}/6F07", ftype="TR", sfi="07",
           nb_rec="N/A", rec_size="N/A", file_size="14", ar=2, content_req="Y", default="",
           params="", svc="", high_upd="N", template=T, pe=PE, created="Y", source=SRC,
           notes="", pb_type="", tmpl_ver="1", family="Full", oid=OID),
        _e(fid="6FAD", name="EF_AD", asn1="ef-ad", mapping=f"{bi}/6FAD", ftype="TR", sfi="03",
           nb_rec="N/A", rec_size="N/A", file_size="3", ar=10, content_req="N", default="000000",
           params="", svc="", high_upd="N", template=T, pe=PE, created="Y", source=SRC,
           notes="", pb_type="", tmpl_ver="1", family="Full", oid=OID),
        _e(fid="6F06", name="EF_ARR", asn1="ef-arr", mapping=f"{bi}/6F06", ftype="LF", sfi="06",
           nb_rec="X", rec_size="X", file_size="", ar=10, content_req="Y", default="",
           params="Record size, File size", svc="", high_upd="N", template=T, pe=PE, created="Y",
           source=SRC, notes="", pb_type="", tmpl_ver="1", family="Full", oid=OID),
    ]

    # ===================== OPT-ISIM v3 =====================
    T, PE, SRC = "OPT_ISIM", "PE-OPT-ISIM", "PI 3.4.1 §9.6.2.3 v3"
    OID = "{2 23 143 1 2 9 3}"
    oi = [
        ("6F09", "EF_PCSCF", "ef-pcscf", "LF", "", "1", "X", "", 2, "Y", "", "Record size", "1 or 5", "2"),
        ("6F3C", "EF_SMS", "ef-sms", "LF", "", "10", "176", "1760", 5, "N", "00 FF…FF", "", "6 or 8", "2"),
        ("6F42", "EF_SMSP", "ef-smsp", "LF", "", "1", "38", "38", 5, "N", "FF...FF", "", "8", "2"),
        ("6F43", "EF_SMSS", "ef-smss", "TR", "", "N/A", "N/A", "2", 5, "N", "FFFF", "", "6 or 8", "2"),
        ("6F47", "EF_SMSR", "ef-smsr", "LF", "", "10", "30", "300", 5, "N", "00 FF...FF", "", "7 or 8", "2"),
        ("6FD5", "EF_GBABP", "ef-gbabp", "TR", "", "N/A", "N/A", "X", 5, "N", "FF…FF", "File size", "2", "2"),
        ("6FD7", "EF_GBANL", "ef-gbanl", "LF", "", "X", "X", "", 2, "N", "FF...FF", "Record size, File size", "2", "2"),
        ("6FDD", "EF_NAFKCA", "ef-nafkca", "LF", "", "X", "X", "", 2, "N", "FF…FF", "Record size, File size", "2 or 4", "2"),
        ("6FE7", "EF_UICCIARI", "ef-uicciari", "LF", "", "X", "X", "", 2, "Y", "", "Record size, File size", "10", "2"),
        ("6FF7", "EF_FromPreferred", "ef-frompreferred", "TR", "", "N/A", "N/A", "1", 2, "N", "00", "", "17", "2"),
        ("6FF8", "EF_IMSConfigData", "ef-imsconfigdata", "BER-TLV", "", "N/A", "N/A", "X", 2, "Y", "", "File size", "18", "2"),
        ("6FFC", "EF_XCAPConfigData", "ef-xcapconfigdata", "BER-TLV", "", "N/A", "N/A", "X", 2, "Y", "", "File size", "19", "2"),
        ("6FFA", "EF_WebRTCURI", "ef-webrtcuri", "LF", "", "X", "X", "", 2, "Y", "", "Record size, File size", "20", "2"),
        ("6FFE", "EF_MuDMiDConfigData", "ef-mudmidconfigdata", "BER-TLV", "", "N/A", "N/A", "X", 2, "Y", "", "File size", "21", "2"),
        ("6F0A", "EF_AC_GBAUAPI", "ef-ac-gbauapi", "LF", "", "X", "X", "", 3, "Y", "", "Record size, File size", "2", "3"),
        ("6F0B", "EF_IMSDCI", "ef-imsdci", "TR", "", "N/A", "N/A", "1", 2, "Y", "", "", "22", "3"),
    ]
    for fid, name, asn1, ftype, sfi, nb, rs, fs, ar, cr, dflt, params, svc, ver in oi:
        r.append(_e(fid=fid, name=name, asn1=asn1, mapping=f"{bi}/{fid}", ftype=ftype, sfi=sfi,
                    nb_rec=nb, rec_size=rs, file_size=fs, ar=ar, content_req=cr, default=dflt,
                    params=params, svc=svc, high_upd="N", template=T, pe=PE, created="N",
                    source=SRC, notes="", pb_type="", tmpl_ver=ver, family="Full", oid=OID))

    # ===================== CSIM mandatory =====================
    T, PE, SRC = "CSIM_Mandatory", "PE-CSIM", "PI 3.4.1 §9.7.1"
    OID = "{2 23 143 1 2 10 2}"
    bc = "3F00/ADF_CSIM"
    csim_m = [
        ("XXXX", "ADF_CSIM", "adf-csim", "ADF", "", "", "", "", 14, "N", "", "AID, Temporary FID, pinStatusTemplateDO", "", "N"),
        ("6F06", "EF_ARR", "ef-arr", "LF", "17", "X", "X", "", 10, "Y", "", "Record size, File size", "", "N"),
        ("6F21", "EF_CALL_COUNT", "ef-call-count", "CY", "", "10", "2", "20", 7, "N", "00 00", "", "", "Y"),
        ("6F22", "EF_IMSI_M", "ef-imsi-m", "TR", "04", "N/A", "N/A", "10", 6, "N", "00…00", "", "", "N"),
        ("6F23", "EF_IMSI_T", "ef-imsi-t", "TR", "05", "N/A", "N/A", "10", 6, "N", "00…00", "", "", "N"),
        ("6F24", "EF_TMSI", "ef-tmsi", "TR", "06", "N/A", "N/A", "16", 13, "N", "00…00 FF…FF 00…00", "", "", "Y"),
        ("6F25", "EF_AH", "ef-ah", "TR", "", "N/A", "N/A", "2", 5, "N", "00 00", "", "", "N"),
        ("6F26", "EF_AOP", "ef-aop", "TR", "", "N/A", "N/A", "1", 5, "Y", "", "", "", "N"),
        ("6F27", "EF_ALOC", "ef-aloc", "TR", "", "N/A", "N/A", "7", 5, "Y", "", "", "", "Y"),
        ("6F28", "EF_CDMAHOME", "ef-cdmahome", "LF", "0C", "X", "5", "", 5, "N", "00...00", "File size", "", "N"),
        ("6F29", "EF_ZNREGI", "ef-znregi", "LF", "", "X", "8", "", 5, "N", "00…00", "File size", "", "Y"),
        ("6F2A", "EF_SNREGI", "ef-snregi", "TR", "0D", "N/A", "N/A", "7", 5, "Y", "", "", "", "Y"),
        ("6F2B", "EF_DISTREGI", "ef-distregi", "TR", "", "N/A", "N/A", "8", 5, "N", "00…00", "", "", "Y"),
        ("6F2C", "EF_ACCOLC", "ef-accolc", "TR", "03", "N/A", "N/A", "1", 2, "Y", "", "", "", "N"),
        ("6F2D", "EF_TERM", "ef-term", "TR", "", "N/A", "N/A", "1", 5, "Y", "", "", "", "N"),
        ("6F2F", "EF_ACP", "ef-acp", "TR", "", "N/A", "N/A", "7", 5, "Y", "", "", "", "N"),
        ("6F30", "EF_PRL", "ef-prl", "TR", "07", "N/A", "N/A", "X", 2, "Y", "", "File size", "", "N"),
        ("6F31", "EF_RUIMID", "ef-ruimid", "TR", "", "N/A", "N/A", "5", 4, "Y", "", "", "", "N"),
        ("6F32", "EF_CSIM_ST", "ef-csim-st", "TR", "02", "N/A", "N/A", "6", 2, "Y", "", "", "", "N"),
        ("6F33", "EF_SPC", "ef-spc", "TR", "", "N/A", "N/A", "3", 3, "N", "00…00", "", "", "N"),
        ("6F34", "EF_OTAPASPC", "ef-otapaspc", "TR", "", "N/A", "N/A", "1", 5, "N", "00", "", "", "N"),
        ("6F35", "EF_NAMLOCK", "ef-namlock", "TR", "", "N/A", "N/A", "1", 5, "Y", "", "", "", "N"),
        ("6F36", "EF_OTA", "ef-ota", "TR", "", "N/A", "N/A", "17", 2, "Y", "", "", "", "N"),
        ("6F37", "EF_SP", "ef-sp", "TR", "", "N/A", "N/A", "1", 5, "Y", "", "", "", "N"),
        ("6F38", "EF_ESN_MEID_ME", "ef-esn-meid-me", "TR", "", "N/A", "N/A", "8", 10, "N", "00…00", "", "", "N"),
        ("6F3A", "EF_LI", "ef-li", "TR", "0A", "N/A", "N/A", "6", 1, "N", "FF…FF", "", "", "N"),
        ("6F42", "EF_USGIND", "ef-usgind", "TR", "", "N/A", "N/A", "1", 2, "Y", "", "", "", "N"),
        ("6F43", "EF_AD", "ef-ad", "TR", "01", "N/A", "N/A", "3", 10, "N", "00…00", "", "", "N"),
        ("6F45", "EF_MAX_PRL", "ef-max-prl", "TR", "", "N/A", "N/A", "4", 2, "Y", "", "", "", "N"),
        ("6F46", "EF_SPCS", "ef-spcs", "TR", "", "N/A", "N/A", "1", 12, "Y", "", "", "", "N"),
        ("6F55", "EF_MECRP", "ef-mecrp", "TR", "", "N/A", "N/A", "3", 5, "N", "00..00", "", "", "N"),
        ("6F70", "EF_HOME_TAG", "ef-home-tag", "TR", "", "N/A", "N/A", "X", 2, "Y", "", "File size", "", "N"),
        ("6F71", "EF_GROUP_TAG", "ef-group-tag", "TR", "", "N/A", "N/A", "X", 2, "Y", "", "File size", "", "N"),
        ("6F72", "EF_SPECIFIC_TAG", "ef-specific-tag", "TR", "", "N/A", "N/A", "X", 2, "Y", "", "File size", "", "N"),
        ("6F73", "EF_CALL_PROMPT", "ef-call-prompt", "TR", "", "N/A", "N/A", "X", 2, "Y", "", "File size", "", "N"),
    ]
    for fid, name, asn1, ftype, sfi, nb, rs, fs, ar, cr, dflt, params, svc, hu in csim_m:
        r.append(_e(fid=fid, name=name, asn1=asn1,
                    mapping=bc if fid == "XXXX" else f"{bc}/{fid}",
                    ftype=ftype, sfi=sfi, nb_rec=nb, rec_size=rs, file_size=fs, ar=ar,
                    content_req=cr, default=dflt, params=params, svc=svc, high_upd=hu,
                    template=T, pe=PE, created="Y", source=SRC, notes="", pb_type="",
                    tmpl_ver="2", family="Full", oid=OID))

    # ===================== OPT-CSIM =====================
    T, PE, SRC = "OPT_CSIM", "PE-OPT-CSIM", "PI 3.4.1 §9.7.2"
    OID = "{2 23 143 1 2 11 2}"
    oc = [
        ("6F2E", "EF_SSCI", "ef-ssci", "TR", "", "N/A", "N/A", "1", 5, "Y", "", "", ""),
        ("6F3B", "EF_FDN", "ef-fdn", "LF", "", "20", "26", "520", 8, "N", "FF…FF", "", "2"),
        ("6F3C", "EF_SMS", "ef-sms", "LF", "", "X", "X", "", 5, "N", "00 FF…FF", "Record size, File size", "6", "Y"),
        ("6F3D", "EF_SMSP", "ef-smsp", "LF", "", "X", "X", "", 5, "N", "FF…FF", "Record size, File size", "7"),
        ("6F3E", "EF_SMSS", "ef-smss", "TR", "", "N/A", "N/A", "X", 5, "N", "FF…FF", "File size", "6"),
        ("6F3F", "EF_SSFC", "ef-ssfc", "TR", "", "N/A", "N/A", "X", 5, "Y", "", "File size", ""),
        ("6F41", "EF_SPN", "ef-spn", "TR", "08", "N/A", "N/A", "35", 10, "Y", "", "", "10"),
        ("6F44", "EF_MDN", "ef-mdn", "LF", "", "X", "11", "", 5, "Y", "", "File size", ""),
        ("6F47", "EF_ECC", "ef-ecc", "TR", "09", "N/A", "N/A", "X", 10, "N", "FF…FF", "File size", ""),
        ("6F48", "EF_ME3GPDOPC", "ef-me3gpdopc", "TR", "", "N/A", "N/A", "1", 5, "N", "00", "", "14,15"),
        ("6F49", "EF_3GPDOPM", "ef-3gpdopm", "TR", "", "N/A", "N/A", "1", 5, "Y", "", "", "14,15"),
        ("6F4A", "EF_SIPCAP", "ef-sipcap", "TR", "", "N/A", "N/A", "4", 2, "Y", "", "", "14"),
        ("6F4B", "EF_MIPCAP", "ef-mipcap", "TR", "", "N/A", "N/A", "5", 2, "Y", "", "", "15"),
        ("6F4C", "EF_SIPUPP", "ef-sipupp", "TR", "", "N/A", "N/A", "X", 2, "Y", "", "File size", "14"),
        ("6F4D", "EF_MIPUPP", "ef-mipupp", "TR", "", "N/A", "N/A", "X", 2, "Y", "", "File size", "15"),
        ("6F4E", "EF_SIPSP", "ef-sipsp", "TR", "", "N/A", "N/A", "1", 5, "Y", "", "", "14"),
        ("6F4F", "EF_MIPSP", "ef-mipsp", "TR", "", "N/A", "N/A", "1", 5, "Y", "", "", "15"),
        ("6F50", "EF_SIPPAPSS", "ef-sippapss", "TR", "", "N/A", "N/A", "X", 5, "Y", "", "File size", "14"),
        ("6F53", "EF_PUZL", "ef-puzl", "TR", "", "N/A", "N/A", "X", 2, "Y", "", "File size", ""),
        ("6F54", "EF_MAXPUZL", "ef-maxpuzl", "TR", "", "N/A", "N/A", "5", 2, "Y", "", "", ""),
        ("6F56", "EF_HRPDCAP", "ef-hrpdcap", "TR", "", "N/A", "N/A", "3", 2, "Y", "", "", "8"),
        ("6F57", "EF_HRPDUPP", "ef-hrpdupp", "TR", "", "N/A", "N/A", "X", 2, "Y", "", "File size", "8"),
        ("6F58", "EF_CSSPR", "ef-csspr", "TR", "", "N/A", "N/A", "1", 2, "N", "FF", "", ""),
        ("6F59", "EF_ATC", "ef-atc", "TR", "", "N/A", "N/A", "1", 2, "Y", "", "", "8"),
        ("6F5A", "EF_EPRL", "ef-eprl", "TR", "0E", "N/A", "N/A", "X", 2, "Y", "", "File size", ""),
        ("6F5B", "EF_BCSMScfg", "ef-bcsmscfg", "TR", "", "N/A", "N/A", "1", 2, "Y", "", "", "9"),
        ("6F5C", "EF_BCSMSpref", "ef-bcsmspref", "TR", "", "N/A", "N/A", "1", 5, "N", "FF", "", "9", "Y"),
        ("6F5D", "EF_BCSMStable", "ef-bcsmstable", "LF", "", "X", "X", "", 2, "N", "00 FF…FF", "Record size, File size", "9", "Y"),
        ("6F5E", "EF_BCSMSp", "ef-bcsmsp", "LF", "", "X", "2", "", 5, "N", "FF FF", "File size", "9", "Y"),
        ("6F63", "EF_BAKPARA", "ef-bakpara", "LF", "", "X", "X", "", 2, "Y", "", "Record size, File size", "18", "Y"),
        ("6F64", "EF_UpBAKPARA", "ef-upbakpara", "CY", "", "X", "X", "", 2, "Y", "", "Record size, File size", "18", "Y"),
        ("6F65", "EF_MMSN", "ef-mmsn", "LF", "", "X", "X", "", 5, "N", "00 00 00 FF…FF", "Record size, File size", "19"),
        ("6F66", "EF_EXT8", "ef-ext8", "LF", "", "X", "X", "", 5, "N", "FF…FF", "Record size, File size", "20"),
        ("6F67", "EF_MMSICP", "ef-mmsicp", "TR", "", "N/A", "N/A", "X", 2, "N", "FF…FF", "File size", "19"),
        ("6F68", "EF_MMSUP", "ef-mmsup", "LF", "", "X", "X", "", 5, "N", "FF…FF", "Record size, File size", "19"),
        ("6F69", "EF_MMSUCP", "ef-mmsucp", "TR", "", "N/A", "N/A", "X", 5, "N", "FF…FF", "File size", "19,21"),
        ("6F6A", "EF_AUTH_CAPABILITY", "ef-auth-capability", "LF", "", "X", "5", "", 2, "N", "00…00", "File size", "22"),
        ("6F6B", "EF_3GCIK", "ef-3gcik", "TR", "0B", "N/A", "N/A", "32", 2, "Y", "", "", "16"),
        ("6F6C", "EF_DCK", "ef-dck", "TR", "", "N/A", "N/A", "20", 5, "Y", "", "", "25"),
        ("6F6D", "EF_GID1", "ef-gid1", "TR", "", "N/A", "N/A", "X", 2, "Y", "", "File size", "23"),
        ("6F6E", "EF_GID2", "ef-gid2", "TR", "", "N/A", "N/A", "X", 2, "Y", "", "File size", "24"),
        ("6F6F", "EF_CDMACNL", "ef-cdmacnl", "TR", "", "N/A", "N/A", "X", 2, "Y", "", "File size", "26"),
        ("6F74", "EF_SF_EUIMID", "ef-sf-euimid", "TR", "", "N/A", "N/A", "7", 4, "Y", "", "", "34"),
        ("6F75", "EF_EST", "ef-est", "TR", "0F", "N/A", "N/A", "X", 8, "Y", "", "File size", "2"),
        ("6F76", "EF_HIDDEN_KEY", "ef-hidden-key", "TR", "", "N/A", "N/A", "4", 5, "Y", "", "", ""),
        ("6F77", "EF_LCSVER", "ef-lcsver", "TR", "", "N/A", "N/A", "X", 2, "Y", "", "File size", "17"),
        ("6F78", "EF_LCSCP", "ef-lcscp", "TR", "", "N/A", "N/A", "X", 2, "Y", "", "File size", "17"),
        ("6F79", "EF_SDN", "ef-sdn", "LF", "", "X", "X", "", 2, "Y", "", "Record size, File size", "4"),
        ("6F7A", "EF_EXT2", "ef-ext2", "LF", "", "X", "13", "", 8, "Y", "", "File size", "3"),
        ("6F7B", "EF_EXT3", "ef-ext3", "LF", "", "X", "13", "", 2, "Y", "", "File size", "5"),
        ("6F7C", "EF_ICI", "ef-ici", "CY", "10", "X", "X", "", 5, "Y", "", "Record size, File size", "28", "Y"),
        ("6F7D", "EF_OCI", "ef-oci", "CY", "11", "X", "X", "", 5, "Y", "", "Record size, File size", "27", "Y"),
        ("6F7E", "EF_EXT5", "ef-ext5", "LF", "", "X", "13", "", 5, "Y", "", "File size", "29"),
        ("6F7F", "EF_CCP2", "ef-ccp2", "LF", "12", "X", "X", "", 5, "Y", "", "Record size, File size", "33"),
        ("6F80", "EF_AppLabels", "ef-applabels", "TR", "", "N/A", "N/A", "X", 2, "Y", "", "File size", ""),
        ("6F81", "EF_MODEL", "ef-model", "TR", "", "N/A", "N/A", "126", 5, "N", "FF..FF", "", ""),
        ("6F82", "EF_RC", "ef-rc", "TR", "", "N/A", "N/A", "X", 10, "Y", "", "File size", "36"),
        ("6F83", "EF_SMSCAP", "ef-smscap", "TR", "", "N/A", "N/A", "4", 2, "Y", "", "", "6"),
        ("6F84", "EF_MIPFlags", "ef-mipflags", "TR", "", "N/A", "N/A", "1", 2, "Y", "", "", "35"),
        ("6F85", "EF_3GPDUPPExt", "ef-3gpduppext", "TR", "", "N/A", "N/A", "X", 2, "Y", "", "File size", "14"),
        ("6F87", "EF_IPV6CAP", "ef-ipv6cap", "TR", "", "N/A", "N/A", "21", 2, "Y", "", "", "35"),
        ("6F88", "EF_TCPConfig", "ef-tcpconfig", "TR", "", "N/A", "N/A", "2", 2, "Y", "", "", "14"),
        ("6F89", "EF_DGC", "ef-dgc", "TR", "", "N/A", "N/A", "3", 2, "Y", "", "", "14"),
        ("6F8A", "EF_WAPBrowserCP", "ef-wapbrowsercp", "TR", "", "N/A", "N/A", "X", 2, "Y", "", "File size", "37"),
        ("6F8B", "EF_WAPBrowserBM", "ef-wapbrowserbm", "TR", "", "N/A", "N/A", "X", 5, "Y", "", "File size", "37", "Y"),
        ("6F8C", "EF_MMSConfig", "ef-mmsconfig", "TR", "", "N/A", "N/A", "8", 2, "Y", "", "", "19"),
        ("6F8D", "EF_JDL", "ef-jdl", "TR", "", "N/A", "N/A", "X", 2, "Y", "", "File size", "38"),
    ]
    for row in oc:
        fid, name, asn1, ftype, sfi, nb, rs, fs, ar, cr, dflt = row[:11]
        params = row[11] if len(row) > 11 else ""
        svc = row[12] if len(row) > 12 else ""
        hu = row[13] if len(row) > 13 else "N"
        r.append(_e(fid=fid, name=name, asn1=asn1, mapping=f"{bc}/{fid}", ftype=ftype, sfi=sfi,
                    nb_rec=nb, rec_size=rs, file_size=fs, ar=ar, content_req=cr, default=dflt,
                    params=params, svc=svc, high_upd=hu, template=T, pe=PE, created="N",
                    source=SRC, notes="", pb_type="", tmpl_ver="2", family="Full", oid=OID))

    # ===================== EAP =====================
    T, PE, SRC = "DF_EAP", "PE-EAP", "PI 3.4.1 §9.8"
    OID = "{2 23 143 1 2 12}"
    # FID for DF EAP not fixed in PDF text - leave as DF_EAP
    be = "3F00/DF_EAP"
    eap = [
        ("DF_EAP", "DF_EAP", "df-eap", "DF", "", "", "", "", 14, "N", "", "FID, pinStatusTemplateDO", "N"),
        ("4F01", "EF_EAPKEYS", "ef-eapkeys", "TR", "", "N/A", "N/A", "X", 2, "Y", "", "File size", "Y"),
        ("4F02", "EF_EAPSTATUS", "ef-eapstatus", "TR", "", "N/A", "N/A", "1", 2, "N", "00", "", "Y"),
        ("4F03", "EF_PUId", "ef-puid", "TR", "", "N/A", "N/A", "X", 2, "Y", "", "File size", "N"),
        ("4F04", "EF_Ps", "ef-ps", "TR", "", "N/A", "N/A", "X", 5, "N", "FF…FF", "File size", "Y"),
        ("4F20", "EF_CurID", "ef-curid", "TR", "", "N/A", "N/A", "X", 5, "N", "FF…FF", "File size", "Y"),
        ("4F21", "EF_ReID", "ef-reid", "TR", "", "N/A", "N/A", "X", 5, "Y", "", "File size", "N"),
        ("4F22", "EF_Realm", "ef-realm", "TR", "", "N/A", "N/A", "X", 5, "Y", "", "File size", "N"),
    ]
    for fid, name, asn1, ftype, sfi, nb, rs, fs, ar, cr, dflt, params, hu in eap:
        r.append(_e(fid=fid, name=name, asn1=asn1,
                    mapping=be if name == "DF_EAP" else f"{be}/{fid}",
                    ftype=ftype, sfi=sfi, nb_rec=nb, rec_size=rs, file_size=fs, ar=ar,
                    content_req=cr, default=dflt, params=params, svc="", high_upd=hu,
                    template=T, pe=PE, created="N", source=SRC, notes="", pb_type="",
                    tmpl_ver="1", family="Full", oid=OID))

    # ===================== SSIM =====================
    T, PE, SRC = "SSIM", "PE-SSIM", "PI 3.4.1 §9.11"
    OID = "{2 23 143 1 2 19}"
    bs = "3F00/ADF_SSIM"
    r += [
        _e(fid="XXXX", name="ADF_SSIM", asn1="adf-ssim", mapping=bs, ftype="ADF", sfi="",
           nb_rec="", rec_size="", file_size="", ar=14, content_req="N", default="",
           params="AID, Temporary FID, pinStatusTemplateDO", svc="", high_upd="N",
           template=T, pe=PE, created="Y", source=SRC, notes="", pb_type="", tmpl_ver="1",
           family="Full", oid=OID),
        _e(fid="6F06", name="EF_ARR", asn1="ef-arr", mapping=f"{bs}/6F06", ftype="LF", sfi="06",
           nb_rec="X", rec_size="X", file_size="", ar=10, content_req="Y", default="",
           params="Record size, File size", svc="", high_upd="N", template=T, pe=PE, created="Y",
           source=SRC, notes="", pb_type="", tmpl_ver="1", family="Full", oid=OID),
        _e(fid="6F01", name="EF_EAPID", asn1="ef-eapId", mapping=f"{bs}/6F01", ftype="TR", sfi="01",
           nb_rec="N/A", rec_size="N/A", file_size="X", ar=2, content_req="Y", default="",
           params="File size", svc="X", high_upd="N", template=T, pe=PE, created="Y",
           source=SRC, notes="", pb_type="", tmpl_ver="1", family="Full", oid=OID),
        _e(fid="6F02", name="EF_NSSAI", asn1="ef-nssai", mapping=f"{bs}/6F02", ftype="LF", sfi="02",
           nb_rec="See NOTE", rec_size="4", file_size="", ar=2, content_req="Y", default="",
           params="File size", svc="X", high_upd="N", template=T, pe=PE, created="Y",
           source=SRC, notes="NB_Rec identical to EF_EAPSTATUS", pb_type="", tmpl_ver="1",
           family="Full", oid=OID),
        _e(fid="6F03", name="EF_EAPSTATUS", asn1="ef-eapStatus", mapping=f"{bs}/6F03", ftype="LF", sfi="03",
           nb_rec="See NOTE", rec_size="5", file_size="", ar=2, content_req="N", default="FF FF FF FF 00",
           params="File size", svc="", high_upd="N", template=T, pe=PE, created="Y",
           source=SRC, notes="NB_Rec identical to EF_NSSAI", pb_type="", tmpl_ver="1",
           family="Full", oid=OID),
    ]

    # ===================== IoT Minimal mandatory =====================
    T, PE, SRC = "IoT_Minimal_Mandatory", "PE-IoT", "PI 3.4.1 §9.10.1"
    OID = "{2 23 143 1 2 17}"
    iot = [
        ("3F00", "MF", "mf", "3F00", "MF", "", "", "", "", 7, "N", "", "pinStatusTemplateDO default 010A"),
        ("2F05", "EF_PL", "ef-pl", "3F00/2F05", "TR", "05", "N/A", "N/A", "2", 1, "N", "FF...FF", ""),
        ("2FE2", "EF_ICCID", "ef-iccid", "3F00/2FE2", "TR", "", "N/A", "N/A", "10", 6, "N", "from Profile Header", ""),
        ("2F00", "EF_DIR", "ef-dir", "3F00/2F00", "LF", "1E", "1", "5", "5", 5, "N", "Note 4 AID from PIX", ""),
        ("2F06", "EF_ARR", "ef-arr", "3F00/2F06", "LF", "", "8", "33", "264", 5, "N", "§9.10.3 defaults", ""),
        ("2F08", "EF_UMPC", "ef-umpc", "3F00/2F08", "TR", "08", "N/A", "N/A", "5", 5, "N", "eUICC platform dependent", ""),
        ("7FF1", "ADF_USIM", "adf-usim", "3F00/7FF1", "ADF", "", "", "", "", 7, "N", "", "pinStatusTemplateDO 01810A"),
        ("6F07", "EF_IMSI", "ef-imsi", "3F00/7FF1/6F07", "TR", "07", "N/A", "N/A", "9", 2, "Y", "", ""),
        ("6F06", "EF_ARR", "ef-arr-usim", "3F00/7FF1/6F06", "LF", "17", "X", "X", "", 5, "N", "", "linkPath to 2F06 by default"),
        ("6F08", "EF_KEYS", "ef-keys", "3F00/7FF1/6F08", "TR", "08", "N/A", "N/A", "33", 4, "N", "07FF…FF", "Y"),
        ("6F09", "EF_KEYSPS", "ef-keysPS", "3F00/7FF1/6F09", "TR", "09", "N/A", "N/A", "33", 4, "N", "07FF…FF", "Y"),
        ("6F31", "EF_HPPLMN", "ef-hpplmn", "3F00/7FF1/6F31", "TR", "12", "N/A", "N/A", "1", 2, "N", "0A", ""),
        ("6F38", "EF_UST", "ef-ust", "3F00/7FF1/6F38", "TR", "04", "N/A", "N/A", "17", 2, "N", "000000000100..00", ""),
        ("6F5B", "EF_START_HFN", "ef-start-hfn", "3F00/7FF1/6F5B", "TR", "0F", "N/A", "N/A", "6", 4, "N", "F00000 F00000", "Y"),
        ("6F5C", "EF_THRESHOLD", "ef-threshold", "3F00/7FF1/6F5C", "TR", "10", "N/A", "N/A", "3", 2, "N", "FF FF FF", ""),
        ("6F73", "EF_PSLOCI", "ef-psloci", "3F00/7FF1/6F73", "TR", "0C", "N/A", "N/A", "14", 4, "N", "FF…FF 00 00 FF 01", "Y"),
        ("6F78", "EF_ACC", "ef-acc", "3F00/7FF1/6F78", "TR", "06", "N/A", "N/A", "2", 2, "Y", "", ""),
        ("6F7B", "EF_FPLMN", "ef-fplmn", "3F00/7FF1/6F7B", "TR", "0D", "N/A", "N/A", "12", 4, "N", "FF…FF", ""),
        ("6F7E", "EF_LOCI", "ef-loci", "3F00/7FF1/6F7E", "TR", "0B", "N/A", "N/A", "11", 4, "N", "FFFFFFFFFFFFFF0000 FF 01", "Y"),
        ("6FAD", "EF_AD", "ef-ad", "3F00/7FF1/6FAD", "TR", "03", "N/A", "N/A", "4", 5, "N", "00 00 00 02", ""),
        ("6FB7", "EF_ECC", "ef-ecc", "3F00/7FF1/6FB7", "LF", "01", "1", "4", "4", 5, "N", "FF…FF", ""),
        ("6FC4", "EF_NETPAR", "ef-netpar", "3F00/7FF1/6FC4", "TR", "", "N/A", "N/A", "128", 4, "N", "FF…FF", "Y"),
    ]
    for fid, name, asn1, mapping, ftype, sfi, nb, rs, fs, ar, cr, dflt, notes in iot:
        hu = "Y" if notes == "Y" else "N"
        n = notes if notes not in ("Y", "") else ""
        r.append(_e(fid=fid, name=name, asn1=asn1, mapping=mapping, ftype=ftype, sfi=sfi,
                    nb_rec=nb, rec_size=rs, file_size=fs, ar=ar, content_req=cr, default=dflt,
                    params="", svc="", high_upd=hu, template=T, pe=PE, created="Y",
                    source=SRC, notes=n, pb_type="", tmpl_ver="1", family="IoT Minimal", oid=OID))

    # ===================== IoT Optional =====================
    T, PE, SRC = "IoT_Minimal_Optional", "PE-OPT-IoT", "PI 3.4.1 §9.10.2"
    OID = "{2 23 143 1 2 18}"
    ioo = [
        ("6F3B", "EF_FDN", "ef-fdn", "3F00/7FF1/6F3B", "LF", "", "20", "26", "520", 8, "N", "FF…FF", "2 or 89"),
        ("6F3C", "EF_SMS", "ef-sms", "3F00/7FF1/6F3C", "LF", "", "10", "176", "1760", 4, "N", "00 FF…FF", "10"),
        ("6F42", "EF_SMSP", "ef-smsp", "3F00/7FF1/6F42", "LF", "", "1", "38", "38", 4, "N", "FF...FF", "12"),
        ("6F43", "EF_SMSS", "ef-smss", "3F00/7FF1/6F43", "TR", "", "N/A", "N/A", "2", 4, "N", "FF FF", "10"),
        ("6F46", "EF_SPN", "ef-spn", "3F00/7FF1/6F46", "TR", "", "N/A", "N/A", "17", 5, "Y", "", "19"),
        ("6F56", "EF_EST", "ef-est", "3F00/7FF1/6F56", "TR", "05", "N/A", "N/A", "1", 8, "Y", "", "2,6,34 or 35"),
        ("6F61", "EF_OPLMNwAcT", "ef-oplmnwact", "3F00/7FF1/6F61", "TR", "11", "N/A", "N/A", "40", 2, "N", "Repeat FFFFFF0000", "42"),
        ("6F62", "EF_HPLMNwAcT", "ef-hplmnwact", "3F00/7FF1/6F62", "TR", "13", "N/A", "N/A", "5", 2, "N", "Repeat FFFFFF0000", "43"),
        ("6FD9", "EF_EHPLMN", "ef-ehplmn", "3F00/7FF1/6FD9", "TR", "1D", "N/A", "N/A", "15", 2, "N", "FF…FF", "71"),
        ("6FE3", "EF_EPSLOCI", "ef-epsloci", "3F00/7FF1/6FE3", "TR", "1E", "N/A", "N/A", "18", 4, "N", "FF…FF 0000 01", "85", "Y"),
        ("6FE4", "EF_EPSNSC", "ef-epsnsc", "3F00/7FF1/6FE4", "LF", "18", "1", "80", "80", 4, "N", "FF…FF", "85", "Y"),
        ("5FC0", "DF_5GS", "df-df-5gs", "3F00/7FF1/5FC0", "DF", "", "", "", "", 7, "N", "", "", "N"),
        ("4F01", "EF_5GS3GPPLOCI", "ef-5gs3gpploci", "3F00/7FF1/5FC0/4F01", "TR", "01", "N/A", "N/A", "20", 4, "N",
         "FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF00000001", "122", "Y"),
        ("4F02", "EF_5GSN3GPPLOCI", "ef-5gsn3gpploci", "3F00/7FF1/5FC0/4F02", "TR", "02", "N/A", "N/A", "20", 4, "N",
         "FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF00000001", "122", "Y"),
        ("4F03", "EF_5GS3GPPNSC", "ef-5gs3gppnsc", "3F00/7FF1/5FC0/4F03", "LF", "03", "2", "62", "124", 4, "N", "FF..FF", "122 and 136", "Y"),
        ("4F04", "EF_5GSN3GPPNSC", "ef-5gsn3gppnsc", "3F00/7FF1/5FC0/4F04", "LF", "04", "2", "62", "124", 4, "N", "FF..FF", "122 and 136", "Y"),
        ("4F05", "EF_5GAUTHKEYS", "ef-5gauthkeys", "3F00/7FF1/5FC0/4F05", "TR", "05", "N/A", "N/A", "110", 4, "N", "FF..FF", "123", "Y"),
        ("4F06", "EF_UAC_AIC", "ef-uac-aic", "3F00/7FF1/5FC0/4F06", "TR", "06", "N/A", "N/A", "4", 2, "Y", "", "126"),
        ("4F07", "EF_SUCI_Calc_Info", "ef-suci-calc-info", "3F00/7FF1/5FC0/4F07", "TR", "07", "N/A", "N/A", "44", 2, "N", "FF..FF", "124"),
        ("4F08", "EF_OPL5G", "ef-opl5g", "3F00/7FF1/5FC0/4F08", "LF", "08", "1", "10", "10", 5, "N", "FF..FF", "129"),
        ("4F09", "EF_SUPINAI", "ef-supi-nai", "3F00/7FF1/5FC0/4F09", "TR", "09", "N/A", "N/A", "20", 2, "Y", "", "130"),
        ("4F0A", "EF_Routing_Indicator", "ef-routing-indicator", "3F00/7FF1/5FC0/4F0A", "TR", "0A", "N/A", "N/A", "4", 2, "N", "F0FF 0000", "124"),
        ("4F0B", "EF_URSP", "ef-ursp", "3F00/7FF1/5FC0/4F0B", "BER-TLV", "", "N/A", "N/A", "200", 2, "N", "No TLV", "132"),
        ("4F0C", "EF_TN3GPPSNN", "ef-tn3gppsnn", "3F00/7FF1/5FC0/4F0C", "TR", "0C", "N/A", "N/A", "1", 2, "N", "00", "135"),
        ("5FD0", "DF_SAIP", "df-df-saip", "3F00/7FF1/5FD0", "DF", "", "", "", "", 7, "N", "", ""),
        ("4F01", "EF_SUCI_Calc_Info_USIM", "ef-suci-calc-info-usim", "3F00/7FF1/5FD0/4F01", "TR", "", "N/A", "N/A", "44", 3, "N", "FF..FF", "125"),
    ]
    for row in ioo:
        fid, name, asn1, mapping, ftype, sfi, nb, rs, fs, ar, cr, dflt = row[:12]
        svc = row[12] if len(row) > 12 else ""
        hu = row[13] if len(row) > 13 else "N"
        r.append(_e(fid=fid, name=name, asn1=asn1, mapping=mapping, ftype=ftype, sfi=sfi,
                    nb_rec=nb, rec_size=rs, file_size=fs, ar=ar, content_req=cr, default=dflt,
                    params="", svc=svc, high_upd=hu, template=T, pe=PE, created="N",
                    source=SRC, notes="", pb_type="", tmpl_ver="1", family="IoT Minimal", oid=OID))

    return r


CATALOG = _rows()
