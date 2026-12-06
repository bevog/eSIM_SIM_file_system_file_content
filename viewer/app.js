(() => {
  const state = {
    data: null,
    view: "pe",
    family: "Full",
    selectedFileKey: null,
    selectedPe: null,
    selectedApp: null,
    selectedApdu: null,
    fsTab: "attrs",
    vars: {},
    package: null,
    selectedPkgPe: null,
    pkgTab: "value",
    selectedArr: null,
    coverage: null,
    apiOk: false,
    selectedPkgIndex: null,
    isdrTab: "overview",
    selectedIsdrCmd: null,
    isdrResult: null,
    scpTab: "overview",
    selectedScpProto: null,
    scpCheck: null,
    scanResult: null,
  };

  const ISD_R_FALLBACK = {
    title: "ISD-R (Issuer Security Domain – Root)",
    aid: "A0000005591010FFFFFFFF8900000100",
    aid_notes: "GSMA SGP.22 / SGP.32 eUICC root security domain for local profile assistant (ES10x).",
    select_apdu: "00A4040010A0000005591010FFFFFFFF8900000100",
    safety: "Workbench only exposes allow-listed ES10 reads.",
    related_aids: {
      "ISD-R": "A0000005591010FFFFFFFF8900000100",
    },
    es10_reads: [
      { id: "euicc_info1", name: "GetEuiccInfo1", tag: "BF20", payload_hex: "BF2000", store_data_apdu: "80E2910003BF2000", description: "eUICC Info1", interface: "ES10b" },
      { id: "euicc_info2", name: "GetEuiccInfo2", tag: "BF22", payload_hex: "BF2200", store_data_apdu: "80E2910003BF2200", description: "eUICC Info2", interface: "ES10b" },
      { id: "eid", name: "GetEuiccData (EID)", tag: "BF3E", payload_hex: "BF3E035C015A", store_data_apdu: "80E2910006BF3E035C015A", description: "Read EID", interface: "ES10c" },
      { id: "profiles", name: "ProfileInfoListRequest", tag: "BF2D", payload_hex: "BF2D00", store_data_apdu: "80E2910003BF2D00", description: "List profiles", interface: "ES10c" },
      { id: "addresses", name: "EuiccConfiguredAddresses", tag: "BF3C", payload_hex: "BF3C00", store_data_apdu: "80E2910003BF3C00", description: "SM-DP+/SM-DS addresses", interface: "ES10a" },
    ],
  };

  const INS_MAP = {
    A4: "SELECT",
    B0: "READ BINARY",
    B2: "READ RECORD",
    D6: "UPDATE BINARY",
    DC: "UPDATE RECORD",
    "20": "VERIFY",
    "50": "INITIALIZE UPDATE",
    "82": "EXTERNAL AUTHENTICATE",
    "88": "AUTHENTICATE",
    "84": "GET CHALLENGE",
    C0: "GET RESPONSE",
    "70": "MANAGE CHANNEL",
    CA: "GET DATA",
    D8: "PUT KEY",
    E2: "STORE DATA",
    E4: "DELETE",
    E6: "INSTALL",
    E8: "LOAD",
    F2: "GET STATUS",
  };

  const ISD_R_AID = "A0000005591010FFFFFFFF8900000100";

  const $ = (id) => document.getElementById(id);
  const esc = (s) =>
    String(s ?? "")
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;");

  const ATTR = [
    ["File_Type", "Type"], ["File_Category", "Category"], ["SFI", "SFI"],
    ["Number_of_Records", "Records"], ["Record_Length", "Record length"],
    ["File_Length", "File length"], ["Content_Required", "Content required"],
    ["Default_Value", "Default"], ["Default_Pattern_Type", "Default pattern"],
    ["High_Update_Activity", "High update"], ["Associated_Service", "Service"],
    ["Parameters_Required", "Parameters"], ["Phonebook_File_Type", "Phonebook type"],
  ];
  const ACCESS = [
    ["Access_Rule_No", "ARR #"], ["AC_Read", "Read"], ["AC_Update", "Update"],
    ["AC_Increase", "Increase"], ["AC_Deactivate", "Deactivate"],
    ["AC_Activate", "Activate"], ["AC_Delete", "Delete"], ["Security_Attr_Ref", "Security attr"],
  ];
  const SOURCE = [
    ["Template_Name", "Template"], ["Template_OID", "OID"], ["PE_Type", "PE"],
    ["Created_By_Default", "Created by default"], ["ASN1_Field", "ASN.1"],
    ["Standard_Source", "Standard"], ["Content_Notes", "Notes"],
    ["Profile_Family", "Family"], ["Has_Core_Layout", "Core layout"],
  ];

  function fileKey(f) {
    return `${f.Profile_Family}|${f.File_Mapping}|${f.FID}`;
  }

  function setStatus(left, right) {
    $("sb-left").textContent = left || "";
    if (right) $("sb-right").textContent = right;
  }

  function setView(view) {
    state.view = view;
    document.querySelectorAll(".rib[data-view]").forEach((b) => {
      b.classList.toggle("active", b.dataset.view === view);
    });
    document.querySelectorAll(".view").forEach((p) => {
      p.hidden = p.dataset.viewPanel !== view;
    });
    const renderers = {
      pe: renderPe,
      fs: renderFs,
      apps: renderApps,
      validate: renderValidation,
      personalize: renderPersonalize,
      package: renderPackage,
      compare: renderCompare,
      apdu: renderApdu,
      isdr: renderIsdr,
      scp: renderScp,
      scan: renderScan,
      arr: renderArr,
      coverage: renderCoverage,
      ts48: renderTs48,
      specs: renderSpecs,
    };
    renderers[view]?.();
    const pkg = state.package ? ` · package ${state.package.summary?.iccid || state.package.source || "open"}` : "";
    setStatus(`View: ${view}${pkg}`, `${state.data?.file_count || 0} files · PI V3.4.1`);
  }

  function renderKv(el, file, fields) {
    el.innerHTML = fields
      .map(([k, label]) => {
        const v = file[k];
        if (v === undefined || v === null || v === "") return "";
        return `<dt>${esc(label)}</dt><dd>${esc(v)}</dd>`;
      })
      .join("");
  }

  /* ---------- PE View ---------- */
  function paintPeList() {
    const q = ($("pe-q").value || "").toLowerCase();
    const pes = state.data.profile_elements || [];
    const filtered = pes.filter((p) => {
      if (!q) return true;
      const hay = `${p.pe} ${(p.templates || []).join(" ")} ${JSON.stringify(p.asn1_fields)}`.toLowerCase();
      return hay.includes(q);
    });
    $("pe-list").innerHTML = filtered
      .map((p) => {
        const active = state.selectedPe === p.pe ? "active" : "";
        return `<li><button type="button" class="${active}" data-pe="${esc(p.pe)}">
          <span class="pe-name">${esc(p.pe)}</span>
          <span class="pe-meta">${p.file_count} files · ${(p.templates || []).join(", ")}</span>
        </button></li>`;
      })
      .join("");
    $("pe-list").querySelectorAll("button").forEach((btn) => {
      btn.addEventListener("click", () => showPe(btn.dataset.pe));
    });
  }

  function renderPe() {
    paintPeList();
    if (state.selectedPe) showPe(state.selectedPe, { skipList: true });
  }

  function showPe(peName, opts = {}) {
    const p = (state.data.profile_elements || []).find((x) => x.pe === peName);
    if (!p) return;
    state.selectedPe = peName;
    if (!opts.skipList) paintPeList();
    $("pe-empty").hidden = true;
    $("pe-detail").hidden = false;
    $("pe-title").textContent = p.pe;
    $("pe-meta").textContent = `OID ${p.oid || "—"} · families: ${(p.families || []).join(", ")} · created-by-default ${p.created_by_default}/${p.file_count} · content-required ${p.content_required}`;
    $("pe-asn").querySelector("tbody").innerHTML = (p.asn1_fields || [])
      .map((f) => `<tr><td class="mono">${esc(f.field)}</td><td>${f.optional ? "Y" : "N"}</td></tr>`)
      .join("") || `<tr><td colspan="2">No ASN.1 inventory for this PE</td></tr>`;
    $("pe-files").querySelector("tbody").innerHTML = (p.files || [])
      .map(
        (f) => `<tr data-map="${esc(f.File_Mapping)}" data-fam="${esc(f.Profile_Family)}" style="cursor:pointer">
          <td class="mono">${esc(f.FID)}</td><td>${esc(f.File_Name)}</td>
          <td class="mono">${esc(f.File_Mapping)}</td><td>${esc(f.File_Type)}</td>
          <td>${esc(f.Created_By_Default)}</td><td>${esc(f.Content_Required)}</td></tr>`
      )
      .join("");
    $("pe-files").querySelectorAll("tbody tr").forEach((tr) => {
      tr.addEventListener("click", () => {
        const file = (state.data.files || []).find(
          (f) => f.File_Mapping === tr.dataset.map && f.Profile_Family === tr.dataset.fam
        );
        if (file) {
          state.family = file.Profile_Family;
          $("fs-family").value = state.family;
          setView("fs");
          showFile(file);
        }
      });
    });
  }

  /* ---------- File System ---------- */
  function layoutsFor(file) {
    const fid = String(file.FID || "").split("-")[0];
    return (state.data.content_layouts || []).filter(
      (l) => l.FID === fid || l.File_Name === file.File_Name
    );
  }

  function searchingFs() {
    return Boolean(($("fs-q").value || "").trim());
  }

  function matchingFs() {
    const q = ($("fs-q").value || "").trim().toLowerCase();
    return (state.data.files || []).filter((f) => {
      if (f.Profile_Family !== state.family) return false;
      if (!q) return true;
      const hay = [f.File, f.FID, f.File_Name, f.File_Mapping, f.PE_Type, f.Content_Notes, f.ASN1_Field]
        .join(" ")
        .toLowerCase();
      return hay.includes(q);
    });
  }

  function renderTreeNode(node, depth = 0) {
    const kids = node.children || [];
    const isContainer = kids.length > 0 || ["MF", "DF", "ADF"].includes(node.category);
    if (isContainer) {
      const det = document.createElement("details");
      det.open = depth < 2;
      const sum = document.createElement("summary");
      const row = node.row || {};
      const key = row.FID ? fileKey({ ...row, Profile_Family: state.family }) : "";
      sum.dataset.key = key;
      const fid = (node.label || "").split(/\s+/)[0] || node.id;
      sum.innerHTML = `<span class="fid">${esc(fid)}</span><span class="nm">${esc(
        (node.label || "").replace(fid, "").trim() || node.id
      )}</span><span class="kind">${esc(node.ftype || node.category || "")}</span>`;
      sum.addEventListener("click", (ev) => {
        if (node.row) {
          ev.preventDefault();
          showFile(findFile(node.row));
        }
      });
      det.appendChild(sum);
      kids.forEach((c) => det.appendChild(renderTreeNode(c, depth + 1)));
      return det;
    }
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "leaf";
    const row = node.row || {};
    btn.dataset.key = fileKey({ ...row, Profile_Family: state.family });
    btn.innerHTML = `<span class="fid">${esc(row.FID || node.id)}</span><span class="nm">${esc(
      row.File_Name || node.label
    )}</span><span class="kind">${esc(row.File_Type || "")}</span>`;
    btn.addEventListener("pointerdown", (ev) => {
      ev.preventDefault();
      showFile(findFile(row) || row);
    });
    return btn;
  }

  function findFile(row) {
    return (state.data.files || []).find(
      (f) =>
        f.Profile_Family === state.family &&
        f.File_Mapping === row.File_Mapping &&
        f.FID === row.FID
    );
  }

  function renderFs() {
    const tree = state.data.trees?.[state.family];
    const root = $("fs-tree");
    root.innerHTML = "";
    (tree?.children || []).forEach((c) => root.appendChild(renderTreeNode(c)));

    const hits = matchingFs();
    $("status-pill").textContent = `${hits.length} files · ${state.family}`;
    if (searchingFs()) {
      root.hidden = true;
      $("fs-hits").hidden = false;
      $("fs-hits").innerHTML = hits
        .slice(0, 400)
        .map((f) => {
          const active = state.selectedFileKey === fileKey(f) ? "active" : "";
          return `<li><button type="button" class="${active}" data-key="${esc(fileKey(f))}">
            <span class="pe-name">${esc(f.FID)} ${esc(f.File_Name)}</span>
            <span class="pe-meta">${esc(f.File_Mapping)}</span>
          </button></li>`;
        })
        .join("");
      $("fs-hits").querySelectorAll("button").forEach((b) => {
        b.addEventListener("pointerdown", (ev) => {
          ev.preventDefault();
          const f = hits.find((x) => fileKey(x) === b.dataset.key);
          if (f) showFile(f);
        });
      });
    } else {
      root.hidden = false;
      $("fs-hits").hidden = true;
    }
    highlightFs();
  }

  function highlightFs() {
    document.querySelectorAll("#fs-tree summary.active, #fs-tree button.leaf.active, #fs-hits button.active").forEach((el) => {
      el.classList.remove("active");
    });
    if (!state.selectedFileKey) return;
    document.querySelectorAll(`[data-key="${CSS.escape(state.selectedFileKey)}"]`).forEach((el) => {
      el.classList.add("active");
    });
  }

  function showFile(file) {
    if (!file) return;
    state.selectedFileKey = fileKey(file);
    $("fs-empty").hidden = true;
    $("fs-detail").hidden = false;
    $("fs-title").textContent = file.File || `${file.FID} ${file.File_Name}`;
    $("fs-path").textContent = file.File_Mapping || "";
    const badges = [
      `<span class="badge">${esc(file.File_Type || "")}</span>`,
      `<span class="badge">${esc(file.PE_Type || "")}</span>`,
    ];
    if (file.Created_By_Default === "Y") badges.push('<span class="badge yes">created by default</span>');
    if (file.Content_Required === "Y") badges.push('<span class="badge warn">content required</span>');
    if (file.Has_Core_Layout === "Y") badges.push('<span class="badge yes">interpreted</span>');
    $("fs-badges").innerHTML = badges.join("");
    renderKv($("fs-attrs"), file, ATTR);
    renderKv($("fs-access"), file, ACCESS);
    renderKv($("fs-source"), file, SOURCE);
    const arrNo = file.Access_Rule_No;
    if (arrNo) {
      const dd = Array.from($("fs-access").querySelectorAll("dt")).find((el) => el.textContent === "ARR #");
      if (dd && dd.nextElementSibling) {
        const link = document.createElement("button");
        link.type = "button";
        link.className = "rib";
        link.style.marginTop = "0.35rem";
        link.textContent = `Open ARR #${arrNo}`;
        link.addEventListener("click", () => {
          state.selectedArr = `${file.Profile_Family}|${arrNo}`;
          $("arr-family").value = file.Profile_Family;
          setView("arr");
        });
        dd.nextElementSibling.after(link);
      }
    }

    const layouts = layoutsFor(file);
    if (!layouts.length) {
      $("fs-layout-empty").hidden = false;
      $("fs-layout-wrap").hidden = true;
    } else {
      $("fs-layout-empty").hidden = true;
      $("fs-layout-wrap").hidden = false;
      $("fs-layout").querySelector("tbody").innerHTML = layouts
        .map(
          (r) => `<tr><td>${esc(r.Field_Name)}</td><td>${esc(r.Byte_Offset ?? "")}</td>
            <td>${esc(r.Length_Bytes ?? r.Length_Bits ?? "")}</td><td>${esc(r.Encoding || "")}</td>
            <td>${esc(r.Value_Domain || "")}</td><td>${esc(r.Description || "")}</td></tr>`
        )
        .join("");
    }

    $("fs-details-body").textContent = [
      `File: ${file.File}`,
      `Path: ${file.File_Mapping}`,
      `PE: ${file.PE_Type}`,
      `Template: ${file.Template_Name} ${file.Template_OID || ""}`,
      `ARR #${file.Access_Rule_No}: R=${file.AC_Read} U=${file.AC_Update}`,
      `Default: ${file.Default_Value || "(none)"}`,
      `Notes: ${file.Content_Notes || ""}`,
    ].join("\n");

    highlightFs();
    setFsTab(state.fsTab);
  }

  function setFsTab(tab) {
    state.fsTab = tab;
    document.querySelectorAll("[data-fs-tab]").forEach((b) => b.classList.toggle("active", b.dataset.fsTab === tab));
    document.querySelectorAll("[data-fs-panel]").forEach((p) => {
      p.hidden = p.dataset.fsPanel !== tab;
    });
  }

  /* ---------- Applications ---------- */
  function renderApps() {
    const apps = state.data.applications || [];
    $("app-list").innerHTML = apps
      .map((a) => {
        const active = state.selectedApp === a.name ? "active" : "";
        return `<li><button type="button" class="${active}" data-app="${esc(a.name)}">
          <span class="pe-name">${esc(a.name)}</span>
          <span class="pe-meta">${esc(a.aid || a.adf)} · ${a.file_count} files</span>
        </button></li>`;
      })
      .join("");
    $("app-list").querySelectorAll("button").forEach((b) => {
      b.addEventListener("click", () => {
        state.selectedApp = b.dataset.app;
        if (b.dataset.app === "ISD-R") {
          setView("isdr");
          return;
        }
        renderApps();
      });
    });
    $("app-table").querySelector("tbody").innerHTML = apps
      .map(
        (a) => `<tr class="${state.selectedApp === a.name ? "selected" : ""}" data-app="${esc(a.name)}" style="cursor:pointer">
          <td><b>${esc(a.name)}</b></td>
          <td class="mono">${esc(a.aid)}</td>
          <td class="mono">${esc(a.file_id || a.adf)}</td>
          <td>${a.file_count}</td><td>${a.mandatory}</td><td>${a.optional}</td>
          <td>${esc(a.description)}${a.name === "ISD-R" ? " · open ISD-R view" : ""}</td></tr>`
      )
      .join("");
    $("app-table").querySelectorAll("tbody tr").forEach((tr) => {
      tr.addEventListener("click", () => {
        state.selectedApp = tr.dataset.app;
        if (tr.dataset.app === "ISD-R") setView("isdr");
        else renderApps();
      });
    });
    const sel = apps.find((a) => a.name === state.selectedApp) || apps[0];
    $("app-samples").innerHTML = (sel?.sample_files || []).map((s) => `<li>${esc(s)}</li>`).join("") || "<li>—</li>";
    if (sel) $("app-title").textContent = `Application: ${sel.name}`;
  }

  /* ---------- Validation ---------- */
  function renderValidation() {
    const v = state.data.validation || { issues: [] };
    const errors = v.issues.filter((i) => i.level === "error").length;
    const warns = v.issues.filter((i) => i.level !== "error").length;
    $("val-stats").innerHTML = `
      <div class="stat">Issues <b>${v.issue_count || 0}</b></div>
      <div class="stat">Errors <b>${errors}</b></div>
      <div class="stat">Warnings <b>${warns}</b></div>
      <div class="stat">Files <b>${state.data.file_count}</b></div>`;
    if (!v.issues.length) {
      $("val-ok").hidden = false;
      $("val-table").querySelector("tbody").innerHTML = "";
    } else {
      $("val-ok").hidden = true;
      $("val-table").querySelector("tbody").innerHTML = v.issues
        .map(
          (i) => `<tr class="${i.level === "error" ? "err" : ""}">
            <td class="${i.level === "error" ? "status-err" : ""}">${esc(i.level)}</td>
            <td>${esc(i.message)}</td></tr>`
        )
        .join("");
    }
  }

  /* ---------- Personalization ---------- */
  function swapNibbles(digits) {
    const clean = String(digits).replace(/\D/g, "");
    let padded = clean.length % 2 ? clean + "F" : clean;
    let out = "";
    for (let i = 0; i < padded.length; i += 2) {
      out += padded[i + 1] + padded[i];
    }
    return out.toUpperCase();
  }

  function encodeEfImsi(imsi) {
    const d = String(imsi).replace(/\D/g, "");
    const len = Math.ceil((d.length + 1) / 2);
    // parity nibble 9 (odd) + first digit, then rest nibble-swapped pairs — simplified demo
    let body = "9" + d[0];
    const rest = d.slice(1);
    const padded = rest.length % 2 ? rest + "F" : rest;
    for (let i = 0; i < padded.length; i += 2) body += padded[i + 1] + padded[i];
    const hex = body.toUpperCase();
    const lenByte = len.toString(16).padStart(2, "0").toUpperCase();
    return (lenByte + hex).match(/.{1,2}/g).join(" ");
  }

  function renderPersonalize() {
    const demo = state.data.personalization || { variables: [], functions: [] };
    if (!Object.keys(state.vars).length) {
      demo.variables.forEach((v) => {
        state.vars[v.name] = v.default;
      });
    }
    $("var-table").querySelector("tbody").innerHTML = demo.variables
      .map(
        (v) => `<tr>
          <td class="mono">${esc(v.name)}</td>
          <td><input class="var-input" data-var="${esc(v.name)}" value="${esc(state.vars[v.name] || v.default)}" /></td>
        </tr>`
      )
      .join("");
    $("var-notes").textContent = demo.variables
      .map((v) => `${v.name}: ${v.note || ""}`)
      .join(" · ");
    $("var-table").querySelectorAll("input").forEach((inp) => {
      inp.addEventListener("input", () => {
        state.vars[inp.dataset.var] = inp.value;
        updateVarPreview();
      });
    });
    $("fn-list").innerHTML = demo.functions
      .map((f) => `<li><code>${esc(f.example)}</code> — ${esc(f.description)}</li>`)
      .join("");
    updateVarPreview();
  }

  function updateVarPreview() {
    const iccid = state.vars.ICCID || "";
    const imsi = state.vars.IMSI || "";
    const rows = [
      ["SwapNibbles(ICCID)", swapNibbles(iccid)],
      ["EF_ICCID hex", swapNibbles(iccid).match(/.{1,2}/g)?.join(" ") || ""],
      ["EncodeEfImsi(IMSI)", encodeEfImsi(imsi)],
      ["SPN text", state.vars.SPN || ""],
    ];
    $("var-preview").innerHTML = rows
      .map(
        ([label, val]) => `<div class="preview-row">
          <div class="preview-label">${esc(label)}</div>
          <div class="preview-value mono">${esc(val)}</div>
        </div>`
      )
      .join("");
  }

  /* ---------- Compare ---------- */
  function renderCompare() {
    const full = new Map();
    const iot = new Map();
    for (const f of state.data.files || []) {
      const key = `${f.FID}|${f.File_Name}|${(f.File_Mapping || "").replace(/^3F00\/7FF1/, "3F00/ADF_USIM")}`;
      const label = `${f.File_Name} (${f.FID})`;
      if (f.Profile_Family === "Full") full.set(key, { ...f, label });
      else iot.set(key, { ...f, label });
    }
    const keys = new Set([...full.keys(), ...iot.keys()]);
    const onlyDiff = $("cmp-only-diff").checked;
    const q = ($("cmp-q").value || "").toLowerCase();
    const rows = [];
    for (const k of [...keys].sort()) {
      const a = full.get(k);
      const b = iot.get(k);
      let mark = "=";
      let detail = "present in both";
      if (a && !b) {
        mark = "−";
        detail = "only in Full";
      } else if (!a && b) {
        mark = "+";
        detail = "only in IoT Minimal";
      } else if (a && b && a.File_Type !== b.File_Type) {
        mark = "≠";
        detail = `type ${a.File_Type} vs ${b.File_Type}`;
      }
      if (onlyDiff && mark === "=") continue;
      const path = a?.File_Mapping || b?.File_Mapping || k;
      const name = a?.label || b?.label || k;
      if (q && !`${path} ${name} ${detail}`.toLowerCase().includes(q)) continue;
      rows.push({ mark, path, name, a, b, detail });
    }
    const cls = { "=": "eq", "≠": "diff", "−": "miss", "+": "extra" };
    $("cmp-table").querySelector("tbody").innerHTML = rows
      .map(
        (r) => `<tr>
          <td class="mark ${cls[r.mark] || ""}">${r.mark}</td>
          <td><div>${esc(r.name)}</div><div class="mono" style="font-size:0.7rem;color:#5c6b7a">${esc(r.path)}</div></td>
          <td>${r.a ? esc(r.a.File_Type) : "—"}</td>
          <td>${r.b ? esc(r.b.File_Type) : "—"}</td>
          <td>${esc(r.detail)}</td></tr>`
      )
      .join("");
    setStatus(`Compare: ${rows.length} rows`, "Full vs IoT Minimal");
  }

  /* ---------- Opened Package ---------- */
  function acceptPackage(pkg, label) {
    state.package = pkg;
    state.selectedPkgPe = pkg.elements?.[0]?.name || null;
    $("status-pill").textContent = label || pkg.summary?.profileType || "Package";
    setView("package");
    setStatus(`Opened ${label || pkg.source || "package"} · ${pkg.elementCount || pkg.elements?.length || 0} PEs`);
  }

  function renderPackage() {
    const pkg = state.package;
    if (!pkg) {
      $("pkg-empty").hidden = false;
      $("pkg-detail").hidden = true;
      $("pkg-list").innerHTML = "";
      $("pkg-count").textContent = "";
      return;
    }
    const q = ($("pkg-q").value || "").toLowerCase();
    const els = (pkg.elements || []).filter((e) => !q || String(e.name || "").toLowerCase().includes(q));
    $("pkg-count").textContent = `${els.length}/${pkg.elements?.length || 0}`;
    $("pkg-list").innerHTML = els
      .map((e) => {
        const active = state.selectedPkgPe === e.name && String(e.index) === String(state.selectedPkgIndex || e.index) ? "active" : state.selectedPkgPe === e.name ? "active" : "";
        return `<li><button type="button" class="${active}" data-idx="${e.index}" data-name="${esc(e.name)}">
          <span class="pe-name">${esc(e.name)}</span>
          <span class="pe-meta">#${e.index} · tag ${e.tag}</span>
        </button></li>`;
      })
      .join("");
    $("pkg-list").querySelectorAll("button").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.selectedPkgPe = btn.dataset.name;
        state.selectedPkgIndex = Number(btn.dataset.idx);
        showPackagePe();
        renderPackage();
      });
    });
    showPackagePe();
  }

  function showPackagePe() {
    const pkg = state.package;
    if (!pkg) return;
    $("pkg-empty").hidden = true;
    $("pkg-detail").hidden = false;
    const sum = pkg.summary || {};
    $("pkg-title").textContent = sum.profileType || pkg.source || "Opened package";
    $("pkg-meta").textContent = [
      sum.iccid ? `ICCID ${sum.iccid}` : null,
      sum.imsi ? `IMSI ${sum.imsi}` : null,
      sum.version ? `v${sum.version.major}.${sum.version.minor}` : null,
      `${pkg.elementCount || pkg.elements?.length || 0} elements`,
    ]
      .filter(Boolean)
      .join(" · ");
    const flags = [
      sum.hasUSIM && "USIM",
      sum.hasISIM && "ISIM",
      sum.hasCSIM && "CSIM",
    ].filter(Boolean);
    $("pkg-badges").innerHTML = flags.map((f) => `<span class="badge yes">${esc(f)}</span>`).join("");
    $("pkg-summary").innerHTML = [
      sum.iccid && `<div class="stat">ICCID <b>${esc(sum.iccid)}</b></div>`,
      sum.imsi && `<div class="stat">IMSI <b>${esc(sum.imsi)}</b></div>`,
      sum.usimAid && `<div class="stat">USIM AID <b>${esc(sum.usimAid)}</b></div>`,
      sum.isimAid && `<div class="stat">ISIM AID <b>${esc(sum.isimAid)}</b></div>`,
    ]
      .filter(Boolean)
      .join("");
    const el =
      (pkg.elements || []).find((e) => e.index === state.selectedPkgIndex) ||
      (pkg.elements || []).find((e) => e.name === state.selectedPkgPe);
    document.querySelectorAll("[data-pkg-tab]").forEach((b) => {
      b.classList.toggle("active", b.dataset.pkgTab === state.pkgTab);
    });
    if (!el) {
      $("pkg-body").textContent = "Select a PE…";
      return;
    }
    if (state.pkgTab === "hex") {
      $("pkg-body").textContent = el.rawHex || "(no raw hex)";
    } else {
      $("pkg-body").textContent = JSON.stringify(el.value, null, 2);
    }
  }

  /* ---------- APDU ---------- */
  function localDecodeApdu(hexStr) {
    const clean = String(hexStr || "").replace(/[^0-9A-Fa-f]/g, "");
    if (clean.length < 8 || clean.length % 2) throw new Error("need even hex, at least CLA INS P1 P2");
    const bytes = clean.match(/.{2}/g).map((x) => x.toUpperCase());
    const [cla, ins, p1, p2] = bytes;
    let data = [];
    let le = null;
    if (bytes.length === 4) {
      /* case 1 */
    } else if (bytes.length === 5) {
      le = parseInt(bytes[4], 16);
    } else {
      const lc = parseInt(bytes[4], 16);
      data = bytes.slice(5, 5 + lc);
      const rest = bytes.slice(5 + lc);
      if (rest.length === 1) le = parseInt(rest[0], 16);
      else if (rest.length > 1) data = bytes.slice(5);
    }
    const name = INS_MAP[ins] || `INS_${ins}`;
    const notes = [];
    const catalog_hits = [];
    let fid = null;
    let aid = null;
    let application = null;
    if (ins === "A4") {
      if (data.length === 2) {
        fid = data.join("");
        notes.push(`SELECT by FID ${fid}`);
        for (const f of state.data?.files || []) {
          const fFid = String(f.FID || "").split("-")[0].toUpperCase();
          if (fFid === fid) {
            catalog_hits.push({
              File: f.File || f.File_Name,
              File_Mapping: f.File_Mapping,
              PE_Type: f.PE_Type,
              Profile_Family: f.Profile_Family,
              AC_Read: f.AC_Read,
            });
          }
        }
      } else if (data.length >= 5) {
        aid = data.join("");
        notes.push(`SELECT by AID (${data.length} bytes)`);
        if (aid === ISD_R_AID || aid.startsWith("A0000005591010")) {
          application = "ISD-R";
          notes.push("Matches GSMA ISD-R (eUICC profile management)");
        }
        const apps = state.data?.ts48_reference?.applications || {};
        for (const [app, meta] of Object.entries(apps)) {
          const prefix = String(meta.aid || meta.aid_prefix || "")
            .replace(/\s+/g, "")
            .toUpperCase();
          if (prefix && aid.startsWith(prefix)) {
            notes.push(`Matches TS.48 application ${app}`);
            application = app;
          }
        }
      } else notes.push("SELECT (empty / MF path)");
    } else if (ins === "50") {
      notes.push(`GP INITIALIZE UPDATE KVN=${p1} hostChallenge=${data.join("")}`);
    } else if (ins === "82") {
      notes.push(`GP EXTERNAL AUTHENTICATE secLevel=${p1} (cryptogram redacted)`);
      data = data.map(() => "FF");
    } else if (ins === "E4") {
      notes.push("GP DELETE (destructive — not executed by workbench)");
    } else if (ins === "E6") {
      notes.push("GP INSTALL");
    } else if (ins === "E8") {
      notes.push("GP LOAD (CAP)");
    } else if (ins === "D8") {
      notes.push("GP PUT KEY (dangerous — not executed)");
      data = data.map(() => "FF");
    } else if (ins === "F2") {
      notes.push(`GP GET STATUS P1=${p1} P2=${p2}`);
    } else if (ins === "E2") {
      const payload = data.join("");
      const es10 = {
        BF2000: "GetEuiccInfo1",
        BF2200: "GetEuiccInfo2",
        BF3E035C015A: "GetEuiccData (EID)",
        BF2D00: "ProfileInfoListRequest",
        BF3C00: "EuiccConfiguredAddresses",
      };
      notes.push(`STORE DATA P1=${p1} seq=${p2}`);
      if (es10[payload]) notes.push(`ES10 allow-listed read: ${es10[payload]}`);
    } else if (ins === "B0") {
      notes.push(`READ BINARY offset=${(parseInt(p1, 16) << 8) | parseInt(p2, 16)} le=${le}`);
    } else if (ins === "B2") {
      notes.push(`READ RECORD rec=${parseInt(p1, 16)} mode=${p2}`);
    } else if (ins === "20") {
      notes.push("VERIFY (PIN/CHV) — PIN bytes redacted");
      data = data.map(() => "FF");
    }
    return {
      cla,
      ins,
      p1,
      p2,
      name,
      data_hex: data.join(""),
      le,
      fid,
      aid,
      application,
      catalog_hits: catalog_hits.slice(0, 8),
      notes,
    };
  }

  function formatDecode(d) {
    const lines = [
      `${d.name}  CLA=${d.cla} INS=${d.ins} P1=${d.p1} P2=${d.p2}`,
      d.data_hex ? `Data (${d.data_hex.length / 2} B): ${d.data_hex}` : "Data: (none)",
      d.le != null ? `Le: ${d.le}` : null,
      ...(d.notes || []),
    ].filter(Boolean);
    if (d.application) lines.push(`Application: ${d.application}`);
    if (d.catalog_hits?.length) {
      lines.push("Catalog hits:");
      for (const h of d.catalog_hits) {
        lines.push(`  [${h.Profile_Family}] ${h.File || ""} ${h.File_Mapping || ""} PE=${h.PE_Type || ""} R=${h.AC_Read || ""}`);
      }
    }
    return lines.join("\n");
  }

  async function decodeApduInteractive() {
    const hex = $("apdu-decode-input").value;
    const out = $("apdu-decode-out");
    try {
      let decoded;
      if (state.apiOk) {
        const res = await fetch("/api/apdu/decode", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ hex }),
        });
        const body = await res.json();
        if (!res.ok) throw new Error(body.error || res.statusText);
        decoded = body;
      } else {
        decoded = localDecodeApdu(hex);
      }
      out.hidden = false;
      out.textContent = formatDecode(decoded);
      setStatus(`Decoded ${decoded.name}`);
    } catch (err) {
      out.hidden = false;
      out.textContent = `Decode error: ${err.message}`;
    }
  }

  function renderApdu() {
    const q = ($("apdu-q").value || "").toLowerCase();
    const errOnly = $("apdu-errors").checked;
    const rows = (state.data.apdu_sample || []).filter((r) => {
      if (errOnly && r.ok) return false;
      if (!q) return true;
      return `${r.command} ${r.decode} ${r.path || ""} ${r.status}`.toLowerCase().includes(q);
    });
    $("apdu-table").querySelector("tbody").innerHTML = rows
      .map(
        (r) => `<tr class="${r.ok ? "" : "err"} ${state.selectedApdu === r.n ? "selected" : ""}" data-n="${r.n}" style="cursor:pointer">
          <td>${r.n}</td><td class="mono">${esc(r.time)}</td><td>${esc(r.source)}</td>
          <td class="${r.ok ? "status-ok" : "status-err"}">${esc(r.status)}</td>
          <td><div>${esc(r.command)}</div><div class="mono" style="font-size:0.68rem;color:#5c6b7a">${esc(r.command_hex)}</div></td>
          <td class="mono">${esc(r.response_hex)}</td></tr>`
      )
      .join("");
    $("apdu-table").querySelectorAll("tbody tr").forEach((tr) => {
      tr.addEventListener("click", () => {
        state.selectedApdu = Number(tr.dataset.n);
        const row = (state.data.apdu_sample || []).find((x) => x.n === state.selectedApdu);
        showApduInfo(row);
        if (row?.command_hex) $("apdu-decode-input").value = row.command_hex.replace(/\s+/g, "");
        renderApdu();
      });
    });
    if (state.selectedApdu) {
      const row = (state.data.apdu_sample || []).find((x) => x.n === state.selectedApdu);
      showApduInfo(row);
    }
  }

  function showApduInfo(row) {
    if (!row) {
      $("apdu-info").textContent = "Select a row…";
      return;
    }
    let linked = "";
    if (row.path) {
      const f = (state.data.files || []).find(
        (x) => x.Profile_Family === "Full" && x.File_Mapping === row.path
      );
      if (f) {
        linked = `\nCatalog link:\n  ${f.File}\n  ARR #${f.Access_Rule_No} Read=${f.AC_Read} Update=${f.AC_Update}`;
      }
    }
    let local = "";
    try {
      local = `\n\nLive decode:\n${formatDecode(localDecodeApdu(row.command_hex))}`;
    } catch {
      /* ignore */
    }
    $("apdu-info").textContent = [
      `Info View`,
      `────────`,
      `#${row.n}  ${row.time}  ${row.source}`,
      `Status: ${row.status} (${row.ok ? "OK" : "ERROR"})`,
      ``,
      `Command: ${row.command}`,
      `  ${row.command_hex}`,
      `Response:`,
      `  ${row.response_hex}`,
      ``,
      `Decode: ${row.decode}`,
      row.path ? `Path: ${row.path}` : "",
      linked,
      local,
    ]
      .filter(Boolean)
      .join("\n");
  }

  /* ---------- ISD-R / ES10 ---------- */
  function isdrRef() {
    return state.data?.isd_r && Object.keys(state.data.isd_r).length
      ? state.data.isd_r
      : ISD_R_FALLBACK;
  }

  function setIsdrTab(tab) {
    state.isdrTab = tab;
    document.querySelectorAll("[data-isdr-tab]").forEach((b) => {
      b.classList.toggle("active", b.dataset.isdrTab === tab);
    });
    document.querySelectorAll("[data-isdr-panel]").forEach((p) => {
      p.hidden = p.dataset.isdrPanel !== tab;
    });
  }

  function renderIsdr() {
    const ref = isdrRef();
    const cmds = ref.es10_reads || [];
    if (!state.selectedIsdrCmd && cmds[0]) state.selectedIsdrCmd = cmds[0].id;
    $("isdr-title").textContent = ref.title || "ISD-R";
    $("isdr-meta").textContent = ref.aid_notes || "";
    $("isdr-aid").textContent = `AID ${ref.aid || ""}`;
    $("isdr-safety").textContent = ref.safety || "";
    $("isdr-select-apdu").textContent = ref.select_apdu || "";
    $("isdr-badges").innerHTML = (ref.specs || ["SGP.22", "ES10x"])
      .map((s) => `<span class="badge yes">${esc(s)}</span>`)
      .join("");
    $("isdr-related").innerHTML = Object.entries(ref.related_aids || {})
      .map(([k, v]) => `<dt>${esc(k)}</dt><dd>${esc(v)}</dd>`)
      .join("");
    $("isdr-cmd-list").innerHTML = cmds
      .map((c) => {
        const active = state.selectedIsdrCmd === c.id ? "active" : "";
        return `<li><button type="button" class="${active}" data-id="${esc(c.id)}">
          <span class="pe-name">${esc(c.name)}</span>
          <span class="pe-meta">${esc(c.interface)} · ${esc(c.tag)}</span>
        </button></li>`;
      })
      .join("");
    $("isdr-cmd-list").querySelectorAll("button").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.selectedIsdrCmd = btn.dataset.id;
        setIsdrTab("command");
        renderIsdr();
      });
    });
    const cmd = cmds.find((c) => c.id === state.selectedIsdrCmd) || cmds[0];
    if (cmd) {
      $("isdr-cmd-title").textContent = cmd.name;
      $("isdr-cmd-desc").textContent = cmd.description || "";
      $("isdr-cmd-kv").innerHTML = [
        ["ID", cmd.id],
        ["Interface", cmd.interface],
        ["Tag", cmd.tag],
        ["Payload", cmd.payload_hex],
      ]
        .map(([k, v]) => `<dt>${esc(k)}</dt><dd class="mono">${esc(v)}</dd>`)
        .join("");
      $("isdr-cmd-apdu").textContent = cmd.store_data_apdu || "";
    }
    paintIsdrResult();
    paintIsdrPackage();
    setIsdrTab(state.isdrTab);
    refreshIsdrReaders().catch(() => {});
  }

  function paintIsdrResult() {
    const info = state.isdrResult;
    if (!info) {
      $("isdr-result-meta").textContent = "Run Load Demo or Read Card to populate.";
      $("isdr-result-table").querySelector("tbody").innerHTML = "";
      $("isdr-profiles").querySelector("tbody").innerHTML = "";
      $("isdr-result-raw").textContent = "";
      $("isdr-summary").innerHTML = "";
      return;
    }
    $("isdr-result-meta").textContent = `${info.mode || info.status || "result"} · AID ${info.isd_r_aid || ""}`;
    const rows = [];
    if (info.eid) rows.push(["EID", info.eid]);
    if (info.status) rows.push(["Status", info.status]);
    if (info.note) rows.push(["Note", info.note]);
    for (const section of ["euicc_info1", "euicc_info2", "addresses"]) {
      for (const [k, v] of Object.entries(info[section] || {})) {
        rows.push([`${section}.${k}`, Array.isArray(v) ? v.join(", ") : String(v)]);
      }
    }
    $("isdr-result-table").querySelector("tbody").innerHTML = rows
      .map(([k, v]) => `<tr><td>${esc(k)}</td><td class="mono">${esc(v)}</td></tr>`)
      .join("");
    $("isdr-profiles").querySelector("tbody").innerHTML = (info.profiles || [])
      .map(
        (p) => `<tr>
          <td class="mono">${esc(p.iccid)}</td>
          <td>${esc(p.state)}</td>
          <td>${esc(p.profile_class)}</td>
          <td>${esc(p.profile_name || p.nickname || "")}</td>
          <td class="mono">${esc(p.isdp_aid)}</td></tr>`
      )
      .join("") || `<tr><td colspan="5">No profiles</td></tr>`;
    const rawBits = Object.keys(info)
      .filter((k) => k.endsWith("_raw"))
      .map((k) => `${k}:\n${info[k]}`);
    $("isdr-result-raw").textContent = rawBits.join("\n\n") || JSON.stringify(info, null, 2);
    $("isdr-summary").innerHTML = [
      info.eid && `<div class="stat">EID <b>${esc(info.eid)}</b></div>`,
      `<div class="stat">Profiles <b>${(info.profiles || []).length}</b></div>`,
      info.euicc_info1?.svn && `<div class="stat">SVN <b>${esc(info.euicc_info1.svn)}</b></div>`,
      info.mode && `<div class="stat">Mode <b>${esc(info.mode)}</b></div>`,
    ]
      .filter(Boolean)
      .join("");
  }

  function paintIsdrPackage() {
    const pkg = state.package;
    const els = (pkg?.elements || []).filter((e) =>
      /securityDomain|rfm/i.test(e.name || "")
    );
    if (!els.length) {
      $("isdr-pkg-empty").hidden = false;
      $("isdr-pkg-body").hidden = true;
      $("isdr-pkg-empty").textContent = pkg
        ? "Opened package has no securityDomain / rfm PEs."
        : "Open a DER/JSON package to show PE-SecurityDomain / RFM from the converter.";
      return;
    }
    $("isdr-pkg-empty").hidden = true;
    $("isdr-pkg-body").hidden = false;
    $("isdr-pkg-body").textContent = JSON.stringify(
      els.map((e) => ({ index: e.index, name: e.name, value: e.value })),
      null,
      2
    );
  }

  async function refreshIsdrReaders() {
    const el = $("isdr-readers");
    if (!state.apiOk) {
      el.textContent = "API offline — demo decode still works locally after Load Demo via static fallback.";
      return;
    }
    try {
      const res = await fetch("/api/isdr/readers", { cache: "no-store" });
      const body = await res.json();
      if (!body.available) {
        el.textContent = body.detail || "pyscard not installed";
      } else if (!body.readers?.length) {
        el.textContent = "PC/SC ready — no readers attached (use Load Demo).";
      } else {
        el.textContent = `Readers: ${body.readers.join(" · ")}`;
      }
    } catch (err) {
      el.textContent = `Readers probe failed: ${err.message}`;
    }
  }

  async function loadIsdrDemo() {
    setStatus("Loading ISD-R demo…");
    try {
      let info;
      if (state.apiOk) {
        const res = await fetch("/api/isdr/demo", { cache: "no-store" });
        info = await res.json();
        if (!res.ok) throw new Error(info.error || res.statusText);
      } else {
        throw new Error("API required for demo decode");
      }
      state.isdrResult = info;
      setIsdrTab("result");
      renderIsdr();
      setStatus(`ISD-R demo · EID ${info.eid || "—"}`);
    } catch (err) {
      setStatus(`ISD-R demo failed: ${err.message}`);
    }
  }

  async function loadIsdrLive() {
    setStatus("Reading ISD-R from card…");
    try {
      if (!state.apiOk) throw new Error("Workbench API required");
      const res = await fetch("/api/isdr/read", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({}),
      });
      const info = await res.json();
      if (!res.ok) throw new Error(info.error || res.statusText);
      state.isdrResult = info;
      setIsdrTab("result");
      renderIsdr();
      setStatus(`ISD-R live · EID ${info.eid || info.status || "ok"}`);
    } catch (err) {
      setStatus(`ISD-R card read failed: ${err.message}`);
    }
  }

  async function decodeIsdrResponse() {
    const hex = $("isdr-decode-input").value;
    const out = $("isdr-decode-out");
    try {
      if (!state.apiOk) throw new Error("API required for ES10 decode");
      const res = await fetch("/api/isdr/decode", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ command_id: state.selectedIsdrCmd || "", hex }),
      });
      const body = await res.json();
      if (!res.ok) throw new Error(body.error || res.statusText);
      out.hidden = false;
      out.textContent = JSON.stringify(body.decoded, null, 2);
      setStatus(`Decoded ${body.command_id}`);
    } catch (err) {
      out.hidden = false;
      out.textContent = `Decode error: ${err.message}`;
    }
  }

  /* ---------- SCP / JavaCard ---------- */
  function scpRef() {
    return state.data?.scp_javacard && Object.keys(state.data.scp_javacard).length
      ? state.data.scp_javacard
      : { title: "SCP / JavaCard", protocols: [], pi_services: [], gp_commands: [], common_aids: {} };
  }

  function setScpTab(tab) {
    state.scpTab = tab;
    document.querySelectorAll("[data-scp-tab]").forEach((b) => {
      b.classList.toggle("active", b.dataset.scpTab === tab);
    });
    document.querySelectorAll("[data-scp-panel]").forEach((p) => {
      p.hidden = p.dataset.scpPanel !== tab;
    });
  }

  function renderScp() {
    const ref = scpRef();
    $("scp-title").textContent = ref.title || "SCP / JavaCard";
    $("scp-meta").textContent = ref.source || "";
    $("scp-safety").textContent = ref.safety || "";
    $("scp-badges").innerHTML = (ref.protocols || [])
      .slice(0, 4)
      .map((p) => `<span class="badge">${esc(p.name)}</span>`)
      .join("");
    if (!state.selectedScpProto && ref.protocols?.[0]) state.selectedScpProto = ref.protocols[0].id;
    $("scp-proto-list").innerHTML = (ref.protocols || [])
      .map((p) => {
        const active = state.selectedScpProto === p.id ? "active" : "";
        return `<li><button type="button" class="${active}" data-id="${esc(p.id)}">
          <span class="pe-name">${esc(p.name)}</span>
          <span class="pe-meta">id=${esc(p.scp_id)} · ${esc(p.status || "")}</span>
        </button></li>`;
      })
      .join("");
    $("scp-proto-list").querySelectorAll("button").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.selectedScpProto = btn.dataset.id;
        setScpTab("overview");
        renderScp();
      });
    });
    $("scp-svc-list").innerHTML = (ref.pi_services || [])
      .map(
        (s) => `<li><button type="button" data-svc="${esc(s.id)}">
          <span class="pe-name">${esc(s.id)}</span>
          <span class="pe-meta">${esc(s.asn1 || "")}</span>
        </button></li>`
      )
      .join("");
    const proto = (ref.protocols || []).find((p) => p.id === state.selectedScpProto) || ref.protocols?.[0];
    if (proto) {
      $("scp-detail-title").textContent = proto.name;
      $("scp-detail-desc").textContent = proto.euicc_role || proto.crypto || "";
      $("scp-detail-kv").innerHTML = [
        ["SCP id", proto.scp_id],
        ["Variant", proto.variant || "—"],
        ["Crypto", proto.crypto],
        ["Status", proto.status],
        ["PI services", (proto.related_pi_services || []).join(", ") || "—"],
        ["Tooling", proto.tooling || "—"],
      ]
        .map(([k, v]) => `<dt>${esc(k)}</dt><dd>${esc(v)}</dd>`)
        .join("");
    }
    $("scp-aids").innerHTML = Object.entries(ref.common_aids || {})
      .map(([k, v]) => `<dt>${esc(k)}</dt><dd class="mono">${esc(v)}</dd>`)
      .join("");
    $("scp-gp-table").querySelector("tbody").innerHTML = (ref.gp_commands || [])
      .map((c) => `<tr><td class="mono">${esc(c.ins)}</td><td>${esc(c.name)}</td><td>${esc(c.description || c.apdu_template || "")}</td></tr>`)
      .join("");
    const tool = ref.tooling || {};
    $("scp-tooling").textContent = [tool.docs, tool.sim_reader_gp, tool.workbench_isdr].filter(Boolean).join(" · ");
    paintScpCheck();
    setScpTab(state.scpTab);
  }

  function paintScpCheck() {
    const chk = state.scpCheck;
    if (!chk) {
      $("scp-check-stats").innerHTML = `<div class="stat">Run <b>Check Package</b> or <b>Check Sample</b></div>`;
      $("scp-svc-table").querySelector("tbody").innerHTML = "";
      $("scp-sd-table").querySelector("tbody").innerHTML = "";
      $("scp-key-table").querySelector("tbody").innerHTML = "";
      $("scp-findings").innerHTML = "";
      return;
    }
    $("scp-check-stats").innerHTML = [
      `<div class="stat">Hints <b>${esc((chk.scp_hints || []).join(", ") || "—")}</b></div>`,
      `<div class="stat">SD instances <b>${(chk.security_domains || []).length}</b></div>`,
      `<div class="stat">Key entries <b>${(chk.keys || []).length}</b></div>`,
    ].join("");
    $("scp-svc-table").querySelector("tbody").innerHTML = (chk.services || [])
      .map((s) => {
        const v = s.present === true ? "true" : s.present === false ? "false" : "—";
        return `<tr><td>${esc(s.service)}</td><td class="mono">${v}</td></tr>`;
      })
      .join("");
    $("scp-sd-table").querySelector("tbody").innerHTML = (chk.security_domains || [])
      .map(
        (s) => `<tr>
          <td class="mono">${esc(s.instance_aid)}</td>
          <td class="mono">${esc(s.package_aid)}</td>
          <td class="mono">${esc(s.class_aid)}</td>
          <td class="mono">${esc(s.privileges)}</td>
          <td>${esc(s.lifecycle)}</td></tr>`
      )
      .join("") || `<tr><td colspan="5">None</td></tr>`;
    const keyRows = [];
    for (const k of chk.keys || []) {
      for (const c of k.components || []) {
        keyRows.push(
          `<tr><td>${esc(k.kvn)}</td><td>${esc(k.key_id)}</td><td>${esc(k.usage_qualifier)}</td>
           <td>${esc(c.key_type_name)} (0x${Number(c.key_type).toString(16)})</td><td>${esc(c.mac_length)}</td></tr>`
        );
      }
    }
    $("scp-key-table").querySelector("tbody").innerHTML = keyRows.join("") || `<tr><td colspan="5">None</td></tr>`;
    $("scp-findings").innerHTML = (chk.findings || [])
      .map((f) => {
        const cls = f.level === "ok" ? "find-ok" : f.level === "warn" ? "find-warn" : "find-info";
        return `<li class="${cls}">[${esc(f.level)}] ${esc(f.message)}</li>`;
      })
      .join("");
  }

  async function runScpCheck(pkg) {
    setStatus("Checking SCP / JavaCard…");
    try {
      if (!state.apiOk) throw new Error("Workbench API required");
      const res = await fetch("/api/scp/check", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ package: pkg || {} }),
      });
      const body = await res.json();
      if (!res.ok) throw new Error(body.error || res.statusText);
      state.scpCheck = body;
      setScpTab("check");
      renderScp();
      setStatus(`SCP check · ${(body.scp_hints || []).join(", ") || "done"}`);
    } catch (err) {
      setStatus(`SCP check failed: ${err.message}`);
    }
  }

  async function decodeScpInitUpdate() {
    const out = $("scp-init-out");
    try {
      if (!state.apiOk) throw new Error("API required");
      const res = await fetch("/api/scp/decode-init-update", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ hex: $("scp-init-input").value }),
      });
      const body = await res.json();
      if (!res.ok) throw new Error(body.error || res.statusText);
      out.hidden = false;
      out.textContent = JSON.stringify(body, null, 2);
      setStatus(`INIT UPDATE → ${body.protocol || "?"}`);
    } catch (err) {
      out.hidden = false;
      out.textContent = `Decode error: ${err.message}`;
    }
  }

  /* ---------- Scan / Inventory ---------- */
  function renderScan() {
    const res = state.scanResult;
    if (!res) {
      $("scan-stats").innerHTML = `<div class="stat">Open a package then <b>Analyze Package</b>, or <b>Analyze Sample</b></div>`;
      $("scan-guarantee").textContent = "";
      $("scan-limits").innerHTML = "";
      $("scan-pe-table").querySelector("tbody").innerHTML = "";
      $("scan-ts48-table").querySelector("tbody").innerHTML = "";
      $("scan-table").querySelector("tbody").innerHTML = "";
      return;
    }
    const st = res.stats || {};
    $("scan-stats").innerHTML = [
      `<div class="stat">Package FIDs <b>${st.package_fids || 0}</b></div>`,
      `<div class="stat">Catalog FIDs <b>${st.catalog_fids || 0}</b></div>`,
      `<div class="stat">In both <b>${st.in_both || 0}</b></div>`,
      `<div class="stat">Only package <b>${st.only_package || 0}</b></div>`,
      `<div class="stat">Missing defaults <b>${st.missing_created_by_default || 0}</b></div>`,
      `<div class="stat">TS.48 in pkg <b>${st.ts48_in_package || 0}/${st.ts48_critical || 0}</b></div>`,
    ].join("");
    const g = res.guarantee || {};
    $("scan-guarantee").textContent = `${g.note || ""} Live full scan: ${g.live_full_scan || ""}`;
    $("scan-limits").innerHTML = (res.inventory?.limits || [])
      .map((l) => `<li>${esc(l)}</li>`)
      .join("");
    $("scan-pe-table").querySelector("tbody").innerHTML = Object.entries(res.inventory?.by_pe || {})
      .map(
        ([pe, fids]) => `<tr>
          <td class="mono">${esc(pe)}</td>
          <td class="mono" style="font-size:0.7rem">${esc((fids || []).join(" "))}</td>
          <td>${(fids || []).length}</td></tr>`
      )
      .join("");
    $("scan-ts48-table").querySelector("tbody").innerHTML = (res.ts48 || [])
      .map(
        (r) => `<tr>
          <td class="${r.in_package ? "cov-ok" : "cov-miss"}">${r.in_package ? "IN" : "OUT"}</td>
          <td>${esc(r.ts48_name)}</td>
          <td class="mono">${esc(r.fid)}</td></tr>`
      )
      .join("");
    paintScanRows();
  }

  function paintScanRows() {
    const res = state.scanResult;
    if (!res) return;
    const q = ($("scan-q").value || "").toLowerCase();
    const missDef = $("scan-missing-defaults").checked;
    const pkgOnly = $("scan-pkg-only").checked;
    const rows = (res.rows || []).filter((r) => {
      if (missDef && !(r.created_by_default && !r.in_package)) return false;
      if (pkgOnly && !(r.in_package && !r.in_catalog)) return false;
      if (!q) return true;
      return `${r.fid} ${(r.package_pes || []).join(" ")} ${(r.catalog_names || []).join(" ")}`
        .toLowerCase()
        .includes(q);
    });
    $("scan-table").querySelector("tbody").innerHTML = rows
      .map(
        (r) => `<tr>
          <td class="mono">${esc(r.fid)}</td>
          <td class="${r.in_package ? "cov-ok" : "cov-miss"}">${r.in_package ? "Y" : "N"}</td>
          <td class="${r.in_catalog ? "cov-ok" : "cov-miss"}">${r.in_catalog ? "Y" : "N"}</td>
          <td>${r.created_by_default ? "Y" : ""}</td>
          <td class="mono" style="font-size:0.7rem">${esc((r.package_pes || []).join(", "))}</td>
          <td>${esc((r.catalog_names || []).filter(Boolean).join(", "))}</td>
          <td><button type="button" class="rib" data-apdu="${esc(r.select_apdu)}">Decode</button></td></tr>`
      )
      .join("");
    $("scan-table").querySelectorAll("button[data-apdu]").forEach((btn) => {
      btn.addEventListener("click", () => {
        $("apdu-decode-input").value = btn.dataset.apdu;
        setView("apdu");
        decodeApduInteractive();
      });
    });
  }

  async function runScanCoverage(pkg, family) {
    setStatus("Analyzing package inventory…");
    try {
      if (!state.apiOk) throw new Error("Workbench API required");
      const res = await fetch("/api/scan/coverage", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ package: pkg, family: family || "Full" }),
      });
      const body = await res.json();
      if (!res.ok) throw new Error(body.error || res.statusText);
      state.scanResult = body;
      setView("scan");
      renderScan();
      setStatus(`Inventory: ${body.stats?.package_fids || 0} package FIDs`);
    } catch (err) {
      setStatus(`Scan analysis failed: ${err.message}`);
    }
  }

  function exportScanCsv() {
    const res = state.scanResult;
    if (!res?.rows?.length) {
      setStatus("Nothing to export — run Analyze first");
      return;
    }
    const cols = ["fid", "in_package", "in_catalog", "created_by_default", "package_pes", "catalog_names", "select_apdu"];
    const lines = [cols.join(",")];
    for (const r of res.rows) {
      const row = {
        ...r,
        package_pes: (r.package_pes || []).join("|"),
        catalog_names: (r.catalog_names || []).join("|"),
      };
      lines.push(
        cols
          .map((c) => {
            const v = String(row[c] ?? "");
            return /["',\n]/.test(v) ? `"${v.replaceAll('"', '""')}"` : v;
          })
          .join(",")
      );
    }
    downloadBlob("package_fid_inventory.csv", new Blob([lines.join("\n")], { type: "text/csv" }));
    setStatus(`Exported ${res.rows.length} FID rows`);
  }

  /* ---------- ARR Browser ---------- */
  function renderArr() {
    const family = $("arr-family").value || "Full";
    const q = ($("arr-q").value || "").toLowerCase();
    const rules = (state.data.access_rules || []).filter((r) => {
      if (r.Profile_Family !== family) return false;
      if (!q) return true;
      return `${r.Rule_No} ${r.Read} ${r.Update} ${r.Notes} ${r.ARR_Record_Hex}`.toLowerCase().includes(q);
    });
    $("arr-list").innerHTML = rules
      .map((r) => {
        const key = `${r.Profile_Family}|${r.Rule_No}`;
        const active = state.selectedArr === key ? "active" : "";
        return `<li><button type="button" class="${active}" data-key="${esc(key)}">
          <span class="pe-name">ARR #${esc(r.Rule_No)}</span>
          <span class="pe-meta">R=${esc(r.Read)} · U=${esc(r.Update)}</span>
        </button></li>`;
      })
      .join("");
    $("arr-list").querySelectorAll("button").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.selectedArr = btn.dataset.key;
        showArr();
        renderArr();
      });
    });
    if (state.selectedArr) showArr();
    else {
      $("arr-empty").hidden = false;
      $("arr-detail").hidden = true;
    }
  }

  function showArr() {
    if (!state.selectedArr) return;
    const [fam, no] = state.selectedArr.split("|");
    const r = (state.data.access_rules || []).find(
      (x) => String(x.Profile_Family) === fam && String(x.Rule_No) === String(no)
    );
    if (!r) return;
    $("arr-empty").hidden = true;
    $("arr-detail").hidden = false;
    $("arr-title").textContent = `ARR #${r.Rule_No} · ${r.Profile_Family}`;
    $("arr-meta").textContent = r.Notes || "PI Annex A access rule";
    const fields = [
      ["Read", r.Read],
      ["Update", r.Update],
      ["Increase", r.Increase],
      ["Activate", r.Activate],
      ["Deactivate", r.Deactivate],
      ["Delete", r.Delete],
      ["Delete Self", r.Delete_Self],
      ["Terminate", r.Terminate],
      ["Create DF", r.Create_DF],
      ["Create EF", r.Create_EF],
    ];
    $("arr-kv").innerHTML = fields
      .filter(([, v]) => v)
      .map(([k, v]) => `<dt>${esc(k)}</dt><dd>${esc(v)}</dd>`)
      .join("");
    $("arr-hex").textContent = r.ARR_Record_Hex || "(empty)";
    const files = (state.data.files || []).filter(
      (f) => f.Profile_Family === r.Profile_Family && String(f.Access_Rule_No) === String(r.Rule_No)
    );
    $("arr-files").querySelector("tbody").innerHTML = files
      .slice(0, 80)
      .map(
        (f) => `<tr style="cursor:pointer" data-map="${esc(f.File_Mapping)}" data-fam="${esc(f.Profile_Family)}">
          <td class="mono">${esc(f.FID)}</td><td>${esc(f.File_Name || f.File)}</td>
          <td class="mono">${esc(f.File_Mapping)}</td><td>${esc(f.PE_Type)}</td></tr>`
      )
      .join("") || `<tr><td colspan="4">No files reference this rule</td></tr>`;
    $("arr-files").querySelectorAll("tbody tr[data-map]").forEach((tr) => {
      tr.addEventListener("click", () => {
        const file = (state.data.files || []).find(
          (f) => f.File_Mapping === tr.dataset.map && f.Profile_Family === tr.dataset.fam
        );
        if (file) {
          state.family = file.Profile_Family;
          $("fs-family").value = state.family;
          setView("fs");
          showFile(file);
        }
      });
    });
  }

  /* ---------- Coverage ---------- */
  function buildCoverageLocal() {
    const ref = state.data.ts48_reference?.files || {};
    const byFid = {};
    for (const f of state.data.files || []) {
      const fid = String(f.FID || "").split("-")[0];
      (byFid[fid] ||= []).push(f);
    }
    const rows = Object.entries(ref).map(([name, meta]) => {
      const variants = meta.file_id_variants || (meta.file_id ? [meta.file_id] : []);
      const hits = [];
      for (const v of variants) {
        for (const h of byFid[String(v)] || []) hits.push(h);
      }
      const seen = new Set();
      const uniq = [];
      for (const h of hits) {
        if (seen.has(h.File_Mapping)) continue;
        seen.add(h.File_Mapping);
        uniq.push(h);
      }
      return {
        ts48_name: name,
        fid: variants.filter(Boolean).join("/"),
        structure: meta.structure || meta.type || "",
        in_catalog: uniq.length > 0,
        catalog_count: uniq.length,
        catalog_paths: uniq.slice(0, 6).map((h) => h.File_Mapping),
      };
    });
    return {
      ts48_file_count: rows.length,
      covered: rows.filter((r) => r.in_catalog).length,
      missing: rows.filter((r) => !r.in_catalog).length,
      rows,
    };
  }

  async function loadCoverage(force) {
    if (state.coverage && !force) return state.coverage;
    if (state.apiOk) {
      try {
        const res = await fetch("/api/coverage", { cache: "no-store" });
        if (res.ok) {
          state.coverage = await res.json();
          return state.coverage;
        }
      } catch {
        /* fall through */
      }
    }
    state.coverage = buildCoverageLocal();
    return state.coverage;
  }

  async function renderCoverage() {
    const cov = await loadCoverage(false);
    $("cov-stats").innerHTML = `
      <div class="stat">TS.48 files <b>${cov.ts48_file_count}</b></div>
      <div class="stat">In catalog <b>${cov.covered}</b></div>
      <div class="stat">Missing <b>${cov.missing}</b></div>`;
    const onlyMiss = $("cov-missing").checked;
    const q = ($("cov-q").value || "").toLowerCase();
    const rows = (cov.rows || []).filter((r) => {
      if (onlyMiss && r.in_catalog) return false;
      if (!q) return true;
      return `${r.ts48_name} ${r.fid} ${r.structure}`.toLowerCase().includes(q);
    });
    $("cov-table").querySelector("tbody").innerHTML = rows
      .map(
        (r) => `<tr>
          <td class="${r.in_catalog ? "cov-ok" : "cov-miss"}">${r.in_catalog ? "OK" : "MISS"}</td>
          <td>${esc(r.ts48_name)}</td>
          <td class="mono">${esc(r.fid)}</td>
          <td>${esc(r.structure)}</td>
          <td>${r.catalog_count}</td>
          <td class="mono" style="font-size:0.7rem">${esc((r.catalog_paths || []).join(", "))}</td>
        </tr>`
      )
      .join("");
  }

  /* ---------- TS.48 / Specs ---------- */
  function renderTs48() {
    const ref = state.data.ts48_reference || {};
    const apps = ref.applications || {};
    $("ts48-apps").querySelector("tbody").innerHTML = Object.entries(apps)
      .map(([name, a]) => {
        const aid = a.aid || a.aid_prefix || "";
        const fid = (a.file_id_variants || [a.file_id || ""]).filter(Boolean).join(" / ");
        return `<tr><td>${esc(name)}</td><td class="mono">${esc(aid)}</td><td class="mono">${esc(fid)}</td><td>${esc(a.description || "")}</td></tr>`;
      })
      .join("");
    const q = ($("ts48-q").value || "").toLowerCase();
    const files = Object.entries(ref.files || {}).filter(([n, f]) => {
      if (!q) return true;
      return `${n} ${f.file_id} ${f.description}`.toLowerCase().includes(q);
    });
    $("ts48-files").querySelector("tbody").innerHTML = files
      .map(
        ([n, f]) => `<tr><td>${esc(n)}</td><td class="mono">${esc((f.file_id_variants || [f.file_id]).filter(Boolean).join(" / "))}</td>
          <td class="mono">${esc(f.parent || "")}</td><td>${esc(f.structure || f.type || "")}</td><td>${esc(f.description || "")}</td></tr>`
      )
      .join("");
  }

  function renderSpecs() {
    const spec = state.data.spec_status || {};
    $("spec-source").textContent = spec.source || "";
    const rsp = spec.rsp || {};
    const groups = [
      ["M2M", rsp.m2m],
      ["Consumer", rsp.consumer],
      ["eSIM IoT", rsp.iot],
      ["Common / SAS / TS.48", rsp.common],
      ["TCA", rsp.tca],
    ];
    $("spec-groups").innerHTML = groups
      .map(([title, rows]) => {
        if (!rows?.length) return "";
        return `<article class="spec-card"><h3>${esc(title)}</h3>
          <div class="table-wrap"><table class="grid"><thead><tr><th>Spec</th><th>Version</th><th>Date</th><th>Notes</th></tr></thead>
          <tbody>${rows.map((r) => `<tr><td class="mono">${esc(r.id)}</td><td>${esc(r.version)}</td><td>${esc(r.date)}</td><td>${esc(r.note)}</td></tr>`).join("")}
          </tbody></table></div></article>`;
      })
      .join("");
  }

  function downloadBlob(filename, blob) {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = filename;
    a.click();
    URL.revokeObjectURL(a.href);
  }

  function exportJson() {
    const payload = state.package
      ? { catalog_meta: { product: state.data?.product, file_count: state.data?.file_count }, package: state.package }
      : state.data;
    downloadBlob(
      state.package ? "opened_profile_package.json" : "euicc_profile_workbench_catalog.json",
      new Blob([JSON.stringify(payload, null, 2)], { type: "application/json" })
    );
    setStatus(state.package ? "Exported opened package JSON" : "Exported catalog JSON");
  }

  function exportCsv() {
    const files = (state.data.files || []).filter((f) => f.Profile_Family === state.family);
    const cols = [
      "Profile_Family",
      "File_Mapping",
      "FID",
      "File_Name",
      "File_Type",
      "PE_Type",
      "Access_Rule_No",
      "AC_Read",
      "AC_Update",
      "Content_Required",
      "Default_Value",
    ];
    const lines = [cols.join(",")];
    for (const f of files) {
      lines.push(
        cols
          .map((c) => {
            const v = String(f[c] ?? "");
            return /["',\n]/.test(v) ? `"${v.replaceAll('"', '""')}"` : v;
          })
          .join(",")
      );
    }
    downloadBlob(`catalog_${state.family.replace(/\s+/g, "_").toLowerCase()}.csv`, new Blob([lines.join("\n")], { type: "text/csv" }));
    setStatus(`Exported ${files.length} rows (${state.family})`);
  }

  async function openFile(file) {
    setStatus(`Opening ${file.name}…`);
    const lower = file.name.toLowerCase();
    if (lower.endsWith(".json")) {
      const text = await file.text();
      const pkg = JSON.parse(text);
      if (!pkg.elements && !pkg.summary) throw new Error("JSON is not a converter profile export");
      acceptPackage(pkg, file.name);
      return;
    }
    if (state.apiOk) {
      const buf = await file.arrayBuffer();
      const res = await fetch("/api/convert", {
        method: "POST",
        headers: {
          "Content-Type": "application/octet-stream",
          "X-Filename": file.name,
        },
        body: buf,
      });
      const body = await res.json();
      if (!res.ok) throw new Error(body.error || res.statusText);
      acceptPackage(body, file.name);
      return;
    }
    throw new Error("DER convert needs workbench server (python3 scripts/serve_workbench.py). JSON packages work offline.");
  }

  async function loadSample() {
    setStatus("Loading sample…");
    try {
      if (state.apiOk) {
        const res = await fetch("/api/sample-profile", { cache: "no-store" });
        if (res.ok) {
          acceptPackage(await res.json(), "TS48 sample (API)");
          return;
        }
      }
      const res = await fetch("./samples/ts48_suci_summary.json", { cache: "no-store" });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      acceptPackage(await res.json(), "TS48 sample");
    } catch (err) {
      setStatus(`Sample load failed: ${err.message}`);
    }
  }

  function bind() {
    document.querySelectorAll(".rib[data-view]").forEach((b) => {
      b.addEventListener("click", () => setView(b.dataset.view));
    });
    $("btn-export-json").addEventListener("click", exportJson);
    $("btn-export-csv").addEventListener("click", exportCsv);
    $("btn-open").addEventListener("click", () => $("file-open").click());
    $("btn-sample").addEventListener("click", () => loadSample().catch((e) => setStatus(e.message)));
    $("file-open").addEventListener("change", async (ev) => {
      const file = ev.target.files?.[0];
      ev.target.value = "";
      if (!file) return;
      try {
        await openFile(file);
      } catch (err) {
        setStatus(`Open failed: ${err.message}`);
      }
    });
    $("pe-q").addEventListener("input", renderPe);
    $("fs-family").addEventListener("change", () => {
      state.family = $("fs-family").value;
      state.selectedFileKey = null;
      $("fs-detail").hidden = true;
      $("fs-empty").hidden = false;
      renderFs();
    });
    $("fs-q").addEventListener("input", renderFs);
    document.querySelectorAll("[data-fs-tab]").forEach((b) => {
      b.addEventListener("click", () => setFsTab(b.dataset.fsTab));
    });
    document.querySelectorAll("[data-pkg-tab]").forEach((b) => {
      b.addEventListener("click", () => {
        state.pkgTab = b.dataset.pkgTab;
        showPackagePe();
        document.querySelectorAll("[data-pkg-tab]").forEach((x) => {
          x.classList.toggle("active", x.dataset.pkgTab === state.pkgTab);
        });
      });
    });
    $("pkg-q").addEventListener("input", renderPackage);
    $("cmp-only-diff").addEventListener("change", renderCompare);
    $("cmp-q").addEventListener("input", renderCompare);
    $("apdu-q").addEventListener("input", renderApdu);
    $("apdu-errors").addEventListener("change", renderApdu);
    $("apdu-clear-filter").addEventListener("click", () => {
      $("apdu-q").value = "";
      $("apdu-errors").checked = false;
      renderApdu();
    });
    $("apdu-decode-btn").addEventListener("click", () => decodeApduInteractive());
    $("apdu-decode-input").addEventListener("keydown", (e) => {
      if (e.key === "Enter") decodeApduInteractive();
    });
    $("arr-family").addEventListener("change", () => {
      state.selectedArr = null;
      renderArr();
    });
    $("arr-q").addEventListener("input", renderArr);
    document.querySelectorAll("[data-isdr-tab]").forEach((b) => {
      b.addEventListener("click", () => {
        setIsdrTab(b.dataset.isdrTab);
      });
    });
    $("isdr-demo").addEventListener("click", () => loadIsdrDemo());
    $("isdr-live").addEventListener("click", () => loadIsdrLive());
    $("isdr-refresh-readers").addEventListener("click", () => refreshIsdrReaders());
    $("isdr-decode-btn").addEventListener("click", () => decodeIsdrResponse());
    $("isdr-decode-input").addEventListener("keydown", (e) => {
      if (e.key === "Enter") decodeIsdrResponse();
    });
    $("isdr-send-apdu").addEventListener("click", () => {
      const cmd = (isdrRef().es10_reads || []).find((c) => c.id === state.selectedIsdrCmd);
      if (cmd?.store_data_apdu) {
        $("apdu-decode-input").value = cmd.store_data_apdu;
        setView("apdu");
        decodeApduInteractive();
      }
    });
    document.querySelectorAll("[data-scp-tab]").forEach((b) => {
      b.addEventListener("click", () => setScpTab(b.dataset.scpTab));
    });
    $("scp-check-pkg").addEventListener("click", () => {
      if (!state.package) {
        setStatus("Open a package first (or use Check Sample)");
        return;
      }
      runScpCheck(state.package);
    });
    $("scp-check-sample").addEventListener("click", async () => {
      try {
        let pkg = state.package;
        if (!pkg) {
          if (state.apiOk) {
            const res = await fetch("/api/sample-profile", { cache: "no-store" });
            pkg = await res.json();
            if (!res.ok) throw new Error(pkg.error || res.statusText);
          } else {
            const res = await fetch("./samples/ts48_suci_summary.json", { cache: "no-store" });
            pkg = await res.json();
          }
          // Load into state without switching away from SCP view
          state.package = pkg;
          state.selectedPkgPe = pkg.elements?.[0]?.name || null;
          state.selectedPkgIndex = pkg.elements?.[0]?.index ?? null;
          $("status-pill").textContent = "TS48 sample (SCP check)";
        }
        await runScpCheck(pkg);
        setView("scp");
        setScpTab("check");
      } catch (err) {
        setStatus(`Sample SCP check failed: ${err.message}`);
      }
    });
    $("scp-init-btn").addEventListener("click", () => decodeScpInitUpdate());
    $("scp-init-input").addEventListener("keydown", (e) => {
      if (e.key === "Enter") decodeScpInitUpdate();
    });
    $("scan-run").addEventListener("click", () => {
      if (!state.package) {
        setStatus("Open a package first (or Analyze Sample)");
        return;
      }
      runScanCoverage(state.package, $("scan-family").value);
    });
    $("scan-sample").addEventListener("click", async () => {
      try {
        let pkg = state.package;
        if (!pkg) {
          const res = await fetch(state.apiOk ? "/api/sample-profile" : "./samples/ts48_suci_summary.json", {
            cache: "no-store",
          });
          pkg = await res.json();
          if (!res.ok) throw new Error(pkg.error || res.statusText);
          state.package = pkg;
          state.selectedPkgPe = pkg.elements?.[0]?.name || null;
          $("status-pill").textContent = "TS48 sample (scan)";
        }
        await runScanCoverage(pkg, $("scan-family").value);
      } catch (err) {
        setStatus(`Scan sample failed: ${err.message}`);
      }
    });
    $("scan-export").addEventListener("click", exportScanCsv);
    $("scan-q").addEventListener("input", paintScanRows);
    $("scan-missing-defaults").addEventListener("change", paintScanRows);
    $("scan-pkg-only").addEventListener("change", paintScanRows);
    $("scan-family").addEventListener("change", () => {
      if (state.scanResult && state.package) runScanCoverage(state.package, $("scan-family").value);
    });
    $("cov-missing").addEventListener("change", () => renderCoverage());
    $("cov-q").addEventListener("input", () => renderCoverage());
    $("cov-refresh").addEventListener("click", async () => {
      await loadCoverage(true);
      renderCoverage();
    });
    $("ts48-q").addEventListener("input", renderTs48);
  }

  async function probeApi() {
    try {
      const res = await fetch("/api/health", { cache: "no-store" });
      if (!res.ok) return false;
      const body = await res.json();
      state.apiOk = !!body.ok;
      return state.apiOk;
    } catch {
      state.apiOk = false;
      return false;
    }
  }

  async function boot() {
    bind();
    try {
      const res = await fetch("./catalog.json", { cache: "no-store" });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      state.data = await res.json();
      const api = await probeApi();
      $("status-pill").textContent = api
        ? `${state.data.product || "Workbench"} · API`
        : state.data.product || "Workbench";
      const firstPe = state.data.profile_elements?.[0]?.pe;
      if (firstPe) state.selectedPe = firstPe;
      setView("pe");
      if (api) setStatus("Workbench + API ready", `${state.data.file_count} files`);
    } catch (err) {
      $("status-pill").textContent = `Load failed: ${err.message}`;
      setStatus(`Failed to load catalog.json (${err.message})`);
    }
  }

  boot();
})();
