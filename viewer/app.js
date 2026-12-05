(() => {
  const state = {
    data: null,
    family: "Full",
    selectedKey: null,
    mode: "explorer",
    sub: "attrs",
  };

  const $ = (id) => document.getElementById(id);
  const els = {
    family: $("family"),
    q: $("q"),
    ftype: $("ftype"),
    template: $("template"),
    layoutOnly: $("layoutOnly"),
    tree: $("tree"),
    hitList: $("hit-list"),
    topMeta: $("top-meta"),
    detail: $("detail"),
    detailEmpty: $("detail-empty"),
    dTitle: $("d-title"),
    dPath: $("d-path"),
    dBadges: $("d-badges"),
    dAttrs: $("d-attrs"),
    dAccess: $("d-access"),
    dSource: $("d-source"),
    dLayout: $("d-layout"),
    dLayoutEmpty: $("d-layout-empty"),
    ts48Apps: $("ts48-apps").querySelector("tbody"),
    ts48Files: $("ts48-files").querySelector("tbody"),
    ts48Q: $("ts48-q"),
    specSource: $("spec-source"),
    specGroups: $("spec-groups"),
    toolMap: $("tool-map"),
    glossary: $("glossary-table").querySelector("tbody"),
  };

  const ATTR_FIELDS = [
    ["File_Type", "Type"],
    ["File_Category", "Category"],
    ["SFI", "SFI"],
    ["Number_of_Records", "Records"],
    ["Record_Length", "Record length"],
    ["File_Length", "File length"],
    ["Content_Required", "Content required"],
    ["Default_Value", "Default"],
    ["Default_Pattern_Type", "Default pattern"],
    ["High_Update_Activity", "High update"],
    ["Associated_Service", "Service / UST"],
    ["Parameters_Required", "Parameters"],
    ["Phonebook_File_Type", "Phonebook type"],
    ["LCSI_Default", "LCSI default"],
  ];
  const ACCESS_FIELDS = [
    ["Access_Rule_No", "ARR #"],
    ["AC_Read", "Read"],
    ["AC_Update", "Update"],
    ["AC_Increase", "Increase"],
    ["AC_Deactivate", "Deactivate"],
    ["AC_Activate", "Activate"],
    ["AC_Delete", "Delete"],
    ["Security_Attr_Ref", "Security attr"],
  ];
  const SOURCE_FIELDS = [
    ["Template_Name", "Template"],
    ["Template_OID", "OID"],
    ["Template_Version", "Template ver"],
    ["PE_Type", "PE"],
    ["Created_By_Default", "Created by default"],
    ["ASN1_Field", "ASN.1 field"],
    ["Standard_Source", "Standard"],
    ["Content_Notes", "Notes"],
    ["Profile_Family", "Profile family"],
    ["Has_Core_Layout", "Has core layout"],
  ];

  function esc(s) {
    return String(s ?? "")
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;");
  }

  function fileKey(f) {
    return `${f.Profile_Family}|${f.File_Mapping}|${f.FID}`;
  }

  function uniqueSorted(values) {
    return [...new Set(values.filter(Boolean))].sort((a, b) =>
      String(a).localeCompare(String(b))
    );
  }

  function fillSelect(select, values) {
    const cur = select.value;
    select.innerHTML = '<option value="">All</option>';
    for (const v of values) {
      const o = document.createElement("option");
      o.value = v;
      o.textContent = v;
      select.appendChild(o);
    }
    if (values.includes(cur)) select.value = cur;
  }

  function layoutsFor(file) {
    const fid = String(file.FID || "").split("-")[0];
    const name = file.File_Name;
    return (state.data.content_layouts || []).filter(
      (l) => l.FID === fid || l.File_Name === name
    );
  }

  function matchingFiles() {
    const q = els.q.value.trim().toLowerCase();
    const ftype = els.ftype.value;
    const template = els.template.value;
    const layoutOnly = els.layoutOnly.checked;
    return (state.data.files || []).filter((f) => {
      if (f.Profile_Family !== state.family) return false;
      if (ftype && f.File_Type !== ftype) return false;
      if (template && f.Template_Name !== template) return false;
      if (layoutOnly && f.Has_Core_Layout !== "Y") return false;
      if (!q) return true;
      const hay = [
        f.File, f.FID, f.File_Name, f.File_Mapping, f.Template_Name,
        f.PE_Type, f.ASN1_Field, f.Standard_Source, f.Content_Notes,
        f.Phonebook_File_Type, f.Associated_Service,
      ].join(" ").toLowerCase();
      return hay.includes(q);
    });
  }

  function searching() {
    return Boolean(
      els.q.value.trim() || els.ftype.value || els.template.value || els.layoutOnly.checked
    );
  }

  function renderDl(target, file, fields) {
    target.innerHTML = fields
      .map(([key, label]) => {
        const val = file[key];
        if (val === undefined || val === null || val === "") return "";
        return `<dt>${esc(label)}</dt><dd>${esc(val)}</dd>`;
      })
      .join("");
  }

  function showDetail(file) {
    if (!file) {
      els.detail.hidden = true;
      els.detailEmpty.hidden = false;
      return;
    }
    state.selectedKey = fileKey(file);
    els.detailEmpty.hidden = true;
    els.detail.hidden = false;
    els.dTitle.textContent = file.File || `${file.FID} ${file.File_Name}`;
    els.dPath.textContent = file.File_Mapping || "";
    const badges = [
      `<span class="badge">${esc(file.File_Type || "")}</span>`,
      `<span class="badge">${esc(file.Profile_Family || "")}</span>`,
    ];
    if (file.Created_By_Default === "Y") badges.push('<span class="badge yes">created by default</span>');
    if (file.Content_Required === "Y") badges.push('<span class="badge warn">content required</span>');
    if (file.Has_Core_Layout === "Y") badges.push('<span class="badge yes">core layout</span>');
    els.dBadges.innerHTML = badges.join("");

    renderDl(els.dAttrs, file, ATTR_FIELDS);
    renderDl(els.dAccess, file, ACCESS_FIELDS);
    renderDl(els.dSource, file, SOURCE_FIELDS);

    const layouts = layoutsFor(file);
    if (!layouts.length) {
      els.dLayout.hidden = true;
      els.dLayoutEmpty.hidden = false;
    } else {
      els.dLayoutEmpty.hidden = true;
      els.dLayout.hidden = false;
      els.dLayout.querySelector("tbody").innerHTML = layouts
        .map(
          (r) => `<tr>
            <td>${esc(r.Field_Name)}</td>
            <td>${esc(r.Byte_Offset ?? "")}</td>
            <td>${esc(r.Length_Bytes ?? r.Length_Bits ?? "")}</td>
            <td>${esc(r.Encoding || "")}</td>
            <td>${esc(r.Value_Domain || "")}</td>
            <td>${esc(r.Description || "")}</td>
          </tr>`
        )
        .join("");
    }
    highlightSelection();
  }

  function findFileFromNode(node) {
    if (!node?.row) return null;
    const r = node.row;
    return (state.data.files || []).find(
      (f) =>
        f.Profile_Family === state.family &&
        f.File_Mapping === r.File_Mapping &&
        f.FID === r.FID
    ) || r;
  }

  function renderTreeNode(node, depth = 0) {
    const kids = node.children || [];
    const hasKids = kids.length > 0;
    const isContainer = hasKids || ["MF", "DF", "ADF"].includes(node.category);
    if (isContainer) {
      const det = document.createElement("details");
      det.open = depth < 2;
      const sum = document.createElement("summary");
      sum.dataset.key = node.row ? fileKey({ ...node.row, Profile_Family: state.family }) : "";
      const fid = (node.label || "").split(/\s+/)[0] || node.id;
      sum.innerHTML = `<span class="fid">${esc(fid)}</span><span class="nm">${esc(
        (node.label || "").replace(fid, "").trim() || node.id
      )}</span><span class="kind">${esc(node.ftype || node.category || "")}</span>`;
      sum.addEventListener("click", (ev) => {
        if (node.row) {
          ev.preventDefault();
          showDetail(findFileFromNode(node));
        }
      });
      det.appendChild(sum);
      for (const child of kids) det.appendChild(renderTreeNode(child, depth + 1));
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
      showDetail(findFileFromNode(node) || row);
    });
    return btn;
  }

  function renderTree() {
    const tree = state.data.trees?.[state.family];
    els.tree.innerHTML = "";
    if (!tree) {
      els.tree.textContent = "No tree for this family.";
      return;
    }
    // Root children are the MF (and maybe others)
    for (const child of tree.children || []) {
      els.tree.appendChild(renderTreeNode(child, 0));
    }
    highlightSelection();
  }

  function renderHits() {
    const rows = matchingFiles();
    els.topMeta.textContent = `${rows.length} / ${(state.data.files || []).filter((f) => f.Profile_Family === state.family).length} files · PI V3.4.1`;
    if (!searching()) {
      els.hitList.hidden = true;
      els.tree.hidden = false;
      return;
    }
    els.tree.hidden = true;
    els.hitList.hidden = false;
    els.hitList.innerHTML = "";
    const frag = document.createDocumentFragment();
    for (const f of rows.slice(0, 400)) {
      const li = document.createElement("li");
      const btn = document.createElement("button");
      btn.type = "button";
      btn.dataset.key = fileKey(f);
      if (state.selectedKey === fileKey(f)) btn.classList.add("active");
      btn.innerHTML = `<span class="fid">${esc(f.FID)}</span> <strong>${esc(f.File_Name)}</strong><span class="path">${esc(f.File_Mapping)}</span>`;
      btn.addEventListener("pointerdown", (ev) => {
        ev.preventDefault();
        showDetail(f);
      });
      li.appendChild(btn);
      frag.appendChild(li);
    }
    els.hitList.appendChild(frag);
  }

  function highlightSelection() {
    document.querySelectorAll(".tree summary.active, .tree button.leaf.active, .hit-list button.active").forEach((el) => {
      el.classList.remove("active");
    });
    if (!state.selectedKey) return;
    document.querySelectorAll(`[data-key="${CSS.escape(state.selectedKey)}"]`).forEach((el) => {
      el.classList.add("active");
    });
  }

  function renderExplorer() {
    renderTree();
    renderHits();
  }

  function renderTs48() {
    const ref = state.data.ts48_reference || {};
    const apps = ref.applications || {};
    els.ts48Apps.innerHTML = Object.entries(apps)
      .map(([name, a]) => {
        const aid = a.aid || a.aid_prefix || "";
        const fid = (a.file_id_variants || [a.file_id || ""]).filter(Boolean).join(" / ");
        return `<tr><td>${esc(name)}</td><td class="mono">${esc(aid)}</td><td class="mono">${esc(fid)}</td><td>${esc(a.description || a.aid_note || "")}</td></tr>`;
      })
      .join("");

    const q = (els.ts48Q.value || "").trim().toLowerCase();
    const files = Object.entries(ref.files || {}).filter(([name, f]) => {
      if (!q) return true;
      return `${name} ${f.file_id} ${f.parent} ${f.description} ${f.structure}`.toLowerCase().includes(q);
    });
    els.ts48Files.innerHTML = files
      .map(
        ([name, f]) => `<tr>
          <td>${esc(name)}</td>
          <td class="mono">${esc((f.file_id_variants || [f.file_id]).filter(Boolean).join(" / "))}</td>
          <td class="mono">${esc(f.parent || "")}</td>
          <td>${esc(f.structure || f.type || "")}</td>
          <td>${esc(f.description || "")}</td>
        </tr>`
      )
      .join("");
  }

  function renderSpecs() {
    const spec = state.data.spec_status || {};
    els.specSource.textContent = spec.source || "";
    const rsp = spec.rsp || {};
    const groups = [
      ["M2M (SGP.01 / SGP.02)", rsp.m2m],
      ["Consumer (SGP.21 / SGP.22)", rsp.consumer],
      ["eSIM IoT (SGP.31 / SGP.32)", rsp.iot],
      ["Common / SAS / FWA / TS.48", rsp.common],
      ["TCA Profile Package", rsp.tca],
    ];
    els.specGroups.innerHTML = groups
      .map(([title, rows]) => {
        if (!rows?.length) return "";
        return `<article class="spec-card"><h3>${esc(title)}</h3>
          <div class="table-wrap"><table class="data"><thead><tr><th>Spec</th><th>Version</th><th>Date</th><th>Notes</th></tr></thead>
          <tbody>${rows
            .map(
              (r) => `<tr><td class="mono">${esc(r.id)}</td><td>${esc(r.version)}</td><td>${esc(r.date)}</td><td>${esc(r.note)}</td></tr>`
            )
            .join("")}</tbody></table></div></article>`;
      })
      .join("");

    els.toolMap.innerHTML = (spec.tooling_map || [])
      .map(
        (t) => `<article class="card">
          <h4>${esc(t.name)}</h4>
          <div class="inspired">${esc(t.inspired_by || "")}</div>
          <ul>${(t.capabilities || []).map((c) => `<li>${esc(c)}</li>`).join("")}</ul>
        </article>`
      )
      .join("");
  }

  function renderGlossary() {
    const rows = state.data.spec_status?.glossary || [];
    els.glossary.innerHTML = rows
      .map((g) => `<tr><td class="mono">${esc(g.term)}</td><td>${esc(g.def)}</td></tr>`)
      .join("");
  }

  function setMode(mode) {
    state.mode = mode;
    document.querySelectorAll(".mode").forEach((b) => {
      b.classList.toggle("active", b.dataset.mode === mode);
    });
    document.querySelectorAll(".mode-panel").forEach((p) => {
      p.hidden = p.dataset.modePanel !== mode;
    });
    if (mode === "ts48") renderTs48();
    if (mode === "specs") renderSpecs();
    if (mode === "glossary") renderGlossary();
  }

  function setSub(sub) {
    state.sub = sub;
    document.querySelectorAll(".subtab").forEach((b) => {
      b.classList.toggle("active", b.dataset.sub === sub);
    });
    document.querySelectorAll(".subpanel").forEach((p) => {
      p.hidden = p.dataset.subpanel !== sub;
    });
  }

  function bind() {
    document.querySelectorAll(".mode").forEach((b) => {
      b.addEventListener("click", () => setMode(b.dataset.mode));
    });
    document.querySelectorAll(".subtab").forEach((b) => {
      b.addEventListener("click", () => setSub(b.dataset.sub));
    });
    els.family.addEventListener("change", () => {
      state.family = els.family.value;
      state.selectedKey = null;
      showDetail(null);
      const famFiles = (state.data.files || []).filter((f) => f.Profile_Family === state.family);
      fillSelect(els.ftype, uniqueSorted(famFiles.map((f) => f.File_Type)));
      fillSelect(els.template, uniqueSorted(famFiles.map((f) => f.Template_Name)));
      renderExplorer();
    });
    els.q.addEventListener("input", renderExplorer);
    for (const el of [els.ftype, els.template, els.layoutOnly]) {
      el.addEventListener("change", renderExplorer);
    }
    els.ts48Q.addEventListener("input", renderTs48);
  }

  async function boot() {
    bind();
    try {
      const res = await fetch("./catalog.json", { cache: "no-store" });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      state.data = await res.json();
      els.topMeta.textContent = `${state.data.file_count} files · ${state.data.product || "Profile Explorer"}`;
      const famFiles = (state.data.files || []).filter((f) => f.Profile_Family === state.family);
      fillSelect(els.ftype, uniqueSorted(famFiles.map((f) => f.File_Type)));
      fillSelect(els.template, uniqueSorted(famFiles.map((f) => f.Template_Name)));
      renderExplorer();
      const first = famFiles[0];
      if (first) showDetail(first);
    } catch (err) {
      els.topMeta.textContent = `Failed to load catalog.json (${err.message})`;
    }
  }

  boot();
})();
