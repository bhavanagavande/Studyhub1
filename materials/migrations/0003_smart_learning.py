from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    dependencies = [('materials','0002_studyplanner_materialreview'), migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [
        migrations.CreateModel(name='Quiz', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('title', models.CharField(max_length=200)), ('description', models.TextField(blank=True)),
            ('duration_minutes', models.PositiveIntegerField(default=10)), ('is_published', models.BooleanField(default=True)),
            ('created_on', models.DateTimeField(auto_now_add=True)), ('updated_on', models.DateTimeField(auto_now=True)),
            ('created_by', models.ForeignKey(null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='created_quizzes', to=settings.AUTH_USER_MODEL)),
            ('subject', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='quizzes', to='materials.subject')),
        ], options={'ordering':['-created_on']}),
        migrations.CreateModel(name='QuizQuestion', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('question', models.TextField()), ('option_a', models.CharField(max_length=300)), ('option_b', models.CharField(max_length=300)),
            ('option_c', models.CharField(max_length=300)), ('option_d', models.CharField(max_length=300)),
            ('correct_option', models.CharField(choices=[('A','A'),('B','B'),('C','C'),('D','D')], max_length=1)),
            ('explanation', models.TextField(blank=True)), ('marks', models.PositiveIntegerField(default=1)),
            ('quiz', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='questions', to='materials.quiz')),
        ], options={'ordering':['id']}),
        migrations.CreateModel(name='QuizAttempt', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('score', models.PositiveIntegerField(default=0)), ('total_marks', models.PositiveIntegerField(default=0)), ('percentage', models.FloatField(default=0)),
            ('attempted_on', models.DateTimeField(auto_now_add=True)),
            ('quiz', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='attempts', to='materials.quiz')),
            ('student', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='quiz_attempts', to=settings.AUTH_USER_MODEL)),
        ], options={'ordering':['-attempted_on']}),
        migrations.CreateModel(name='ExamEvent', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('title', models.CharField(max_length=200)), ('exam_date', models.DateField()), ('start_time', models.TimeField(blank=True, null=True)),
            ('venue', models.CharField(blank=True, max_length=200)), ('description', models.TextField(blank=True)), ('is_active', models.BooleanField(default=True)),
            ('created_on', models.DateTimeField(auto_now_add=True)),
            ('created_by', models.ForeignKey(null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='exam_events', to=settings.AUTH_USER_MODEL)),
            ('subject', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='exam_events', to='materials.subject')),
        ], options={'ordering':['exam_date','start_time']}),
    ]
