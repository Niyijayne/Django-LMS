from django.urls import path
from django.contrib.auth.views import LogoutView
from . import views

app_name = 'lms'

# URL configuration for LMS application
# Maps URLs to corresponding view functions
urlpatterns = [
    # Authentication 
    path('login/', views.login_view, name="login"),
    path('logout/', LogoutView.as_view(next_page="lms:login"), name="logout"),

    #Shared URLs - Help page and material download
    path('help/', views.help_page, name="help_page"),
    path('materials/download/<int:material_id>/', views.download_material, name='download_material'),
    
    #Student facing URLS
    path('student/dashboard/', views.student_dashboard, name='student_dashboard'),
    path('student/materials/<int:offering_id>/', views.student_course_materials, name='student_course_materials'),

    #Lecturer facing URLS
    path('lecturer/dashboard/', views.lecturer_dashboard, name='lecturer_dashboard'),
    path('lecturer/course/<int:offering_id>/materials/',views.lecturer_course_materials,name='lecturer_course_materials'),
    path('lecturer/course/<int:offering_id>/materials/upload/', views.lecturer_upload_material,name='lecturer_upload_material'),
    path('lecturer/course/<int:offering_id>/results/',views.lecturer_course_results,name='lecturer_course_results'),

    # Admin URLS (custom dashboard, NOT Django admin)
    path('dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('dashboard/users/', views.admin_users, name='admin_users'),
    path('dashboard/courses/', views.admin_courses, name='admin_courses'),
    path('dashboard/sessions/', views.admin_sessions, name='admin_sessions'),
    path('dashboard/departments/', views.admin_departments, name='admin_departments'),
    path('dashboard/course-offerings/', views.admin_course_offerings, name='admin_course_offerings'),
    path('dashboard/announcements/', views.admin_announcements, name='admin_announcements'),
    path("dashboard/support/", views.admin_support_requests, name="admin_support_requests"),
    path("dashboard/support/<int:request_id>/", views.support_request_detail, name="support_request_detail"),
]
   


