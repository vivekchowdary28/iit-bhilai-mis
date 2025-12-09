from pydantic import BaseModel, Field, ConfigDict, EmailStr
from typing import Optional, Literal
from datetime import datetime, timezone
from bson import ObjectId

# Pydantic models for MongoDB collections

class User(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    user_id: str
    email: EmailStr
    password_hash: str
    role: Literal["student", "faculty", "admin"]
    is_active: bool = True
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    role: Literal["student", "faculty", "admin"]

class UserResponse(BaseModel):
    user_id: str
    email: str
    role: str
    is_active: bool

class Student(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    student_id: str
    user_id: str
    roll_no: str
    program: str  # B.Tech, M.Tech, PhD
    department: str
    semester: int
    admission_year: int
    status: str = "active"  # active, graduated, suspended

class StudentCreate(BaseModel):
    email: EmailStr
    password: str
    roll_no: str
    program: str
    department: str
    semester: int
    admission_year: int

class StudentResponse(BaseModel):
    student_id: str
    user_id: str
    email: str
    roll_no: str
    program: str
    department: str
    semester: int
    admission_year: int
    status: str

class Faculty(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    faculty_id: str
    user_id: str
    employee_id: str
    department: str
    designation: str  # Professor, Associate Professor, Assistant Professor

class FacultyCreate(BaseModel):
    email: EmailStr
    password: str
    employee_id: str
    department: str
    designation: str

class FacultyResponse(BaseModel):
    faculty_id: str
    user_id: str
    email: str
    employee_id: str
    department: str
    designation: str

class Course(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    course_id: str
    course_code: str
    course_name: str
    credits: int
    semester: int  # Which semester this course is offered
    department: str
    is_active: bool = True

class CourseCreate(BaseModel):
    course_code: str
    course_name: str
    credits: int
    semester: int
    department: str

class CourseOffering(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    offering_id: str
    course_id: str
    academic_year: str  # e.g., "2024-25"
    semester_type: Literal["odd", "even", "summer"]
    section: str  # A, B, C
    max_students: int = 60

class CourseOfferingCreate(BaseModel):
    course_id: str
    academic_year: str
    semester_type: Literal["odd", "even", "summer"]
    section: str
    max_students: int = 60

class CourseOfferingDetail(BaseModel):
    offering_id: str
    course_id: str
    course_code: str
    course_name: str
    credits: int
    academic_year: str
    semester_type: str
    section: str
    max_students: int
    enrolled_count: int = 0

class FacultyCourseAssignment(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    assignment_id: str
    faculty_id: str
    course_offering_id: str
    assigned_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class FacultyCourseAssignmentCreate(BaseModel):
    faculty_id: str
    course_offering_id: str

class Registration(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    registration_id: str
    student_id: str
    course_offering_id: str
    status: str = "registered"  # registered, dropped, completed
    registered_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class RegistrationCreate(BaseModel):
    course_offering_id: str

class Marks(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    marks_id: str
    student_id: str
    course_offering_id: str
    internal_marks: Optional[float] = None
    endsem_marks: Optional[float] = None
    total_marks: Optional[float] = None
    grade: Optional[str] = None
    is_finalized: bool = False
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class MarksUpload(BaseModel):
    student_id: str
    internal_marks: Optional[float] = None
    endsem_marks: Optional[float] = None

class MarksResponse(BaseModel):
    marks_id: str
    student_id: str
    roll_no: str
    student_name: str
    course_offering_id: str
    internal_marks: Optional[float]
    endsem_marks: Optional[float]
    total_marks: Optional[float]
    grade: Optional[str]
    is_finalized: bool

class GradeSheetItem(BaseModel):
    course_code: str
    course_name: str
    credits: int
    grade: Optional[str]
    grade_point: Optional[float]
    academic_year: str
    semester_type: str

class AuditLog(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    log_id: str
    user_id: str
    action: str  # create, update, delete, finalize
    entity: str  # user, course, marks, etc.
    entity_id: str
    old_value: Optional[str] = None
    new_value: Optional[str] = None
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
