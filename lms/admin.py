from django.contrib import admin
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin
from .models import Department, AcademicSession, Student, Profile, Course, Enrollment, Result, Material, Announcement, CourseOffering, SupportRequest


# Register your models here.
# Registers application models with Django admin interface
admin.site.register(Department)
admin.site.register(AcademicSession)
admin.site.register(Student)
admin.site.register(Profile)
admin.site.register(Course)
admin.site.register(CourseOffering)
admin.site.register(SupportRequest)


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ('student', 'course_offering', 'session')
    list_filter = ('session', 'course_offering')
    search_fields = ['student__matric_number', 'course__code']

    # Function to show academic year from related session
    def academic_year_display(self, obj):
        return obj.session.session if obj.session else 'N/A'
    academic_year_display.short_description = 'Academic Session'
    

@admin.register(Result)
class ResultsAdmin(admin.ModelAdmin):
    list_display = ('enrollment', 'student_name', 'course_code', 'score', 'grade', 'grade_point')
    list_filter = ('enrollment__session', 'grade')
    search_fields = ['enrollment__student__matric_number', 'enrollment__course__CourseCode']

    # Correctly traverse to the student's first and last name
    def student_name(self, obj):
        # obj is a Results instance
        # obj.enrollment is the Enrollment instance
        # obj.enrollment.student is the Students instance
        student = obj.enrollment.student
        return f"{student.first_name} {student.last_name}"
    student_name.short_description = 'Student'

    # Show course code from enrollment
    def course_code(self, obj):
        return obj.enrollment.course_offering.course.code
    course_code.short_description = 'Course'

admin.site.register(Material)
admin.site.register(Announcement)

class StudentInline(admin.StackedInline):
    model = Student
    can_delete = False

admin.site.unregister(User)
admin.site.register(User)
