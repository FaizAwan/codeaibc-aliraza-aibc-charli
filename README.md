# Horizon International School — School Management System (front end)

A complete school-management front end built with **only HTML, CSS and JavaScript** — no framework, no server, no build step. Open `index.html` by double-clicking it and everything works.

## What it does
Runs a school end to end, demo-style, for four user roles:

- **Admin** — full access to every module
- **Teacher** — people, academics, attendance, homework, exams, marks
- **Student / Parent** — read-only timetable, homework, results, fee challans

## Modules (18)
Students · Parents · Admissions · Classes & Sections · Subjects · Teachers · Timetable · Student Attendance · Staff Attendance · Homework · Exams · Marks & Result Cards · Fee Structures · Fee Challans · Fee Payments · Scholarships & Discounts · Library Books · Transport Routes — plus a Dashboard with KPIs computed from the data.

## Features
- Role picker login (no password — demo accounts), session remembered per browser
- Dark-green sidebar design with grouped, role-filtered navigation
- Searchable tables in every module
- Add / edit / delete records with modal forms and a confirm dialog before deleting
- Attendance marking (present / absent / late) saved per day, per person
- Challan generation and "Mark paid", which automatically creates a payment record
- Result cards with percentage and grade (A–F)
- Toasts, mobile drawer sidebar, keyboard focus states, reduced-motion support

## How to run
1. Double-click `index.html` (or press Preview in the studio).
2. Pick a role on the login screen.
3. Explore the sidebar; try adding a student, marking attendance, generating a challan.

## Where the data lives
All records are demo data stored in `localStorage` under the key `sms-db-v1`, so edits survive page reloads **in this browser only**. There is no server and no database — this is a front-end simulation.

To reset the demo data, open the browser console and run:
```js
resetDB()
```

## Folder structure
```
index.html        — app shell, login screen, loads all scripts
css/style.css     — design system (tokens, components, responsive rules)
js/data.js        — demo database + localStorage load/save helpers
js/ui.js          — DOM helpers, tables, modals, toasts, badges, KPIs
js/modules.js     — module registry (roles, columns, form fields), generic CRUD, dashboard
js/views.js       — custom views: timetable, attendance, results, challans
js/app.js         — login, navigation, routing, mobile sidebar
```

## Notes
- All links and paths are relative, so the site also works when published inside a sub-folder.
- The demo numbers are clearly sample data, not real school figures.
- If you later want a real backend, the module registry in `js/modules.js` is the single place to swap demo data for API calls.