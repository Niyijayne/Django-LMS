
from django.db import models
from django.contrib.auth.models import User


# Represents an academic department within the intitution
# Linked to Student and Courses
class Department(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


# Represents and academic session within an institution
# (e.g) 2024/2025 - First Semester
# Organizes course offerings and results
class AcademicSession(models.Model):
    level = models.IntegerField(choices=[
        (1, 'ND1'),
        (2, 'ND2'),
        (3, 'HND1'),
        (4, 'HND2'),
    ])

    semester = models.IntegerField(choices=[
        (1, 'First Semester'),
        (2, 'Second Semester'),
    ])

    session = models.CharField(max_length=9) # e.g. 2024/2025

    is_current = models.BooleanField(default=False)

    class Meta: unique_together = ('session', 'level', 'semester')

    def __str__(self):
        return f"{self.session} - {self.get_level_display()} - {self.get_semester_display()}"


# Extends default Django User model to store roles: Admin, Studnet and Lecturer
# Enables Role Based Access Control (RBAC)
class Profile(models.Model):
    ROLE_CHOICES = (
        ('student', 'Student'),
        ('lecturer', 'Lecturer'),
        ('admin', 'Admin'),
    )

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True)

    def is_student(self):
        return self.role == 'student'

    def is_lecturer(self):
        return self.role == 'lecturer'

    def is_admin(self):
        return self.role == 'admin'

    def __str__(self):
        return f"{self.user.username} ({self.role})"


# Stores additional infromation for student users e.g. matriculation number, full name, date of birth e.t.c
# Linked to the user model
class Student(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    matric_number = models.CharField(max_length=20, unique=True, blank=True, null=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    middle_name = models.CharField(max_length=100, blank=True)
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True)
    date_of_birth = models.DateField(null=True, blank=True)

    GENDER_CHOICES = (
        ('Male', 'Male'),
        ('Female', 'Female'),
    )
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)

    def get_gpa(self, session):
        from services.gpa import calculate_gpa
        return calculate_gpa(self, session)
    
    def get_cgpa(self):
        from services.gpa import calculate_cgpa
        return calculate_cgpa(self)

    def __str__(self):
        return f"{self.matric_number} - {self.user.get_full_name()}"


# Represents a course offered by a department
class Course(models.Model):
    code = models.CharField(max_length=10, unique=True)
    title = models.CharField(max_length=100)
    unit = models.IntegerField()
    department = models.ForeignKey(Department, null=True, blank=True, on_delete=models.SET_NULL)
    lecturer = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)

    def __str__(self):
        return f"{self.code} - {self.title}"

# Links courses to a specific academic session
# Allows courses to be offered multiple times across sessions
class CourseOffering(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    session = models.ForeignKey(AcademicSession, on_delete=models.CASCADE)
    lecturer = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    semester = models.CharField(max_length=10, choices= (('First', 'First Semester'), ('Second', 'Second Semester'),) )
    class Meta: unique_together = ('course', 'session', 'semester')
    def __str__(self):
        return f"{self.course.code} - {self.session} - {self.course}"


# Represents a Student's enrollment to a specific course offering
# Used to track Course registration
class Enrollment(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    course_offering = models.ForeignKey(CourseOffering, on_delete=models.CASCADE)
    session = models.ForeignKey(AcademicSession, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.student} - {self.course_offering} ({self.session})"


# Stores academic results for a student in a course offering
class Result(models.Model):
    enrollment = models.OneToOneField(Enrollment, on_delete=models.CASCADE)
    score = models.FloatField(null=True, blank=True)
    grade = models.CharField(max_length=2, blank=True)
    grade_point = models.FloatField(null=True, blank=True)
    transcript_file = models.FileField(upload_to='transcripts/', null=True, blank=True)

    def save(self, *args, **kwargs):
        if self.score is not None:
            if self.score >= 80:
                self.grade, self.grade_point = 'A', 5.0
            elif self.score >= 60:
                self.grade, self.grade_point = 'B', 4.0
            elif self.score >= 50:
                self.grade, self.grade_point = 'C', 3.0
            elif self.score >= 45:
                self.grade, self.grade_point = 'D', 2.0
            elif self.score >= 40:
                self.grade, self.grade_point = 'E', 1.0
            else:
                self.grade, self.grade_point = 'F', 0.0

            super().save(*args, **kwargs)


# Stores learning materials uploaded for a course offering
# Accesible to enrolled students
class Material(models.Model):
    course_offering = models.ForeignKey(CourseOffering, on_delete=models.CASCADE)
    session = models.ForeignKey(AcademicSession, on_delete=models.CASCADE)
    title = models.CharField(max_length=100)
    file = models.FileField(upload_to='materials/')
    uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} ({self.course_offering})"


# Stores announcements and general academic updates passed from school administration 
class Announcement(models.Model):
    title = models.CharField(max_length=100)
    message = models.TextField()
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    session = models.ForeignKey(AcademicSession, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
    
# Represents a support request submitted by a student
# Allows Admins to track and update request status    
class SupportRequest(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    subject = models.CharField(max_length=200)
    message = models.TextField()
    submitted_at = models.DateTimeField(auto_now_add=True)
    STATUS_CHOICES = [
        ('Open', 'Open'),
        ('In Progress', 'In Progress'),
        ('Closed','Closed'),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Open')
    response = models.TextField(blank=True, null=True)
    responded_by = models.ForeignKey(User, blank=True, null=True, on_delete=models.SET_NULL)

    def __str__(self):
        return f"{self.student.user.username} - {self.subject[:30]}"
    
    