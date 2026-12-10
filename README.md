# Student Management System

A single-file, web-based academic records portal built with **Streamlit**. It lets you register students, search / filter / sort them, edit or delete records, and export everything to Excel. Data is stored locally in a JSON file, so no database setup is needed.

## Project Overview

The Student Management System provides a clean dashboard for managing student records:

- Register new students with validation
- View all records in a colour-coded, sortable table
- Search by student ID, name or course
- Filter by course and sort by date, name or GPA
- Edit or delete a record through pop-up dialogs
- Export the full table to a formatted Excel file
- Load sample data with one click for quick demos

## Features

| Feature | Description |
|---|---|
| Register student | Form with name, age (5-100), GPA (0-10) and course (pick or type a new one) |
| Auto-generated ID | Unique ID in the format `STU-<year>-<4 digits>` (e.g. `STU-2026-4821`) |
| Duplicate protection | Blocks a second record with the same name and course (case-insensitive) |
| Dashboard cards | Total students and most popular course |
| Search | Case-insensitive match on ID, name or course |
| Filter | Dropdown of all courses currently in the data |
| Sort | Newest, Oldest, Name A-Z / Z-A, GPA High-Low / Low-High |
| Colour-coded GPA | Green (>= 8.5), Indigo (>= 7), Amber (>= 5), Red (< 5) |
| Edit record | Dialog to update name, age, GPA and course; `updated_at` is refreshed |
| Delete record | Confirmation dialog before permanent removal |
| Excel export | `students_export.xlsx` with auto-sized columns |
| Load samples | Inserts 5 demo students (skips ones that already exist) |
| Persistence | Every change is written to `students.json` |

## Technologies Used

- **Python 3.9+**
- **Streamlit** (UI, session state, dialogs, dataframe selection)
- **pandas** (tabular view, filtering, sorting, styling)
- **openpyxl** (Excel writer engine)
- **JSON** (local storage)
- Custom **CSS** injected through `st.markdown`

## Project Structure

```text
student-management-system/
├── app.py              # The complete application (this code)
├── students.json       # Auto-created data file (created on first save)
├── requirements.txt    # Python dependencies
└── README.md
```

> `students.json` is created automatically the first time a record is saved. The app file can have any name; examples below use `app.py`.

## Requirements

- Python 3.9 or later
- A recent Streamlit release (1.50 or newer is recommended, because the code uses `width="stretch"` on buttons and tables and `accept_new_options` on the select box)

`requirements.txt`:

```text
streamlit>=1.50
pandas
openpyxl
```

## Installation

### 1. Get the code

```bash
git clone <your-repository-url>
cd student-management-system
```

### 2. (Optional) Create a virtual environment

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the application

```bash
streamlit run app.py
```

Open the URL shown in the terminal (default: `http://localhost:8501`).

## How to Use

1. **Add a student**: fill in the *Register New Student* form on the left and click **Add Student Record**.
2. **Load demo data**: click **Load Samples** (top right) to insert five sample students.
3. **Find records**: use the search box, course dropdown and sort dropdown above the table.
4. **Edit / Delete**: click a row in the table to select it, then use the **Edit** or **Delete** buttons that appear under the table.
5. **Export**: click **Export Excel** to download all records as `students_export.xlsx`.

## Data Model

Each student is stored as a JSON object:

| Field | Type | Description |
|---|---|---|
| `id` | string | Unique ID, e.g. `STU-2026-1234` |
| `name` | string | Full name |
| `age` | integer | 5 to 100 |
| `course` | string | Course / program name |
| `gpa` | float | 0.00 to 10.00, rounded to 2 decimals |
| `created_at` | string | `YYYY-MM-DD HH:MM:SS` |
| `updated_at` | string | `YYYY-MM-DD HH:MM:SS` |

Example `students.json`:

```json
[
  {
    "id": "STU-2026-4821",
    "name": "Aarav Sharma",
    "age": 20,
    "course": "B.Tech Computer Science",
    "gpa": 9.15,
    "created_at": "2026-12-10 10:30:00",
    "updated_at": "2026-12-10 10:30:00"
  }
]
```

## Validation Rules

- Full Name, Age, GPA and Course are all required on the add form.
- A student with the same name and course (ignoring case) cannot be added twice.
- Age must be between 5 and 100; GPA between 0 and 10.
- In the edit dialog, name and course cannot be empty.

## Known Limitations

- Storage is a local JSON file; it is not suitable for many concurrent users (the last writer wins).
- Only 9,000 unique IDs are available per year (`1000`-`9999`).
- The edit dialog does not re-check for duplicate name + course combinations.
- There is no login or role-based access.

## Future Enhancements

- Database backend (SQLite / MongoDB / PostgreSQL)
- User authentication and roles
- Bulk import from Excel / CSV
- Charts and analytics (GPA distribution, course-wise counts)
- Pagination for very large datasets
- Audit trail of edits and deletions

## Author

**Your Name**
B.Tech - Artificial Intelligence and Data Science

## License

This project is developed for academic and educational purposes.
