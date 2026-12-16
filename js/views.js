/* Custom module views: timetable, attendance, results, challans. */

function timetablePage(){
  const periods = ["08:00","09:00","10:00","11:00","12:00"];
  const days = ["Mon","Tue","Wed","Thu","Fri"];
  const plan = {
    Mon:["Mathematics","English","Science","Islamiat","Games"],
    Tue:["English","Mathematics","Islamiat","Science","Library"],
    Wed:["Science","Islamiat","Mathematics","English","Art"],
    Thu:["Islamiat","Science","English","Mathematics","Games"],
    Fri:["Mathematics","English","Science","Islamiat","Dismissal 12:00"]
  };
  const grid = el("div", {class:"tt-grid"});
  grid.appendChild(el("div", {class:"tt-cell head", text:"Day"}));
  periods.forEach(p => grid.appendChild(el("div", {class:"tt-cell head", text:p})));
  days.forEach(d => {
    grid.appendChild(el("div", {class:"tt-cell head", text:d}));
    plan[d].forEach(subj => grid.appendChild(el("div", {class:"tt-cell", text:subj})));
  });
  return el("div", {class:"card"}, [el("h3", {text:"Weekly timetable — Grade 6 - A"}), grid]);
}

function attendancePage(kind){
  const people = kind === "student" ? db.students : db.teachers;
  const store = kind === "student" ? db.attendance : db.staffAttendance;
  const today = new Date().toISOString().slice(0,10);
  const card = el("div", {class:"card"});
  card.appendChild(el("h3", {text:"Mark attendance — " + today}));
  const counts = {present:0, absent:0, late:0, none:0};
  people.forEach(p => {
    const rec = store.find(a => a.date === today && a.person === p.name);
    const status = rec ? rec.status : null;
    if(status && counts[status] != null) counts[status]++; else counts.none++;
    const row = el("div", {class:"att-row"}, [el("span", {text:p.name + (kind === "student" ? " (" + p.class + ")" : "")})]);
    const actions = el("div", {class:"att-actions"});
    ["present","absent","late"].forEach(s => {
      const b = el("button", {
        class:"att-btn" + (status === s ? " selected-" + s[0] : ""),
        text:s[0].toUpperCase() + s.slice(1),
        onclick:() => {
          let r = store.find(a => a.date === today && a.person === p.name);
          if(!r){ r = {id:nextId(store), date:today, person:p.name}; store.push(r); }
          r.status = s;
          saveDB();
          toast(p.name + " marked " + s + ".");
          renderModule(currentModule);
        }
      });
      actions.appendChild(b);
    });
    row.appendChild(actions);
    card.appendChild(row);
  });
  const summary = el("p", {text:"Present " + counts.present + ", absent " + counts.absent + ", late " + counts.late + ", unmarked " + counts.none + "."});
  const wrap = el("div", {}, [card, el("div", {class:"card"}, [el("h3", {text:"Summary for today"}), summary])]);
  return wrap;
}

function resultsPage(){
  const card = el("div", {class:"card"});
  card.appendChild(el("h3", {text:"Result card — Mid Term 2025"}));
  const headRow = el("tr", {}, ["Student","Subject","Total","Obtained","Percent","Grade"].map(h => el("th", {text:h})));
  const thead = el("thead", {}, [headRow]);
  const tbody = el("tbody");
  db.marks.forEach(m => {
    const pct = Math.round(m.obtained / m.total * 100);
    const grade = pct >= 80 ? "A" : pct >= 70 ? "B" : pct >= 60 ? "C" : pct >= 50 ? "D" : "F";
    const tr = el("tr");
    [m.student, m.subject, m.total, m.obtained, pct + "%", grade].forEach(v => {
      tr.appendChild(el("td", {text:String(v)}));
    });
    tbody.appendChild(tr);
  });
  const table = el("table", {}, [thead, tbody]);
  card.appendChild(el("div", {class:"table-wrap"}, [table]));
  const wrap = el("div", {}, [card]);
  /* Only admin and teacher can enter marks; students and parents read only. */
  if(canEdit()){
    wrap.appendChild(el("button", {class:"btn", text:"Add marks", onclick:() => formModal("Add marks", [
      {key:"student",label:"Student",required:true},
      {key:"exam",label:"Exam",required:true},
      {key:"subject",label:"Subject",required:true},
      {key:"total",label:"Total marks",type:"number",required:true},
      {key:"obtained",label:"Marks obtained",type:"number",required:true}
    ], null, data => {
      data.id = nextId(db.marks);
      db.marks.push(data);
      saveDB();
      toast("Marks added.");
      renderModule(currentModule);
    })}));
  }
  return wrap;
}

function challansPage(){
  const editable = currentRole === "admin"; /* parents view their challans only */
  const view = listView({
    title:"Fee challans",
    rows: () => db.challans,
    columns:[{key:"id"},{key:"student"},{key:"month"},{key:"amount"},{key:"status",badge:true}],
    canAdd: editable,
    onAdd: () => formModal("Generate challan", [
      {key:"student",label:"Student",required:true},
      {key:"month",label:"Month",required:true},
      {key:"amount",label:"Amount",type:"number",required:true}
    ], null, data => {
      data.id = nextId(db.challans) + 1000;
      data.status = "Pending";
      db.challans.push(data);
      saveDB();
      toast("Challan " + data.id + " generated.");
      renderModule(currentModule);
    }),
    rowActions: editable ? (r => r.status === "Paid" ? [] : [
      el("button", {class:"btn btn-small", text:"Mark paid", onclick:() => {
        r.status = "Paid";
        db.payments.push({id:nextId(db.payments), challan:String(r.id), student:r.student, date:new Date().toISOString().slice(0,10), method:"Cash", amount:r.amount});
        saveDB();
        toast("Challan " + r.id + " marked paid.");
        renderModule(currentModule);
      }})
    ]) : null
  });
  return view.node;
}