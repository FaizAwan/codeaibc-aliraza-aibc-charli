/* Module registry + generic CRUD + dashboard. Custom views live in js/views.js. */
const MODULES = {
  dashboard: {title:"Dashboard", group:null, roles:["admin","teacher","student","parent"]},
  students: {title:"Students", group:"People", roles:["admin","teacher"],
    columns:[{key:"name"},{key:"class"},{key:"roll"},{key:"guardian"},{key:"phone"},{key:"status",badge:true}],
    fields:[{key:"name",label:"Full name",required:true},{key:"class",label:"Class - section",required:true},{key:"roll",label:"Roll number"},{key:"guardian",label:"Guardian"},{key:"phone",label:"Phone"},{key:"status",label:"Status",type:"select",options:["Active","Inactive"]}]},
  parents: {title:"Parents", group:"People", roles:["admin","teacher"],
    columns:[{key:"name"},{key:"student"},{key:"relation"},{key:"phone"},{key:"email"}],
    fields:[{key:"name",label:"Full name",required:true},{key:"student",label:"Child's name",required:true},{key:"relation",label:"Relation",type:"select",options:["Father","Mother","Guardian"]},{key:"phone",label:"Phone"},{key:"email",label:"Email"}]},
  admissions: {title:"Admissions", group:"People", roles:["admin"],
    columns:[{key:"applicant"},{key:"class"},{key:"date"},{key:"stage",badge:true}],
    fields:[{key:"applicant",label:"Applicant name",required:true},{key:"class",label:"Class applied for",required:true},{key:"date",label:"Application date",type:"date"},{key:"stage",label:"Stage",type:"select",options:["Received","Documents verified","Interview scheduled","Fee pending","Admitted"]}]},
  teachers: {title:"Teachers", group:"People", roles:["admin"],
    columns:[{key:"name"},{key:"subject"},{key:"phone"},{key:"email"},{key:"status",badge:true}],
    fields:[{key:"name",label:"Full name",required:true},{key:"subject",label:"Subject",required:true},{key:"phone",label:"Phone"},{key:"email",label:"Email"},{key:"status",label:"Status",type:"select",options:["Active","On leave"]}]},
  classes: {title:"Classes & Sections", group:"Academics", roles:["admin","teacher"],
    columns:[{key:"name"},{key:"section"},{key:"teacher"},{key:"students"},{key:"room"}],
    fields:[{key:"name",label:"Class name",required:true},{key:"section",label:"Section",required:true},{key:"teacher",label:"Class teacher"},{key:"students",label:"Student count",type:"number"},{key:"room",label:"Room"}]},
  subjects: {title:"Subjects", group:"Academics", roles:["admin","teacher"],
    columns:[{key:"name"},{key:"code"},{key:"classes"}],
    fields:[{key:"name",label:"Subject name",required:true},{key:"code",label:"Code",required:true},{key:"classes",label:"Classes"}]},
  timetable: {title:"Timetable", group:"Academics", roles:["admin","teacher","student","parent"], custom:"timetable"},
  homework: {title:"Homework", group:"Academics", roles:["admin","teacher","student","parent"],
    columns:[{key:"class"},{key:"subject"},{key:"title"},{key:"due"},{key:"status",badge:true}],
    fields:[{key:"class",label:"Class - section",required:true},{key:"subject",label:"Subject",required:true},{key:"title",label:"Assignment title",required:true},{key:"due",label:"Due date",type:"date"},{key:"status",label:"Status",type:"select",options:["Assigned","Checked"]}]},
  attendance: {title:"Student Attendance", group:"Attendance", roles:["admin","teacher"], custom:"attendance"},
  "staff-attendance": {title:"Staff Attendance", group:"Attendance", roles:["admin"], custom:"staffAttendance"},
  exams: {title:"Exams", group:"Exams", roles:["admin","teacher"],
    columns:[{key:"name"},{key:"class"},{key:"start"},{key:"end"},{key:"status",badge:true}],
    fields:[{key:"name",label:"Exam name",required:true},{key:"class",label:"Class(es)",required:true},{key:"start",label:"Start date",type:"date"},{key:"end",label:"End date",type:"date"},{key:"status",label:"Status",type:"select",options:["Scheduled","Completed"]}]},
  results: {title:"Marks & Result Cards", group:"Exams", roles:["admin","teacher","student","parent"], custom:"results"},
  "fee-structures": {title:"Fee Structures", group:"Fees", roles:["admin"],
    columns:[{key:"class"},{key:"tuition"},{key:"transport"},{key:"exam"},{key:"total"}],
    fields:[{key:"class",label:"Class",required:true},{key:"tuition",label:"Tuition fee",type:"number",required:true},{key:"transport",label:"Transport fee",type:"number"},{key:"exam",label:"Exam fee",type:"number"},{key:"total",label:"Total fee",type:"number",required:true}]},
  "fee-challans": {title:"Fee Challans", group:"Fees", roles:["admin","parent"], custom:"challans"},
  "fee-payments": {title:"Fee Payments", group:"Fees", roles:["admin"],
    columns:[{key:"challan"},{key:"student"},{key:"date"},{key:"method"},{key:"amount"}],
    fields:[{key:"challan",label:"Challan number",required:true},{key:"student",label:"Student",required:true},{key:"date",label:"Payment date",type:"date"},{key:"method",label:"Method",type:"select",options:["Cash","Bank transfer","Card"]},{key:"amount",label:"Amount",type:"number",required:true}]},
  scholarships: {title:"Scholarships & Discounts", group:"Fees", roles:["admin"],
    columns:[{key:"student"},{key:"type"},{key:"percent"},{key:"note"}],
    fields:[{key:"student",label:"Student",required:true},{key:"type",label:"Type",required:true},{key:"percent",label:"Discount percent",type:"number"},{key:"note",label:"Note"}]},
  library: {title:"Library Books", group:"Services", roles:["admin","teacher"],
    columns:[{key:"title"},{key:"author"},{key:"copies"},{key:"available"},{key:"shelf"}],
    fields:[{key:"title",label:"Book title",required:true},{key:"author",label:"Author",required:true},{key:"copies",label:"Copies",type:"number",required:true},{key:"available",label:"Available now",type:"number"},{key:"shelf",label:"Shelf"}]},
  transport: {title:"Transport Routes", group:"Services", roles:["admin"],
    columns:[{key:"route"},{key:"vehicle"},{key:"driver"},{key:"stops"},{key:"fare"}],
    fields:[{key:"route",label:"Route name",required:true},{key:"vehicle",label:"Vehicle number",required:true},{key:"driver",label:"Driver"},{key:"stops",label:"Stops",type:"number"},{key:"fare",label:"Monthly fare",type:"number"}]}
};

/* Roles that may create, edit or delete records. Students and parents read only. */
function canEdit(){
  return currentRole === "admin" || currentRole === "teacher";
}

/* Generic CRUD page for a config module. */
function crudPage(key){
  const cfg = MODULES[key];
  const editable = canEdit();
  const view = listView({
    title: cfg.title,
    rows: () => db[key],
    columns: cfg.columns,
    canAdd: editable,
    onAdd: () => formModal("Add — " + cfg.title, cfg.fields, null, data => {
      data.id = nextId(db[key]);
      db[key].push(data);
      saveDB();
      toast("Record added.");
      renderModule(key);
    }),
    rowActions: editable ? (r => [
      el("button", {class:"btn btn-ghost btn-small", text:"Edit", onclick:() => formModal("Edit — " + cfg.title, cfg.fields, r, data => {
        Object.assign(r, data);
        saveDB();
        toast("Record updated.");
        renderModule(key);
      })}),
      el("button", {class:"btn btn-ghost btn-small", text:"Delete", onclick:() => confirmDialog("Delete this record permanently?", () => {
        db[key] = db[key].filter(x => x !== r);
        saveDB();
        toast("Record deleted.");
        renderModule(key);
      })})
    ]) : null
  });
  return view.node;
}

/* Dashboard overview. */
function dashboardPage(role){
  const paid = db.challans.filter(c => c.status === "Paid").length;
  const pending = db.challans.filter(c => c.status !== "Paid");
  const wrap = el("div", {}, [
    kpiGrid([
      {value: db.students.length, label:"Students enrolled"},
      {value: db.teachers.length, label:"Teachers"},
      {value: db.classes.length, label:"Classes"},
      {value: pending.length, label:"Unpaid challans"}
    ]),
    el("div", {class:"card"}, [
      el("h3", {text:"Fee collection this month"}),
      el("p", {text:"Paid challans: " + paid + " of " + db.challans.length + ". Collected amount: Rs " +
        db.payments.reduce((s,p) => s + Number(p.amount || 0), 0).toLocaleString() + "."})
    ]),
    el("div", {class:"card"}, [
      el("h3", {text:"Upcoming"}),
      el("ul", {}, [
        el("li", {text:"Mid Term 2025 starts 25 November."}),
        el("li", {text: db.homework.filter(h => h.status === "Assigned").length + " homework assignments pending review."}),
        el("li", {text: db.admissions.length + " admission applications in progress."})
      ])
    ])
  ]);
  if(role !== "admin" && role !== "teacher"){
    wrap.appendChild(el("div", {class:"card"}, [
      el("h3", {text:"Signed in as " + role}),
      el("p", {text:"You can view the timetable, homework, results and fee challans from the sidebar."})
    ]));
  }
  return wrap;
}

/* Build the page node for a module key, honouring the current role. */
function buildPage(key){
  const cfg = MODULES[key];
  if(!cfg) return el("p", {class:"empty", text:"Module not found."});
  if(!cfg.roles.includes(currentRole)){
    return el("div", {class:"card"}, [el("h3", {text:"Not available"}),
      el("p", {text:"The " + cfg.title + " module is not available to " + currentRole + " accounts."})]);
  }
  if(key === "dashboard") return dashboardPage(currentRole);
  switch(cfg.custom){
    case "timetable": return timetablePage();
    case "attendance": return attendancePage("student");
    case "staffAttendance": return attendancePage("staff");
    case "results": return resultsPage();
    case "challans": return challansPage();
    default: return crudPage(key);
  }
}