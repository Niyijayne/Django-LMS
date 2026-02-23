from ..models import Enrollment, Result

# Contains GPA/CGPA computation logic
#GPA Calculation
def calculate_gpa(student, session):
    enrollments = Enrollment.objects.filter(
        student=student,
        session=session
    )

    total_units = 0
    total_points = 0

    for enrollment in enrollments:
        try:
            result = enrollment.result
        except Result.DoesNotExist:
            continue

        unit = enrollment.course_offering.course.unit
        total_units += unit
        total_points += result.grade_point * unit
    if total_units == 0:
       return 0.0

    return round(total_points / total_units, 2) 

#CGPA Calculation
def calculate_cgpa(student):
    enrollments = Enrollment.objects.filter(student=student)

    total_units = 0
    total_points = 0

    for enrollment in enrollments:
        try:
            result = enrollment.result
        except Result.DoesNotExist:
            continue

        unit = enrollment.course_offering.course.unit
        total_units += unit
        total_points += result.grade_point * unit

    if total_units == 0:
        return 0.0

    return round(total_points / total_units, 2)  
    
