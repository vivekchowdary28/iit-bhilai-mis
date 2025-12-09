import asyncio
import os
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
from pathlib import Path
import uuid
from datetime import datetime, timezone
from auth_utils import hash_password

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

async def create_sample_data():
    """Create sample data for testing"""
    
    print("Creating sample data...")
    
    # Clear existing data (for fresh start)
    await db.users.delete_many({})
    await db.students.delete_many({})
    await db.faculty.delete_many({})
    await db.courses.delete_many({})
    await db.course_offerings.delete_many({})
    await db.faculty_course_assignments.delete_many({})
    await db.registrations.delete_many({})
    await db.marks.delete_many({})
    await db.audit_logs.delete_many({})
    
    # 1. Create Admin User
    admin_user_id = str(uuid.uuid4())
    admin_data = {
        "user_id": admin_user_id,
        "email": "admin@iitbh.ac.in",
        "password_hash": hash_password("IITBhilai_MIS@123"),
        "role": "admin",
        "is_active": True,
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    await db.users.insert_one(admin_data)
    print("✓ Created admin user")
    
    # 2. Create Sample Students
    students_data = [
        {
            "email": "alice.sharma@iitbh.ac.in",
            "password": "student123",
            "roll_no": "12112001",
            "program": "B.Tech",
            "department": "Computer Science",
            "semester": 6,
            "admission_year": 2021
        },
        {
            "email": "bob.kumar@iitbh.ac.in",
            "password": "student123",
            "roll_no": "12112002",
            "program": "B.Tech",
            "department": "Computer Science",
            "semester": 6,
            "admission_year": 2021
        },
        {
            "email": "carol.singh@iitbh.ac.in",
            "password": "student123",
            "roll_no": "12113001",
            "program": "B.Tech",
            "department": "Electrical Engineering",
            "semester": 4,
            "admission_year": 2022
        }
    ]
    
    student_ids = []
    for student in students_data:
        user_id = str(uuid.uuid4())
        student_id = str(uuid.uuid4())
        
        user_data = {
            "user_id": user_id,
            "email": student["email"],
            "password_hash": hash_password(student["password"]),
            "role": "student",
            "is_active": True,
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        await db.users.insert_one(user_data)
        
        student_record = {
            "student_id": student_id,
            "user_id": user_id,
            "roll_no": student["roll_no"],
            "program": student["program"],
            "department": student["department"],
            "semester": student["semester"],
            "admission_year": student["admission_year"],
            "status": "active"
        }
        await db.students.insert_one(student_record)
        student_ids.append(student_id)
    
    print(f"✓ Created {len(students_data)} students")
    
    # 3. Create Sample Faculty
    faculty_data = [
        {
            "email": "dr.patel@iitbh.ac.in",
            "password": "faculty123",
            "employee_id": "FAC001",
            "department": "Computer Science",
            "designation": "Professor"
        },
        {
            "email": "dr.verma@iitbh.ac.in",
            "password": "faculty123",
            "employee_id": "FAC002",
            "department": "Computer Science",
            "designation": "Associate Professor"
        },
        {
            "email": "dr.reddy@iitbh.ac.in",
            "password": "faculty123",
            "employee_id": "FAC003",
            "department": "Electrical Engineering",
            "designation": "Assistant Professor"
        }
    ]
    
    faculty_ids = []
    for faculty in faculty_data:
        user_id = str(uuid.uuid4())
        faculty_id = str(uuid.uuid4())
        
        user_data = {
            "user_id": user_id,
            "email": faculty["email"],
            "password_hash": hash_password(faculty["password"]),
            "role": "faculty",
            "is_active": True,
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        await db.users.insert_one(user_data)
        
        faculty_record = {
            "faculty_id": faculty_id,
            "user_id": user_id,
            "employee_id": faculty["employee_id"],
            "department": faculty["department"],
            "designation": faculty["designation"]
        }
        await db.faculty.insert_one(faculty_record)
        faculty_ids.append(faculty_id)
    
    print(f"✓ Created {len(faculty_data)} faculty members")
    
    # 4. Create Sample Courses
    courses_data = [
        {"course_code": "CS201", "course_name": "Data Structures", "credits": 4, "semester": 3, "department": "Computer Science"},
        {"course_code": "CS301", "course_name": "Database Systems", "credits": 4, "semester": 5, "department": "Computer Science"},
        {"course_code": "CS401", "course_name": "Machine Learning", "credits": 4, "semester": 7, "department": "Computer Science"},
        {"course_code": "EE201", "course_name": "Circuit Theory", "credits": 4, "semester": 3, "department": "Electrical Engineering"},
        {"course_code": "MA201", "course_name": "Probability & Statistics", "credits": 3, "semester": 4, "department": "Mathematics"},
        {"course_code": "CS501", "course_name": "Software Engineering", "credits": 3, "semester": 9, "department": "Computer Science"}
    ]
    
    course_ids = []
    for course in courses_data:
        course_id = str(uuid.uuid4())
        course_record = {
            "course_id": course_id,
            "course_code": course["course_code"],
            "course_name": course["course_name"],
            "credits": course["credits"],
            "semester": course["semester"],
            "department": course["department"],
            "is_active": True
        }
        await db.courses.insert_one(course_record)
        course_ids.append((course_id, course["course_code"]))
    
    print(f"✓ Created {len(courses_data)} courses")
    
    # 5. Create Course Offerings for 2024-25
    offering_ids = []
    for course_id, course_code in course_ids[:4]:  # First 4 courses
        offering_id = str(uuid.uuid4())
        offering_data = {
            "offering_id": offering_id,
            "course_id": course_id,
            "academic_year": "2024-25",
            "semester_type": "odd",
            "section": "A",
            "max_students": 60
        }
        await db.course_offerings.insert_one(offering_data)
        offering_ids.append((offering_id, course_code))
    
    print(f"✓ Created {len(offering_ids)} course offerings")
    
    # 6. Assign Faculty to Course Offerings
    # Assign faculty[0] to first 2 courses, faculty[1] to next 2 courses
    assignments = [
        (faculty_ids[0], offering_ids[0][0]),  # Dr. Patel - CS201
        (faculty_ids[0], offering_ids[1][0]),  # Dr. Patel - CS301
        (faculty_ids[1], offering_ids[2][0]),  # Dr. Verma - CS401
        (faculty_ids[2], offering_ids[3][0]),  # Dr. Reddy - EE201
    ]
    
    for faculty_id, offering_id in assignments:
        assignment_id = str(uuid.uuid4())
        assignment_data = {
            "assignment_id": assignment_id,
            "faculty_id": faculty_id,
            "course_offering_id": offering_id,
            "assigned_at": datetime.now(timezone.utc).isoformat()
        }
        await db.faculty_course_assignments.insert_one(assignment_data)
    
    print(f"✓ Created {len(assignments)} faculty assignments")
    
    # 7. Register students for some courses
    registrations = [
        (student_ids[0], offering_ids[0][0]),  # Alice - CS201
        (student_ids[0], offering_ids[1][0]),  # Alice - CS301
        (student_ids[1], offering_ids[0][0]),  # Bob - CS201
        (student_ids[1], offering_ids[1][0]),  # Bob - CS301
        (student_ids[2], offering_ids[3][0]),  # Carol - EE201
    ]
    
    for student_id, offering_id in registrations:
        registration_id = str(uuid.uuid4())
        reg_data = {
            "registration_id": registration_id,
            "student_id": student_id,
            "course_offering_id": offering_id,
            "status": "registered",
            "registered_at": datetime.now(timezone.utc).isoformat()
        }
        await db.registrations.insert_one(reg_data)
        
        # Create marks entry
        marks_id = str(uuid.uuid4())
        marks_data = {
            "marks_id": marks_id,
            "student_id": student_id,
            "course_offering_id": offering_id,
            "internal_marks": None,
            "endsem_marks": None,
            "total_marks": None,
            "grade": None,
            "is_finalized": False,
            "updated_at": datetime.now(timezone.utc).isoformat()
        }
        await db.marks.insert_one(marks_data)
    
    print(f"✓ Created {len(registrations)} registrations with marks entries")
    
    print("\n" + "="*50)
    print("Sample Data Created Successfully!")
    print("="*50)
    print("\nLogin Credentials:")
    print("\nAdmin:")
    print("  Email: admin@iitbh.ac.in")
    print("  Password: IITBhilai_MIS@123")
    print("\nStudents (password for all: student123):")
    print("  alice.sharma@iitbh.ac.in (CS, Sem 6)")
    print("  bob.kumar@iitbh.ac.in (CS, Sem 6)")
    print("  carol.singh@iitbh.ac.in (EE, Sem 4)")
    print("\nFaculty (password for all: faculty123):")
    print("  dr.patel@iitbh.ac.in (CS Prof)")
    print("  dr.verma@iitbh.ac.in (CS Assoc Prof)")
    print("  dr.reddy@iitbh.ac.in (EE Asst Prof)")
    print("="*50)

if __name__ == "__main__":
    asyncio.run(create_sample_data())
    client.close()
