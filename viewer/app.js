(() => {
  const state = {
    files: [],
    layouts: [],
    selected: null,
  };

  const els = {
    q: document.getElementById("q"),
    family: document.getElementById("family"),
    ftype: document.getElementById("ftype"),
    template: document.getElementById("template"),
    layoutOnly: document.getElementById("layoutOnly"),
    meta: document.getElementById("meta"),
    list: document.getElementById("list"),
    detail: document.getElementById("detail"),
  };

  const DETAIL_FIELDS = [
    ["File_Type", "Type"],
    ["File_Category", "Category"],
    ["SFI", "SFI"],
    ["Number_of_Records", "Records"],
    ["Record_Length", "Record length"],
    ["File_Length", "File length"],
    ["Access_Rule_No", "ARR #"],
    ["AC_Read", "AC Read"],
    ["AC_Update", "AC Update"],
    ["AC_Increase", "AC Increase"],
    ["AC_Deactivate", "AC Deactivate"],
    ["AC_Activate", "AC Activate"],
    ["AC_Delete", "AC Delete"],
    ["Content_Required", "Content required"],
    ["Default_Value", "Default"],
    ["Default_Pattern_Type", "Default pattern"],
    ["High_Update_Activity", "High update"],
    ["Associated_Service", "UST / service"],
    ["Template_Name", "Template"],
    ["Template_OID", "OID"],
    ["PE_Type", "PE"],
    ["Created_By_Default", "Created by default"],
    ["Parameters_Required", "Parameters"],
    ["ASN1_Field", "ASN.1 field"],
    ["Standard_Source", "Source"],
    ["Content_Notes", "Notes"],
    ["Phonebook_File_Type", "Phonebook type"],
    ["Profile_Family", "Profile family"],
    ["Security_Attr_Ref", "Security attr"],
    ["Has_Core_Layout", "Has core layout"],
  ];

  function uniqueSorted(values) {
    return [...new Set(values.filter(Boolean))].sort((a, b) =>
      String(a).localeCompare(String(b))
    );
  }

  function fillSelect(select, values) {
    const current = select.value;
    select.innerHTML = '<option value="">All</option>';
    for (const v of values) {
      const opt = document.createElement("option");
      opt.value = v;
      opt.textContent = v;
      select.appendChild(opt);
    }
    if (values.includes(current)) select.value = current;
  }

  function haystack(file) {
    return [
      file.File,
      file.FID,
      file.File_Name,
      file.File_Mapping,
      file.Template_Name,
      file.PE_Type,
      file.ASN1_Field,
      file.Standard_Source,
      file.Content_Notes,
      file.Phonebook_File_Type,
      file.Associated_Service,
    ]
      .join(" ")
      .toLowerCase();
  }

  function filtered() {
    const q = els.q.value.trim().toLowerCase();
    const family = els.family.value;
    const ftype = els.ftype.value;
    const template = els.template.value;
    const layoutOnly = els.layoutOnly.checked;

    return state.files.filter((f) => {
      if (family && f.Profile_Family !== family) return false;
      if (ftype && f.File_Type !== ftype) return false;
      if (template && f.Template_Name !== template) return false;
      if (layoutOnly && f.Has_Core_Layout !== "Y") return false;
      if (q && !haystack(f).includes(q)) return false;
      return true;
    });
  }

  function layoutsFor(file) {
    const fid = String(file.FID || "").split("-")[0];
    const name = file.File_Name;
    return state.layouts.filter(
      (l) => l.FID === fid || l.File_Name === name
    );
  }

  function renderList() {
    const rows = filtered();
    els.meta.textContent = `${rows.length} / ${state.files.length} files · PI V3.4.1`;
    els.list.innerHTML = "";

    const frag = document.createDocumentFragment();
    for (const file of rows) {
      const li = document.createElement("li");
      const btn = document.createElement("button");
      btn.type = "button";
      if (state.selected && state.selected.File_Mapping === file.File_Mapping && state.selected.FID === file.FID && state.selected.Profile_Family === file.Profile_Family) {
        btn.classList.add("active");
      }
      btn.innerHTML = `
        <span class="fid">${escapeHtml(file.FID || "")}</span>
        <span class="name">${escapeHtml(file.File_Name || file.File || "")}</span>
        <span class="path">${escapeHtml(file.File_Mapping || "")}</span>
      `;
      // pointerdown runs before input blur/change can rebuild the list
      btn.addEventListener("pointerdown", (ev) => {
        ev.preventDefault();
        state.selected = file;
        renderList();
        renderDetail(file);
      });
      li.appendChild(btn);
      frag.appendChild(li);
    }
    els.list.appendChild(frag);
  }

  function escapeHtml(s) {
    return String(s)
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;");
  }

  function renderDetail(file) {
    const badges = [];
    badges.push(`<span class="badge">${escapeHtml(file.File_Type || "")}</span>`);
    badges.push(`<span class="badge">${escapeHtml(file.Profile_Family || "")}</span>`);
    if (file.Created_By_Default === "Y") {
      badges.push('<span class="badge yes">created by default</span>');
    }
    if (file.Content_Required === "Y") {
      badges.push('<span class="badge warn">content required</span>');
    }
    if (file.Has_Core_Layout === "Y") {
      badges.push('<span class="badge yes">core layout</span>');
    }

    const pairs = DETAIL_FIELDS
      .map(([key, label]) => {
        const val = file[key];
        if (val === undefined || val === null || val === "") return "";
        return `<dt>${escapeHtml(label)}</dt><dd>${escapeHtml(val)}</dd>`;
      })
      .join("");

    const layoutRows = layoutsFor(file);
    let layoutHtml = "";
    if (layoutRows.length) {
      layoutHtml = `
        <h3 class="section-title">Core content layout</h3>
        <table class="layout-table">
          <thead>
            <tr>
              <th>Field</th>
              <th>Off</th>
              <th>Len</th>
              <th>Encoding</th>
              <th>Notes</th>
            </tr>
          </thead>
          <tbody>
            ${layoutRows
              .map(
                (r) => `<tr>
                  <td>${escapeHtml(r.Field_Name || "")}</td>
                  <td>${escapeHtml(r.Byte_Offset ?? "")}</td>
                  <td>${escapeHtml(r.Length_Bytes ?? r.Length_Bits ?? "")}</td>
                  <td>${escapeHtml(r.Encoding || "")}</td>
                  <td>${escapeHtml(r.Description || "")}</td>
                </tr>`
              )
              .join("")}
          </tbody>
        </table>
      `;
    }

    els.detail.innerHTML = `
      <h2>${escapeHtml(file.File || "")}</h2>
      <div class="path-line">${escapeHtml(file.File_Mapping || "")}</div>
      <div class="badges">${badges.join("")}</div>
      <dl class="grid">${pairs}</dl>
      ${layoutHtml}
    `;
  }

  function bind() {
    els.q.addEventListener("input", renderList);
    for (const el of [els.family, els.ftype, els.template, els.layoutOnly]) {
      el.addEventListener("change", renderList);
    }
  }

  async function boot() {
    bind();
    try {
      const res = await fetch("./catalog.json", { cache: "no-store" });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      state.files = data.files || [];
      state.layouts = data.content_layouts || [];

      fillSelect(els.family, uniqueSorted(state.files.map((f) => f.Profile_Family)));
      fillSelect(els.ftype, uniqueSorted(state.files.map((f) => f.File_Type)));
      fillSelect(els.template, uniqueSorted(state.files.map((f) => f.Template_Name)));

      renderList();
      if (state.files[0]) {
        state.selected = filtered()[0] || state.files[0];
        renderDetail(state.selected);
        renderList();
      }
    } catch (err) {
      els.meta.textContent = `Failed to load catalog.json (${err.message}). Run python3 scripts/build_excel.py first.`;
    }
  }

  boot();
})();
