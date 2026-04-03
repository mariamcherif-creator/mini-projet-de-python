import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'school.settings')
django.setup()

from exam.models import ExamResult
from django.db import transaction

count = 0
with transaction.atomic():
    for r in ExamResult.objects.select_related('exam').all():
        percentage = (r.marks_obtained / r.exam.total_marks) * 100 if r.exam.total_marks else 0
        if percentage >= 90:
            r.grade = 'A+'
            r.remarks = 'Excellent'
        elif percentage >= 80:
            r.grade = 'A'
            r.remarks = 'Very Good'
        elif percentage >= 70:
            r.grade = 'B+'
            r.remarks = 'Good'
        elif percentage >= 60:
            r.grade = 'B'
            r.remarks = 'Above Average'
        elif percentage >= 50:
            r.grade = 'C+'
            r.remarks = 'Average'
        elif percentage >= 40:
            r.grade = 'C'
            r.remarks = 'Pass'
        elif percentage >= 30:
            r.grade = 'D'
            r.remarks = 'Poor'
        else:
            r.grade = 'F'
            r.remarks = 'Fail'
        r.save()
        count += 1

print('Updated', count, 'ExamResult rows')