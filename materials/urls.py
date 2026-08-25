from django.urls import path
from . import views

app_name = 'materials'

urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about_view, name='about'),
    path('faq/', views.faq_view, name='faq'),
    path('feedback/', views.feedback_view, name='feedback'),
    path('contact/', views.contact_view, name='contact'),

    path('dashboard/', views.dashboard, name='dashboard'),
    path('dashboard/admin/', views.admin_dashboard, name='admin_dashboard'),

    path('notifications/', views.notifications_list, name='notifications_list'),

    path('branches/', views.branch_list, name='branch_list'),
    path('branches/add/', views.branch_add, name='branch_add'),
    path('branches/<int:pk>/edit/', views.branch_edit, name='branch_edit'),
    path('branches/<int:pk>/delete/', views.branch_delete, name='branch_delete'),

    path('export/subjects/', views.export_subjects_csv, name='export_subjects_csv'),
    path('export/materials/', views.export_materials_csv, name='export_materials_csv'),
    path('export/students/', views.export_students_csv, name='export_students_csv'),

    path('subjects/', views.subject_list, name='subject_list'),
    path('subjects/add/', views.subject_add, name='subject_add'),
    path('subjects/<int:pk>/edit/', views.subject_edit, name='subject_edit'),
    path('subjects/<int:pk>/delete/', views.subject_delete, name='subject_delete'),

    path('materials/', views.material_list, name='material_list'),
    path('materials/upload/', views.material_upload, name='material_upload'),
    path('materials/<int:pk>/', views.material_detail, name='material_detail'),
    path('materials/<int:pk>/download/', views.material_download, name='material_download'),
    path('materials/<int:pk>/edit/', views.material_edit, name='material_edit'),
    path('materials/<int:pk>/delete/', views.material_delete, name='material_delete'),
    path('materials/<int:pk>/favorite/', views.toggle_favorite, name='toggle_favorite'),

    path('my-favorites/', views.favorites_list, name='favorites_list'),
    path('my-downloads/', views.download_history_view, name='download_history'),
    path('planner/', views.planner, name='planner'),
    path('planner/add/', views.task_add, name='task_add'),
    path('planner/<int:pk>/edit/', views.task_edit, name='task_edit'),
    path('planner/<int:pk>/delete/', views.task_delete, name='task_delete'),
    path('planner/<int:pk>/toggle/', views.task_toggle, name='task_toggle'),
    path('materials/<int:pk>/review/', views.material_review, name='material_review'),

    path('quizzes/', views.quiz_list, name='quiz_list'),
    path('quizzes/<int:pk>/take/', views.quiz_take, name='quiz_take'),
    path('quiz-history/', views.quiz_history, name='quiz_history'),
    path('analytics/', views.learning_analytics, name='learning_analytics'),
    path('exam-calendar/', views.exam_calendar, name='exam_calendar'),
    path('manage/quizzes/', views.quiz_admin_list, name='quiz_admin_list'),
    path('manage/quizzes/add/', views.quiz_add, name='quiz_add'),
    path('manage/quizzes/<int:pk>/edit/', views.quiz_edit, name='quiz_edit'),
    path('manage/quizzes/<int:quiz_pk>/questions/add/', views.quiz_question_add, name='quiz_question_add'),
    path('manage/exams/', views.exam_admin_list, name='exam_admin_list'),
    path('manage/exams/add/', views.exam_add, name='exam_add'),

]
