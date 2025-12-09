from fastapi import APIRouter, HTTPException, status, Depends
from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import List
import uuid
from datetime import datetime, timezone

from models import (
    StudentCreate, StudentResponse, FacultyCreate, FacultyResponse,
    CourseCreate, Course, CourseOfferingCreate, CourseOfferingDetail,
    FacultyCourseAssignmentCreate, UserResponse
)
from auth_utils import require_role, hash_password
from audit_utils import create_audit_log

router = APIRouter(prefix="/admin", tags=["Admin"])

def get_db():
    from server import db
    return db

# Student Management
@router.post("/students", response_model=StudentResponse)
async def create_student(
    student: StudentCreate,
    current_user: dict = Depends(require_role("admin")),
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    """Create a new student user"""
    # Check if email already exists
    existing_user = await db.users.find_one({"email": student.email})
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Check if roll number already exists
    existing_roll = await db.students.find_one({"roll_no": student.roll_no})
    if existing_roll:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Roll number already exists"
        )
    
    # Create user
    user_id = str(uuid.uuid4())
    user_data = {
        "user_id": user_id,
        "email": student.email,
        "password_hash": hash_password(student.password),
        "role": "student",
        "is_active": True,
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    await db.users.insert_one(user_data)
    
    # Create student record
    student_id = str(uuid.uuid4())
    student_data = {
        "student_id": student_id,
        "user_id": user_id,
        "roll_no": student.roll_no,
        "program": student.program,
        "department": student.department,
        "semester": student.semester,
        "admission_year": student.admission_year,
        "status": "active"
    }
    await db.students.insert_one(student_data)
    
    # Audit log
    await create_audit_log(db, current_user["user_id"], "create", "student", student_id, None, student_data)
    
    return StudentResponse(
        student_id=student_id,
        user_id=user_id,
        email=student.email,
        roll_no=student.roll_no,
        program=student.program,
        department=student.department,
        semester=student.semester,
        admission_year=student.admission_year,
        status="active"
    )

@router.get("/students", response_model=List[StudentResponse])
async def list_students(
    current_user: dict = Depends(require_role("admin")),
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    """List all students"""
    students = await db.students.find({}, {"_id": 0}).to_list(1000)
    
    result = []
    for student in students:
        user = await db.users.find_one({"user_id": student["user_id"]}, {"_id": 0})
        result.append(StudentResponse(
            student_id=student["student_id"],
            user_id=student["user_id"],
            email=user["email"],
            roll_no=student["roll_no"],
            program=student["program"],
            department=student["department"],
            semester=student["semester"],
            admission_year=student["admission_year"],
            status=student["status"]
        ))
    
    return result

# Faculty Management
@router.post("/faculty", response_model=FacultyResponse)
async def create_faculty(
    faculty: FacultyCreate,
    current_user: dict = Depends(require_role("admin")),
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    """Create a new faculty user"""
    # Check if email already exists
    existing_user = await db.users.find_one({"email": faculty.email})
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Check if employee_id already exists
    existing_emp = await db.faculty.find_one({"employee_id": faculty.employee_id})
    if existing_emp:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Employee ID already exists"
        )
    
    # Create user
    user_id = str(uuid.uuid4())
    user_data = {
        "user_id": user_id,
        "email": faculty.email,
        "password_hash": hash_password(faculty.password),
        "role": "faculty",
        "is_active": True,
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    await db.users.insert_one(user_data)
    
    # Create faculty record
    faculty_id = str(uuid.uuid4())
    faculty_data = {
        "faculty_id": faculty_id,
        "user_id": user_id,
        "employee_id": faculty.employee_id,
        "department": faculty.department,
        "designation": faculty.designation
    }
    await db.faculty.insert_one(faculty_data)
    
    # Audit log
    await create_audit_log(db, current_user["user_id"], "create", "faculty", faculty_id, None, faculty_data)
    
    return FacultyResponse(
        faculty_id=faculty_id,
        user_id=user_id,
        email=faculty.email,
        employee_id=faculty.employee_id,
        department=faculty.department,
        designation=faculty.designation
    )

@router.get("/faculty", response_model=List[FacultyResponse])
async def list_faculty(
    current_user: dict = Depends(require_role("admin")),
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    """List all faculty"""
    faculty_list = await db.faculty.find({}, {"_id": 0}).to_list(1000)
    
    result = []
    for fac in faculty_list:
        user = await db.users.find_one({"user_id": fac["user_id"]}, {"_id": 0})
        result.append(FacultyResponse(
            faculty_id=fac["faculty_id"],
            user_id=fac["user_id"],
            email=user["email"],
            employee_id=fac["employee_id"],
            department=fac["department"],
            designation=fac["designation"]
        ))
    
    return result

# Course Management
@router.post("/courses", response_model=Course)
async def create_course(
    course: CourseCreate,
    current_user: dict = Depends(require_role("admin")),
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    """Create a new course"""
    # Check if course_code already exists
    existing_course = await db.courses.find_one({"course_code": course.course_code})
    if existing_course:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Course code already exists"
        )
    
    course_id = str(uuid.uuid4())
    course_data = {
        "course_id": course_id,
        "course_code": course.course_code,
        "course_name": course.course_name,
        "credits": course.credits,
        "semester": course.semester,
        "department": course.department,
        "is_active": True
    }
    await db.courses.insert_one(course_data)
    
    # Audit log
    await create_audit_log(db, current_user["user_id"], "create", "course", course_id, None, course_data)
    
    return Course(**course_data)

@router.get("/courses", response_model=List[Course])
async def list_courses(
    current_user: dict = Depends(require_role("admin")),
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    """List all courses"""
    courses = await db.courses.find({}, {"_id": 0}).to_list(1000)
    return [Course(**course) for course in courses]

# Course Offering Management
@router.post("/course-offerings", response_model=CourseOfferingDetail)
async def create_course_offering(
    offering: CourseOfferingCreate,
    current_user: dict = Depends(require_role("admin")),
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    """Create a new course offering"""
    # Verify course exists
    course = await db.courses.find_one({"course_id": offering.course_id}, {"_id": 0})
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found"
        )
    
    # Check for duplicate offering
    existing_offering = await db.course_offerings.find_one({
        "course_id": offering.course_id,
        "academic_year": offering.academic_year,
        "semester_type": offering.semester_type,
        "section": offering.section
    })
    if existing_offering:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Course offering with same parameters already exists"
        )
    
    offering_id = str(uuid.uuid4())
    offering_data = {
        "offering_id": offering_id,
        "course_id": offering.course_id,
        "academic_year": offering.academic_year,
        "semester_type": offering.semester_type,
        "section": offering.section,
        "max_students": offering.max_students
    }
    await db.course_offerings.insert_one(offering_data)
    
    # Audit log
    await create_audit_log(db, current_user["user_id"], "create", "course_offering", offering_id, None, offering_data)
    
    return CourseOfferingDetail(
        offering_id=offering_id,
        course_id=course["course_id"],
        course_code=course["course_code"],
        course_name=course["course_name"],
        credits=course["credits"],
        academic_year=offering.academic_year,
        semester_type=offering.semester_type,
        section=offering.section,
        max_students=offering.max_students,
        enrolled_count=0
    )

@router.get("/course-offerings", response_model=List[CourseOfferingDetail])
async def list_course_offerings(
    current_user: dict = Depends(require_role("admin")),
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    """List all course offerings"""
    offerings = await db.course_offerings.find({}, {"_id": 0}).to_list(1000)
    
    result = []
    for offering in offerings:
        course = await db.courses.find_one({"course_id": offering["course_id"]}, {"_id": 0})
        enrolled_count = await db.registrations.count_documents({
            "course_offering_id": offering["offering_id"],
            "status": "registered"
        })
        
        result.append(CourseOfferingDetail(
            offering_id=offering["offering_id"],
            course_id=course["course_id"],
            course_code=course["course_code"],
            course_name=course["course_name"],
            credits=course["credits"],
            academic_year=offering["academic_year"],
            semester_type=offering["semester_type"],
            section=offering["section"],
            max_students=offering["max_students"],
            enrolled_count=enrolled_count
        ))
    
    return result

# Faculty Course Assignment
@router.post("/assign-faculty")
async def assign_faculty_to_course(
    assignment: FacultyCourseAssignmentCreate,
    current_user: dict = Depends(require_role("admin")),
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    """Assign faculty to a course offering"""
    # Verify faculty exists
    faculty = await db.faculty.find_one({"faculty_id": assignment.faculty_id})
    if not faculty:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Faculty not found"
        )
    
    # Verify course offering exists
    offering = await db.course_offerings.find_one({"offering_id": assignment.course_offering_id})
    if not offering:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course offering not found"
        )
    
    # Check if already assigned
    existing = await db.faculty_course_assignments.find_one({
        "faculty_id": assignment.faculty_id,
        "course_offering_id": assignment.course_offering_id
    })
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Faculty already assigned to this course offering"
        )
    
    assignment_id = str(uuid.uuid4())
    assignment_data = {
        "assignment_id": assignment_id,
        "faculty_id": assignment.faculty_id,
        "course_offering_id": assignment.course_offering_id,
        "assigned_at": datetime.now(timezone.utc).isoformat()
    }
    await db.faculty_course_assignments.insert_one(assignment_data)
    
    # Audit log
    await create_audit_log(db, current_user["user_id"], "create", "faculty_assignment", assignment_id, None, assignment_data)
    
    return {"message": "Faculty assigned successfully", "assignment_id": assignment_id}
