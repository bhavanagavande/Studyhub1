# StudyHub — Study Material Management Systemm

A modern, responsive, professional web portal built with **Python, Django, HTML,
CSS, Bootstrap 5, JavaScript and SQLite**, designed for Diploma Computer Science
students to upload, organize, search and download academic study material.

**Theme:** Blue & White | Glassmorphism | Smooth scroll animations | Fully responsive

---

## Features

### Public
- Modern landing page (hero, stats, features, recent materials, CTA)
- About page (objectives, benefits, tech stack)
- Contact page (form + embedded map)
- Browse/search/filter study material without logging in

### Authentication
- Student registration (with department, semester, student ID, phone)
- Login / Logout
- Forgot password (email-based reset flow — console email backend in dev)
- Change password
- Profile view & edit (with profile picture)

### Student Dashboard
- Welcome card
- Recently added materials (for their semester)
- Popular materials (sorted by downloads)
- Download history
- Favorite materials
- Quick links to browse, favorites, downloads, profile

### Admin Dashboard (staff/admin users)
- Total students, subjects, materials, downloads (live stats)
- Recent uploads table with edit/delete actions
- Unread contact messages counter

### Subject Management (admin)
- Add / Update / Delete / Search subjects

### Study Material Management (admin)
- Upload PDF / DOCX / DOC / PPT / PPTX / ZIP / TXT (max 20 MB, validated)
- Title, subject, semester, material type, description
- Edit / Delete
- Download counter, download history logging
- PDF preview in-browser; other types show a "download to view" notice

### Everything else requested
- Search + filter (subject & semester) with pagination
- Favorite toggle system
- Contact messages stored in DB, manageable from Django Admin
- Full client + server-side form validation with success/error messages
- Fully responsive Bootstrap 5 layout with glassmorphism cards & animations

---

## Tech Stack

| Layer      | Technology                    |
|------------|--------------------------------|
| Backend    | Python 3, Django 6             |
| Database   | SQLite (default, zero-config)  |
| Frontend   | HTML5, CSS3, Bootstrap 5, JS   |
| Icons      | Font Awesome 6                 |
| Fonts      | Google Fonts (Poppins)         |

---

## Project Structure

```
sms_project/
├── manage.py
├── requirements.txt
├── README.md
├── DATABASE_SCHEMA.md
├── PROJECT_REPORT.md
├── sms_project/              # Project settings & root URLs
│   ├── settings.py
│   ├── urls.py
│   └── ...
├── accounts/                  # Authentication & student profile app
│   ├── models.py              # StudentProfile
│   ├── forms.py                # Register / Profile / styled password forms
│   ├── views.py
│   ├── urls.py
│   ├── admin.py
│   └── templates/accounts/     # login, register, profile, password templates
├── materials/                  # Core app: subjects, materials, downloads, contact
│   ├── models.py                # Subject, StudyMaterial, Download, Favorite, ContactMessage
│   ├── forms.py
│   ├── views.py
│   ├── urls.py
│   ├── admin.py
│   └── templates/materials/     # home, about, contact, dashboards, CRUD templates
├── templates/base.html          # Shared navbar + footer layout
├── static/
│   ├── css/style.css            # Blue/white glassmorphism theme
│   ├── js/main.js               # Scroll animations, validation, interactions
│   └── images/
└── media/uploads/                # Uploaded study material (created at runtime)
```

---

## Setup Instructions (VS Code / any machine)

1. **Extract the project** and open the folder in VS Code:
   `File > Open Folder... > sms_project`

2. **Create and activate a virtual environment:**
   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # macOS/Linux:
   source venv/bin/activate
   ```
   VS Code will usually prompt you to select this environment as the interpreter
   — accept it (or `Ctrl+Shift+P` → "Python: Select Interpreter").

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run database migrations:**
   ```bash
   python manage.py migrate
   ```

5. **Create an admin account** (this account manages subjects/materials):
   ```bash
   python manage.py createsuperuser
   ```

6. **Run the development server:**
   ```bash
   python manage.py runserver
   ```

7. **Open in browser:** `http://127.0.0.1:8000/`
   - Admin panel: `http://127.0.0.1:8000/admin/`
   - Login with your superuser to reach the **Admin Dashboard** automatically.
   - Register a normal account to see the **Student Dashboard**.

### First-time usage flow
1. Login as your superuser → you'll land on the **Admin Dashboard**.
2. Go to **Manage Subjects** → add a few subjects (name, code, department, semester).
3. Go to **Upload Material** → upload a PDF/DOCX/etc. against a subject.
4. Register a second account as a student (same or different semester) to see
   how material appears on the **Student Dashboard**, and test search, download,
   and favorites.

---

## Notes

- **Password reset emails** are printed to the **console/terminal** in development
  (`EMAIL_BACKEND = console`). Check your terminal for the reset link after
  requesting a password reset. For production, configure a real SMTP backend
  in `settings.py`.
- **File uploads** are stored under `media/uploads/YYYY/MM/`. Allowed extensions:
  `pdf, doc, docx, ppt, pptx, zip, txt` (max 20 MB — configurable in `settings.py`
  and `materials/models.py`).
- **Roles**: A user is treated as "Admin" if they are a Django superuser/staff
  member, or if their `StudentProfile.role` is set to `admin` (editable from
  the Django Admin panel). Everyone else is treated as a "Student".
- See `DATABASE_SCHEMA.md` for the full table/field reference and
  `PROJECT_REPORT.md` for the written project report.

## Common Issues

- **"No such table" error** → run `python manage.py migrate` again.
- **Images/files not loading** → make sure `DEBUG = True` in `settings.py`
  (already set for development) so Django serves `media/` and `static/` directly.
- **Can't log in as admin** → run `python manage.py createsuperuser` again.
- **Password reset link not received** → check your terminal/console output,
  since the email backend prints there in development mode.


## Professional Upgrade (August 2026)

StudyHub now includes:
- Personal Study Planner with task priority, due dates, status tracking and overdue indicators.
- Material Reviews and 1–5 star ratings with one review per student/material.
- Personalized material recommendations based on the student's branch and semester.
- Study progress widgets on the student dashboard.
- Improved navigation and professional planner/review UI.
- Admin management for Study Tasks and Material Reviews.
- Database migration `materials/0002_studyplanner_materialreview.py`.
