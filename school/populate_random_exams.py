import random, datetime
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'school.settings')
django.setup()

from exam.models import Exam, ExamResult
from subject.models import Subject
from student.models import Student

ExamResult.objects.all().delete()
Exam.objects.all().delete()

subjects = list(Subject.objects.all())
students = list(Student.objects.all())

if not subjects or not students:
    print('Need subjects and students in DB first.')
    exit(1)

exams = []
for i in range(1, 16):
    subj = random.choice(subjects)
    exam = Exam.objects.create(
        name=f'Final Exam {i}',
        exam_date=datetime.date(2025, random.randint(1, 12), random.randint(1, 28)),
        subject=subj,
        class_name=random.choice(['L1 GINFO', 'L2 GINFO', 'L3 GINFO', 'M1 GINFO', 'M2 GINFO']),
        start_time=datetime.time(random.randint(8, 13), 0),
        end_time=datetime.time(random.randint(14, 18), 0),
        total_marks=100,
    )
    exams.append(exam)
    print('Created exam', exam)

for exam in exams:
    sample_students = random.sample(students, min(20, len(students)))
    for student in sample_students:
        marks = random.randint(30, 100)
        ExamResult.objects.create(exam=exam, student=student, marks_obtained=marks, remarks='Auto-generated')

print('Created', len(exams), 'exams and', ExamResult.objects.count(), 'results.')
