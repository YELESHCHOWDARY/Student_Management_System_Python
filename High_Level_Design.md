# High-Level Design (HLD) - Student Management System

## 1. Purpose

A lightweight web application to maintain academic student records. It focuses on simplicity: one Python file, no database server, a modern dashboard UI, and Excel export.

## 2. Scope

**In scope:** add, view, search, filter, sort, edit, delete, export, load demo data, local persistence.
**Out of scope (currently):** authentication, multi-user concurrency, cloud database, bulk import, analytics charts.

## 3. Technology Stack

| Layer | Technology |
|---|---|
| UI / Application framework | Streamlit |
| Data handling | pandas |
| Excel generation | openpyxl (via `pandas.ExcelWriter`) |
| Storage | JSON file (`students.json`) |
| Styling | Custom CSS injected into Streamlit |
| Language | Python 3.9+ |

## 4. System Architecture

```text
+-----------------------------------------------------------+
|                       Web Browser                         |
|        (Dashboard, forms, table, dialogs, download)       |
+-----------------------------+-----------------------------+
                              |  HTTP / WebSocket
                              v
+-----------------------------------------------------------+
|                    Streamlit Server                       |
|                                                           |
|  +----------------+   +------------------+                |
|  | Presentation   |   | Business Logic   |                |
|  | - CSS / layout |   | - validation     |                |
|  | - stat cards   |   | - ID generation  |                |
|  | - styled table |   | - duplicate check|                |
|  | - dialogs      |   | - search/sort    |                |
|  +-------+--------+   +---------+--------+                |
|          |                      |                         |
|          v                      v                         |
|  +---------------------------------------------+          |
|  |   Session State  (ss.students : list[dict]) |          |
|  +----------------------+----------------------+          |
|                         |                                 |
+-------------------------+---------------------------------+
                          | read once / write on change
                          v
                +---------------------+
                |   students.json     |
                |  (local file store) |
                +---------------------+
```

## 5. File Structure

```text
student-management-system/
├── app.py              # Entire application (UI + logic + persistence)
├── students.json       # Auto-created data store
├── requirements.txt    # streamlit, pandas, openpyxl
├── README.md           # Project introduction and usage
├── LOW_LEVEL_DESIGN.md # Line-by-line documentation
└── HIGH_LEVEL_DESIGN.md# This document
```

## 6. Logical Modules (inside `app.py`)

| # | Module | Responsibility |
|---|---|---|
| 1 | Configuration | Constants: file path, columns, courses, sort options, sample data, cell styles |
| 2 | Page setup and styling | `set_page_config`, injected CSS |
| 3 | State and persistence | Session state loading, `save()` |
| 4 | Business helpers | `exists()`, `add()`, `now()` |
| 5 | UI helpers | `gpa_style()`, `stat()` |
| 6 | Dialogs | `edit_dialog()`, `delete_dialog()` |
| 7 | Header | Branding, Load Samples, Export Excel |
| 8 | Dashboard | Total students and top course cards |
| 9 | Registration form | Validated add form |
| 10 | Records view | Search, filter, sort, styled table, row selection, Edit / Delete |

## 7. Functions Overview

| Function | Purpose |
|---|---|
| `now()` | Returns the current timestamp string |
| `save()` | Persists all records to `students.json` |
| `exists(name, course)` | Detects duplicate name + course |
| `add(name, age, course, gpa)` | Creates a record with a unique ID and timestamps |
| `gpa_style(v)` | Returns CSS colour for a GPA band |
| `stat(...)` | Builds HTML for a dashboard card |
| `edit_dialog(s)` | Pop-up to update a record |
| `delete_dialog(s)` | Pop-up to confirm deletion |

## 8. Data Design

**Entity: Student** (stored as a JSON array of objects)

| Field | Type | Notes |
|---|---|---|
| id | string | `STU-<year>-<1000..9999>`, unique |
| name | string | Required |
| age | int | 5-100 |
| course | string | Required; preset or custom |
| gpa | float | 0-10, 2 decimals |
| created_at | datetime string | Set on creation |
| updated_at | datetime string | Updated on edit |

**GPA colour bands:** >= 8.5 green, >= 7 indigo, >= 5 amber, < 5 red.

## 9. Project Workflow

```text
                +------------------+
                |  User opens app  |
                +--------+---------+
                         |
                         v
          +--------------------------------+
          | Load students.json into session|
          +---------------+----------------+
                          |
                          v
           +-----------------------------+
           |  Render dashboard + table   |
           +--+--------+--------+-----+--+
              |        |        |     |
              v        v        v     v
          Register  Search/   Select  Export /
          student   Filter/   a row   Load samples
              |     Sort        |        |
              v        |        v        v
        Validate &     |   Edit or    Download .xlsx /
        add record     |   Delete     insert demo data
              |        |   dialog
              v        |        |
        Save to JSON   |        v
              |        |   Save to JSON
              +--------+--------+
                       |
                       v
                  st.rerun()  -> page refreshes
```

### 9.1 Add Student

1. User fills the form and submits.
2. System checks required fields.
3. System checks duplicate (name + course).
4. A unique ID and timestamps are generated.
5. Record is placed at the top of the list, saved, and the page refreshes.

### 9.2 Search, Filter and Sort

1. Text query filters on ID, name or course (case-insensitive).
2. Course dropdown narrows by exact course.
3. Sort option orders the result.
4. Counter shows "Showing X of Y records".

### 9.3 Edit / Delete

1. User selects a table row.
2. Edit and Delete buttons appear.
3. A modal dialog collects changes or confirmation.
4. Data is updated in memory, saved to JSON, and the page reruns.

### 9.4 Export

1. Current records are converted to a DataFrame.
2. An Excel workbook is generated in memory with auto-sized columns.
3. The browser downloads `students_export.xlsx`.

## 10. Key Design Decisions

| Decision | Reason |
|---|---|
| Single-file app | Easy to read, run and share for academic use |
| JSON storage | No installation or configuration needed |
| `st.session_state` as working copy | Survives Streamlit's rerun-on-every-interaction model |
| Random unique IDs | Avoids exposing the creation order and prevents collisions |
| Dialogs for edit/delete | Keeps the main page uncluttered and protects against accidental deletion |
| Custom CSS | Gives a polished dashboard look beyond default Streamlit |

## 11. Non-Functional Considerations

| Area | Current state |
|---|---|
| Performance | Fine for hundreds to a few thousand records |
| Scalability | Limited by single JSON file and in-memory list |
| Security | No authentication; user text is HTML-escaped in stat cards |
| Reliability | Data saved after every change; no backup or locking |
| Usability | Responsive wide layout, inline validation messages, empty-state hints |
| Maintainability | Compact code with small helper functions |

## 12. Risks and Limitations

- Concurrent sessions can overwrite each other's changes.
- Only 9,000 IDs per year are possible.
- Duplicate check is not applied during edit.
- No audit history for changes.

## 13. Future Enhancements

- Move storage to SQLite / PostgreSQL / MongoDB
- Add login and role-based permissions
- Import students from CSV / Excel
- Charts for GPA distribution and course enrollment
- Pagination and server-side filtering for large data
- Deployment on Streamlit Community Cloud or Docker
