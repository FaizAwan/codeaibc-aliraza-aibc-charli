/* Small UI helpers: DOM building, tables, modals, toasts, badges. */
function el(tag, attrs = {}, children = []){
  const node = document.createElement(tag);
  for(const [k,v] of Object.entries(attrs)){
    if(v == null || v === false) continue;          // skip empty attributes
    if(k === "class") node.className = v;
    else if(k === "text") node.textContent = v;
    else if(k.startsWith("on")) node.addEventListener(k.slice(2), v);
    else node.setAttribute(k, v);
  }
  (Array.isArray(children) ? children : [children]).forEach(c => {
    if(c != null) node.appendChild(typeof c === "string" ? document.createTextNode(c) : c);
  });
  return node;
}

function badge(text){
  const b = el("span", {class:"badge", text});
  const t = String(text).toLowerCase();
  if(["paid","present","active","completed","checked"].includes(t)) b.classList.add("paid");
  else if(["pending","assigned","scheduled","on leave","documents verified","interview scheduled","fee pending"].includes(t)) b.classList.add("pending");
  else if(["overdue","absent"].includes(t)) b.classList.add("overdue");
  return b;
}

/* Standard list view: toolbar (search + add) and a table with row actions. */
function listView(cfg){
  const wrap = el("div");
  const card = el("div", {class:"card"});
  const search = el("input", {type:"search", placeholder:"Search " + cfg.title.toLowerCase() + "…", "aria-label":"Search"});
  const addBtn = cfg.canAdd === false ? null : el("button", {class:"btn", text:"Add record", onclick:() => cfg.onAdd()});

  const toolbar = el("div", {class:"toolbar"}, [search]);
  if(addBtn) toolbar.appendChild(addBtn);
  card.appendChild(toolbar);

  const tableWrap = el("div", {class:"table-wrap"});
  card.appendChild(tableWrap);
  wrap.appendChild(card);

  function render(){
    const q = search.value.trim().toLowerCase();
    const rows = cfg.rows().filter(r => !q || JSON.stringify(r).toLowerCase().includes(q));
    tableWrap.innerHTML = "";
    if(!rows.length){
      tableWrap.appendChild(el("p", {class:"empty", text:"No records found."}));
      return;
    }
    const thead = el("thead", {}, [el("tr", {}, cfg.columns.map(c => el("th", {text:c.label})))]);
    const tbody = el("tbody");
    rows.forEach(r => {
      const tr = el("tr", {}, cfg.columns.map(c => {
        const td = el("td");
        const val = r[c.key];
        if(c.badge) td.appendChild(badge(val));
        else td.textContent = val == null ? "—" : val;
        return td;
      }));
      if(cfg.rowActions){
        const td = el("td");
        cfg.rowActions(r).forEach(b => td.appendChild(b));
        tr.appendChild(td);
      }
      tbody.appendChild(tr);
    });
    const table = el("table", {}, [thead, tbody]);
    tableWrap.appendChild(table);
  }
  search.addEventListener("input", render);
  render();
  return {node:wrap, render};
}

/* Modal form builder. fields: {key,label,type,options,required} */
function formModal(title, fields, initial, onSubmit){
  const backdrop = el("div", {class:"modal-backdrop"});
  const form = el("form", {class:"form-grid"});
  const inputs = {};
  fields.forEach(f => {
    const input = f.type === "select"
      ? el("select", {}, f.options.map(o => el("option", {value:o, text:o})))
      : el("input", {type:f.type || "text", required: f.required ? "required" : null});
    input.value = initial && initial[f.key] != null ? initial[f.key] : (f.type === "select" ? f.options[0] : "");
    inputs[f.key] = input;
    form.appendChild(el("div", {class:"field"}, [
      el("label", {text:f.label}),
      input
    ]));
  });
  const close = () => backdrop.remove();
  form.addEventListener("submit", e => {
    e.preventDefault();
    const data = {};
    fields.forEach(f => data[f.key] = inputs[f.key].value.trim());
    onSubmit(data);
    close();
  });
  const modal = el("div", {class:"modal", role:"dialog", "aria-modal":"true", "aria-label":title}, [
    el("h3", {text:title}),
    form,
    el("div", {class:"modal-actions"}, [
      el("button", {type:"button", class:"btn btn-ghost", text:"Cancel", onclick:close}),
      el("button", {type:"button", class:"btn", text:"Save", onclick:() => form.requestSubmit()})
    ])
  ]);
  backdrop.appendChild(modal);
  backdrop.addEventListener("click", e => { if(e.target === backdrop) close(); });
  document.getElementById("modal-root").appendChild(backdrop);
  const first = modal.querySelector("input,select");
  if(first) first.focus();
}

function confirmDialog(message, onYes){
  const backdrop = el("div", {class:"modal-backdrop"});
  const close = () => backdrop.remove();
  const modal = el("div", {class:"modal", role:"alertdialog", "aria-label":"Confirm"}, [
    el("h3", {text:"Please confirm"}),
    el("p", {text:message}),
    el("div", {class:"modal-actions"}, [
      el("button", {class:"btn btn-ghost", text:"Cancel", onclick:close}),
      el("button", {class:"btn btn-danger", text:"Delete", onclick:() => { close(); onYes(); }})
    ])
  ]);
  backdrop.appendChild(modal);
  backdrop.addEventListener("click", e => { if(e.target === backdrop) close(); });
  document.getElementById("modal-root").appendChild(backdrop);
}

function toast(message){
  const t = el("div", {class:"toast", text:message});
  document.getElementById("toast-root").appendChild(t);
  setTimeout(() => t.remove(), 2600);
}

function kpiGrid(items){
  return el("div", {class:"kpis"}, items.map(i =>
    el("div", {class:"kpi"}, [
      el("div", {class:"kpi-value", text:String(i.value)}),
      el("div", {class:"kpi-label", text:i.label})
    ])
  ));
}