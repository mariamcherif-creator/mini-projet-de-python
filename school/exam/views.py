# exam/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse
import csv
from home_auth.decorators import admin_or_teacher
from .models import Exam, ExamResult
from subject.models import Subject
from student.models import Student


@login_required
def exam_list(request):
    exams = Exam.objects.all()
    return render(request, 'exams/exams.html', {'exams': exams})


@login_required
@admin_or_teacher
def add_exam(request):
    subjects = Subject.objects.all()
    if request.method == 'POST':
        subject_id = request.POST.get('subject')
        Exam.objects.create(
            name=request.POST.get('name'),
            exam_date=request.POST.get('exam_date'),
            subject=Subject.objects.get(id=subject_id) if subject_id else None,
            class_name=request.POST.get('class_name'),
            start_time=request.POST.get('start_time'),
            end_time=request.POST.get('end_time'),
            total_marks=int(request.POST.get('total_marks', 100)),
        )
        messages.success(request, 'Exam added successfully!')
        return redirect('exam_list')
    return render(request, 'exams/add-exam.html', {'subjects': subjects})


@login_required
@admin_or_teacher
def edit_exam(request, pk):
    exam = get_object_or_404(Exam, pk=pk)
    subjects = Subject.objects.all()
    if request.method == 'POST':
        exam.name = request.POST.get('name', exam.name)
        exam.exam_date = request.POST.get('exam_date', exam.exam_date)
        exam.class_name = request.POST.get('class_name', exam.class_name)
        exam.start_time = request.POST.get('start_time', exam.start_time)
        exam.end_time = request.POST.get('end_time', exam.end_time)
        exam.total_marks = int(request.POST.get('total_marks', exam.total_marks))
        subject_id = request.POST.get('subject')
        if subject_id:
            exam.subject = Subject.objects.get(id=subject_id)
        exam.save()
        messages.success(request, 'Exam updated successfully!')
        return redirect('exam_list')
    return render(request, 'exams/edit-exam.html', {'exam': exam, 'subjects': subjects})


@login_required
@admin_or_teacher
def delete_exam(request, pk):
    exam = get_object_or_404(Exam, pk=pk)
    exam.delete()
    messages.success(request, 'Exam deleted successfully!')
    return redirect('exam_list')


@login_required
def exam_results(request, exam_id):
    exam = get_object_or_404(Exam, pk=exam_id)
    results = ExamResult.objects.filter(exam=exam)
    return render(request, 'exams/exam-results.html', {'exam': exam, 'results': results})


@login_required
@admin_or_teacher
def add_result(request, exam_id):
    exam = get_object_or_404(Exam, pk=exam_id)
    students = Student.objects.all()
    if request.method == 'POST':
        student_id = request.POST.get('student')
        if not student_id:
            messages.error(request, 'Please select a student.')
            return render(request, 'exams/add-result.html', {'exam': exam, 'students': students})

        student = get_object_or_404(Student, pk=student_id)

        # Check for existing result
        if ExamResult.objects.filter(exam=exam, student=student).exists():
            messages.error(request, f'Result for {student.first_name} {student.last_name} already exists for this exam.')
            return render(request, 'exams/add-result.html', {'exam': exam, 'students': students})

        ExamResult.objects.create(
            exam=exam,
            student=student,
            marks_obtained=int(request.POST.get('marks_obtained')),
            remarks=request.POST.get('remarks', ''),
        )
        messages.success(request, 'Result added successfully!')
        return redirect('exam_results', exam_id=exam.id)
    return render(request, 'exams/add-result.html', {'exam': exam, 'students': students})


@login_required
@admin_or_teacher
def edit_result(request, pk):
    result = get_object_or_404(ExamResult, pk=pk)
    if request.method == 'POST':
        result.marks_obtained = int(request.POST.get('marks_obtained', result.marks_obtained))
        result.remarks = request.POST.get('remarks', result.remarks)
        result.save()
        messages.success(request, 'Result updated successfully!')
        return redirect('exam_results', exam_id=result.exam.id)
    return render(request, 'exams/edit-result.html', {'result': result})


@login_required
@admin_or_teacher
def delete_result(request, pk):
    result = get_object_or_404(ExamResult, pk=pk)
    exam_id = result.exam.id
    result.delete()
    messages.success(request, 'Result deleted successfully!')
    return redirect('exam_results', exam_id=exam_id)


@login_required
@admin_or_teacher
def reset_random_exams(request):
    # Relance la génération d'examens de test en gardant les mêmes sujets/étudiants
    ExamResult.objects.all().delete()
    Exam.objects.all().delete()

    subjects = list(Subject.objects.all())
    students = list(Student.objects.all())
    if not subjects or not students:
        messages.error(request, 'Il faut d’abord des subjects et des students.')
        return redirect('exam_list')

    import random, datetime

    for i in range(1, 11):
        subj = random.choice(subjects)
        exam = Exam.objects.create(
            name=f'Auto Exam {i}',
            exam_date=datetime.date(2025, random.randint(1, 12), random.randint(1, 28)),
            subject=subj,
            class_name=random.choice(['L1 GINFO', 'L2 GINFO', 'L3 GINFO', 'M1 GINFO', 'M2 GINFO']),
            start_time=datetime.time(random.randint(8, 13), 0),
            end_time=datetime.time(random.randint(14, 18), 0),
            total_marks=100,
        )
        for student in random.sample(students, min(20, len(students))):
            marks = random.randint(30, 100)
            ExamResult.objects.create(exam=exam, student=student, marks_obtained=marks, remarks='Auto-generated')

    messages.success(request, 'Examens et résultats aléatoires générés.')
    return redirect('exam_list')


@login_required
def export_results_csv(request):
    results = ExamResult.objects.select_related('exam', 'student', 'exam__subject').all()

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="exam_results.csv"'

    writer = csv.writer(response)
    writer.writerow(['Exam', 'Subject', 'Class', 'Student', 'Student ID', 'Marks', 'Grade', 'Remarks'])

    for r in results:
        writer.writerow([
            r.exam.name,
            r.exam.subject.name if r.exam.subject else '',
            r.exam.class_name,
            f'{r.student.first_name} {r.student.last_name}',
            r.student.student_id,
            r.marks_obtained,
            r.grade,
            r.remarks,
        ])

    return response

