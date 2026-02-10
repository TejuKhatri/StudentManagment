from django.contrib import admin
from .models import Student, Attendance


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ['roll_number', 'get_full_name', 'class_name', 'section', 'phone', 'created_at']
    list_filter = ['class_name', 'section', 'created_at']
    search_fields = ['roll_number', 'user__first_name', 'user__last_name', 'phone']
    
    def get_full_name(self, obj):
        return obj.user.get_full_name()
    get_full_name.short_description = 'Full Name'


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ['student', 'date', 'status', 'marked_by', 'created_at']
    list_filter = ['status', 'date', 'student__class_name', 'student__section']
    search_fields = ['student__roll_number', 'student__user__first_name', 'student__user__last_name']
    date_hierarchy = 'date'