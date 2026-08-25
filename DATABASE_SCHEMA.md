# Database Schema — StudyHub (Study Material Management System)

Database engine: **SQLite** (`db.sqlite3`), managed entirely through Django ORM models.

---

## 1. `auth_user` (Django built-in) — acts as both **Student** and **Admin**

| Field         | Type          | Notes                              |
|---------------|---------------|-------------------------------------|
| id            | AutoField (PK)| |
| username      | CharField     | unique |
| first_name    | CharField     | |
| last_name     | CharField     | |
| email         | EmailField    | |
| password      | CharField     | hashed |
| is_staff      | Boolean       | `True` = treated as Admin |
| is_superuser  | Boolean       | full admin/django-admin access |
| date_joined   | DateTime      | |

> A regular Student account has `is_staff = False`. An Admin account has
> `is_staff = True` (created via `createsuperuser`) **or** has
> `StudentProfile.role = 'admin'`.

---

## 2. `accounts_studentprofile` (Student / Admin profile)

| Field             | Type                         | Notes |
|-------------------|------------------------------|-------|
| id                | AutoField (PK)               | |
| user_id           | OneToOneField → auth_user    | |
| role              | CharField (`student`/`admin`)| default `student` |
| student_id        | CharField(30)                 | roll no. / ID, optional |
| department        | CharField(2)                  | choices: CO, IT |
| semester          | IntegerField                  | 1–6 |
| phone             | CharField(15)                  | optional |
| profile_picture   | ImageField                     | optional, `profile_pics/` |
| bio               | CharField(250)                 | optional |
| created_on        | DateTimeField (auto_now_add)   | |

**Relationships:** 1-to-1 with `auth_user`.

---

## 3. `materials_subject`

| Field        | Type                    | Notes |
|--------------|-------------------------|-------|
| id           | AutoField (PK)          | |
| name         | CharField(150)           | e.g. "Data Structures" |
| code         | CharField(20), unique    | e.g. "CS301" |
| department   | CharField(2)             | choices: CO, IT |
| semester     | IntegerField             | 1–6 |
| description  | CharField(250)           | optional |
| created_on   | DateTimeField            | |

---

## 4. `materials_studymaterial`

| Field           | Type                              | Notes |
|-----------------|-------------------------------------|-------|
| id              | AutoField (PK)                     | |
| title           | CharField(200)                      | |
| subject_id      | ForeignKey → materials_subject       | on_delete=CASCADE |
| semester        | IntegerField                          | 1–6 |
| material_type   | CharField(20)                         | notes/ppt/question_paper/assignment/syllabus/other |
| description     | TextField                             | optional |
| file            | FileField                             | `uploads/YYYY/MM/`, validated extensions |
| uploaded_by_id  | ForeignKey → auth_user                 | on_delete=CASCADE |
| uploaded_on     | DateTimeField (auto_now_add)           | |
| updated_on      | DateTimeField (auto_now)               | |
| download_count  | PositiveIntegerField                   | default 0 |

---

## 5. `materials_download` (Download log / history)

| Field          | Type                                | Notes |
|----------------|---------------------------------------|-------|
| id             | AutoField (PK)                       | |
| student_id     | ForeignKey → auth_user                 | on_delete=CASCADE |
| material_id    | ForeignKey → materials_studymaterial     | on_delete=CASCADE |
| downloaded_on  | DateTimeField (auto_now_add)            | |

---

## 6. `materials_favorite`

| Field         | Type                               | Notes |
|---------------|---------------------------------------|-------|
| id            | AutoField (PK)                       | |
| student_id    | ForeignKey → auth_user                 | on_delete=CASCADE |
| material_id   | ForeignKey → materials_studymaterial    | on_delete=CASCADE |
| added_on      | DateTimeField (auto_now_add)           | |
| *(unique_together: student + material)* | | prevents duplicate favorites |

---

## 7. `materials_contactmessage`

| Field         | Type                | Notes |
|---------------|----------------------|-------|
| id            | AutoField (PK)       | |
| name          | CharField(150)        | |
| email         | EmailField            | |
| subject       | CharField(200)        | |
| message       | TextField             | |
| submitted_on  | DateTimeField (auto_now_add) | |
| is_read       | BooleanField          | default False, manageable via Django Admin |

---

## Entity Relationship Summary

```
auth_user (1) ───── (1) accounts_studentprofile
auth_user (1) ───── (∞) materials_studymaterial   [uploaded_by]
auth_user (1) ───── (∞) materials_download         [student]
auth_user (1) ───── (∞) materials_favorite         [student]

materials_subject (1) ───── (∞) materials_studymaterial
materials_studymaterial (1) ───── (∞) materials_download
materials_studymaterial (1) ───── (∞) materials_favorite

materials_contactmessage — standalone (no FK relationships)
```

To regenerate this schema visually, you can run:
```bash
pip install django-extensions pygraphviz --break-system-packages
python manage.py graph_models accounts materials -o schema.png
```
(requires `django-extensions` added to `INSTALLED_APPS` and Graphviz installed on your system).
