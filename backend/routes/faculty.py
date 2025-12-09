from fastapi import APIRouter, HTTPException, status, Depends
from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import List
import uuid
from datetime import datetime, timezone

from models import (
    CourseOfferingDetail, MarksUpload, MarksResponse, FacultyResponse
)
from auth_utils import require_role
from grade_utils import calculate_total_marks, get_grade
from audit_utils import create_audit_log

router = APIRouter(prefix="/faculty", tags=["Faculty"])

def get_db():
    from server import db
    return db

@router.get("/profile", response_model=FacultyResponse)
async def get_faculty_profile(
    current_user: dict = Depends(require_role("faculty")),
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    """Get faculty profile"""
    faculty = await db.faculty.find_one({"user_id": current_user["user_id"]}, {"_id": 0})
    if not faculty:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Faculty profile not found"
        )
    
    user = await db.users.find_one({"user_id": current_user["user_id"]}, {"_id": 0})
    
    return FacultyResponse(
        faculty_id=faculty["faculty_id"],
        user_id=faculty["user_id"],
        email=user["email"],
        employee_id=faculty["employee_id"],
        department=faculty["department"],
        designation=faculty["designation"]
    )

@router.get("/my-courses", response_model=List[CourseOfferingDetail])
async def get_assigned_courses(
    current_user: dict = Depends(require_role("faculty")),
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    """Get courses assigned to faculty"""
    faculty = await db.faculty.find_one({"user_id": current_user["user_id"]}, {"_id": 0})
    
    assignments = await db.faculty_course_assignments.find({
        "faculty_id": faculty["faculty_id"]
    }, {"_id": 0}).to_list(1000)
    
    result = []
    for assignment in assignments:
        offering = await db.course_offerings.find_one({"offering_id": assignment["course_offering_id"]}, {"_id": 0})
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

@router.get("/course-students/{offering_id}", response_model=List[MarksResponse])
async def get_course_students(
    offering_id: str,
    current_user: dict = Depends(require_role("faculty")),
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    """Get students enrolled in a course offering with their marks"""
    # Verify faculty is assigned to this course
    faculty = await db.faculty.find_one({"user_id": current_user["user_id"]}, {"_id": 0})
    assignment = await db.faculty_course_assignments.find_one({
        "faculty_id": faculty["faculty_id"],
        "course_offering_id": offering_id
    })
    
    if not assignment:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not assigned to this course offering"
        )
    
    # Get all registrations
    registrations = await db.registrations.find({
        "course_offering_id": offering_id,
        "status": "registered"
    }, {"_id": 0}).to_list(1000)
    
    result = []
    for reg in registrations:
        student = await db.students.find_one({"student_id": reg["student_id"]}, {"_id": 0})
        user = await db.users.find_one({"user_id": student["user_id"]}, {"_id": 0})
        marks = await db.marks.find_one({
            "student_id": reg["student_id"],
            "course_offering_id": offering_id
        }, {"_id": 0})
        
        result.append(MarksResponse(
            marks_id=marks["marks_id"] if marks else "",
            student_id=student["student_id"],
            roll_no=student["roll_no"],
            student_name=user["email"].split("@")[0],  # Using email prefix as name
            course_offering_id=offering_id,
            internal_marks=marks.get("internal_marks") if marks else None,
            endsem_marks=marks.get("endsem_marks") if marks else None,
            total_marks=marks.get("total_marks") if marks else None,
            grade=marks.get("grade") if marks else None,
            is_finalized=marks.get("is_finalized", False) if marks else False
        ))
    
    return result

@router.post("/upload-marks/{offering_id}")
async def upload_marks(
    offering_id: str,
    marks_list: List[MarksUpload],
    current_user: dict = Depends(require_role("faculty")),
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    """Upload or update marks for students"""
    # Verify faculty is assigned to this course
    faculty = await db.faculty.find_one({"user_id": current_user["user_id"]}, {"_id": 0})
    assignment = await db.faculty_course_assignments.find_one({
        "faculty_id": faculty["faculty_id"],
        "course_offering_id": offering_id
    })
    
    if not assignment:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not assigned to this course offering"
        )
    
    updated_count = 0
    for marks_data in marks_list:
        # Check if marks are finalized
        existing_marks = await db.marks.find_one({
            "student_id": marks_data.student_id,
            "course_offering_id": offering_id
        }, {"_id": 0})
        
        if existing_marks and existing_marks.get("is_finalized"):
            continue  # Skip finalized marks
        
        # Get current marks
        current_internal = existing_marks.get("internal_marks") if existing_marks else None
        current_endsem = existing_marks.get("endsem_marks") if existing_marks else None
        
        # Update with new values
        new_internal = marks_data.internal_marks if marks_data.internal_marks is not None else current_internal
        new_endsem = marks_data.endsem_marks if marks_data.endsem_marks is not None else current_endsem
        
        # Calculate total and grade
        total_marks = calculate_total_marks(new_internal, new_endsem)
        grade = get_grade(total_marks)
        
        update_data = {
            "internal_marks": new_internal,
            "endsem_marks": new_endsem,
            "total_marks": total_marks,
            "grade": grade,
            "updated_at": datetime.now(timezone.utc).isoformat()
        }
        
        await db.marks.update_one(
            {
                "student_id": marks_data.student_id,
                "course_offering_id": offering_id
            },
            {"$set": update_data}
        )
        
        # Audit log
        await create_audit_log(
            db, current_user["user_id"], "update", "marks",
            existing_marks["marks_id"] if existing_marks else "",
            existing_marks, update_data
        )
        
        updated_count += 1
    
    return {"message": f"Updated marks for {updated_count} students"}

@router.post("/finalize-marks/{offering_id}")
async def finalize_marks(
    offering_id: str,
    current_user: dict = Depends(require_role("faculty")),
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    """Finalize marks for a course offering (makes them immutable)"""
    # Verify faculty is assigned to this course
    faculty = await db.faculty.find_one({"user_id": current_user["user_id"]}, {"_id": 0})
    assignment = await db.faculty_course_assignments.find_one({
        "faculty_id": faculty["faculty_id"],
        "course_offering_id": offering_id
    })
    
    if not assignment:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not assigned to this course offering"
        )
    
    # Finalize all marks for this offering
    result = await db.marks.update_many(
        {
            "course_offering_id": offering_id,
            "is_finalized": False
        },
        {
            "$set": {
                "is_finalized": True,
                "updated_at": datetime.now(timezone.utc).isoformat()
            }
        }
    )
    
    # Audit log
    await create_audit_log(
        db, current_user["user_id"], "finalize", "marks",
        offering_id, None, {"offering_id": offering_id, "finalized": True}
    )
    
    return {"message": f"Finalized marks for {result.modified_count} students"}
