from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db.models import Count, Q
from datetime import datetime, timedelta
from .models import Student, Attendance
from .forms import StudentRegistrationForm, StudentProfileForm, AttendanceForm, BulkAttendanceForm


def is_admin(user):
    return user.is_staff or user.is_superuser


def home(request):
    return render(request, 'attendance/home.html')


def student_register(request):
    if request.method == 'POST':
        form = StudentRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            Student.objects.create(
                user=user,
                roll_number=form.cleaned_data['roll_number'],
                phone=form.cleaned_data['phone'],
                class_name=form.cleaned_data['class_name'],
                section=form.cleaned_data['section']
            )
            messages.success(request, 'Registration successful! You can now login.')
            return redirect('login')
    else:
        form = StudentRegistrationForm()
    return render(request, 'attendance/register.html', {'form': form})


def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            if user.is_staff:
                return redirect('admin_dashboard')
            else:
                return redirect('student_dashboard')
        else:
            messages.error(request, 'Invalid username or password')
    return render(request, 'attendance/login.html')


def user_logout(request):
    logout(request)
    messages.success(request, 'Logged out successfully!')
    return redirect('home')


@login_required
def student_dashboard(request):
    if request.user.is_staff:
        return redirect('admin_dashboard')
    
    try:
        student = request.user.student_profile
        total_days = Attendance.objects.filter(student=student).count()
        present_days = Attendance.objects.filter(student=student, status='present').count()
        absent_days = Attendance.objects.filter(student=student, status='absent').count()
        late_days = Attendance.objects.filter(student=student, status='late').count()
        
        attendance_percentage = (present_days / total_days * 100) if total_days > 0 else 0
        
        recent_attendance = Attendance.objects.filter(student=student)[:10]
        
        context = {
            'student': student,
            'total_days': total_days,
            'present_days': present_days,
            'absent_days': absent_days,
            'late_days': late_days,
            'attendance_percentage': round(attendance_percentage, 2),
            'recent_attendance': recent_attendance,
        }
        return render(request, 'attendance/student_dashboard.html', context)
    except Student.DoesNotExist:
        messages.error(request, 'Student profile not found.')
        return redirect('home')


@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    total_students = Student.objects.count()
    today = datetime.now().date()
    today_present = Attendance.objects.filter(date=today, status='present').count()
    today_absent = Attendance.objects.filter(date=today, status='absent').count()
    
    recent_attendance = Attendance.objects.all()[:10]
    students = Student.objects.all()[:10]
    
    context = {
        'total_students': total_students,
        'today_present': today_present,
        'today_absent': today_absent,
        'recent_attendance': recent_attendance,
        'students': students,
    }
    return render(request, 'attendance/admin_dashboard.html', context)


@login_required
@user_passes_test(is_admin)
def student_list(request):
    students = Student.objects.all()
    return render(request, 'attendance/student_list.html', {'students': students})


@login_required
@user_passes_test(is_admin)
def student_add(request):
    if request.method == 'POST':
        form = StudentRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            Student.objects.create(
                user=user,
                roll_number=form.cleaned_data['roll_number'],
                phone=form.cleaned_data['phone'],
                class_name=form.cleaned_data['class_name'],
                section=form.cleaned_data['section']
            )
            messages.success(request, 'Student added successfully!')
            return redirect('student_list')
    else:
        form = StudentRegistrationForm()
    return render(request, 'attendance/student_form.html', {'form': form, 'title': 'Add Student'})


@login_required
@user_passes_test(is_admin)
def student_edit(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        form = StudentProfileForm(request.POST, instance=student)
        if form.is_valid():
            student = form.save()
            user = student.user
            user.first_name = form.cleaned_data['first_name']
            user.last_name = form.cleaned_data['last_name']
            user.email = form.cleaned_data['email']
            user.save()
            messages.success(request, 'Student updated successfully!')
            return redirect('student_list')
    else:
        form = StudentProfileForm(instance=student)
    return render(request, 'attendance/student_form.html', {'form': form, 'title': 'Edit Student', 'student': student})


@login_required
@user_passes_test(is_admin)
def student_delete(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        student.user.delete()
        messages.success(request, 'Student deleted successfully!')
        return redirect('student_list')
    return render(request, 'attendance/student_confirm_delete.html', {'student': student})


@login_required
@user_passes_test(is_admin)
def mark_attendance(request):
    if request.method == 'POST':
        bulk_form = BulkAttendanceForm(request.POST)
        if bulk_form.is_valid():
            date = bulk_form.cleaned_data['date']
            class_name = bulk_form.cleaned_data.get('class_name')
            section = bulk_form.cleaned_data.get('section')
            
            students = Student.objects.all()
            if class_name:
                students = students.filter(class_name=class_name)
            if section:
                students = students.filter(section=section)
            
            for student in students:
                student_status = request.POST.get(f'status_{student.id}')
                if student_status:
                    Attendance.objects.update_or_create(
                        student=student,
                        date=date,
                        defaults={
                            'status': student_status,
                            'marked_by': request.user
                        }
                    )
            
            messages.success(request, f'Attendance marked for {students.count()} students!')
            return redirect('admin_dashboard')
    else:
        bulk_form = BulkAttendanceForm()
        students = Student.objects.all()
    
    return render(request, 'attendance/mark_attendance.html', {
        'bulk_form': bulk_form,
        'students': students
    })


@login_required
@user_passes_test(is_admin)
def attendance_report(request):
    attendances = Attendance.objects.all()
    
    # Filter by date range
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    class_name = request.GET.get('class_name')
    section = request.GET.get('section')
    
    if start_date:
        attendances = attendances.filter(date__gte=start_date)
    if end_date:
        attendances = attendances.filter(date__lte=end_date)
    if class_name:
        attendances = attendances.filter(student__class_name=class_name)
    if section:
        attendances = attendances.filter(student__section=section)
    
    return render(request, 'attendance/attendance_report.html', {
        'attendances': attendances,
        'start_date': start_date,
        'end_date': end_date,
        'class_name': class_name,
        'section': section,
    })


@login_required
def student_attendance_history(request):
    if request.user.is_staff:
        return redirect('admin_dashboard')
    
    try:
        student = request.user.student_profile
        attendances = Attendance.objects.filter(student=student)
        
        # Filter by month/year
        month = request.GET.get('month')
        year = request.GET.get('year')
        
        if month and year:
            attendances = attendances.filter(date__month=month, date__year=year)
        
        context = {
            'student': student,
            'attendances': attendances,
            'selected_month': month,
            'selected_year': year,
        }
        return render(request, 'attendance/student_attendance_history.html', context)
    except Student.DoesNotExist:
        messages.error(request, 'Student profile not found.')
        return redirect('home')