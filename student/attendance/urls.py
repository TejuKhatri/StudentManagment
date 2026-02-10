from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.student_register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    
    # Student URLs
    path('student/dashboard/', views.student_dashboard, name='student_dashboard'),
    path('student/attendance/history/', views.student_attendance_history, name='student_attendance_history'),
    
    # Admin URLs
    path('admin/dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin/students/', views.student_list, name='student_list'),
    path('admin/students/add/', views.student_add, name='student_add'),
    path('admin/students/edit/<int:pk>/', views.student_edit, name='student_edit'),
    path('admin/students/delete/<int:pk>/', views.student_delete, name='student_delete'),
    path('admin/attendance/mark/', views.mark_attendance, name='mark_attendance'),
    path('admin/attendance/report/', views.attendance_report, name='attendance_report'),
]