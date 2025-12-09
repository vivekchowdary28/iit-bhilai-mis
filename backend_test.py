#!/usr/bin/env python3
"""
Comprehensive Backend API Testing for IIT Bhilai MIS
Tests authentication, role-based access, CRUD operations, and business logic
"""

import requests
import sys
import json
from datetime import datetime
from typing import Dict, Optional

class IITBhilaiMISAPITester:
    def __init__(self, base_url="https://academic-portal-51.preview.emergentagent.com"):
        self.base_url = base_url
        self.tokens = {}  # Store tokens for different roles
        self.test_data = {}  # Store created test data
        self.tests_run = 0
        self.tests_passed = 0
        self.failed_tests = []

    def log_test(self, name: str, success: bool, details: str = ""):
        """Log test results"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            print(f"✅ {name}")
        else:
            print(f"❌ {name} - {details}")
            self.failed_tests.append(f"{name}: {details}")

    def make_request(self, method: str, endpoint: str, data: dict = None, token: str = None, expected_status: int = 200) -> tuple:
        """Make HTTP request with error handling"""
        url = f"{self.base_url}/api/{endpoint}"
        headers = {'Content-Type': 'application/json'}
        
        if token:
            headers['Authorization'] = f'Bearer {token}'

        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=30)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=30)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=headers, timeout=30)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers, timeout=30)

            success = response.status_code == expected_status
            response_data = {}
            
            try:
                response_data = response.json()
            except:
                response_data = {"text": response.text}

            return success, response.status_code, response_data

        except Exception as e:
            return False, 0, {"error": str(e)}

    def test_authentication(self):
        """Test authentication for all roles"""
        print("\n🔐 Testing Authentication...")
        
        # Test credentials
        credentials = {
            "admin": {"email": "admin@iitbh.ac.in", "password": "IITBhilai_MIS@123"},
            "student": {"email": "alice.sharma@iitbh.ac.in", "password": "student123"},
            "faculty": {"email": "dr.patel@iitbh.ac.in", "password": "faculty123"}
        }

        for role, creds in credentials.items():
            success, status, data = self.make_request('POST', 'auth/login', creds)
            
            if success and 'access_token' in data:
                self.tokens[role] = data['access_token']
                self.log_test(f"Login as {role}", True)
                
                # Test /me endpoint
                me_success, me_status, me_data = self.make_request('GET', 'auth/me', token=self.tokens[role])
                if me_success and me_data.get('role') == role:
                    self.log_test(f"Get current user info for {role}", True)
                else:
                    self.log_test(f"Get current user info for {role}", False, f"Status: {me_status}")
            else:
                self.log_test(f"Login as {role}", False, f"Status: {status}, Data: {data}")

        # Test invalid credentials
        success, status, data = self.make_request('POST', 'auth/login', 
            {"email": "invalid@test.com", "password": "wrong"}, expected_status=401)
        self.log_test("Invalid login rejection", success)

    def test_admin_operations(self):
        """Test admin CRUD operations"""
        print("\n👨‍💼 Testing Admin Operations...")
        
        if 'admin' not in self.tokens:
            print("❌ Admin token not available, skipping admin tests")
            return

        admin_token = self.tokens['admin']

        # Test student creation
        student_data = {
            "email": f"test.student.{datetime.now().strftime('%H%M%S')}@iitbh.ac.in",
            "password": "testpass123",
            "roll_no": f"21CS{datetime.now().strftime('%H%M%S')}",
            "program": "B.Tech",
            "department": "Computer Science",
            "semester": 3,
            "admission_year": 2021
        }

        success, status, data = self.make_request('POST', 'admin/students', student_data, admin_token, 200)
        if success:
            self.test_data['student_id'] = data.get('student_id')
            self.log_test("Create student", True)
        else:
            self.log_test("Create student", False, f"Status: {status}, Data: {data}")

        # Test faculty creation
        faculty_data = {
            "email": f"test.faculty.{datetime.now().strftime('%H%M%S')}@iitbh.ac.in",
            "password": "testpass123",
            "employee_id": f"EMP{datetime.now().strftime('%H%M%S')}",
            "department": "Computer Science",
            "designation": "Assistant Professor"
        }

        success, status, data = self.make_request('POST', 'admin/faculty', faculty_data, admin_token, 200)
        if success:
            self.test_data['faculty_id'] = data.get('faculty_id')
            self.log_test("Create faculty", True)
        else:
            self.log_test("Create faculty", False, f"Status: {status}, Data: {data}")

        # Test course creation
        course_data = {
            "course_code": f"CS{datetime.now().strftime('%H%M')}",
            "course_name": "Test Course",
            "credits": 3,
            "semester": 3,
            "department": "Computer Science"
        }

        success, status, data = self.make_request('POST', 'admin/courses', course_data, admin_token, 200)
        if success:
            self.test_data['course_id'] = data.get('course_id')
            self.log_test("Create course", True)
        else:
            self.log_test("Create course", False, f"Status: {status}, Data: {data}")

        # Test course offering creation
        if 'course_id' in self.test_data:
            offering_data = {
                "course_id": self.test_data['course_id'],
                "academic_year": "2024-25",
                "semester_type": "odd",
                "section": "A",
                "max_students": 60
            }

            success, status, data = self.make_request('POST', 'admin/course-offerings', offering_data, admin_token, 200)
            if success:
                self.test_data['offering_id'] = data.get('offering_id')
                self.log_test("Create course offering", True)
            else:
                self.log_test("Create course offering", False, f"Status: {status}, Data: {data}")

        # Test faculty assignment
        if 'faculty_id' in self.test_data and 'offering_id' in self.test_data:
            assignment_data = {
                "faculty_id": self.test_data['faculty_id'],
                "course_offering_id": self.test_data['offering_id']
            }

            success, status, data = self.make_request('POST', 'admin/assign-faculty', assignment_data, admin_token, 200)
            self.log_test("Assign faculty to course", success, f"Status: {status}" if not success else "")

        # Test list operations
        for endpoint, name in [
            ('admin/students', 'List students'),
            ('admin/faculty', 'List faculty'),
            ('admin/courses', 'List courses'),
            ('admin/course-offerings', 'List course offerings')
        ]:
            success, status, data = self.make_request('GET', endpoint, token=admin_token)
            self.log_test(name, success and isinstance(data, list), f"Status: {status}" if not success else "")

    def test_student_operations(self):
        """Test student operations"""
        print("\n🎓 Testing Student Operations...")
        
        if 'student' not in self.tokens:
            print("❌ Student token not available, skipping student tests")
            return

        student_token = self.tokens['student']

        # Test student profile
        success, status, data = self.make_request('GET', 'student/profile', token=student_token)
        self.log_test("Get student profile", success, f"Status: {status}" if not success else "")

        # Test available courses
        success, status, data = self.make_request('GET', 'student/available-courses', token=student_token)
        self.log_test("Get available courses", success and isinstance(data, list), f"Status: {status}" if not success else "")

        # Test course registration (if courses available)
        if success and data and len(data) > 0:
            offering_id = data[0].get('offering_id')
            if offering_id:
                reg_success, reg_status, reg_data = self.make_request('POST', 'student/register-course', 
                    {"course_offering_id": offering_id}, student_token)
                self.log_test("Register for course", reg_success, f"Status: {reg_status}" if not reg_success else "")

        # Test my courses
        success, status, data = self.make_request('GET', 'student/my-courses', token=student_token)
        self.log_test("Get my courses", success and isinstance(data, list), f"Status: {status}" if not success else "")

        # Test grade sheet
        success, status, data = self.make_request('GET', 'student/grade-sheet', token=student_token)
        self.log_test("Get grade sheet", success, f"Status: {status}" if not success else "")

    def test_faculty_operations(self):
        """Test faculty operations"""
        print("\n👨‍🏫 Testing Faculty Operations...")
        
        if 'faculty' not in self.tokens:
            print("❌ Faculty token not available, skipping faculty tests")
            return

        faculty_token = self.tokens['faculty']

        # Test faculty profile
        success, status, data = self.make_request('GET', 'faculty/profile', token=faculty_token)
        self.log_test("Get faculty profile", success, f"Status: {status}" if not success else "")

        # Test assigned courses
        success, status, data = self.make_request('GET', 'faculty/my-courses', token=faculty_token)
        self.log_test("Get assigned courses", success and isinstance(data, list), f"Status: {status}" if not success else "")

        # Test course students (if courses assigned)
        if success and data and len(data) > 0:
            offering_id = data[0].get('offering_id')
            if offering_id:
                students_success, students_status, students_data = self.make_request('GET', 
                    f'faculty/course-students/{offering_id}', token=faculty_token)
                self.log_test("Get course students", students_success and isinstance(students_data, list), 
                    f"Status: {students_status}" if not students_success else "")

                # Test marks upload (if students exist)
                if students_success and students_data and len(students_data) > 0:
                    student_id = students_data[0].get('student_id')
                    if student_id:
                        marks_data = [{
                            "student_id": student_id,
                            "internal_marks": 35.0,
                            "endsem_marks": 50.0
                        }]
                        
                        marks_success, marks_status, marks_response = self.make_request('POST', 
                            f'faculty/upload-marks/{offering_id}', marks_data, faculty_token)
                        self.log_test("Upload marks", marks_success, f"Status: {marks_status}" if not marks_success else "")

                        # Test finalize marks
                        finalize_success, finalize_status, finalize_response = self.make_request('POST', 
                            f'faculty/finalize-marks/{offering_id}', {}, faculty_token)
                        self.log_test("Finalize marks", finalize_success, f"Status: {finalize_status}" if not finalize_success else "")

    def test_access_control(self):
        """Test role-based access control"""
        print("\n🔒 Testing Access Control...")

        # Test student trying to access admin endpoints
        if 'student' in self.tokens:
            success, status, data = self.make_request('GET', 'admin/students', 
                token=self.tokens['student'], expected_status=403)
            self.log_test("Student blocked from admin endpoint", success)

        # Test faculty trying to access admin endpoints
        if 'faculty' in self.tokens:
            success, status, data = self.make_request('GET', 'admin/faculty', 
                token=self.tokens['faculty'], expected_status=403)
            self.log_test("Faculty blocked from admin endpoint", success)

        # Test admin trying to access student endpoints (should work)
        if 'admin' in self.tokens:
            success, status, data = self.make_request('GET', 'student/profile', 
                token=self.tokens['admin'], expected_status=404)  # 404 because admin is not a student
            self.log_test("Admin gets appropriate response for student endpoint", success)

    def test_business_rules(self):
        """Test business rules and validation"""
        print("\n📋 Testing Business Rules...")

        if 'admin' not in self.tokens:
            print("❌ Admin token not available, skipping business rules tests")
            return

        admin_token = self.tokens['admin']

        # Test duplicate email creation
        duplicate_student = {
            "email": "admin@iitbh.ac.in",  # Already exists
            "password": "testpass123",
            "roll_no": "DUPLICATE001",
            "program": "B.Tech",
            "department": "Computer Science",
            "semester": 1,
            "admission_year": 2024
        }

        success, status, data = self.make_request('POST', 'admin/students', 
            duplicate_student, admin_token, expected_status=400)
        self.log_test("Duplicate email rejection", success)

        # Test invalid course offering creation
        invalid_offering = {
            "course_id": "non-existent-course-id",
            "academic_year": "2024-25",
            "semester_type": "odd",
            "section": "A",
            "max_students": 60
        }

        success, status, data = self.make_request('POST', 'admin/course-offerings', 
            invalid_offering, admin_token, expected_status=404)
        self.log_test("Invalid course offering rejection", success)

    def run_all_tests(self):
        """Run all test suites"""
        print("🚀 Starting IIT Bhilai MIS API Testing...")
        print(f"Base URL: {self.base_url}")
        
        try:
            self.test_authentication()
            self.test_admin_operations()
            self.test_student_operations()
            self.test_faculty_operations()
            self.test_access_control()
            self.test_business_rules()
            
        except Exception as e:
            print(f"❌ Test execution failed: {str(e)}")
            return False

        # Print summary
        print(f"\n📊 Test Summary:")
        print(f"Tests Run: {self.tests_run}")
        print(f"Tests Passed: {self.tests_passed}")
        print(f"Tests Failed: {self.tests_run - self.tests_passed}")
        print(f"Success Rate: {(self.tests_passed/self.tests_run*100):.1f}%")

        if self.failed_tests:
            print(f"\n❌ Failed Tests:")
            for test in self.failed_tests:
                print(f"  - {test}")

        return self.tests_passed == self.tests_run

def main():
    """Main test execution"""
    tester = IITBhilaiMISAPITester()
    success = tester.run_all_tests()
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())