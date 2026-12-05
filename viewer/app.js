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
  };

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
      compare: renderCompare,
      apdu: renderApdu,
      ts48: renderTs48,
      specs: renderSpecs,
    };
    renderers[view]?.();
    setStatus(`View: ${view}`, `${state.data?.file_count || 0} files · PI V3.4.1`);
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
        renderApps();
      });
    });
    $("app-table").querySelector("tbody").innerHTML = apps
      .map(
        (a) => `<tr class="${state.selectedApp === a.name ? "selected" : ""}">
          <td><b>${esc(a.name)}</b></td>
          <td class="mono">${esc(a.aid)}</td>
          <td class="mono">${esc(a.file_id || a.adf)}</td>
          <td>${a.file_count}</td><td>${a.mandatory}</td><td>${a.optional}</td>
          <td>${esc(a.description)}</td></tr>`
      )
      .join("");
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

  /* ---------- APDU ---------- */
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
    ]
      .filter(Boolean)
      .join("\n");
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

  function exportJson() {
    const blob = new Blob([JSON.stringify(state.data, null, 2)], { type: "application/json" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "euicc_profile_workbench_catalog.json";
    a.click();
    URL.revokeObjectURL(a.href);
    setStatus("Exported catalog JSON");
  }

  function bind() {
    document.querySelectorAll(".rib[data-view]").forEach((b) => {
      b.addEventListener("click", () => setView(b.dataset.view));
    });
    $("btn-export-json").addEventListener("click", exportJson);
    const openBtn = $("btn-open-hint");
    if (openBtn) {
      openBtn.addEventListener("click", () => {
        setStatus(
          "DER/SAIP open: ./der/build.sh then der/bin/esim_profile_converter -cli -i <file.der> … · Inspector: python3 scripts/run_inspector.py"
        );
        setView("pe");
      });
    }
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
    $("cmp-only-diff").addEventListener("change", renderCompare);
    $("cmp-q").addEventListener("input", renderCompare);
    $("apdu-q").addEventListener("input", renderApdu);
    $("apdu-errors").addEventListener("change", renderApdu);
    $("apdu-clear-filter").addEventListener("click", () => {
      $("apdu-q").value = "";
      $("apdu-errors").checked = false;
      renderApdu();
    });
    $("ts48-q").addEventListener("input", renderTs48);
  }

  async function boot() {
    bind();
    try {
      const res = await fetch("./catalog.json", { cache: "no-store" });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      state.data = await res.json();
      $("status-pill").textContent = state.data.product || "Workbench";
      const firstPe = state.data.profile_elements?.[0]?.pe;
      if (firstPe) state.selectedPe = firstPe;
      setView("pe");
    } catch (err) {
      $("status-pill").textContent = `Load failed: ${err.message}`;
      setStatus(`Failed to load catalog.json (${err.message})`);
    }
  }

  boot();
})();
