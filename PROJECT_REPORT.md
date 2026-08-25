# Project Report

## Study Material Management System (StudyHub)

**Submitted as a Diploma Computer Science Project**

---

### 1. Introduction

The **Study Material Management System** is a web-based application designed
to help Diploma Computer Science students access, organize, and manage their
academic study material — notes, presentations, question papers, syllabus
documents, and assignments — from a single, centralized platform, replacing
scattered WhatsApp groups, pen-drives, and disorganized folders.

### 2. Objective

- To provide a centralized digital repository of subject-wise study material.
- To allow faculty/admins to upload and manage material easily.
- To allow students to search, filter, download, and bookmark material
  relevant to their semester.
- To track usage through download counters and download history.
- To provide a modern, responsive, and easy-to-navigate user interface.

### 3. Scope

The system supports two types of users:
- **Students** — register, log in, browse/search/download study material,
  maintain favorites, and view their download history.
- **Admins** (faculty/staff) — manage subjects and study materials, and
  monitor platform statistics through a dedicated dashboard.

### 4. System Requirements

**Software:**
- Python 3.10+
- Django 5/6
- SQLite (bundled with Python, no separate installation needed)
- A modern web browser

**Hardware:**
- Any machine capable of running Python (development); for deployment, any
  standard web server / cloud hosting environment.

### 5. Technology Stack

| Component        | Technology              |
|-------------------|--------------------------|
| Programming Language | Python                |
| Web Framework      | Django                  |
| Database           | SQLite                  |
| Frontend Markup     | HTML5                   |
| Styling             | CSS3, Bootstrap 5       |
| Client-side Scripting | JavaScript (vanilla)  |
| Icons               | Font Awesome 6          |

### 6. System Modules

1. **Home Page** — Landing page with hero section, statistics, feature
   highlights, recently added materials, and a call-to-action.
2. **User Authentication** — Registration, login, logout, forgot/change
   password, profile view & edit.
3. **Admin Panel / Dashboard** — Platform statistics (students, subjects,
   materials, downloads) and a recent-uploads management table, in addition
   to Django's built-in `/admin/` panel for full data management.
4. **Subject Management** — Add, update, delete, and search subjects.
5. **Study Material Management** — Upload, edit, delete study material with
   file-type and size validation; download and preview functionality.
6. **Student Dashboard** — Welcome card, recently added & popular materials
   for the student's semester, download history, and favorites.
7. **Contact Page** — Contact form (saved to database), contact details, and
   an embedded map.
8. **About Page** — Project information, objectives, benefits, and
   technology stack used.

### 7. Database Design

The system uses six core data entities:
`Student` (via Django's `User` + `StudentProfile`), `Admin` (same table,
differentiated by role/staff flag), `Subject`, `StudyMaterial`, `Download`,
and `ContactMessage`. See **DATABASE_SCHEMA.md** for full field-level detail
and entity relationships.

### 8. Key Features Implemented

- Role-based dashboards (student vs. admin) after a single login flow.
- File upload validation restricting file type (PDF/DOC/DOCX/PPT/PPTX/ZIP/TXT)
  and size (max 20 MB).
- Search and filter (by subject and semester) with pagination on material
  and subject listings.
- Download counter and per-student download history logging.
- Favorite/bookmark system with duplicate-prevention at the database level.
- Client-side (HTML5/Bootstrap) and server-side (Django forms) validation
  with clear success/error messaging.
- Fully responsive design using Bootstrap 5's grid system, tested across
  mobile, tablet, and desktop breakpoints.
- Modern visual design using a blue-and-white color theme with glassmorphism
  cards, smooth scroll-reveal animations, and hover micro-interactions.

### 9. Testing

The application was manually tested end-to-end during development, covering:
- Student registration → automatic login → student dashboard rendering
- Admin login → admin dashboard rendering with correct statistics
- Subject creation via the admin subject-management form
- Study material upload with file validation
- Material search, filtering, and pagination on the public browse page
- File download (with download counter increment and history logging)
- Favorite toggle (add/remove) and its reflection on the dashboard
- Contact form submission and storage
- All page routes returning correct HTTP responses with no server errors

### 10. Benefits

- Saves students time otherwise spent searching for the right notes.
- Keeps all material organized by subject and semester in one place.
- Gives admins/faculty a simple way to manage and monitor content usage.
- Accessible from any device with a browser — desktop, tablet, or mobile.
- Demonstrates a complete full-stack development workflow: database design,
  authentication, file handling, search/filter systems, and responsive UI/UX.

### 11. Future Enhancements

- Email/OTP verification during registration.
- Faculty approval workflow before a new "admin" account is activated.
- Ratings and comments on study material.
- REST API layer (Django REST Framework) for a future mobile app.
- Real-time notifications for newly uploaded material matching a student's
  semester/subjects.

### 12. Conclusion

The Study Material Management System successfully demonstrates the use of
Django for building a full-featured, secure, and responsive web application.
It fulfills the core requirement of giving Diploma Computer Science students
an organized, searchable, and easy-to-use platform for accessing their study
material, while giving admins simple tools to manage that content.

## Smart Learning Upgrade
The upgraded version adds a Quiz Center, timed MCQ assessments, instant scoring, quiz history, personal learning analytics, an exam calendar with countdowns, and administrator controls for creating quizzes/questions and academic events. Existing material search, filtering, favorites, downloads, reviews, notifications and study planner features remain part of the system.
