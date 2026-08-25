# StudyHub Ultimate Upgrade

This version keeps the existing StudyHub foundation and adds a Smart Learning layer.

## Added modules
- Quiz Center with timed MCQ quizzes
- Instant quiz scoring and explanations
- Quiz history and average/best score
- Personal learning analytics
- Exam calendar with countdown
- Admin quiz management and question entry
- Admin exam-event management
- Student dashboard quick access for quizzes, analytics and exams
- Rule-based personalized recommendations (branch + semester + popularity)
- Study Planner, Reviews, Favorites, Downloads and Notifications retained
- Dark mode, responsive UI and glassmorphism styling retained

## Run
```bash
python -m venv venv
venv\\Scripts\\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo_data
python manage.py runserver
```

## Demo accounts
- Admin: `admin` / `Admin@12345`
- Student: `student_demo` / `Student@12345`

Change demo passwords before deployment.

## Important
The recommendation module is rule-based, not an AI/ML model. Do not claim an AI model is integrated unless you connect a real model/API and test it.
