# PI V3.4.1 §9.9 (Full Profile) and §9.10.3 (IoT Minimal) access rules.

FULL_RULES = {
    1: {
        "read": "ALWAYS", "update": "PIN1", "increase": "NEVER",
        "activate": "ADM1", "deactivate": "ADM1", "delete": "ADM1",
        "arr_hex": "8001019000800102A406830101950108800158A40683010A950108",
    },
    2: {
        "read": "PIN1", "update": "ADM1", "increase": "NEVER",
        "activate": "ADM1", "deactivate": "ADM1", "delete": "ADM1",
        "arr_hex": "800101A40683010195010880015AA40683010A950108",
    },
    3: {
        "read": "ADM1", "update": "ADM1", "increase": "NEVER",
        "activate": "ADM1", "deactivate": "ADM1", "delete": "ADM1",
        "arr_hex": "80015BA40683010A950108",
    },
    4: {
        "read": "ALWAYS", "update": "NEVER", "increase": "NEVER",
        "activate": "NEVER", "deactivate": "NEVER", "delete": "ADM1",
        "arr_hex": "800101900080011A9700800140A40683010A950108",
    },
    5: {
        "read": "PIN1", "update": "PIN1", "increase": "NEVER",
        "activate": "ADM1", "deactivate": "ADM1", "delete": "ADM1",
        "arr_hex": "800103A406830101950108800158A40683010A950108",
    },
    6: {
        "read": "PIN1", "update": "ADM1", "increase": "NEVER",
        "activate": "PIN1", "deactivate": "ADM1", "delete": "ADM1",
        "arr_hex": "800111A40683010195010880014AA40683010A950108",
    },
    7: {
        "read": "PIN1", "update": "PIN1", "increase": "PIN1",
        "activate": "ADM1", "deactivate": "ADM1", "delete": "ADM1",
        "arr_hex": "800103A406830101950108800158A40683010A950108840132A406830101950108",
    },
    8: {
        "read": "PIN1", "update": "PIN2", "increase": "NEVER",
        "activate": "ADM1", "deactivate": "ADM1", "delete": "ADM1",
        "arr_hex": "800101A406830101950108800102A406830181950108800158A40683010A950108",
        "notes": "PIN2 refers to local PIN1 per PI NOTE 1",
    },
    9: {
        "read": "ALWAYS", "update": "PIN1", "increase": "NEVER",
        "activate": "PIN1", "deactivate": "PIN1", "delete": "ADM1",
        "arr_hex": "800101900080011AA406830101950108800140A40683010A950108",
    },
    10: {
        "read": "ALWAYS", "update": "ADM1", "increase": "NEVER",
        "activate": "ADM1", "deactivate": "ADM1", "delete": "ADM1",
        "arr_hex": "800101900080015AA40683010A950108",
    },
    11: {
        "read": "ALWAYS", "update": "NEVER", "increase": "NEVER",
        "activate": "ADM1", "deactivate": "ADM1", "delete": "NEVER",
        "arr_hex": "8001019000800118A40683010A9501088001429700",
    },
    12: {
        "read": "PIN1", "update": "NEVER", "increase": "NEVER",
        "activate": "NEVER", "deactivate": "NEVER", "delete": "NEVER",
        "arr_hex": "800101A40683010195010880015A9700",
    },
    13: {
        "read": "PIN1", "update": "PIN1", "increase": "NEVER",
        "activate": "PIN1", "deactivate": "ADM1", "delete": "ADM1",
        "arr_hex": "800113A406830101950108800148A40683010A950108",
    },
    14: {
        # MF/ADF/DF access conditions
        "read": "ADM1", "update": "ADM1", "increase": "NEVER",
        "activate": "ADM1", "deactivate": "ADM1", "delete": "ADM1",
        "delete_self": "ADM1", "terminate": "NEVER",
        "create_df": "ADM1", "create_ef": "ADM1",
        "arr_hex": "80015EA40683010A950108",
        "notes": "DF/MF/ADF rule (Delete self / Terminate / Create DF/EF)",
    },
}

IOT_RULES = {
    1: {
        "read": "ALWAYS", "update": "PIN1", "increase": "NEVER",
        "activate": "ADM1", "deactivate": "ADM1", "delete": "ADM1",
        "arr_hex": "8001019000800102A406830101950108800158A40683010A950108",
    },
    2: {
        "read": "PIN1", "update": "ADM1", "increase": "NEVER",
        "activate": "ADM1", "deactivate": "ADM1", "delete": "ADM1",
        "arr_hex": "800101A40683010195010880015AA40683010A950108",
    },
    3: {
        "read": "ADM1", "update": "ADM1", "increase": "NEVER",
        "activate": "ADM1", "deactivate": "ADM1", "delete": "ADM1",
        "arr_hex": "80015BA40683010A950108",
    },
    4: {
        "read": "PIN1", "update": "PIN1", "increase": "NEVER",
        "activate": "ADM1", "deactivate": "ADM1", "delete": "ADM1",
        "arr_hex": "800103A406830101950108800158A40683010A950108",
    },
    5: {
        "read": "ALWAYS", "update": "ADM1", "increase": "NEVER",
        "activate": "ADM1", "deactivate": "ADM1", "delete": "ADM1",
        "arr_hex": "800101900080015AA40683010A950108",
    },
    6: {
        "read": "ALWAYS", "update": "NEVER", "increase": "NEVER",
        "activate": "ADM1", "deactivate": "ADM1", "delete": "NEVER",
        "arr_hex": "8001019000800118A40683010A9501088001429700",
    },
    7: {
        "read": "ADM1", "update": "ADM1", "increase": "NEVER",
        "activate": "ADM1", "deactivate": "ADM1", "delete": "ADM1",
        "delete_self": "ADM1", "terminate": "NEVER",
        "create_df": "ADM1", "create_ef": "ADM1",
        "arr_hex": "80015EA40683010A950108",
        "notes": "IoT MF/ADF/DF rule",
    },
    8: {
        "read": "PIN1", "update": "PIN2", "increase": "NEVER",
        "activate": "ADM1", "deactivate": "ADM1", "delete": "ADM1",
        "arr_hex": "800101A406830101950108800102A406830181950108800158A40683010A950108",
        "notes": "PIN2 refers to local PIN1",
    },
}


def expand_rule(rule_no, family="Full"):
    table = IOT_RULES if family == "IoT Minimal" else FULL_RULES
    if rule_no is None or rule_no == "":
        return {}
    try:
        n = int(rule_no)
    except (TypeError, ValueError):
        return {}
    return table.get(n, {})
