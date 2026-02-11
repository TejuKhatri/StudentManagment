"""
URL configuration for student project.
"""
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('', include('attendance.urls')),
    path('django-admin/', admin.site.urls),
]