/* Demo database — persisted in localStorage under "sms-db-v1". */
const DEMO_DB = {
  students: [
    {id:1, name:"Aisha Khan", class:"Grade 6 - A", roll:"06A-01", guardian:"Rashid Khan", phone:"0300-1112201", status:"Active"},
    {id:2, name:"Bilal Ahmed", class:"Grade 6 - A", roll:"06A-02", guardian:"Sana Ahmed", phone:"0300-1112202", status:"Active"},
    {id:3, name:"Fatima Noor", class:"Grade 7 - B", roll:"07B-01", guardian:"Imran Noor", phone:"0300-1112203", status:"Active"},
    {id:4, name:"Hamza Tariq", class:"Grade 8 - A", roll:"08A-01", guardian:"Tariq Mehmood", phone:"0300-1112204", status:"Active"},
    {id:5, name:"Zara Sheikh", class:"Grade 8 - A", roll:"08A-02", guardian:"Nadia Sheikh", phone:"0300-1112205", status:"Inactive"},
    {id:6, name:"Usman Raza", class:"Grade 7 - B", roll:"07B-02", guardian:"Ali Raza", phone:"0300-1112206", status:"Active"}
  ],
  parents: [
    {id:1, name:"Rashid Khan", student:"Aisha Khan", relation:"Father", phone:"0300-1112201", email:"rashid@example.com"},
    {id:2, name:"Sana Ahmed", student:"Bilal Ahmed", relation:"Mother", phone:"0300-1112202", email:"sana@example.com"},
    {id:3, name:"Imran Noor", student:"Fatima Noor", relation:"Father", phone:"0300-1112203", email:"imran@example.com"}
  ],
  admissions: [
    {id:1, applicant:"Maryam Aslam", class:"Grade 1", date:"2025-11-02", stage:"Interview scheduled"},
    {id:2, applicant:"Daniyal Iqbal", class:"Grade 3", date:"2025-11-05", stage:"Documents verified"},
    {id:3, applicant:"Noor Hassan", class:"Grade 6", date:"2025-11-08", stage:"Fee pending"}
  ],
  classes: [
    {id:1, name:"Grade 6", section:"A", teacher:"Ms. Farah Iqbal", students:2, room:"12"},
    {id:2, name:"Grade 7", section:"B", teacher:"Mr. Adeel Shah", students:2, room:"14"},
    {id:3, name:"Grade 8", section:"A", teacher:"Ms. Hina Baig", students:2, room:"16"}
  ],
  subjects: [
    {id:1, name:"Mathematics", code:"MTH", classes:"Grade 6-8"},
    {id:2, name:"English", code:"ENG", classes:"Grade 6-8"},
    {id:3, name:"Science", code:"SCI", classes:"Grade 6-8"},
    {id:4, name:"Islamiat", code:"ISL", classes:"Grade 6-8"}
  ],
  teachers: [
    {id:1, name:"Ms. Farah Iqbal", subject:"Mathematics", phone:"0321-500101", email:"farah@example.com", status:"Active"},
    {id:2, name:"Mr. Adeel Shah", subject:"Science", phone:"0321-500102", email:"adeel@example.com", status:"Active"},
    {id:3, name:"Ms. Hina Baig", subject:"English", phone:"0321-500103", email:"hina@example.com", status:"On leave"}
  ],
  homework: [
    {id:1, class:"Grade 6 - A", subject:"Mathematics", title:"Fractions worksheet", due:"2025-11-20", status:"Assigned"},
    {id:2, class:"Grade 7 - B", subject:"Science", title:"Plant cell diagram", due:"2025-11-19", status:"Assigned"},
    {id:3, class:"Grade 8 - A", subject:"English", title:"Essay: my hero", due:"2025-11-18", status:"Checked"}
  ],
  exams: [
    {id:1, name:"Mid Term 2025", class:"All classes", start:"2025-11-25", end:"2025-12-02", status:"Scheduled"},
    {id:2, name:"Quarterly Test", class:"Grade 6-7", start:"2025-10-10", end:"2025-10-12", status:"Completed"}
  ],
  marks: [
    {id:1, student:"Aisha Khan", exam:"Mid Term 2025", subject:"Mathematics", total:75, obtained:68},
    {id:2, student:"Aisha Khan", exam:"Mid Term 2025", subject:"English", total:75, obtained:61},
    {id:3, student:"Bilal Ahmed", exam:"Mid Term 2025", subject:"Mathematics", total:75, obtained:52},
    {id:4, student:"Fatima Noor", exam:"Mid Term 2025", subject:"Science", total:75, obtained:70}
  ],
  feeStructures: [
    {id:1, class:"Grade 6", tuition:4500, transport:2500, exam:500, total:7500},
    {id:2, class:"Grade 7", tuition:4800, transport:2500, exam:500, total:7800},
    {id:3, class:"Grade 8", tuition:5000, transport:2500, exam:500, total:8000}
  ],
  challans: [
    {id:1001, student:"Aisha Khan", month:"November", amount:7500, status:"Paid"},
    {id:1002, student:"Bilal Ahmed", month:"November", amount:7500, status:"Pending"},
    {id:1003, student:"Fatima Noor", month:"November", amount:7800, status:"Overdue"},
    {id:1004, student:"Usman Raza", month:"November", amount:7800, status:"Paid"}
  ],
  payments: [
    {id:1, challan:"1001", student:"Aisha Khan", date:"2025-11-05", method:"Bank transfer", amount:7500},
    {id:2, challan:"1004", student:"Usman Raza", date:"2025-11-06", method:"Cash", amount:7800}
  ],
  scholarships: [
    {id:1, student:"Fatima Noor", type:"Merit scholarship", percent:25, note:"Top position in Grade 7"},
    {id:2, student:"Usman Raza", type:"Sibling discount", percent:10, note:"Two siblings enrolled"}
  ],
  books: [
    {id:1, title:"Oxford Mathematics 6", author:"R. Ali", copies:12, available:8, shelf:"A1"},
    {id:2, title:"Treasury of Poems", author:"S. Malik", copies:6, available:6, shelf:"B2"},
    {id:3, title:"Basic Physics", author:"K. Din", copies:9, available:3, shelf:"C1"}
  ],
  routes: [
    {id:1, route:"Route 1 — North", vehicle:"LEH-4521", driver:"Ghulam Abbas", stops:"8", fare:2500},
    {id:2, route:"Route 2 — South", vehicle:"LEH-7789", driver:"Nasir Javed", stops:"6", fare:2500}
  ],
  attendance: [],       // {id, date, person, kind:"student"|"staff", status:"present|absent|late"}
  staffAttendance: []
};

const DB_KEY = "sms-db-v1";
let db;

function loadDB(){
  try{
    const raw = localStorage.getItem(DB_KEY);
    db = raw ? JSON.parse(raw) : JSON.parse(JSON.stringify(DEMO_DB));
  }catch(e){ db = JSON.parse(JSON.stringify(DEMO_DB)); }
  if(!db.attendance) db.attendance = [];
  if(!db.staffAttendance) db.staffAttendance = [];
  saveDB();
}
function saveDB(){
  try{ localStorage.setItem(DB_KEY, JSON.stringify(db)); }
  catch(e){ /* storage full or blocked — app keeps working in memory */ }
}
function nextId(list){ return list.reduce((m,r)=>Math.max(m, Number(r.id)||0), 0) + 1; }
function resetDB(){ localStorage.removeItem(DB_KEY); loadDB(); }