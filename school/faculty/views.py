# faculty/views.py
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Avg, Count
import datetime
import random
from student.models import Student
from teacher.models import Teacher
from department.models import Department
from subject.models import Subject
from exam.models import Exam, ExamResult


def index(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'authentication/login.html')


@login_required
def dashboard(request):
    if hasattr(request.user, 'is_admin') and request.user.is_admin:
        return redirect('admin_dashboard')
    elif hasattr(request.user, 'is_teacher') and request.user.is_teacher:
        return redirect('teacher_dashboard')
    else:
        # Student dashboard - personalized
        year = int(request.GET.get('year', datetime.date.today().year))
        months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']

        # Get student's personal data
        student = None
        if hasattr(request.user, 'student_profile') and request.user.student_profile:
            student = request.user.student_profile

        # Personal exam results
        personal_results = []
        personal_avg = 0
        personal_grades = {'A+': 0, 'A': 0, 'B+': 0, 'B': 0, 'C+': 0, 'C': 0, 'D': 0, 'F': 0}
        if student:
            personal_results = ExamResult.objects.filter(student=student).select_related('exam__subject')
            if personal_results.exists():
                personal_avg = personal_results.aggregate(avg=Avg('marks_obtained'))['avg'] or 0
                for result in personal_results:
                    personal_grades[result.grade] += 1

        # System-wide data (for comparison)
        random.seed(year + (request.user.id if request.user.is_authenticated else 0))
        students_by_month = []
        teachers_by_month = []

        for m in range(1, 13):
            s_count = Student.objects.filter(joining_date__year=year, joining_date__month=m).count()
            t_count = Teacher.objects.filter(joining_date__year=year, joining_date__month=m).count()

            if s_count == 0:
                s_count = random.randint(5, 20)
            if t_count == 0:
                t_count = random.randint(1, 5)

            students_by_month.append(s_count)
            teachers_by_month.append(t_count)

        boys_count = Student.objects.filter(gender='Male', joining_date__year=year).count()
        girls_count = Student.objects.filter(gender='Female', joining_date__year=year).count()

        if boys_count == 0 and girls_count == 0:
            boys_count = random.randint(20, 80)
            girls_count = random.randint(20, 70)

        # Student exam performance data (system-wide, year-specific)
        results_for_year = ExamResult.objects.filter(exam__exam_date__year=year)
        avg_scores_by_month = []
        for m in range(1, 13):
            monthly = results_for_year.filter(exam__exam_date__month=m)
            if monthly.exists():
                avg = monthly.aggregate(avg=Avg('marks_obtained'))['avg'] or 0
            else:
                avg = random.uniform(50, 85)
            avg_scores_by_month.append(round(avg, 1))

        top_subjects = (
            results_for_year
            .values('exam__subject__name')
            .annotate(avg_score=Avg('marks_obtained'), result_count=Count('id'))
            .order_by('-avg_score')[:5]
        )

        context = {
            'student': student,
            'personal_results': personal_results,
            'personal_avg': round(personal_avg, 1) if personal_avg else 0,
            'personal_grades': personal_grades,
            'total_students': Student.objects.count(),
            'total_teachers': Teacher.objects.count(),
            'total_departments': Department.objects.count(),
            'total_subjects': Subject.objects.count(),
            'total_exams': Exam.objects.count(),
            'total_results': ExamResult.objects.count(),
            'chart_year': year,
            'chart_months': months,
            'chart_students_by_month': students_by_month,
            'chart_teachers_by_month': teachers_by_month,
            'chart_boys': boys_count,
            'chart_girls': girls_count,
            'chart_average_scores_by_month': avg_scores_by_month,
            'top_subjects': top_subjects,
        }
        return render(request, 'students/student-dashboard.html', context)


@login_required
def admin_dashboard(request):
    if not (request.user.is_superuser or getattr(request.user, 'is_admin', False)):
        messages.error(request, "Accès refusé. Vous n'êtes pas administrateur.")
        return redirect('dashboard')

    year = int(request.GET.get('year', datetime.date.today().year))
    months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']

    students_by_month, teachers_by_month = [], []

    # If records exist for the year, use real values; otherwise generate deterministic random data
    random.seed(year)
    for m in range(1, 13):
        s_count = Student.objects.filter(joining_date__year=year, joining_date__month=m).count()
        t_count = Teacher.objects.filter(joining_date__year=year, joining_date__month=m).count()

        if s_count == 0:
            s_count = random.randint(15, 65)
        if t_count == 0:
            t_count = random.randint(3, 22)

        students_by_month.append(s_count)
        teachers_by_month.append(t_count)

    boys_count = Student.objects.filter(gender='Male', joining_date__year=year).count()
    girls_count = Student.objects.filter(gender='Female', joining_date__year=year).count()

    if boys_count == 0 and girls_count == 0:
        boys_count = random.randint(200, 500)
        girls_count = random.randint(180, 520)

    # Class dropdown data for exam-vs-students widget
    classes = list(Student.objects.order_by('student_class').values_list('student_class', flat=True).distinct())
    selected_class = request.GET.get('class', classes[0] if classes else None)

    exams_by_month = [0] * 12
    if selected_class:
        class_exams = Exam.objects.filter(class_name=selected_class, exam_date__year=year)
    else:
        class_exams = Exam.objects.filter(exam_date__year=year)

    for exam in class_exams:
        if exam.exam_date:
            m = exam.exam_date.month - 1
            if 0 <= m < 12:
                exams_by_month[m] += 1

    context = {
        'total_students': Student.objects.count(),
        'total_teachers': Teacher.objects.count(),
        'total_departments': Department.objects.count(),
        'total_subjects': Subject.objects.count(),
        'total_exams': Exam.objects.count(),
        'total_results': ExamResult.objects.count(),
        'chart_year': year,
        'chart_months': months,
        'chart_students_by_month': students_by_month,
        'chart_teachers_by_month': teachers_by_month,
        'chart_boys': boys_count,
        'chart_girls': girls_count,
        'classes': classes,
        'selected_class': selected_class,
        'chart_exams_by_month': exams_by_month,
    }
    return render(request, 'Home/index.html', context)


@login_required
def teacher_dashboard(request):
    if not getattr(request.user, 'is_teacher', False) and not request.user.is_superuser:
        messages.error(request, "Accès refusé. Vous n'êtes pas enseignant.")
        return redirect('dashboard')

    year = int(request.GET.get('year', datetime.date.today().year))
    months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']

    # Get teacher's personal data
    teacher = None
    if hasattr(request.user, 'teacher_profile') and request.user.teacher_profile:
        teacher = request.user.teacher_profile

    # Fallback: recherche d'enseignant par email si pas encore lié
    if not teacher and request.user.email:
        teacher = Teacher.objects.filter(email__iexact=request.user.email).first()

    # Optionnel : liaison user->teacher (une seule fois)
    if teacher and not getattr(request.user, 'teacher_profile', None):
        try:
            if teacher.user is None:
                teacher.user = request.user
                teacher.save(update_fields=['user'])
        except Exception:
            pass

    # Liste tous les enseignants pour la sélection (superuser/admin) ou pour permettre autres profs
    all_teachers = Teacher.objects.all()
    selected_teacher_id = request.GET.get('teacher_id')

    if selected_teacher_id:
        selected_teacher = all_teachers.filter(id=selected_teacher_id).first()
    else:
        selected_teacher = teacher or (all_teachers.first() if all_teachers.exists() else None)

    # Mono suivant selected_teacher
    teacher = selected_teacher

    # Get teacher's subjects and related data
    teacher_subjects = Subject.objects.filter(teacher=teacher) if teacher else []
    teacher_exams = Exam.objects.filter(subject__in=teacher_subjects) if teacher else []
    teacher_students = Student.objects.filter(student_class__in=[exam.class_name for exam in teacher_exams]).distinct() if teacher_exams else []
    upcoming_exams = teacher_exams.filter(exam_date__gte=datetime.date.today()).order_by('exam_date')[:5] if teacher_exams else []

    teacher_class_names = list(teacher_subjects.values_list('name', flat=True)) if teacher else []

    students_by_month = []
    exams_by_month = []
    for m in range(1, 13):
        s_count = Student.objects.filter(
            student_class__in=[exam.class_name for exam in teacher_exams],
            joining_date__year=year,
            joining_date__month=m
        ).count() if teacher_exams else 0

        e_count = teacher_exams.filter(exam_date__year=year, exam_date__month=m).count() if teacher_exams else 0

        students_by_month.append(s_count)
        exams_by_month.append(e_count)

    boys_count = Student.objects.filter(student_class__in=[exam.class_name for exam in teacher_exams], gender='Male', joining_date__year=year).count() if teacher_exams else 0
    girls_count = Student.objects.filter(student_class__in=[exam.class_name for exam in teacher_exams], gender='Female', joining_date__year=year).count() if teacher_exams else 0

    if not teacher_exams and boys_count == 0 and girls_count == 0:
        boys_count = random.randint(70, 220)
        girls_count = random.randint(60, 210)

    # Teacher's exam results statistics
    teacher_exam_results = ExamResult.objects.filter(exam__subject__teacher=teacher).select_related('exam', 'student') if teacher else []
    teacher_avg_score = teacher_exam_results.aggregate(avg=Avg('marks_obtained'))['avg'] or 0 if teacher_exam_results else 0
    teacher_pass_rate = (teacher_exam_results.filter(marks_obtained__gte=50).count() / teacher_exam_results.count() * 100) if teacher_exam_results else 0

    # Grade distribution for donut chart
    grade_counts = [0, 0, 0, 0, 0]  # A, B, C, D, F
    grade_labels = ['A (90-100%)', 'B (80-89%)', 'C (70-79%)', 'D (60-69%)', 'F (<60%)']

    if teacher_exam_results:
        for result in teacher_exam_results:
            score = result.marks_obtained
            if score >= 90:
                grade_counts[0] += 1
            elif score >= 80:
                grade_counts[1] += 1
            elif score >= 70:
                grade_counts[2] += 1
            elif score >= 60:
                grade_counts[3] += 1
            else:
                grade_counts[4] += 1

    # Recent exam results for table
    recent_results = teacher_exam_results.order_by('-exam__exam_date')[:10] if teacher_exam_results else []

    context = {
        'year': year,
        'chart_year': year,
        'chart_months': months,
        'chart_students_by_month': students_by_month,
        'chart_teachers_by_month': exams_by_month,
        'chart_boys': boys_count,
        'chart_girls': girls_count,
        'teacher': teacher,
        'all_teachers': all_teachers,
        'selected_teacher_id': selected_teacher.id if selected_teacher else None,
        'teacher_avg_score': round(teacher_avg_score, 1) if teacher_avg_score else 0,
        'teacher_pass_rate': round(teacher_pass_rate, 1) if teacher_pass_rate else 0,
        'teacher_exam_count': teacher_exam_results.count() if teacher_exam_results else 0,
        'total_subjects': len(teacher_subjects),
        'total_students': len(teacher_students),
        'total_exams': len(teacher_exams),
        'upcoming_exams': upcoming_exams,
        'recent_results': recent_results,
        'teacher_donut_data': {
            'labels': grade_labels,
            'series': grade_counts
        },
        'years': list(range(2022, 2028))
    }
    return render(request, 'Home/teacher-dashboard.html', context)


@login_required
def teacher_results(request):
    if not (request.user.is_superuser or getattr(request.user, 'is_admin', False) or getattr(request.user, 'is_teacher', False)):
        messages.error(request, "Accès refusé. Vous n'êtes pas enseignant ou administrateur.")
        return redirect('dashboard')

    teacher = None
    if hasattr(request.user, 'teacher_profile') and request.user.teacher_profile:
        teacher = request.user.teacher_profile

    if teacher:
        teacher_subjects = Subject.objects.filter(teacher=teacher)
        exam_results = ExamResult.objects.filter(
            exam__subject__in=teacher_subjects
        ).select_related('exam__subject', 'student').order_by('-exam__exam_date', '-marks_obtained')
    else:
        # Admins and superusers see all results; non-teachers are blocked earlier
        teacher_subjects = Subject.objects.all() if (request.user.is_superuser or getattr(request.user, 'is_admin', False)) else Subject.objects.none()
        exam_results = ExamResult.objects.all().select_related('exam__subject', 'student').order_by('-exam__exam_date', '-marks_obtained')

    # Statistics
    total_results = exam_results.count()
    avg_score = exam_results.aggregate(avg=Avg('marks_obtained'))['avg'] or 0
    pass_rate = (exam_results.filter(marks_obtained__gte=50).count() / total_results * 100) if total_results > 0 else 0

    # Grade distribution
    grade_counts = {'A+': 0, 'A': 0, 'B+': 0, 'B': 0, 'C+': 0, 'C': 0, 'D': 0, 'F': 0}
    for result in exam_results:
        grade_counts[result.grade] += 1

    context = {
        'teacher': teacher,
        'exam_results': exam_results,
        'total_results': total_results,
        'avg_score': round(avg_score, 1),
        'pass_rate': round(pass_rate, 1),
        'grade_counts': grade_counts,
        'teacher_subjects': teacher_subjects,
    }
    return render(request, 'faculty/teacher-results.html', context)


from django.db.models import Q

@login_required
def search_view(request):
    query = request.GET.get('q', '')
    students = []
    teachers = []
    if query:
        students = Student.objects.filter(
            Q(first_name__icontains=query) | 
            Q(last_name__icontains=query) | 
            Q(student_id__icontains=query)
        )
        teachers = Teacher.objects.filter(
            Q(first_name__icontains=query) | 
            Q(last_name__icontains=query) | 
            Q(teacher_id__icontains=query)
        )
    context = {
        'query': query,
        'students': students,
        'teachers': teachers
    }
    return render(request, 'Home/search-results.html', context)
