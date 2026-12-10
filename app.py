import json, random
from collections import Counter
from datetime import datetime
from html import escape
from io import BytesIO
from pathlib import Path
import pandas as pd
import streamlit as st
DB = Path(__file__).parent / "students.json"
COLS = ["id", "name", "age", "course", "gpa", "created_at", "updated_at"]
COURSES = ["B.Tech Computer Science", "Data Science & AI", "Electronics & Communication",
           "Mechanical Engineering", "Business Administration"]
SORTS = {"Newest Added": ("created_at", False), "Oldest Added": ("created_at", True),
         "Name (A–Z)": ("name", True), "Name (Z–A)": ("name", False),
         "GPA (High to Low)": ("gpa", False), "GPA (Low to High)": ("gpa", True)}
SAMPLES = [("Aarav Sharma", 20, COURSES[0], 9.15), ("Ananya Reddy", 21, COURSES[1], 9.42),
           ("Rohan Verma", 19, COURSES[0], 7.85), ("Meera Nair", 22, COURSES[2], 8.6),
           ("Kabir Mehta", 20, COURSES[4], 6.9)]
CELL = {"id": "background:#f1f5f9;color:#334155;font-weight:600;font-family:monospace",
        "course": "background:#eef2ff;color:#4338ca;font-weight:500",
        "name": "font-weight:600;color:#0f172a"}
now = lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S")
st.set_page_config(page_title="Student Management System", page_icon="🎓", layout="wide")
st.markdown("""<style>
.block-container{max-width:1280px;padding-top:1.5rem}
header[data-testid=stHeader]{background:transparent}
.brand{display:flex;align-items:center;gap:12px}
.logo{width:44px;height:44px;border-radius:12px;background:#4f46e5;display:flex;align-items:center;justify-content:center;font-size:22px}
.brand h1{font-size:20px;font-weight:700;color:#0f172a;margin:0;padding:0;line-height:1.2}
.brand p{font-size:12px;color:#64748b;margin:0}
.stat{box-sizing:border-box;width:100%;height:112px;background:#fff;border:1px solid #e2e8f0;border-radius:16px;
  padding:0 20px;display:flex;align-items:center;justify-content:space-between;gap:12px;box-shadow:0 1px 2px rgba(0,0,0,.06)}
.stat>div:first-child{min-width:0}
.stat .l{font-size:12px;font-weight:600;text-transform:uppercase;letter-spacing:.05em;color:#94a3b8}
.stat .v{font-size:26px;font-weight:700;color:#0f172a;line-height:1.3;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.stat .s{font-size:12px;color:#64748b}
.stat .i{width:48px;height:48px;border-radius:12px;display:flex;align-items:center;justify-content:center;font-size:22px;flex-shrink:0}
[data-testid=stForm]{background:#fff;border:1px solid #e2e8f0;border-radius:16px;padding:24px;box-shadow:0 1px 2px rgba(0,0,0,.06)}
.stTextInput input,.stNumberInput input,[data-baseweb=select]>div{border-radius:12px}
.stButton>button,.stFormSubmitButton>button,.stDownloadButton>button{border-radius:12px;font-weight:600}
.st-key-samples button{background:#f1f5f9;color:#334155;border:none}
.st-key-export button{background:#059669;color:#fff;border:none}
.st-key-export button:hover{background:#047857;color:#fff}
.st-key-export button:disabled{background:#a7f3d0;color:#fff}
.st-key-delete button{background:#fff1f2;color:#be123c;border:1px solid #fecdd3}
.st-key-delete button:hover{background:#e11d48;color:#fff}
[data-testid=stDataFrame] [data-testid=stElementToolbar]{display:none!important}
[data-testid=stNumberInputStepUp],[data-testid=stNumberInputStepDown]{display:none}
</style>""", unsafe_allow_html=True)
ss = st.session_state
if "students" not in ss:
    ss.students = json.loads(DB.read_text(encoding="utf-8")) if DB.exists() else []
def save():
    DB.write_text(json.dumps(ss.students, indent=2, ensure_ascii=False), encoding="utf-8")
def exists(name, course):
    return any(s["name"].lower() == name.lower() and s["course"].lower() == course.lower() for s in ss.students)
def add(name, age, course, gpa):
    year, used = datetime.now().year, {s["id"] for s in ss.students}
    free = [i for n in range(1000, 10000) if (i := f"STU-{year}-{n}") not in used]
    t = now()
    ss.students.insert(0, dict(id=random.choice(free), name=name, age=int(age), course=course,
                               gpa=round(gpa, 2), created_at=t, updated_at=t))
def gpa_style(v):
    bg, fg = (("#ecfdf5", "#047857") if v >= 8.5 else ("#eef2ff", "#4338ca") if v >= 7 else
              ("#fffbeb", "#b45309") if v >= 5 else ("#fff1f2", "#be123c"))
    return f"background:{bg};color:{fg};font-weight:700"
def stat(label, value, sub, icon, bg):
    return (f'<div class="stat"><div><div class="l">{label}</div><div class="v">{escape(str(value))}</div>'
            f'<div class="s">{sub}</div></div><div class="i" style="background:{bg}">{icon}</div></div>')
@st.dialog("Update Student Record")
def edit_dialog(s):
    st.caption(s["id"])
    name = st.text_input("Full Name", s["name"])
    c1, c2 = st.columns(2)
    age = c1.number_input("Age (5–100)", 5, 100, s["age"])
    gpa = c2.number_input("GPA (0–10)", 0.0, 10.0, float(s["gpa"]), 0.01)
    course = st.text_input("Course / Program", s["course"])
    if st.button("Save Changes", type="primary"):
        if not name.strip() or not course.strip():
            return st.error("Name and course cannot be empty.")
        s.update(name=name.strip(), age=int(age), gpa=round(gpa, 2), course=course.strip(), updated_at=now())
        save()
        st.rerun()
@st.dialog("Delete Student Record?")
def delete_dialog(s):
    st.write(f"Delete **{s['name']}** ({s['id']})? This cannot be undone.")
    if st.button("Delete Record", type="primary"):
        ss.students.remove(s)
        save()
        st.rerun()
# ---------- Header ----------
h1, h2, h3 = st.columns([6, 1.3, 1.3], vertical_alignment="center")
h1.markdown('<div class="brand"><div class="logo">🎓</div><div><h1>Student Management System</h1>'
            '<p>Academic Records Portal</p></div></div>', unsafe_allow_html=True)
if h2.button("Load Samples", key="samples", width="stretch"):
    new = [x for x in SAMPLES if not exists(x[0], x[2])]
    for x in new:
        add(*x)
    if new:
        save()
        st.rerun()
    st.warning("Sample records are already loaded.")
df = pd.DataFrame(ss.students, columns=COLS)
buf = BytesIO()
with pd.ExcelWriter(buf, engine="openpyxl") as w:
    df.to_excel(w, index=False, sheet_name="Students")
    for c in w.sheets["Students"].columns:
        w.sheets["Students"].column_dimensions[c[0].column_letter].width = max(max(len(str(x.value or "")) for x in c) + 3, 12)
h3.download_button("Export Excel", buf.getvalue(), "students_export.xlsx", key="export",
                   disabled=df.empty, width="stretch")
# ---------- Stats (two equal-size cards) ----------
top = Counter(df["course"]).most_common(1)
m1, m2 = st.columns(2)
m1.markdown(stat("Total Students", len(df), "Active enrolled records", "👥", "#eef2ff"), unsafe_allow_html=True)
m2.markdown(stat("Top Course", top[0][0] if top else "—",
                 f"{top[0][1]} student{'s' * (top[0][1] > 1)} enrolled" if top else "No enrollments yet",
                 "✨", "#fffbeb"), unsafe_allow_html=True)
st.write("")
left, right = st.columns([4, 8], gap="large")
# ---------- Add form ----------
with left, st.form("add", clear_on_submit=True):
    st.subheader("Register New Student")
    name = st.text_input("Full Name *", placeholder="e.g. Aarav Sharma")
    c1, c2 = st.columns(2)
    age = c1.number_input("Age (5–100) *", 5, 100, None, placeholder="e.g. 20")
    gpa = c2.number_input("GPA (0–10) *", 0.0, 10.0, None, 0.01, placeholder="e.g. 8.75")
    course = st.selectbox("Course / Program *", COURSES, index=None, accept_new_options=True,
                          placeholder="Pick or type a course")
    if st.form_submit_button("＋ Add Student Record", type="primary", width="stretch"):
        if not name.strip() or not course or age is None or gpa is None:
            st.error("Full Name, Age, GPA and Course are required.")
        elif exists(name.strip(), course.strip()):
            st.error("A student with this name and course already exists.")
        else:
            add(name.strip(), age, course.strip(), gpa)
            save()
            st.rerun()
# ---------- Records ----------
with right:
    st.subheader("Enrolled Students")
    f1, f2, f3 = st.columns([3, 2, 2])
    q = f1.text_input("Search", placeholder="🔍 Student ID, name or course…", label_visibility="collapsed")
    course_f = f2.selectbox("Course", ["All Courses"] + sorted(df["course"].unique()), label_visibility="collapsed")
    sort_by = f3.selectbox("Sort", list(SORTS), label_visibility="collapsed")
    view = df
    if q:
        view = view[view[["id", "name", "course"]].apply(
            lambda c: c.str.contains(q.strip(), case=False, regex=False)).any(axis=1)]
    if course_f != "All Courses":
        view = view[view["course"] == course_f]
    view = view.sort_values(SORTS[sort_by][0], ascending=SORTS[sort_by][1], kind="stable")
    st.caption(f"Showing {len(view)} of {len(df)} record{'s' * (len(df) != 1)}")
    if view.empty:
        st.info("No student records found. Add one or load samples.")
    else:
        styled = view.style.map(gpa_style, subset=["gpa"]).format({"gpa": "{:.2f}"})
        for col, css in CELL.items():
            styled = styled.map(lambda _, css=css: css, subset=[col])
        rows = st.dataframe(styled, hide_index=True, width="stretch", on_select="rerun",
                            selection_mode="single-row").selection.rows
        if rows and rows[0] < len(view):
            student = next(s for s in ss.students if s["id"] == view.iloc[rows[0]]["id"])
            b1, b2, _ = st.columns([1, 1, 4])
            if b1.button("✏️ Edit", key="edit", width="stretch"):
                edit_dialog(student)
            if b2.button("🗑️ Delete", key="delete", width="stretch"):
                delete_dialog(student)
        else:
            st.caption("Select a row to edit or delete it.")