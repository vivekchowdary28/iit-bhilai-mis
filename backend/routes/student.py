from fastapi import APIRouter, HTTPException, status, Depends
from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import List, Dict, Optional
import uuid
from datetime import datetime, timezone

from models import (
    StudentResponse, CourseOfferingDetail, RegistrationCreate,
    GradeSheetItem, MarksResponse
)
from auth_utils import require_role
from grade_utils import calculate_spi, calculate_cpi, get_grade_point
from audit_utils import create_audit_log

router = APIRouter(prefix="/student", tags=["Student"])

def get_db():
    from server import db
    return db

@router.get("/profile", response_model=StudentResponse)
async def get_student_profile(
    current_user: dict = Depends(require_role("student")),
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    """Get student profile"""
    student = await db.students.find_one({"user_id": current_user["user_id"]}, {"_id": 0})
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student profile not found"
        )
    
    user = await db.users.find_one({"user_id": current_user["user_id"]}, {"_id": 0})
    
    return StudentResponse(
        student_id=student["student_id"],
        user_id=student["user_id"],
        email=user["email"],
        roll_no=student["roll_no"],
        program=student["program"],
        department=student["department"],
        semester=student["semester"],
        admission_year=student["admission_year"],
        status=student["status"]
    )

@router.get("/available-courses", response_model=List[CourseOfferingDetail])
async def get_available_courses(
    current_user: dict = Depends(require_role("student")),
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    """Get available course offerings for registration"""
    # Get all active course offerings
    offerings = await db.course_offerings.find({}, {"_id": 0}).to_list(1000)
    
    # Get student's current registrations
    student = await db.students.find_one({"user_id": current_user["user_id"]}, {"_id": 0})
    registrations = await db.registrations.find({
        "student_id": student["student_id"],
        "status": "registered"
    }, {"_id": 0}).to_list(1000)
    
    registered_offering_ids = {reg["course_offering_id"] for reg in registrations}
    
    result = []
    for offering in offerings:
        # Skip if already registered
        if offering["offering_id"] in registered_offering_ids:
            continue
        
        course = await db.courses.find_one({"course_id": offering["course_id"]}, {"_id": 0})
        enrolled_count = await db.registrations.count_documents({
            "course_offering_id": offering["offering_id"],
            "status": "registered"
        })
        
        # Skip if full
        if enrolled_count >= offering["max_students"]:
            continue
        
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

@router.post("/register-course")
async def register_for_course(
    registration: RegistrationCreate,
    current_user: dict = Depends(require_role("student")),
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    """Register for a course offering"""
    student = await db.students.find_one({"user_id": current_user["user_id"]}, {"_id": 0})
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student profile not found"
        )
    
    # Verify course offering exists
    offering = await db.course_offerings.find_one({"offering_id": registration.course_offering_id}, {"_id": 0})
    if not offering:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course offering not found"
        )
    
    # Check if already registered
    existing_reg = await db.registrations.find_one({
        "student_id": student["student_id"],
        "course_offering_id": registration.course_offering_id,
        "status": "registered"
    })
    if existing_reg:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Already registered for this course offering"
        )
    
    # Check if course is full
    enrolled_count = await db.registrations.count_documents({
        "course_offering_id": registration.course_offering_id,
        "status": "registered"
    })
    if enrolled_count >= offering["max_students"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Course offering is full"
        )
    
    # Create registration
    registration_id = str(uuid.uuid4())
    reg_data = {
        "registration_id": registration_id,
        "student_id": student["student_id"],
        "course_offering_id": registration.course_offering_id,
        "status": "registered",
        "registered_at": datetime.now(timezone.utc).isoformat()
    }
    await db.registrations.insert_one(reg_data)
    
    # Create marks entry (empty initially)
    marks_id = str(uuid.uuid4())
    marks_data = {
        "marks_id": marks_id,
        "student_id": student["student_id"],
        "course_offering_id": registration.course_offering_id,
        "internal_marks": None,
        "endsem_marks": None,
        "total_marks": None,
        "grade": None,
        "is_finalized": False,
        "updated_at": datetime.now(timezone.utc).isoformat()
    }
    await db.marks.insert_one(marks_data)
    
    # Audit log
    await create_audit_log(db, current_user["user_id"], "create", "registration", registration_id, None, reg_data)
    
    return {"message": "Successfully registered for course", "registration_id": registration_id}

@router.get("/my-courses", response_model=List[CourseOfferingDetail])
async def get_my_courses(
    current_user: dict = Depends(require_role("student")),
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    """Get student's registered courses"""
    student = await db.students.find_one({"user_id": current_user["user_id"]}, {"_id": 0})
    
    registrations = await db.registrations.find({
        "student_id": student["student_id"],
        "status": "registered"
    }, {"_id": 0}).to_list(1000)
    
    result = []
    for reg in registrations:
        offering = await db.course_offerings.find_one({"offering_id": reg["course_offering_id"]}, {"_id": 0})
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

@router.get("/grade-sheet")
async def get_grade_sheet(
    current_user: dict = Depends(require_role("student")),
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    """Get student's complete grade sheet with SPI and CPI"""
    student = await db.students.find_one({"user_id": current_user["user_id"]}, {"_id": 0})
    
    # Get all registrations
    registrations = await db.registrations.find({
        "student_id": student["student_id"]
    }, {"_id": 0}).to_list(1000)
    
    # Organize by semester
    semester_data = {}
    
    for reg in registrations:
        offering = await db.course_offerings.find_one({"offering_id": reg["course_offering_id"]}, {"_id": 0})
        course = await db.courses.find_one({"course_id": offering["course_id"]}, {"_id": 0})
        marks = await db.marks.find_one({
            "student_id": student["student_id"],
            "course_offering_id": reg["course_offering_id"]
        }, {"_id": 0})
        
        semester_key = f"{offering['academic_year']}_{offering['semester_type']}"
        
        if semester_key not in semester_data:
            semester_data[semester_key] = {
                "academic_year": offering["academic_year"],
                "semester_type": offering["semester_type"],
                "courses": []
            }
        
        grade_point = get_grade_point(marks.get("grade")) if marks else None
        
        semester_data[semester_key]["courses"].append({
            "course_code": course["course_code"],
            "course_name": course["course_name"],
            "credits": course["credits"],
            "grade": marks.get("grade") if marks and marks.get("is_finalized") else None,
            "grade_point": grade_point,
            "internal_marks": marks.get("internal_marks") if marks and marks.get("is_finalized") else None,
            "endsem_marks": marks.get("endsem_marks") if marks and marks.get("is_finalized") else None,
            "total_marks": marks.get("total_marks") if marks and marks.get("is_finalized") else None
        })
    
    # Calculate SPI for each semester
    semesters = []
    all_courses = []
    
    for sem_key, sem_data in semester_data.items():
        spi = calculate_spi(sem_data["courses"])
        semesters.append({
            "academic_year": sem_data["academic_year"],
            "semester_type": sem_data["semester_type"],
            "courses": sem_data["courses"],
            "spi": spi
        })
        all_courses.extend(sem_data["courses"])
    
    # Calculate CPI
    cpi = calculate_spi(all_courses)  # CPI is same as overall SPI
    
    return {
        "student": {
            "roll_no": student["roll_no"],
            "program": student["program"],
            "department": student["department"]
        },
        "semesters": semesters,
        "cpi": cpi
    }
