/* App shell: role login, navigation, routing. */
let currentRole = null;
let currentModule = "dashboard";

loadDB();

const loginEl = document.getElementById("login");
const appEl = document.getElementById("app");
const navEl = document.getElementById("nav");
const contentEl = document.getElementById("content");
const titleEl = document.getElementById("page-title");
const userInfo = document.getElementById("user-info");

document.getElementById("today-date").textContent =
  new Date().toLocaleDateString(undefined, {weekday:"long", day:"numeric", month:"long", year:"numeric"});

/* --- Login --- */
document.querySelectorAll(".role-btn").forEach(btn => {
  btn.addEventListener("click", () => {
    currentRole = btn.dataset.role;
    localStorage.setItem("sms-role", currentRole);
    enterApp();
  });
});
document.getElementById("logout").addEventListener("click", () => {
  localStorage.removeItem("sms-role");
  currentRole = null;
  appEl.hidden = true;
  loginEl.hidden = false;
});

function enterApp(){
  loginEl.hidden = true;
  appEl.hidden = false;
  userInfo.textContent = "Signed in as " + currentRole;
  buildNav();
  go("dashboard");
}

/* --- Navigation (grouped, role-filtered) --- */
function buildNav(){
  navEl.innerHTML = "";
  const groups = new Map();
  Object.entries(MODULES).forEach(([key, cfg]) => {
    if(!cfg.roles.includes(currentRole)) return;
    const g = cfg.group || "Overview";
    if(!groups.has(g)) groups.set(g, []);
    groups.get(g).push([key, cfg]);
  });
  groups.forEach((items, group) => {
    const section = el("div", {class:"nav-group"});
    section.appendChild(el("p", {class:"nav-group-title", text:group}));
    items.forEach(([key, cfg]) => {
      section.appendChild(el("button", {class:"nav-link", "data-module":key, text:cfg.title,
        onclick:() => { go(key); closeSidebar(); }}));
    });
    navEl.appendChild(section);
  });
}

function go(key){
  currentModule = key;
  document.querySelectorAll(".nav-link").forEach(b =>
    b.classList.toggle("active", b.dataset.module === key));
  titleEl.textContent = MODULES[key] ? MODULES[key].title : "Not found";
  renderModule(key);
  contentEl.focus({preventScroll:true});
}

function renderModule(key){
  contentEl.innerHTML = "";
  contentEl.appendChild(buildPage(key));
}

/* --- Mobile sidebar --- */
const sidebar = document.getElementById("sidebar");
document.getElementById("menu-btn").addEventListener("click", () => sidebar.classList.add("open"));
function closeSidebar(){ sidebar.classList.remove("open"); }
document.addEventListener("click", e => {
  if(sidebar.classList.contains("open") && !sidebar.contains(e.target) && e.target.id !== "menu-btn") closeSidebar();
});

/* Restore previous session */
const savedRole = localStorage.getItem("sms-role");
if(["admin","teacher","student","parent"].includes(savedRole)){
  currentRole = savedRole;
  enterApp();
} else {
  loginEl.hidden = false;
}