"""
Populates the database with realistic demo data so the project looks
complete out-of-the-box: branches, an admin account, a student account,
subjects across several semesters, sample study materials, and feedback.

Usage:
    python manage.py seed_demo_data
"""
from django.contrib.auth.models import User
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.db import transaction

from accounts.models import StudentProfile, Branch
from materials.models import Subject, StudyMaterial, Feedback, Quiz, QuizQuestion, ExamEvent


DEMO_BRANCHES = [
    # (code, name, description)
    ("CO", "Computer Engineering", "Programming, data structures, databases and web technologies."),
    ("IT", "Information Technology", "Networking, information systems and software development."),
    ("ME", "Mechanical Engineering", "Thermodynamics, manufacturing and machine design."),
    ("EE", "Electrical Engineering", "Power systems, circuits and electrical machines."),
]

DEMO_SUBJECTS = [
    # (name, code, branch_code, semester, description)
    ("Fundamentals of Programming", "CO301", "CO", 3, "Basics of C programming, loops, arrays and functions."),
    ("Data Structures", "CO302", "CO", 3, "Linked lists, stacks, queues, trees and graphs."),
    ("Database Management Systems", "CO401", "CO", 4, "SQL, normalization, ER diagrams and transactions."),
    ("Operating Systems", "CO402", "CO", 4, "Process scheduling, memory management, and file systems."),
    ("Web Technology using Python-Django", "CO501", "CO", 5, "Django MVT, ORM, REST APIs and deployment."),
    ("Software Engineering", "CO502", "CO", 5, "SDLC models, requirement analysis and testing."),
]

DEMO_MATERIALS = [
    # (subject_code, title, material_type, description)
    ("CO301", "Unit 1 - Introduction to C", "notes", "Covers variables, data types and operators."),
    ("CO301", "Unit 2 - Control Structures PPT", "ppt", "Presentation on if-else, loops and switch-case."),
    ("CO302", "Linked List Practical", "assignment", "Implementing singly and doubly linked lists."),
    ("CO302", "Winter 2025 Question Paper", "question_paper", "Previous year MSBTE question paper."),
    ("CO401", "Unit 3 - Normalization Notes", "notes", "1NF, 2NF, 3NF and BCNF explained with examples."),
    ("CO501", "Django Models & ORM PPT", "ppt", "Slides covering Django ORM, querysets and migrations."),
]

DEMO_FEEDBACK = [
    # (name, email, rating, message)
    ("Priya Deshmukh", "priya@example.com", 5, "StudyHub saved me before my exams — everything organized by semester!"),
    ("Rohan Kulkarni", "rohan@example.com", 5, "Clean interface and downloads work instantly. Highly recommend to juniors."),
    ("Sneha Patil", "sneha@example.com", 4, "Great collection of question papers. Would love more lab manuals too."),
]


class Command(BaseCommand):
    help = "Seed the database with demo branches, subjects, materials, users and feedback."

    @transaction.atomic
    def handle(self, *args, **options):
        # ---- Branches ----
        branch_map = {}
        for code, name, desc in DEMO_BRANCHES:
            branch, _ = Branch.objects.update_or_create(
                code=code, defaults={"name": name, "description": desc}
            )
            branch_map[code] = branch
        self.stdout.write(self.style.SUCCESS(f"Seeded {len(DEMO_BRANCHES)} branches."))

        # ---- Admin account ----
        admin, created = User.objects.get_or_create(
            username="admin",
            defaults={"email": "admin@studyhub.local", "is_staff": True, "is_superuser": True},
        )
        if created:
            admin.set_password("Admin@12345")
            admin.save()
            self.stdout.write(self.style.SUCCESS("Created admin user -> username: admin / password: Admin@12345"))
        StudentProfile.objects.update_or_create(user=admin, defaults={"role": "admin"})

        # ---- Demo student account ----
        student, created = User.objects.get_or_create(
            username="student_demo",
            defaults={"email": "student@studyhub.local", "first_name": "Aarav", "last_name": "Sharma"},
        )
        if created:
            student.set_password("Student@12345")
            student.save()
            self.stdout.write(self.style.SUCCESS("Created demo student -> username: student_demo / password: Student@12345"))
        StudentProfile.objects.update_or_create(
            user=student,
            defaults={
                "role": "student", "student_id": "MSBTE2026DEMO",
                "branch": branch_map["CO"], "semester": 3, "phone": "9000000000",
            },
        )

        # ---- Subjects ----
        subject_map = {}
        for name, code, branch_code, sem, desc in DEMO_SUBJECTS:
            subject, _ = Subject.objects.update_or_create(
                code=code,
                defaults={"name": name, "branch": branch_map[branch_code], "semester": sem, "description": desc},
            )
            subject_map[code] = subject
        self.stdout.write(self.style.SUCCESS(f"Seeded {len(DEMO_SUBJECTS)} subjects."))

        # ---- Study materials (with a tiny placeholder file each) ----
        created_count = 0
        for code, title, mtype, desc in DEMO_MATERIALS:
            subject = subject_map[code]
            if StudyMaterial.objects.filter(title=title, subject=subject).exists():
                continue
            placeholder = ContentFile(
                f"Demo placeholder file for '{title}' ({subject.code}).".encode(),
                name=f"{code}_{mtype}_demo.pdf",
            )
            StudyMaterial.objects.create(
                title=title,
                subject=subject,
                semester=subject.semester,
                material_type=mtype,
                description=desc,
                file=placeholder,
                uploaded_by=admin,
            )
            created_count += 1
        self.stdout.write(self.style.SUCCESS(f"Seeded {created_count} study materials."))

        # ---- Feedback / testimonials ----
        feedback_created = 0
        for name, email, rating, message in DEMO_FEEDBACK:
            _, created = Feedback.objects.get_or_create(
                email=email, message=message,
                defaults={"name": name, "rating": rating, "is_published": True},
            )
            if created:
                feedback_created += 1
        self.stdout.write(self.style.SUCCESS(f"Seeded {feedback_created} feedback entries."))

        # ---- Smart quizzes ----
        quiz_specs = [
            ("Django Fundamentals – Quick Test", "CO501", 10, [
                ("Which architecture does Django use?", "MVC", "MVT", "MVVM", "MVP", "B", "Django follows Model-View-Template architecture."),
                ("What does ORM stand for?", "Object Relational Mapping", "Online Resource Manager", "Object Request Method", "Open Relational Model", "A", "ORM maps Python objects to relational tables."),
                ("Which file normally defines models?", "views.py", "urls.py", "models.py", "admin.py", "C", "Django model classes are defined in models.py."),
            ]),
            ("Operating Systems Viva Practice", "CO402", 8, [
                ("Which component manages hardware resources?", "Compiler", "Operating System", "Browser", "Database", "B", "The operating system manages system resources."),
                ("Which scheduling algorithm uses a time quantum?", "FCFS", "SJF", "Round Robin", "Priority", "C", "Round Robin uses a fixed time quantum."),
            ]),
        ]
        for title, code, duration, questions in quiz_specs:
            quiz, _ = Quiz.objects.get_or_create(title=title, subject=subject_map[code], defaults={"description": "Demo practice quiz for StudyHub students.", "duration_minutes": duration, "is_published": True, "created_by": admin})
            if quiz.questions.count() == 0:
                for q, a, b, c, d, correct, explanation in questions:
                    QuizQuestion.objects.create(quiz=quiz, question=q, option_a=a, option_b=b, option_c=c, option_d=d, correct_option=correct, explanation=explanation)

        # ---- Exam calendar ----
        exam_specs = [("Web Technology Internal Assessment", "CO501", "2026-08-15", "10:00", "Lab 2"), ("Operating Systems Unit Test", "CO402", "2026-08-22", "11:00", "Room 204")]
        for title, code, date, time, venue in exam_specs:
            ExamEvent.objects.get_or_create(title=title, defaults={"subject": subject_map[code], "exam_date": date, "start_time": time, "venue": venue, "description": "Demo academic assessment.", "created_by": admin, "is_active": True})

        self.stdout.write(self.style.SUCCESS(
            "\nDemo data ready!\n"
            "  Admin login    -> admin / Admin@12345\n"
            "  Student login  -> student_demo / Student@12345\n"
        ))
