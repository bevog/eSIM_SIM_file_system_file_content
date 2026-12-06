"""Byte-level layouts for core EFs (P0–P2). Sources: 3GPP TS 31.102 / 31.103, ETSI TS 102 221."""

# (fid, file_name, parent, field_name, byte_off, bit_off, len_bytes, len_bits,
#  encoding, value_domain, description, standard_clause, example)

LAYOUTS = [
    # EF_ICCID 2FE2
    ("2FE2", "EF_ICCID", "3F00", "ICCID digits (BCD nibble-swapped)", 0, 0, 10, None,
     "BCD", "19–20 digits + pad F", "Integrated Circuit Card Identifier", "TS 102 221 / ITU-T E.118", "98 44 ..."),
    ("2FE2", "EF_ICCID", "3F00", "Major industry identifier / country / issuer / account / check", 0, 0, 10, None,
     "BCD structure", "see E.118", "Full ICCID packing", "ITU-T E.118", ""),

    # EF_DIR 2F00
    ("2F00", "EF_DIR", "3F00", "Record: Application template tag '61'", 0, 0, None, None,
     "BER-TLV", "ISO 7816-4", "One ADF entry per record", "TS 102 221 §13.1", "61 xx ..."),
    ("2F00", "EF_DIR", "3F00", "AID tag '4F'", None, None, None, None,
     "BER-TLV", "5–16 bytes", "Application Identifier", "ISO 7816-4", "4F 0C A0 00 00 00 87 ..."),
    ("2F00", "EF_DIR", "3F00", "Label tag '50'", None, None, None, None,
     "BER-TLV", "UTF-8/ISO", "Application label", "ISO 7816-4", "50 04 55 53 49 4D"),

    # EF_PL 2F05
    ("2F05", "EF_PL", "3F00", "Language 1 (ISO 639)", 0, 0, 2, None,
     "alpha", "2-letter code or FF", "Preferred language code 1", "TS 102 221", "65 6E (en)"),
    ("2F05", "EF_PL", "3F00", "Language 2..n", 2, 0, None, None,
     "alpha", "pairs of bytes", "Additional languages until FF", "TS 102 221", "FF FF"),

    # EF_ARR 2F06
    ("2F06", "EF_ARR", "3F00", "ARR record: compact security attributes", 0, 0, None, None,
     "BER-TLV", "AM_DO / SC_DO", "Access rule for referenced files", "TS 102 221 §9.2.7", "80 01 01 90 00 ..."),

    # EF_UMPC 2F08
    ("2F08", "EF_UMPC", "3F00", "Maximum power consumption class", 0, 0, 1, None,
     "int", "platform", "eUICC max power class", "TS 102 221 / PI §9.2", ""),
    ("2F08", "EF_UMPC", "3F00", "Additional power / reserved", 1, 0, 4, None,
     "hex", "platform dependent", "Byte 2 may be profile-modifiable per PI note", "PI 3.4.1 §9.2 Note", ""),

    # EF_IMSI 6F07
    ("6F07", "EF_IMSI", "ADF_USIM", "Length of IMSI", 0, 0, 1, None,
     "int", "3–8", "Number of bytes of IMSI (excl. this byte)", "TS 31.102", "08"),
    ("6F07", "EF_IMSI", "ADF_USIM", "Parity / unused nibble", 1, 0, 1, 4,
     "bit", "odd/even", "Lower nibble of first IMSI byte", "TS 31.102", "9"),
    ("6F07", "EF_IMSI", "ADF_USIM", "IMSI digits (BCD nibble-swapped)", 1, 0, 8, None,
     "BCD", "MCC+MNC+MSIN", "International Mobile Subscriber Identity", "TS 31.102", "09 10 10 ..."),

    # EF_AD 6FAD
    ("6FAD", "EF_AD", "ADF_USIM", "UE operation mode", 0, 0, 1, None,
     "enum", "00 normal / 01 type approval / ...", "Administrative Data byte 1", "TS 31.102", "00"),
    ("6FAD", "EF_AD", "ADF_USIM", "Additional info / ciphering indicator bits", 1, 0, 1, None,
     "bitflags", "see 31.102", "Including special RFU bits", "TS 31.102", "00"),
    ("6FAD", "EF_AD", "ADF_USIM", "Length of MNC in IMSI", 3, 0, 1, None,
     "int", "2 or 3", "MNC length coding", "TS 31.102", "02"),

    # EF_UST 6F38
    ("6F38", "EF_UST", "ADF_USIM", "Service n bits (byte-aligned)", 0, 0, None, None,
     "bitflags", "1=available", "USIM Service Table; bit n = service n", "TS 31.102", "FF FE ..."),
    ("6F38", "EF_UST", "ADF_USIM", "Service 1 Local Phone Book", 0, 0, 1, 1,
     "bit", "0/1", "First service bit", "TS 31.102", "1"),

    # EF_EST 6F56
    ("6F56", "EF_EST", "ADF_USIM", "Enabled Services bits", 0, 0, 1, None,
     "bitflags", "1=enabled", "FDN / BDN / ACL enable flags etc.", "TS 31.102", "00"),

    # EF_ACC 6F78
    ("6F78", "EF_ACC", "ADF_USIM", "Access Control Class bit map", 0, 0, 2, None,
     "bitflags", "classes 0–15", "UE access control class", "TS 31.102", "00 00"),

    # EF_SPN 6F46
    ("6F46", "EF_SPN", "ADF_USIM", "Display condition", 0, 0, 1, None,
     "bitflags", "b1 display SPN in HPLMN; b2 display rPLMN", "SPN display condition", "TS 31.102", "00"),
    ("6F46", "EF_SPN", "ADF_USIM", "Service Provider Name", 1, 0, 16, None,
     "GSM default alphabet / UCS2", "text + FF pad", "SPN string", "TS 31.102", "4F 70 65 72 ..."),

    # EF_KEYS 6F08
    ("6F08", "EF_KEYS", "ADF_USIM", "Key set identifier KSI", 0, 0, 1, None,
     "int", "07 = no key available", "Ciphering/integrity key set id", "TS 31.102", "07"),
    ("6F08", "EF_KEYS", "ADF_USIM", "CK (ciphering key)", 1, 0, 16, None,
     "hex", "128-bit", "Ciphering key", "TS 31.102", "FF..."),
    ("6F08", "EF_KEYS", "ADF_USIM", "IK (integrity key)", 17, 0, 16, None,
     "hex", "128-bit", "Integrity key", "TS 31.102", "FF..."),

    # EF_KEYSPS 6F09
    ("6F09", "EF_KEYSPS", "ADF_USIM", "KSI_ps", 0, 0, 1, None,
     "int", "07 = no key", "PS domain key set id", "TS 31.102", "07"),
    ("6F09", "EF_KEYSPS", "ADF_USIM", "CK_ps", 1, 0, 16, None, "hex", "128-bit", "PS ciphering key", "TS 31.102", "FF..."),
    ("6F09", "EF_KEYSPS", "ADF_USIM", "IK_ps", 17, 0, 16, None, "hex", "128-bit", "PS integrity key", "TS 31.102", "FF..."),

    # EF_HPPLMN 6F31
    ("6F31", "EF_HPPLMN", "ADF_USIM", "Higher Priority PLMN search period", 0, 0, 1, None,
     "int", "n × 6 minutes; 00 reserved; FF never", "HPPLMN timer", "TS 31.102", "0A"),

    # EF_LOCI 6F7E
    ("6F7E", "EF_LOCI", "ADF_USIM", "TMSI", 0, 0, 4, None, "hex", "", "Temporary Mobile Subscriber Identity", "TS 31.102", "FF FF FF FF"),
    ("6F7E", "EF_LOCI", "ADF_USIM", "LAI (MCC/MNC/LAC)", 4, 0, 5, None, "BCD+hex", "", "Location Area Information", "TS 31.102", "FF FF FF 00 00"),
    ("6F7E", "EF_LOCI", "ADF_USIM", "Location update status", 10, 0, 1, None,
     "enum", "00 updated / 01 not updated / 02 PLMN not allowed / 03 location area not allowed",
     "LU status", "TS 31.102", "01"),

    # EF_PSLOCI 6F73
    ("6F73", "EF_PSLOCI", "ADF_USIM", "P-TMSI", 0, 0, 4, None, "hex", "", "Packet TMSI", "TS 31.102", "FF..."),
    ("6F73", "EF_PSLOCI", "ADF_USIM", "P-TMSI signature value", 4, 0, 3, None, "hex", "", "P-TMSI signature", "TS 31.102", "FF..."),
    ("6F73", "EF_PSLOCI", "ADF_USIM", "RAI", 7, 0, 6, None, "BCD+hex", "", "Routing Area Identification", "TS 31.102", "FF..."),
    ("6F73", "EF_PSLOCI", "ADF_USIM", "Routing area update status", 13, 0, 1, None, "enum", "see 31.102", "RAU status", "TS 31.102", "01"),

    # EF_EPSLOCI 6FE3
    ("6FE3", "EF_EPSLOCI", "ADF_USIM", "GUTI", 0, 0, 12, None, "hex", "", "Globally Unique Temporary Identifier", "TS 31.102", "FF..."),
    ("6FE3", "EF_EPSLOCI", "ADF_USIM", "Last visited registered TAI", 12, 0, 5, None, "BCD+hex", "", "Tracking Area Identity", "TS 31.102", "FF..."),
    ("6FE3", "EF_EPSLOCI", "ADF_USIM", "EPS update status", 17, 0, 1, None, "enum", "see 31.102", "EPS update status", "TS 31.102", "01"),

    # EF_EPSNSC 6FE4
    ("6FE4", "EF_EPSNSC", "ADF_USIM", "EPS NAS Security Context record", 0, 0, 80, None,
     "structured", "KASME, NAS counts, algos...", "One security context per record", "TS 31.102", "FF..."),

    # EF_FPLMN 6F7B
    ("6F7B", "EF_FPLMN", "ADF_USIM", "Forbidden PLMN entries (3 bytes each)", 0, 0, 12, None,
     "BCD", "MCC+MNC; FFFFFF empty", "Up to 4 FPLMN codes", "TS 31.102", "FF FF FF ..."),

    # EF_PLMNwAct 6F60
    ("6F60", "EF_PLMNwAct", "ADF_USIM", "PLMN + Access Technology Identifier (5 bytes/entry)", 0, 0, 5, None,
     "BCD+bitmap", "PLMN 3B + ACT 2B", "User controlled PLMN selector with Access Technology", "TS 31.102", "FF FF FF 00 00"),

    ("6F61", "EF_OPLMNwAcT", "ADF_USIM", "PLMN + ACT entry", 0, 0, 5, None,
     "BCD+bitmap", "", "Operator controlled PLMN with ACT", "TS 31.102", "FF FF FF 00 00"),
    ("6F62", "EF_HPLMNwAcT", "ADF_USIM", "HPLMN + ACT entry", 0, 0, 5, None,
     "BCD+bitmap", "", "Home PLMN with Access Technology", "TS 31.102", "FF FF FF 00 00"),

    # START-HFN / THRESHOLD
    ("6F5B", "EF_START_HFN", "ADF_USIM", "START CS", 0, 0, 3, None, "int24", "", "START value CS domain", "TS 31.102", "F0 00 00"),
    ("6F5B", "EF_START_HFN", "ADF_USIM", "START PS", 3, 0, 3, None, "int24", "", "START value PS domain", "TS 31.102", "F0 00 00"),
    ("6F5C", "EF_THRESHOLD", "ADF_USIM", "THRESHOLD value", 0, 0, 3, None, "int24", "", "Max START before key reauth", "TS 31.102", "FF FF FF"),

    # NETPAR
    ("6FC4", "EF_NETPAR", "ADF_USIM", "Network parameters (cell info cache)", 0, 0, 128, None,
     "opaque/TLV", "UE stored", "Network Parameters", "TS 31.102", "FF..."),

    # ECC
    ("6FB7", "EF_ECC", "ADF_USIM", "Emergency call code (BCD)", 0, 0, 3, None, "BCD", "", "Emergency number digits", "TS 31.102", "FF FF FF"),
    ("6FB7", "EF_ECC", "ADF_USIM", "Emergency Call Code Alpha Identifier / category", 3, 0, None, None,
     "alpha/bit", "optional extended", "Depending on record size (min 4)", "TS 31.102", ""),

    # SMS record summary
    ("6F3C", "EF_SMS", "ADF_USIM", "Status", 0, 0, 1, None, "enum", "00 free / 01 read / 03 to be read / ...", "SMS record status", "TS 31.102", "00"),
    ("6F3C", "EF_SMS", "ADF_USIM", "Remainder (TS 23.040 TPDU etc.)", 1, 0, 175, None, "binary", "", "SMS TPDU container", "TS 31.102 / 23.040", "FF..."),

    ("6F42", "EF_SMSP", "ADF_USIM", "Alpha identifier + parameters indicators + TP-DA/SMSC etc.", 0, 0, 38, None,
     "structured", "see 31.102", "SMS Parameters record", "TS 31.102", "FF..."),
    ("6F43", "EF_SMSS", "ADF_USIM", "Last used TP-MR", 0, 0, 1, None, "int", "0–255", "Message reference", "TS 31.102", "FF"),
    ("6F43", "EF_SMSS", "ADF_USIM", "Memory capacity exceeded flag", 1, 0, 1, None, "bitflags", "", "SMS memory status", "TS 31.102", "FF"),

    # FDN record
    ("6F3B", "EF_FDN", "ADF_USIM", "Alpha identifier", 0, 0, None, None, "alpha", "X-14 bytes typical", "Name", "TS 31.102", "FF..."),
    ("6F3B", "EF_FDN", "ADF_USIM", "Length of BCD number / TON-NPI / Dialling number / CCP/EXT ids", None, None, None, None,
     "structured", "see 31.102 ADN/FDN", "Fixed Dialling Number record", "TS 31.102", ""),

    # 5GS
    ("4F01", "EF_5GS3GPPLOCI", "DF_5GS", "5G-GUTI", 0, 0, 13, None, "hex", "", "5G Globally Unique Temporary Identifier", "TS 31.102", "FF..."),
    ("4F01", "EF_5GS3GPPLOCI", "DF_5GS", "Last visited registered TAI", 13, 0, 6, None, "BCD+hex", "", "5GS TAI", "TS 31.102", "FF..."),
    ("4F01", "EF_5GS3GPPLOCI", "DF_5GS", "5GS update status", 19, 0, 1, None, "enum", "see 31.102", "Registration status", "TS 31.102", "01"),
    ("4F02", "EF_5GSN3GPPLOCI", "DF_5GS", "Same structure as 5GS3GPPLOCI for non-3GPP", 0, 0, 20, None, "structured", "", "Non-3GPP 5GS location", "TS 31.102", "FF..."),
    ("4F03", "EF_5GS3GPPNSC", "DF_5GS", "5GS NAS Security Context record", 0, 0, 62, None, "structured", "keys, counts, algos", "Security context", "TS 31.102", "FF..."),
    ("4F05", "EF_5GAUTHKEYS", "DF_5GS", "Kausf / related 5G auth keys material", 0, 0, 110, None, "hex", "", "5G authentication keys", "TS 31.102", "FF..."),
    ("4F06", "EF_UAC_AIC", "DF_5GS", "UAC Access Identities / Categories info", 0, 0, 4, None, "bitflags", "", "Unified Access Control", "TS 31.102", ""),
    ("4F07", "EF_SUCI_Calc_Info", "DF_5GS", "SUCI calculation / protection scheme info", 0, 0, None, None, "structured", "see 31.102", "SUCI calc parameters", "TS 31.102", "FF..."),
    ("4F0A", "EF_Routing_Indicator", "DF_5GS", "Routing Indicator (BCD)", 0, 0, 4, None, "BCD", "", "Routing Indicator for SUCI", "TS 31.102", "F0 FF 00 00"),

    # ISIM
    ("6F02", "EF_IMPI", "ADF_ISIM", "IMPI (NAI) TLV or raw", 0, 0, None, None, "RFC4282 NAI", "", "IMS private user identity", "TS 31.103", ""),
    ("6F04", "EF_IMPU", "ADF_ISIM", "IMPU URI per record", 0, 0, None, None, "URI", "", "IMS public user identity", "TS 31.103", ""),
    ("6F03", "EF_Domain", "ADF_ISIM", "Home Network Domain Name", 0, 0, None, None, "FQDN", "", "IMS domain", "TS 31.103", ""),
    ("6F07", "EF_IST", "ADF_ISIM", "ISIM Service Table bits", 0, 0, 14, None, "bitflags", "1=available", "ISIM services", "TS 31.103", ""),
    ("6FAD", "EF_AD", "ADF_ISIM", "UE operation mode / admin", 0, 0, 3, None, "structured", "", "Administrative Data (ISIM)", "TS 31.103", "00 00 00"),
    ("6F09", "EF_PCSCF", "ADF_ISIM", "P-CSCF address (IPv4/IPv6/FQDN)", 0, 0, None, None, "structured", "see 31.103", "P-CSCF Address", "TS 31.103", ""),

    # Extra USIM / telecom high-value files
    ("6F05", "EF_LI", "ADF_USIM", "Language 1 (ISO 639)", 0, 0, 2, None, "alpha", "2-letter or FF", "Preferred language", "TS 31.102", "65 6E"),
    ("6F05", "EF_LI", "ADF_USIM", "Language 2..n", 2, 0, None, None, "alpha", "pairs", "Additional languages", "TS 31.102", "FF FF"),
    ("6F28", "EF_GID1", "ADF_USIM", "Group Identifier level 1", 0, 0, None, None, "hex", "operator defined", "GID1", "TS 31.102", "FF..."),
    ("6F29", "EF_GID2", "ADF_USIM", "Group Identifier level 2", 0, 0, None, None, "hex", "operator defined", "GID2", "TS 31.102", "FF..."),
    ("6F40", "EF_MSISDN", "ADF_USIM", "Alpha identifier", 0, 0, None, None, "alpha", "", "MSISDN alpha tag", "TS 31.102", "FF..."),
    ("6F40", "EF_MSISDN", "ADF_USIM", "Length of BCD / TON-NPI / Dialling number", None, None, None, None,
     "structured", "ADN-like", "MSISDN dialling number", "TS 31.102", ""),
    ("6FC5", "EF_PNN", "ADF_USIM", "Full / Short network name IEIs", 0, 0, None, None, "BER-TLV", "TS 24.008", "PLMN Network Name record", "TS 31.102", ""),
    ("6FC6", "EF_OPL", "ADF_USIM", "Location Area Identifier + PNN record id", 0, 0, 8, None, "BCD+hex", "", "Operator PLMN List entry", "TS 31.102", "FF..."),
    ("6FD9", "EF_EHPLMN", "ADF_USIM", "Equivalent HPLMN codes (3 bytes each)", 0, 0, None, None, "BCD", "MCC+MNC", "Equivalent Home PLMN", "TS 31.102", "FF FF FF"),
    ("6F4C", "EF_MBI", "ADF_USIM", "Mailbox Identifier record", 0, 0, None, None, "structured", "", "Mailbox Identifier", "TS 31.102", ""),
    ("6F4F", "EF_CCP2", "ADF_USIM", "Capability Configuration Parameters 2", 0, 0, None, None, "structured", "see 31.102", "CCP2", "TS 31.102", ""),
    ("6FE8", "EF_NASCONFIG", "ADF_USIM", "NAS configuration parameters", 0, 0, None, None, "structured", "see 31.102", "NAS Configuration", "TS 31.102", ""),
    ("6F80", "EF_ICI", "ADF_USIM", "Incoming Call Information record", 0, 0, None, None, "structured", "", "ICI", "TS 31.102", ""),
    ("6F81", "EF_OCI", "ADF_USIM", "Outgoing Call Information record", 0, 0, None, None, "structured", "", "OCI", "TS 31.102", ""),
    ("2F00", "EF_DIR", "3F00", "Application label (tag 50) length/value", None, None, None, None, "BER-TLV", "UTF-8/ISO", "Optional label after AID", "TS 102 221", "50 04 55 53 49 4D"),
    ("6F06", "EF_ARR", "ADF_USIM", "ARR record compact security attributes", 0, 0, None, None, "BER-TLV", "AM_DO / SC_DO", "USIM access rule record", "TS 102 221 / 31.102", "80 01 01 ..."),
    ("4F20", "EF_NSI", "DF_SAIP", "SUPI / SUCI related identity info", 0, 0, None, None, "structured", "see SGP/TS.48", "Network Specific Identifier", "TS 31.102 / TS.48", ""),

    # FCP tags reference (not a real file)
    ("FCP", "FCP_Tags", "—", "Tag 82 fileDescriptor", None, None, "2–4", None, "DO", "ETSI 102 222", "File descriptor (structure, shareable, record info)", "TS 102 221/222", "42 21 00 xx"),
    ("FCP", "FCP_Tags", "—", "Tag 83 fileID", None, None, "2", None, "hex", "FID", "File Identifier", "TS 102 221", "6F 07"),
    ("FCP", "FCP_Tags", "—", "Tag 84 dfName (AID)", None, None, "5–16", None, "AID", "ADF only", "Application Identifier", "TS 102 221", "A0 00 00 00 87 ..."),
    ("FCP", "FCP_Tags", "—", "Tag 8A lcsi", None, None, "1", None, "enum", "05=activated", "Life cycle status integer", "TS 102 221", "05"),
    ("FCP", "FCP_Tags", "—", "Tag 8B securityAttributesReferenced", None, None, "1–3", None, "ARR ref", "EF ARR + record", "Referenced security attributes", "TS 102 221", "6F 06 01"),
    ("FCP", "FCP_Tags", "—", "Tag 80 efFileSize", None, None, "var", None, "int", "EF only", "File size", "TS 102 221", "00 09"),
    ("FCP", "FCP_Tags", "—", "Tag 88 shortEFID", None, None, "0–1", None, "SFI", "optional", "Short File Identifier", "TS 102 221", "07"),
    ("FCP", "FCP_Tags", "—", "Tag C6 pinStatusTemplateDO", None, None, "var", None, "DO", "DF/ADF only", "PIN status template (proprietary PRIVATE 6 in PI ASN.1)", "TS 102 221 / PI Fcp", "01 0A"),
]

COLUMNS = [
    "FID", "File_Name", "Parent", "Field_Name", "Byte_Offset", "Bit_Offset",
    "Length_Bytes", "Length_Bits", "Encoding", "Value_Domain", "Description",
    "Standard_Clause", "Example_Value",
]
