# Low-Level Design (LLD) - Student Management System

This document explains the source file **statement by statement**. Sections follow the order of the code. Each table row quotes a statement (or a group of closely related lines) and explains what it does and why.

---

## 1. Execution Model (read this first)

Streamlit **re-runs the entire script from top to bottom** every time the user interacts with a widget (click, typing, selecting a row). Because of this:

- Anything that must survive between runs is kept in `st.session_state` (`ss`).
- `st.rerun()` is called after a data change so the page redraws with fresh data.
- `st.rerun()` works by raising an internal exception, so code after it in the same branch does **not** execute.

---

## 2. Imports

| Code | Explanation |
|---|---|
| `import json, random` | `json` reads/writes the data file. `random` picks a random student ID. |
| `from collections import Counter` | Counts occurrences; used to find the most popular course. |
| `from datetime import datetime` | Current date/time for timestamps and the ID year. |
| `from html import escape` | Escapes `<`, `>`, `&` so user text cannot inject HTML into the stat card. |
| `from io import BytesIO` | In-memory binary buffer to build the Excel file without touching disk. |
| `from pathlib import Path` | Object-oriented file paths. |
| `import pandas as pd` | DataFrame for display, filtering, sorting, styling and Excel export. |
| `import streamlit as st` | The UI framework. |

---

## 3. Constants and Configuration

| Code | Explanation |
|---|---|
| `DB = Path(__file__).parent / "students.json"` | Path of the data file, placed in the same folder as the script (independent of the working directory). |
| `COLS = ["id", "name", "age", "course", "gpa", "created_at", "updated_at"]` | Fixed column order for the DataFrame; guarantees the table/Excel have these columns even when there are zero students. |
| `COURSES = [...]` | Five preset course names shown in the course dropdown. Index positions are reused by `SAMPLES`. |
| `SORTS = {label: (column, ascending)}` | Maps each sort-dropdown label to the DataFrame column and sort direction. `("created_at", False)` = newest first. |
| `SAMPLES = [(name, age, course, gpa), ...]` | Five demo students. `COURSES[0]`, `[1]`, `[2]`, `[4]` are reused so sample courses always match preset courses. |
| `CELL = {"id": "...", "course": "...", "name": "..."}` | CSS strings applied to the ID, course and name columns of the table (ID in monospace grey, course in indigo pill-like background, name in bold). |
| `now = lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S")` | One-line function returning the current timestamp as text. |

---

## 4. Page Configuration

| Code | Explanation |
|---|---|
| `st.set_page_config(page_title=..., page_icon="🎓", layout="wide")` | Sets browser tab title, icon and wide layout. Must be the **first** Streamlit call in the script. |

---

## 5. Custom CSS (`st.markdown("""<style>...""", unsafe_allow_html=True)`)

`unsafe_allow_html=True` allows the raw `<style>` block to be rendered. Each rule:

| Selector | Purpose |
|---|---|
| `.block-container{max-width:1280px;padding-top:1.5rem}` | Limits content width to 1280 px and trims the top gap. |
| `header[data-testid=stHeader]{background:transparent}` | Makes Streamlit's top bar blend into the page. |
| `.brand{display:flex;align-items:center;gap:12px}` | Lays out logo and title side by side. |
| `.logo{...}` | 44x44 rounded indigo square holding the 🎓 emoji. |
| `.brand h1{...}` | Title style: 20 px, bold, dark, no margins. |
| `.brand p{...}` | Subtitle style: small grey text. |
| `.stat{...}` | Dashboard card: fixed 112 px height, white background, border, rounded corners, flex row with text on the left and icon on the right, soft shadow. `box-sizing:border-box;width:100%` make both cards equal width. |
| `.stat>div:first-child{min-width:0}` | Lets the text block shrink so long values can be truncated with an ellipsis. |
| `.stat .l` | Label: small uppercase grey text. |
| `.stat .v` | Value: large bold text, single line with `text-overflow:ellipsis` for long course names. |
| `.stat .s` | Sub-text under the value. |
| `.stat .i` | 48x48 rounded icon box that never shrinks (`flex-shrink:0`). |
| `[data-testid=stForm]{...}` | Styles the add-student form as a white card. |
| `.stTextInput input, .stNumberInput input, [data-baseweb=select]>div{border-radius:12px}` | Rounds all inputs and select boxes. |
| `.stButton>button, .stFormSubmitButton>button, .stDownloadButton>button{...}` | Rounds all buttons and makes text semi-bold. |
| `.st-key-samples button{...}` | Styles the button created with `key="samples"` (grey). Streamlit adds the class `st-key-<key>` to keyed widgets. |
| `.st-key-export button{...}` + `:hover` + `:disabled` | Green Export button, darker on hover, pale green when disabled (no data). |
| `.st-key-delete button{...}` + `:hover` | Soft-red Delete button that turns solid red on hover. |
| `[data-testid=stDataFrame] [data-testid=stElementToolbar]{display:none!important}` | Hides the dataframe's download/search/fullscreen toolbar. |
| `[data-testid=stNumberInputStepUp], [data-testid=stNumberInputStepDown]{display:none}` | Hides the +/- stepper buttons on number inputs. |

---

## 6. Session State and Persistence

| Code | Explanation |
|---|---|
| `ss = st.session_state` | Short alias used throughout. |
| `if "students" not in ss:` | Runs only once per browser session (first load). |
| `ss.students = json.loads(DB.read_text(encoding="utf-8")) if DB.exists() else []` | Loads the list of student dictionaries from disk, or starts with an empty list if the file does not exist yet. |

---

## 7. Helper Functions

### 7.1 `save()`

```python
def save():
    DB.write_text(json.dumps(ss.students, indent=2, ensure_ascii=False), encoding="utf-8")
```

| Part | Explanation |
|---|---|
| `json.dumps(ss.students, ...)` | Serialises the list to JSON text. |
| `indent=2` | Human-readable formatting. |
| `ensure_ascii=False` | Keeps non-English characters as-is instead of `\uXXXX` escapes. |
| `DB.write_text(..., encoding="utf-8")` | Overwrites the file with the new content. |

### 7.2 `exists(name, course)`

```python
def exists(name, course):
    return any(s["name"].lower() == name.lower() and s["course"].lower() == course.lower() for s in ss.students)
```

Returns `True` if any stored student has the same name **and** the same course, comparing in lower case. `any(...)` stops at the first match.

### 7.3 `add(name, age, course, gpa)`

| Code | Explanation |
|---|---|
| `year, used = datetime.now().year, {s["id"] for s in ss.students}` | Current year for the ID prefix; a **set** of IDs already in use (fast membership test). |
| `free = [i for n in range(1000, 10000) if (i := f"STU-{year}-{n}") not in used]` | Builds every possible ID `STU-<year>-1000` ... `9999`. The walrus operator `:=` assigns each candidate to `i`, and only unused ones are kept. |
| `t = now()` | One timestamp reused for both `created_at` and `updated_at`. |
| `ss.students.insert(0, dict(id=random.choice(free), name=name, age=int(age), course=course, gpa=round(gpa, 2), created_at=t, updated_at=t))` | Picks a random free ID, builds the record (age cast to int because `number_input` may return float, GPA rounded to 2 decimals) and inserts it at the **start** of the list so new records appear first. |

> If all 9,000 IDs for a year are used, `random.choice(free)` raises `IndexError`.

### 7.4 `gpa_style(v)`

| Code | Explanation |
|---|---|
| `bg, fg = (("#ecfdf5", "#047857") if v >= 8.5 else ("#eef2ff", "#4338ca") if v >= 7 else ("#fffbeb", "#b45309") if v >= 5 else ("#fff1f2", "#be123c"))` | Chained conditional expression choosing (background, text) colours: green >= 8.5, indigo >= 7, amber >= 5, red otherwise. |
| `return f"background:{bg};color:{fg};font-weight:700"` | Returns a CSS string; pandas Styler applies it to each GPA cell. |

### 7.5 `stat(label, value, sub, icon, bg)`

Builds the HTML for one dashboard card and returns it as a string.

| Part | Explanation |
|---|---|
| `<div class="stat">` | Card container (styled by CSS above). |
| `<div class="l">{label}</div>` | Small heading. |
| `<div class="v">{escape(str(value))}</div>` | Main value, HTML-escaped for safety (course names are user-entered). |
| `<div class="s">{sub}</div>` | Sub-text (generated by the app, not escaped). |
| `<div class="i" style="background:{bg}">{icon}</div>` | Icon tile with the given background colour. |

---

## 8. Dialog Functions

`@st.dialog("title")` turns a function into a modal pop-up. Widgets inside it do not trigger a full-page rerun until `st.rerun()` is called.

### 8.1 `edit_dialog(s)`

| Code | Explanation |
|---|---|
| `@st.dialog("Update Student Record")` | Registers the function as a dialog with this title. |
| `def edit_dialog(s):` | `s` is the **actual dictionary** stored in `ss.students` (not a copy). |
| `st.caption(s["id"])` | Shows the (non-editable) student ID. |
| `name = st.text_input("Full Name", s["name"])` | Text box pre-filled with the current name. |
| `c1, c2 = st.columns(2)` | Two side-by-side columns. |
| `age = c1.number_input("Age (5-100)", 5, 100, s["age"])` | Integer input, min 5, max 100, default current age. |
| `gpa = c2.number_input("GPA (0-10)", 0.0, 10.0, float(s["gpa"]), 0.01)` | Float input, step 0.01, default current GPA. |
| `course = st.text_input("Course / Program", s["course"])` | Free-text course field. |
| `if st.button("Save Changes", type="primary"):` | Runs the block when clicked. |
| `if not name.strip() or not course.strip(): return st.error(...)` | Rejects empty/whitespace-only values, shows an error and exits the function. |
| `s.update(name=name.strip(), age=int(age), gpa=round(gpa, 2), course=course.strip(), updated_at=now())` | Modifies the stored dictionary in place; only `updated_at` is refreshed (`created_at` and `id` stay). |
| `save()` | Writes the change to `students.json`. |
| `st.rerun()` | Closes the dialog and refreshes the page. |

### 8.2 `delete_dialog(s)`

| Code | Explanation |
|---|---|
| `st.write(f"Delete **{s['name']}** ({s['id']})? This cannot be undone.")` | Confirmation message with the student's name and ID in bold. |
| `if st.button("Delete Record", type="primary"):` | Executes on confirm. |
| `ss.students.remove(s)` | Removes the dictionary from the list (matched by equality). |
| `save()` / `st.rerun()` | Persist and refresh. |

---

## 9. Page Header

| Code | Explanation |
|---|---|
| `h1, h2, h3 = st.columns([6, 1.3, 1.3], vertical_alignment="center")` | Three columns in a 6 : 1.3 : 1.3 ratio, vertically centred. Left holds the brand, the others hold buttons. |
| `h1.markdown('<div class="brand">...</div>', unsafe_allow_html=True)` | Renders logo, title *Student Management System* and subtitle *Academic Records Portal*. |
| `if h2.button("Load Samples", key="samples", width="stretch"):` | Full-width button; `key="samples"` creates the CSS class `st-key-samples`. |
| `new = [x for x in SAMPLES if not exists(x[0], x[2])]` | Keeps only sample students not already present (name = `x[0]`, course = `x[2]`). |
| `for x in new: add(*x)` | Adds each; `*x` unpacks `(name, age, course, gpa)` into the arguments. |
| `if new: save(); st.rerun()` | If something was added, persist and refresh. |
| `st.warning("Sample records are already loaded.")` | Reached only when `new` is empty (otherwise `rerun` stopped the script). |

---

## 10. Excel Export

| Code | Explanation |
|---|---|
| `df = pd.DataFrame(ss.students, columns=COLS)` | Converts the list of dicts into a DataFrame with fixed columns. This `df` is used by the rest of the page. |
| `buf = BytesIO()` | In-memory file. |
| `with pd.ExcelWriter(buf, engine="openpyxl") as w:` | Opens an Excel writer targeting the buffer. |
| `df.to_excel(w, index=False, sheet_name="Students")` | Writes the table into sheet *Students* without the index column. |
| `for c in w.sheets["Students"].columns:` | Iterates over every column of the worksheet (each `c` is a tuple of cells). |
| `w.sheets["Students"].column_dimensions[c[0].column_letter].width = max(max(len(str(x.value or "")) for x in c) + 3, 12)` | Sets width to the longest cell text in that column + 3 characters, with a minimum of 12. `x.value or ""` avoids `None`. |
| `h3.download_button("Export Excel", buf.getvalue(), "students_export.xlsx", key="export", disabled=df.empty, width="stretch")` | Download button supplying the bytes and filename; disabled when there are no records. |

---

## 11. Dashboard Statistics

| Code | Explanation |
|---|---|
| `top = Counter(df["course"]).most_common(1)` | List with one `(course, count)` tuple, or an empty list when there is no data. |
| `m1, m2 = st.columns(2)` | Two equal-width columns for the two cards. |
| `m1.markdown(stat("Total Students", len(df), "Active enrolled records", "👥", "#eef2ff"), unsafe_allow_html=True)` | Total-students card. |
| `m2.markdown(stat("Top Course", top[0][0] if top else "—", f"{top[0][1]} student{'s' * (top[0][1] > 1)} enrolled" if top else "No enrollments yet", "✨", "#fffbeb"), unsafe_allow_html=True)` | Top-course card. `'s' * (count > 1)` appends "s" only when the count is greater than 1 (`True * 's'` = `'s'`, `False * 's'` = `''`). |
| `st.write("")` | Adds a small vertical gap. |

---

## 12. Main Layout

| Code | Explanation |
|---|---|
| `left, right = st.columns([4, 8], gap="large")` | Two-panel layout: form on the left (1/3), table on the right (2/3). |

### 12.1 Add Student Form

| Code | Explanation |
|---|---|
| `with left, st.form("add", clear_on_submit=True):` | Enters the left column **and** a form together. In a form, widgets do not trigger reruns until submit; `clear_on_submit=True` empties the fields after a successful submit. |
| `st.subheader("Register New Student")` | Form heading. |
| `name = st.text_input("Full Name *", placeholder=...)` | Name field. |
| `c1, c2 = st.columns(2)` | Age and GPA side by side. |
| `age = c1.number_input("Age (5-100) *", 5, 100, None, placeholder=...)` | `value=None` leaves it blank until the user types (returns `None` if empty). |
| `gpa = c2.number_input("GPA (0-10) *", 0.0, 10.0, None, 0.01, placeholder=...)` | Same idea with step 0.01. |
| `course = st.selectbox("Course / Program *", COURSES, index=None, accept_new_options=True, placeholder=...)` | Dropdown with no initial choice; the user can pick a preset or type a new course. |
| `if st.form_submit_button("＋ Add Student Record", type="primary", width="stretch"):` | Submit button; block runs on click. |
| `if not name.strip() or not course or age is None or gpa is None:` | Required-field validation. |
| `elif exists(name.strip(), course.strip()):` | Duplicate check. |
| `else: add(...); save(); st.rerun()` | Create the record, persist, refresh. |

### 12.2 Records Panel

| Code | Explanation |
|---|---|
| `with right:` | Everything below is drawn in the right column. |
| `st.subheader("Enrolled Students")` | Section heading. |
| `f1, f2, f3 = st.columns([3, 2, 2])` | Search, course filter and sort controls in one row. |
| `q = f1.text_input("Search", placeholder="🔍 ...", label_visibility="collapsed")` | Search box with its label hidden. |
| `course_f = f2.selectbox("Course", ["All Courses"] + sorted(df["course"].unique()), label_visibility="collapsed")` | Filter list: *All Courses* plus the alphabetically sorted unique courses present in the data. |
| `sort_by = f3.selectbox("Sort", list(SORTS), label_visibility="collapsed")` | Sort options taken from the `SORTS` keys. |
| `view = df` | Start with the whole table. |
| `if q: view = view[view[["id","name","course"]].apply(lambda c: c.str.contains(q.strip(), case=False, regex=False)).any(axis=1)]` | For each of the three columns, test if the text contains the query (case-insensitive, plain text, not regex); keep rows where **any** column matches. |
| `if course_f != "All Courses": view = view[view["course"] == course_f]` | Exact course filter. |
| `view = view.sort_values(SORTS[sort_by][0], ascending=SORTS[sort_by][1], kind="stable")` | Sorts by the chosen column/direction; `stable` keeps the original order of ties. |
| `st.caption(f"Showing {len(view)} of {len(df)} record{'s' * (len(df) != 1)}")` | Result counter with correct pluralisation. |
| `if view.empty: st.info("No student records found...")` | Empty-state message. |
| `styled = view.style.map(gpa_style, subset=["gpa"]).format({"gpa": "{:.2f}"})` | Pandas Styler: colour the GPA cells and show two decimals. |
| `for col, css in CELL.items(): styled = styled.map(lambda _, css=css: css, subset=[col])` | Applies the fixed style from `CELL` to every cell in the column. `css=css` binds the current value (avoids the late-binding closure bug). |
| `rows = st.dataframe(styled, hide_index=True, width="stretch", on_select="rerun", selection_mode="single-row").selection.rows` | Shows the table; clicking a row triggers a rerun and the selected **row positions** are returned. |
| `if rows and rows[0] < len(view):` | A row is selected and the index is valid for the current view (protects against stale selection after filtering). |
| `student = next(s for s in ss.students if s["id"] == view.iloc[rows[0]]["id"])` | Maps the selected row to the real dictionary by unique ID. |
| `b1, b2, _ = st.columns([1, 1, 4])` | Two small button columns and a spacer. |
| `if b1.button("✏️ Edit", key="edit", width="stretch"): edit_dialog(student)` | Opens the edit pop-up. |
| `if b2.button("🗑️ Delete", key="delete", width="stretch"): delete_dialog(student)` | Opens the delete confirmation. |
| `else: st.caption("Select a row to edit or delete it.")` | Hint shown when nothing is selected. |

---

## 13. Function Reference

| Function | Inputs | Output / Effect |
|---|---|---|
| `now()` | none | Timestamp string |
| `save()` | none | Writes `ss.students` to `students.json` |
| `exists(name, course)` | two strings | `bool` duplicate check |
| `add(name, age, course, gpa)` | name, age, course, GPA | Inserts a new record at index 0 |
| `gpa_style(v)` | GPA number | CSS string |
| `stat(label, value, sub, icon, bg)` | strings | HTML string for a card |
| `edit_dialog(s)` | student dict | Modal; updates dict in place |
| `delete_dialog(s)` | student dict | Modal; removes dict from list |

---

## 14. Control Flow Summary

```text
Script start
  -> imports, constants
  -> set_page_config
  -> inject CSS
  -> load students into session_state (first run only)
  -> define helpers and dialogs
  -> header (Load Samples button)
  -> build DataFrame + Excel buffer + Export button
  -> stat cards
  -> left: add form      right: search / filter / sort / table / edit / delete
Any interaction -> whole script re-runs from the top
```

---

## 15. Edge Cases and Known Limitations

| Case | Current behaviour |
|---|---|
| No data file | Starts with an empty list; file is created on first save |
| Empty database | Export disabled; stat cards show 0 and "—" |
| Same name, different course | Allowed |
| Duplicate name + course via edit | **Not** checked |
| All 9,000 IDs for a year used | `IndexError` in `add()` |
| Two browser sessions open at once | Each holds its own copy in memory; saving overwrites the file (last write wins) |
| `sub` text in `stat()` | Not escaped (safe today because it is app-generated) |
| Course filter list | Built from existing data only |
| Streamlit version | Needs a recent release for `width="stretch"` and `accept_new_options` |
