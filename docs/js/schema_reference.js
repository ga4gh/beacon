// Follow the reader's route through shared definitions. The generated "Used in"
// links also work on direct visits, on reload and without JavaScript.
function showSchemaPath(article) {
  const path = article.querySelector(".schema-path");
  const key = "beacon-schema-path";
  let trail = [];
  try {
    if (article.querySelector("#beacon-terms")) {
      sessionStorage.removeItem(key);
      return;
    }
    const saved = JSON.parse(sessionStorage.getItem(key) || "[]");
    const index = saved.findIndex(item => item.pathname === location.pathname);
    // Trim the trail on return visits to avoid loops.
    if (path && index > 0) trail = saved.slice(0, index);
  } catch {
    // The browser may have disabled storage.
    return;
  }
  const title = article.querySelector(".schema-page").firstChild.textContent;
  if (path) {
    for (const item of trail) {
      const link = document.createElement("a");
      link.href = location.origin + item.pathname;
      link.hash = item.hash;
      link.textContent = item.title;
      path.append(link);
    }
    const here = document.createElement("span");
    here.textContent = title;
    path.append(here);
  }
  article.addEventListener("click", event => {
    const link = event.target.closest("a");
    // Only forward navigation in this tab should extend the trail.
    if (!link || event.button || event.ctrlKey || event.metaKey || event.shiftKey ||
        link.origin !== location.origin || link.pathname === location.pathname ||
        link.closest(".schema-path, .schema-nav, h2, .headerlink") ||
        trail.some(item => item.pathname === link.pathname)) return;
    const row = link.closest("tr");
    const field = row?.querySelector("a[id^='field-']");
    const next = [...trail, { title, pathname: location.pathname, hash: field?.id || location.hash }];
    // A nested-field shortcut skips the intermediate type page.
    const type = row?.cells[1].querySelector("a");
    if (type && link.closest("details") && link.hash.startsWith("#in-")) {
      next.push({ title: type.textContent, pathname: type.pathname, hash: "field-" + link.textContent });
    }
    sessionStorage.setItem(key, JSON.stringify([...next, {pathname: link.pathname}]));
  });
}

// Enhance the generated Markdown tables, including after instant navigation.
function enhanceSchemaTables() {
  const article = document.querySelector("article:has(> .schema-page)");
  if (!article || article.dataset.enhanced) return;
  article.dataset.enhanced = "true";
  showSchemaPath(article);
  const directory = article.querySelector("#beacon-terms");

  // Indent JSON after rendering so each Markdown table row stays on one line.
  for (const code of article.querySelectorAll(".schema-more > code, .schema-hint > code")) {
    if (/^[\[{]/.test(code.textContent)) {
      code.classList.add("schema-json");
      code.textContent = JSON.stringify(JSON.parse(code.textContent), null, 2);
    }
  }

  for (const table of article.querySelectorAll("table")) {
    // Skip filters below four data rows. The row count includes the header.
    if (table.rows.length < 5) continue;
    const groups = directory ? ["All", "Fields", "Definitions"] : ["All", "Required", "Optional"];
    const rows = Array.from(table.tBodies[0].rows, row => ({
      row,
      group: row.querySelector(".schema-required, .schema-field") ? 1 : 2,
      name: row.cells[0].querySelector("a").textContent.toLowerCase(),
      initial: row.cells[0].textContent[0].toUpperCase().replace(/[^A-Z]/, "#"),
      text: row.textContent.toLowerCase(),
    }));

    const toolbar = document.createElement("div");
    toolbar.className = "schema-toolbar";
    const search = document.createElement("input");
    search.type = "search";
    search.placeholder = directory ? "Find a term or parent" : "Find a field, type or value";
    search.setAttribute("aria-label", search.placeholder);
    toolbar.append(search);

    function buttons(labels, className, label) {
      const bar = document.createElement("div");
      bar.className = className;
      bar.setAttribute("role", "group");
      bar.setAttribute("aria-label", label);
      toolbar.append(bar);
      return labels.map((text, index) => {
        const button = document.createElement("button");
        button.type = "button";
        button.textContent = text;
        button.setAttribute("aria-pressed", index === 0);
        button.onclick = () => {
          for (const other of bar.children) other.setAttribute("aria-pressed", other === button);
          filter();
        };
        bar.append(button);
        return button;
      });
    }

    const kinds = buttons(groups, "schema-kinds", directory ? "Term kind" : "Field requirement");
    const counts = kinds.map(button => button.appendChild(document.createElement("span")));
    const initials = directory
      ? buttons(["A–Z", ...Array.from(new Set(rows.map(r => r.initial))).sort()],
                "schema-initials", "First letter")
      : [];
    const message = document.createElement("div");
    message.className = "schema-message";
    message.setAttribute("role", "status");
    const reset = document.createElement("button");
    reset.type = "button";
    reset.textContent = "Clear filters";
    reset.onclick = () => {
      search.value = "";
      initials[0]?.click();
      kinds[0].click();
      search.focus();
    };
    const wrapper = table.closest(".md-typeset__scrollwrap") || table;
    const section = document.createElement("section");
    wrapper.before(section);
    section.append(toolbar, message, wrapper);

    function filter() {
      const query = search.value.toLowerCase().trim();
      const selected = button => button.getAttribute("aria-pressed") === "true";
      const kind = kinds.findIndex(selected);
      const letter = initials.slice(1).find(selected)?.textContent;
      const totals = [0, 0, 0];
      const visible = [];
      for (const {row, initial, group, text, name} of rows) {
        const matches = (!letter || initial === letter) && text.includes(query);
        // Count all groups so readers can see what switching groups would show.
        if (matches) {
          totals[0]++;
          totals[group]++;
        }
        row.hidden = !matches || (kind !== 0 && kind !== group);
        if (directory && !row.hidden) visible.push({row, name});
        // Skip expansion for name matches. Only close details opened by search.
        for (const detail of row.querySelectorAll("details")) {
          if (!row.hidden && query && !name.includes(query) && detail.textContent.toLowerCase().includes(query)) {
            if (!detail.open) detail.dataset.revealed = "true";
            detail.open = true;
            // A matching example may be below the fold in a long list.
            if (detail.parentElement === row.cells[3]) {
              const sample = Array.from(detail.querySelectorAll("code"))
                .find(code => code.textContent.toLowerCase().includes(query));
              detail.scrollTop = sample ? sample.offsetTop - detail.firstElementChild.offsetHeight : 0;
            }
          } else if (detail.dataset.revealed) {
            detail.open = false;
            delete detail.dataset.revealed;
          }
        }
      }
      if (directory) {
        // Rank exact names first, then prefixes, substrings and other matches.
        const rank = name => name === query ? 0 : name.startsWith(query) ? 1 : name.includes(query) ? 2 : 3;
        visible.sort((a, b) => rank(a.name) - rank(b.name));
        table.tBodies[0].append(...visible.map(item => item.row));
      }
      counts.forEach((count, i) => { count.textContent = " " + totals[i]; });
      message.textContent = totals[kind] ? "" : "No matches. ";
      if (!totals[kind]) message.append(reset);
      // When filtering mid-table, bring the first result back into view.
      if (toolbar.contains(document.activeElement) &&
          section.getBoundingClientRect().top < toolbar.getBoundingClientRect().top) {
        section.scrollIntoView();
      }
    }
    search.addEventListener("input", filter);
    filter();
  }
}

document$.subscribe(enhanceSchemaTables);
