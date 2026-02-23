# Learning Management System (LMS)

## Overview

This is a web-based Learning Management System (LMS) developed using Django.  
The system is designed to manage academic sessions, courses, enrollments, results, announcements, support requests and automate GPA/CGPA calculation within an educational institution.

The system supports three primary roles:
- Admin
- Lecturer
- Student

## Features

### Admin
- Manage academic sessions
- Manage departments
- Manage courses
- Assign lecturers to course offerings
- View enrollments
- View student results
- Post announcements
- View and resolve support requests

### Lecturer
- View assigned course offerings
- Upload course materials
- Add student results

### Student
- View enrolled courses
- Download course materials
- View results
- Submit support requests

## Technology Stack

- Python
- Django
- HTML
- CSS
- Bootstrap
- SQLite (default database)

## Installation & Setup	

1.	Clone the repository:

Git clone <repository-url>

2.	Navigate into the project folder:

   Cd my_lms_project

3.	Create and activate a virtual environment:

   Python -m venvenv
Env\Scripts\activate  (Windows)

4.	Install dependencies:

   Pip install -r requirements.txt

5.	Run migrations:

   Python manage.py migrate

6.	Create a superuser:

   Python manage.pycreatesuperuser

7.	Start the development server:

   Python manage.pyrunserver

8.	Open in browser:

http://127.0.0.1:8000/

## Default Roles

- Admin: Full system management access
- Lecturer: Manages assigned courses and student results
- Student: Accesses course materials, results, and support services

## System Structure

- Custom admin dashboard for institutional operations
- Django built-in admin for technical management
- Role-based authentication and authorization
- Modular app structure for scalability

## Future Improvements

- Email notifications
- File storage optimization
- Enhanced reporting and analytics

## Author

Developed in partial fulfillment for the award of National Diploma in computer software engineering
