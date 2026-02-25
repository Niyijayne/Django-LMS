from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import Http404, FileResponse, HttpResponseForbidden, HttpResponse
from .models import Material, Enrollment, Student, Result, Announcement, Course, User, AcademicSession, Profile, CourseOffering, SupportRequest, Department
from lms.services.gpa import calculate_gpa, calculate_cgpa
from .forms import MaterialForm
from django.contrib.auth import authenticate, login, get_user_model

# Create your views here.

# ========== SHARED VIEWS(ALL USERS) ==========

# Handles User Authentication and redirect users to appropriate dashboards
def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)

            if user.is_superuser:
                return redirect("lms:admin_dashboard")
            elif user.is_staff:
                return redirect("lms:lecturer_dashboard")
            else:
                return redirect("lms:student_dashboard")

    return render(request, "lms/auth/login.html")


# Allows Authenticated users to download course materials
# Access may be restricted based on enrollment to course offering
@login_required
def download_material(request, material_id):
    material = get_object_or_404(Material, id=material_id)

    user = request.user

    # Admins can download anything
    if user.is_superuser:
        return FileResponse(
            material.file.open('rb'),
            as_attachment=True,
            filename=material.file.name.split('/')[-1]
        )

    # Profile must exist
    if not hasattr(user, 'profile'):
        raise Http404()

    profile = user.profile

    # Lecturers can download their department materials
    if profile.is_lecturer():
        if material.course.department == profile.department:
            return FileResponse(
                material.file.open('rb'),
                as_attachment=True,
                filename=material.file.name.split('/')[-1]
            )
        raise Http404()

    # Students must be enrolled in the course
    if profile.is_student():
        try:
            student = user.student
        except Student.DoesNotExist:
            raise Http404()
        
        enrolled = Enrollment.objects.filter(
            student= student,
            course_offering=material.course_offering,
            
        ).exists()

        if not enrolled:
            raise Http404()

        return FileResponse(
            material.file.open('rb'),
            as_attachment=True,
            filename=material.file.name.split('/')[-1]
        )

    raise Http404()

# Displays system user instructions and guidance
def help_page(request):
    role = "student"
    if request.user.is_superuser:
        role = "admin"
    elif request.user.is_staff:
        role="lecturer"
    return render(request, "lms/help.html", {"role": role})

# ========== STUDENT FACING VIEWS ==========

# Displays student dashboard with announcements, enrolled courses, results and support form
@login_required
def student_dashboard(request):
    #Ensure that profile belongs to a student
    if not hasattr(request.user, 'profile') or not request.user.profile.is_student():
        raise Http404
    #Ensure that user has a student account
    user = request.user
    try:
        student = user.student
    except Student.DoesNotExist:
        raise Http404("Student profile does not exist")
    
    #Get current academic session
    try:
        current_session = AcademicSession.objects.get(is_current=True)
    except AcademicSession.DoesNotExist:
        current_session = None

    #Courses the stuent is enrolled in for this session
    current_session = AcademicSession.objects.filter(is_current=True).first()

    if current_session:
        enrollments = (
            Enrollment.objects.filter(student=student, course_offering__session=current_session).select_related(
            'course_offering',
            'course_offering__course'
        )
        )

        courses = [
        enrollment.course_offering.course
        for enrollment in enrollments
        ]

        #materials uploaded for course offerings in current academic session
        materials = Material.objects.filter(
        course_offering__in=[enrollment.course_offering 
        for enrollment in enrollments])
        
    else:
        enrollments = []
        courses = []
        materials = []


    #Results for the current session
    results = Result.objects.filter(enrollment__in=enrollments)

    #GPA and CGPA calculation
    if current_session:
         gpa=calculate_gpa(student, current_session)
         cgpa = calculate_cgpa(student)
    else:
        gpa = None
        cgpa = None

    #displays announcements
    announcements = Announcement.objects.all().order_by('-created_at')

    
    #student support request display
    student = Student.objects.get(user=request.user)
    if request.method == "POST":
        subject = request.POST.get("subject")
        message = request.POST.get("message")
        

        if subject and message:
            SupportRequest.objects.create(
                student=student,
                subject=subject,
                message=message
            )
        return redirect("lms:student_dashboard")

    requests = SupportRequest.objects.filter(student=student).order_by("-submitted_at")

    context = {
        'student': student,
        'current_session': current_session,
        'results': results,
        'enrollments': enrollments,
        'courses':courses,
        'materials': materials,
        'gpa': gpa,
        'cgpa': cgpa,
        'announcements': announcements,
        "requests": requests
    }

    return render(request, 'lms/student/dashboard.html', context)

# Displays Course Materials for course offerings the student is enrolled in
@login_required
def student_course_materials(request, offering_id):
    student = get_object_or_404(Student, user=request.user)

    course_offering = get_object_or_404(
        CourseOffering,
        id=offering_id
    )

    # Permission check: student must be enrolled
    is_enrolled = Enrollment.objects.filter(
        student=student,
        course_offering=course_offering
    ).exists()

    if not is_enrolled:
        raise Http404()

    materials = Material.objects.filter(
        course_offering=course_offering
    ).order_by('-created_at')

    context = {
        'course_offering': course_offering,
        'materials': materials
    }

    return render(
        request,
        'lms/student/course_materials.html', context
    )

# ========== LECTURER FACING VIEWS ==========

#Displays lecturer dashboard with course offerings and statistics e.g courses lectured, student enrolled, materials upladed e.t.c
@login_required
def lecturer_dashboard(request):
    user = request.user

    # Check if account belongs to a lecturer
    if not user.is_staff:
        raise Http404()

    # Current academic session
    current_session = AcademicSession.objects.filter(is_current=True).first()

    course_offerings = CourseOffering.objects.filter(
        lecturer=user,
        session=current_session
    ).select_related('course', 'session')

    # Course statistics
    total_courses = course_offerings.count()
    total_students = Enrollment.objects.filter(
        course_offering__in=course_offerings
    ).count()
    total_materials = Material.objects.filter(
        course_offering__in=course_offerings
    ).count()

    context = {
        'course_offerings': course_offerings,
        'total_courses': total_courses,
        'total_students': total_students,
        'total_materials': total_materials,
    }

    return render(request, 'lms/lecturer/dashboard.html', context)

#Displays course materials uploaded by user per course offering
@login_required
def lecturer_course_materials(request, offering_id):
    user = request.user

    # Lecturer check
    if not user.is_staff:
        raise Http404()

    course_offering = get_object_or_404(
        CourseOffering,
        id=offering_id,
        lecturer=user
    )

    materials = Material.objects.filter(
        course_offering=course_offering
    ).order_by('-created_at')

    return render(
        request,
        'lms/lecturer/course_materials.html',
        {
            'course_offering': course_offering,
            'materials': materials
        }
    )

#Displays material upload form 
@login_required
def lecturer_upload_material(request, offering_id):
    user = request.user

    #Lecturer Check
    if not user.is_staff:
        raise Http404()

    course_offering = get_object_or_404(
    CourseOffering,
        id=offering_id,
        lecturer=user
    )

    # Upload form
    if request.method == 'POST':
        form = MaterialForm(request.POST, request.FILES)
        if form.is_valid():
            material = form.save(commit=False)
            material.course_offering = course_offering
            material.uploaded_by = user
            material.session = course_offering.session
            material.save()
            return redirect(
                'lms:lecturer_course_materials', offering_id=offering_id
            )
    else:
        form = MaterialForm()

    return render(
        request,
        'lms/lecturer/upload_material.html',
        {
            'course_offering': course_offering,
            'form': form
        }
    )

# Displays Results upload page for students enrolled in a course offering
@login_required
def lecturer_course_results(request, offering_id):
    user = request.user
    #User check
    if not user.is_staff:
        raise Http404()
    course_offering = get_object_or_404(
    CourseOffering,
        id=offering_id,
        lecturer=user
    )

    enrollments = Enrollment.objects.filter(
    course_offering=course_offering
    ).select_related('student__user')

    # Results upload
    if request.method == "POST":
        for enrollment in enrollments:
            score_val = request.POST.get(f"score_{enrollment.id}")

            if score_val: result, created = Result.objects.get_or_create(
                    enrollment=enrollment
                )

        result.score = float(score_val)

        result.save()

        return redirect(
            'lms:lecturer_course_results',
        offering_id=offering_id
        )

    # build results map for display
    results = Result.objects.filter(enrollment__in=enrollments)
    results_map = {r.enrollment_id: r for r in results}

    context = {
        "course_offering": course_offering,
        "enrollments": enrollments,
        "results_map": results_map,
    }

    return render(
        request,
        "lms/lecturer/course_results.html",
        context
    )




# ========== ADMIN FACING VIEWS ===========

# Simple staff check
def is_admin(user):
    return user.is_staff

# Displays admin dashboard with system statistics such as total students, lecturers e.t.c
@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    context = {
        "total_students": Student.objects.count(),
        "total_lecturers": User.objects.filter(is_staff=True).exclude(is_superuser=True).count(),
        "total_courses": Course.objects.count(),
        "total_offerings": CourseOffering.objects.count(),
        "total_enrollments": Enrollment.objects.count(),
        "total_results": Result.objects.count(),
        "total_announcements": Announcement.objects.count(),
    }
    return render(request, 'lms/admin/dashboard.html', context)

# Displays Sessions Page for addition of sessions and viewing of current sessions
@login_required
@user_passes_test(is_admin)
def admin_sessions(request):

    # Create new academic session
    if request.method == "POST":
        session = request.POST.get("session")
        level = request.POST.get("level")
        semester = request.POST.get("semester")
        if session and level and semester:
            AcademicSession.objects.create(
                session=session,
                level=level,
                semester=semester
            )
        return redirect("lms:admin_sessions")

    #list current sessions
    sessions = AcademicSession.objects.all().order_by("-id")

    return render(request, "lms/admin/sessions.html", {
        "sessions": sessions
    })

#Allows admin to create new departments and view current ones
@login_required
@user_passes_test(is_admin)
def admin_departments(request):

    #create department
    if request.method == "POST":
        name = request.POST.get("name")
        if name:
            Department.objects.create(name=name)
        return redirect("lms:admin_departments")

    #list current departments
    departments = Department.objects.all()

    return render(request, "lms/admin/departments.html", {
        "departments": departments
    })


#Allows Admin to create new acdemic courses and view current courses
@login_required
@user_passes_test(is_admin)
def admin_courses(request):

    #create new course
    if request.method == "POST":
        title = request.POST.get("title")
        code = request.POST.get("code")
        unit = request.POST.get("unit")
        department_id = request.POST.get("department")

        #link course to department
        if title and code and unit and department_id:
            department = Department.objects.get(id=department_id)

            Course.objects.create(
                title=title,
                code=code,
                unit=unit,
                department=department
            )

        return redirect("lms:admin_courses")

    #list current courses with department
    courses = Course.objects.select_related("department").all()
    departments = Department.objects.all()

    return render(request, "lms/admin/courses.html", {
        "courses": courses,
        "departments": departments
    })


# Allows Admin to create and view course offerings
@login_required
@user_passes_test(is_admin)
def admin_course_offerings(request):

    # CREATE COURSE OFFERING
    if request.method == "POST" and request.POST.get("action") == "add_offering":
        course_id = request.POST.get("course")
        session_id = request.POST.get("session")
        lecturer_id = request.POST.get("lecturer")

        if course_id and session_id and lecturer_id:
            CourseOffering.objects.create(
                course_id=course_id,
                session_id=session_id,
                lecturer_id=lecturer_id
            )

        return redirect("lms:admin_course_offerings")

    # ENROLL STUDENT
    if request.method == "POST" and request.POST.get("action") == "enroll_student":
        student_id = request.POST.get("student")
        offering_id = request.POST.get("offering")

        if student_id and offering_id:
            offering = CourseOffering.objects.get(id=offering_id)

            # prevent duplicate enrollment
            if not Enrollment.objects.filter(
                student_id=student_id,
                course_offering=offering
            ).exists():

                Enrollment.objects.create(
                    student_id=student_id,
                    course_offering=offering,
                    session=offering.session
                )

        return redirect("lms:admin_course_offerings")

    # LIST DATA
    offerings = CourseOffering.objects.select_related(
        "course", "session", "lecturer"
    ).all()

    courses = Course.objects.all()
    sessions = AcademicSession.objects.all()
    lecturers = User.objects.filter(is_staff=True)
    students = Student.objects.all()

    enrollments = Enrollment.objects.select_related(
        "student", "course_offering"
    )

    return render(request, "lms/admin/course_offerings.html", {
        "offerings": offerings,
        "courses": courses,
        "sessions": sessions,
        "lecturers": lecturers,
        "students": students,
        "enrollments": enrollments
    })


# Allows Admin to create and view announcements
@login_required
@user_passes_test(is_admin)
def admin_announcements(request):
    #create announcements
    if request.method == "POST":
        title = request.POST.get("title")
        message = request.POST.get("message")

        if title and message:
            Announcement.objects.create(
                title=title,
                message=message,
                created_by=request.user
            )

        return redirect("lms:admin_announcements")

    announcements = Announcement.objects.all().order_by("-created_at")

    return render(request, "lms/admin/announcements.html", {
        "announcements": announcements
    })

# Allows admin to create new user, assign profile, and add student records if applicable
@login_required
@user_passes_test(is_admin)
def admin_users(request):
    User = get_user_model()
    users = User.objects.all()
    students = User.objects.filter(is_staff=False)
    lecturers = User.objects.filter(is_staff=True).exclude(is_superuser=True)
    departments = Department.objects.all()

    #create user
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        #profile
        role = request.POST.get("role")
        # Student records
        department_id = request.POST.get("department")
        matric_number = request.POST.get("matric_number")
        full_name = request.POST.get("full_name")

        #prevent duplicate usernames
        if User.objects.filter(username=username).exists():
            return redirect("lms:admin_users")
        
        user = User.objects.create_user(username=username, email=email, password=password)
        if role == "lecturer":
            user.is_staff=True
            user.save()

        elif role == "admin":
            user.is_staff=True
            user.is_superuser=True
            user.save()
        
        #create profile
        Profile.objects.create(user=user, role=role)
        if role == "student":
            full_name = request.POST.get("full_name", "").strip()
            matric_number = request.POST.get("matric_number", "").strip()
            department_id = request.POST.get("department")

            if not full_name or not matric_number or not department_id:
                user.delete()
                return redirect("lms:admin_users")

            first_name, *last_name = full_name.split(" ", 1)
            last_name = last_name[0] if last_name else ""
            department = Department.objects.get(id=department_id)

            Student.objects.create(
                user=user,
                first_name=first_name,
                last_name=last_name,
                matric_number=matric_number,
                department=department
            )
        
        return redirect("lms:admin_users")   
    
    context = {
        "users": users,
        "lecturers": lecturers,
        "departments": departments
    }
    return render(request, 'lms/admin/users.html', context)

# Displays student support requests and status
@login_required
@user_passes_test(is_admin)
def admin_support_requests(request):
    requests = SupportRequest.objects.select_related("student__user").all().order_by("-submitted_at")

    return render(request, "lms/admin/support_requests.html", {
        "requests": requests
    })


# Displays detailed student support requests and resolution progress
@login_required
@user_passes_test(is_admin)
def support_request_detail(request, request_id):

    support_request = get_object_or_404(SupportRequest, id=request_id)
    if request.method == "POST":
        new_status = request.POST.get("status")
        support_request.status = new_status
        support_request.responded_by = request.user
        support_request.save()
    
        return redirect("lms:admin_support_requests")
    return render(request, "lms/admin/support_detail.html", {"support_request": support_request})
