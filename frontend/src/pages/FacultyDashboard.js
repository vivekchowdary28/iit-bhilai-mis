import React, { useState, useContext, useEffect } from 'react';
import { AuthContext } from '../App';
import axios from 'axios';

function FacultyDashboard() {
  const { user, logout, token, API } = useContext(AuthContext);
  const [activeTab, setActiveTab] = useState('profile');
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');

  const showMessage = (msg, isError = false) => {
    if (isError) {
      setError(msg);
      setMessage('');
    } else {
      setMessage(msg);
      setError('');
    }
    setTimeout(() => {
      setMessage('');
      setError('');
    }, 5000);
  };

  const axiosConfig = {
    headers: { Authorization: `Bearer ${token}` }
  };

  return (
    <div data-testid="faculty-dashboard">
      <div className="header">
        <div className="header-content">
          <h1 data-testid="faculty-header">Faculty Portal - IIT Bhilai MIS</h1>
          <div className="user-info">
            <span className="user-email" data-testid="faculty-email">{user.email}</span>
            <button className="btn btn-secondary btn-small" onClick={logout} data-testid="logout-button">Logout</button>
          </div>
        </div>
      </div>

      <div className="container">
        {message && <div className="alert alert-success" data-testid="success-message">{message}</div>}
        {error && <div className="alert alert-error" data-testid="error-message">{error}</div>}

        <div className="tabs">
          <button className={`tab ${activeTab === 'profile' ? 'active' : ''}`} onClick={() => setActiveTab('profile')} data-testid="tab-profile">Profile</button>
          <button className={`tab ${activeTab === 'courses' ? 'active' : ''}`} onClick={() => setActiveTab('courses')} data-testid="tab-courses">My Courses</button>
          <button className={`tab ${activeTab === 'marks' ? 'active' : ''}`} onClick={() => setActiveTab('marks')} data-testid="tab-marks">Manage Marks</button>
        </div>

        {activeTab === 'profile' && <ProfileTab axiosConfig={axiosConfig} API={API} showMessage={showMessage} />}
        {activeTab === 'courses' && <CoursesTab axiosConfig={axiosConfig} API={API} showMessage={showMessage} />}
        {activeTab === 'marks' && <MarksTab axiosConfig={axiosConfig} API={API} showMessage={showMessage} />}
      </div>
    </div>
  );
}

// Profile Tab
function ProfileTab({ axiosConfig, API, showMessage }) {
  const [profile, setProfile] = useState(null);

  useEffect(() => {
    loadProfile();
  }, []);

  const loadProfile = async () => {
    try {
      const response = await axios.get(`${API}/faculty/profile`, axiosConfig);
      setProfile(response.data);
    } catch (err) {
      showMessage('Failed to load profile', true);
    }
  };

  if (!profile) return <div className="loading" data-testid="loading">Loading...</div>;

  return (
    <div className="card" data-testid="faculty-profile">
      <h2>Faculty Profile</h2>
      <div style={{ marginTop: '20px' }}>
        <div className="grid grid-2">
          <div>
            <div className="stat-label">Employee ID</div>
            <div className="stat-value" style={{ fontSize: '24px' }} data-testid="profile-empid">{profile.employee_id}</div>
          </div>
          <div>
            <div className="stat-label">Email</div>
            <div className="stat-value" style={{ fontSize: '24px' }} data-testid="profile-email">{profile.email}</div>
          </div>
          <div>
            <div className="stat-label">Department</div>
            <div className="stat-value" style={{ fontSize: '24px' }} data-testid="profile-department">{profile.department}</div>
          </div>
          <div>
            <div className="stat-label">Designation</div>
            <div className="stat-value" style={{ fontSize: '24px' }} data-testid="profile-designation">{profile.designation}</div>
          </div>
        </div>
      </div>
    </div>
  );
}

// Courses Tab
function CoursesTab({ axiosConfig, API, showMessage }) {
  const [courses, setCourses] = useState([]);

  useEffect(() => {
    loadCourses();
  }, []);

  const loadCourses = async () => {
    try {
      const response = await axios.get(`${API}/faculty/my-courses`, axiosConfig);
      setCourses(response.data);
    } catch (err) {
      showMessage('Failed to load courses', true);
    }
  };

  return (
    <div className="card">
      <h2 data-testid="courses-heading">My Assigned Courses</h2>
      {courses.length === 0 ? (
        <div className="empty-state" data-testid="no-courses">
          <div className="empty-state-icon">📚</div>
          <p>No courses assigned yet</p>
        </div>
      ) : (
        <div className="table-container">
          <table>
            <thead>
              <tr>
                <th>Course Code</th>
                <th>Course Name</th>
                <th>Credits</th>
                <th>Academic Year</th>
                <th>Semester</th>
                <th>Section</th>
                <th>Enrolled Students</th>
              </tr>
            </thead>
            <tbody>
              {courses.map((course) => (
                <tr key={course.offering_id} data-testid={`course-${course.course_code}`}>
                  <td>{course.course_code}</td>
                  <td>{course.course_name}</td>
                  <td>{course.credits}</td>
                  <td>{course.academic_year}</td>
                  <td>{course.semester_type}</td>
                  <td>{course.section}</td>
                  <td>{course.enrolled_count}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

// Marks Management Tab
function MarksTab({ axiosConfig, API, showMessage }) {
  const [courses, setCourses] = useState([]);
  const [selectedCourse, setSelectedCourse] = useState(null);
  const [students, setStudents] = useState([]);
  const [marksData, setMarksData] = useState({});

  useEffect(() => {
    loadCourses();
  }, []);

  const loadCourses = async () => {
    try {
      const response = await axios.get(`${API}/faculty/my-courses`, axiosConfig);
      setCourses(response.data);
    } catch (err) {
      showMessage('Failed to load courses', true);
    }
  };

  const loadStudents = async (offeringId) => {
    try {
      const response = await axios.get(`${API}/faculty/course-students/${offeringId}`, axiosConfig);
      setStudents(response.data);
      
      // Initialize marks data
      const initialMarks = {};
      response.data.forEach(student => {
        initialMarks[student.student_id] = {
          internal_marks: student.internal_marks,
          endsem_marks: student.endsem_marks
        };
      });
      setMarksData(initialMarks);
    } catch (err) {
      showMessage('Failed to load students', true);
    }
  };

  const handleCourseSelect = (course) => {
    setSelectedCourse(course);
    loadStudents(course.offering_id);
  };

  const handleMarksChange = (studentId, field, value) => {
    setMarksData({
      ...marksData,
      [studentId]: {
        ...marksData[studentId],
        [field]: value === '' ? null : parseFloat(value)
      }
    });
  };

  const handleUploadMarks = async () => {
    try {
      const marksArray = Object.keys(marksData).map(studentId => ({
        student_id: studentId,
        internal_marks: marksData[studentId].internal_marks,
        endsem_marks: marksData[studentId].endsem_marks
      }));

      await axios.post(
        `${API}/faculty/upload-marks/${selectedCourse.offering_id}`,
        marksArray,
        axiosConfig
      );
      showMessage('Marks uploaded successfully');
      loadStudents(selectedCourse.offering_id);
    } catch (err) {
      showMessage(err.response?.data?.detail || 'Failed to upload marks', true);
    }
  };

  const handleFinalizeMarks = async () => {
    if (!window.confirm('Are you sure you want to finalize marks? This action cannot be undone.')) {
      return;
    }

    try {
      await axios.post(
        `${API}/faculty/finalize-marks/${selectedCourse.offering_id}`,
        {},
        axiosConfig
      );
      showMessage('Marks finalized successfully');
      loadStudents(selectedCourse.offering_id);
    } catch (err) {
      showMessage(err.response?.data?.detail || 'Failed to finalize marks', true);
    }
  };

  return (
    <div>
      <div className="card">
        <h2 data-testid="marks-heading">Manage Student Marks</h2>
        <div className="form-group" style={{ marginTop: '20px' }}>
          <label>Select Course</label>
          <select
            onChange={(e) => {
              const course = courses.find(c => c.offering_id === e.target.value);
              if (course) handleCourseSelect(course);
            }}
            value={selectedCourse?.offering_id || ''}
            data-testid="marks-course-select"
          >
            <option value="">Choose a course</option>
            {courses.map(c => (
              <option key={c.offering_id} value={c.offering_id}>
                {c.course_code} - {c.course_name} ({c.academic_year} {c.semester_type})
              </option>
            ))}
          </select>
        </div>
      </div>

      {selectedCourse && students.length > 0 && (
        <div className="card">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
            <h3 data-testid="students-list-heading">Students Enrolled: {students.length}</h3>
            <div style={{ display: 'flex', gap: '10px' }}>
              <button className="btn btn-primary" onClick={handleUploadMarks} data-testid="upload-marks-button">
                Upload Marks
              </button>
              <button className="btn btn-success" onClick={handleFinalizeMarks} data-testid="finalize-marks-button">
                Finalize Marks
              </button>
            </div>
          </div>

          <div className="table-container">
            <table>
              <thead>
                <tr>
                  <th>Roll No</th>
                  <th>Student Name</th>
                  <th>Internal (40)</th>
                  <th>End Sem (60)</th>
                  <th>Total</th>
                  <th>Grade</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                {students.map((student) => {
                  const isFinalized = student.is_finalized;
                  return (
                    <tr key={student.student_id} data-testid={`student-marks-${student.roll_no}`}>
                      <td>{student.roll_no}</td>
                      <td>{student.student_name}</td>
                      <td>
                        <input
                          type="number"
                          min="0"
                          max="40"
                          step="0.5"
                          value={marksData[student.student_id]?.internal_marks || ''}
                          onChange={(e) => handleMarksChange(student.student_id, 'internal_marks', e.target.value)}
                          disabled={isFinalized}
                          style={{ width: '80px', padding: '6px' }}
                          data-testid={`internal-${student.roll_no}`}
                        />
                      </td>
                      <td>
                        <input
                          type="number"
                          min="0"
                          max="60"
                          step="0.5"
                          value={marksData[student.student_id]?.endsem_marks || ''}
                          onChange={(e) => handleMarksChange(student.student_id, 'endsem_marks', e.target.value)}
                          disabled={isFinalized}
                          style={{ width: '80px', padding: '6px' }}
                          data-testid={`endsem-${student.roll_no}`}
                        />
                      </td>
                      <td data-testid={`total-${student.roll_no}`}>{student.total_marks || '-'}</td>
                      <td>
                        {student.grade ? (
                          <span className={`badge ${student.grade === 'F' ? 'badge-danger' : 'badge-success'}`} data-testid={`grade-${student.roll_no}`}>
                            {student.grade}
                          </span>
                        ) : (
                          '-'
                        )}
                      </td>
                      <td>
                        {isFinalized ? (
                          <span className="badge badge-success" data-testid={`status-${student.roll_no}`}>Finalized</span>
                        ) : (
                          <span className="badge badge-warning" data-testid={`status-${student.roll_no}`}>Draft</span>
                        )}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>

          <div className="alert alert-info" style={{ marginTop: '20px' }}>
            <strong>Note:</strong> Internal marks are out of 40 and End Semester marks are out of 60. Once finalized, marks cannot be modified.
          </div>
        </div>
      )}

      {selectedCourse && students.length === 0 && (
        <div className="card">
          <div className="empty-state" data-testid="no-students">
            <div className="empty-state-icon">👥</div>
            <p>No students enrolled in this course</p>
          </div>
        </div>
      )}
    </div>
  );
}

export default FacultyDashboard;
