import React, { useState, useContext, useEffect } from 'react';
import { AuthContext } from '../App';
import axios from 'axios';

function StudentDashboard() {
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
    <div data-testid="student-dashboard">
      <div className="header">
        <div className="header-content">
          <h1 data-testid="student-header">Student Portal - IIT Bhilai MIS</h1>
          <div className="user-info">
            <span className="user-email" data-testid="student-email">{user.email}</span>
            <button className="btn btn-secondary btn-small" onClick={logout} data-testid="logout-button">Logout</button>
          </div>
        </div>
      </div>

      <div className="container">
        {message && <div className="alert alert-success" data-testid="success-message">{message}</div>}
        {error && <div className="alert alert-error" data-testid="error-message">{error}</div>}

        <div className="tabs">
          <button className={`tab ${activeTab === 'profile' ? 'active' : ''}`} onClick={() => setActiveTab('profile')} data-testid="tab-profile">Profile</button>
          <button className={`tab ${activeTab === 'register' ? 'active' : ''}`} onClick={() => setActiveTab('register')} data-testid="tab-register">Register Courses</button>
          <button className={`tab ${activeTab === 'courses' ? 'active' : ''}`} onClick={() => setActiveTab('courses')} data-testid="tab-courses">My Courses</button>
          <button className={`tab ${activeTab === 'grades' ? 'active' : ''}`} onClick={() => setActiveTab('grades')} data-testid="tab-grades">Grade Sheet</button>
        </div>

        {activeTab === 'profile' && <ProfileTab axiosConfig={axiosConfig} API={API} showMessage={showMessage} />}
        {activeTab === 'register' && <RegisterTab axiosConfig={axiosConfig} API={API} showMessage={showMessage} />}
        {activeTab === 'courses' && <MyCoursesTab axiosConfig={axiosConfig} API={API} showMessage={showMessage} />}
        {activeTab === 'grades' && <GradesTab axiosConfig={axiosConfig} API={API} showMessage={showMessage} />}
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
      const response = await axios.get(`${API}/student/profile`, axiosConfig);
      setProfile(response.data);
    } catch (err) {
      showMessage('Failed to load profile', true);
    }
  };

  if (!profile) return <div className="loading" data-testid="loading">Loading...</div>;

  return (
    <div className="card" data-testid="student-profile">
      <h2>Student Profile</h2>
      <div style={{ marginTop: '20px' }}>
        <div className="grid grid-2">
          <div>
            <div className="stat-label">Roll Number</div>
            <div className="stat-value" style={{ fontSize: '24px' }} data-testid="profile-roll">{profile.roll_no}</div>
          </div>
          <div>
            <div className="stat-label">Email</div>
            <div className="stat-value" style={{ fontSize: '24px' }} data-testid="profile-email">{profile.email}</div>
          </div>
          <div>
            <div className="stat-label">Program</div>
            <div className="stat-value" style={{ fontSize: '24px' }} data-testid="profile-program">{profile.program}</div>
          </div>
          <div>
            <div className="stat-label">Department</div>
            <div className="stat-value" style={{ fontSize: '24px' }} data-testid="profile-department">{profile.department}</div>
          </div>
          <div>
            <div className="stat-label">Current Semester</div>
            <div className="stat-value" style={{ fontSize: '24px' }} data-testid="profile-semester">{profile.semester}</div>
          </div>
          <div>
            <div className="stat-label">Admission Year</div>
            <div className="stat-value" style={{ fontSize: '24px' }} data-testid="profile-year">{profile.admission_year}</div>
          </div>
        </div>
      </div>
    </div>
  );
}

// Register Courses Tab
function RegisterTab({ axiosConfig, API, showMessage }) {
  const [availableCourses, setAvailableCourses] = useState([]);

  useEffect(() => {
    loadAvailableCourses();
  }, []);

  const loadAvailableCourses = async () => {
    try {
      const response = await axios.get(`${API}/student/available-courses`, axiosConfig);
      setAvailableCourses(response.data);
    } catch (err) {
      showMessage('Failed to load available courses', true);
    }
  };

  const handleRegister = async (offeringId) => {
    try {
      await axios.post(`${API}/student/register-course`, { course_offering_id: offeringId }, axiosConfig);
      showMessage('Successfully registered for course');
      loadAvailableCourses();
    } catch (err) {
      showMessage(err.response?.data?.detail || 'Failed to register for course', true);
    }
  };

  return (
    <div className="card">
      <h2 data-testid="register-heading">Available Course Offerings</h2>
      {availableCourses.length === 0 ? (
        <div className="empty-state" data-testid="no-courses">
          <div className="empty-state-icon">📚</div>
          <p>No available courses for registration</p>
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
                <th>Enrolled/Max</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              {availableCourses.map((course) => (
                <tr key={course.offering_id} data-testid={`available-course-${course.course_code}`}>
                  <td>{course.course_code}</td>
                  <td>{course.course_name}</td>
                  <td>{course.credits}</td>
                  <td>{course.academic_year}</td>
                  <td>{course.semester_type}</td>
                  <td>{course.section}</td>
                  <td>{course.enrolled_count}/{course.max_students}</td>
                  <td>
                    <button
                      className="btn btn-primary btn-small"
                      onClick={() => handleRegister(course.offering_id)}
                      data-testid={`register-btn-${course.course_code}`}
                    >
                      Register
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

// My Courses Tab
function MyCoursesTab({ axiosConfig, API, showMessage }) {
  const [myCourses, setMyCourses] = useState([]);

  useEffect(() => {
    loadMyCourses();
  }, []);

  const loadMyCourses = async () => {
    try {
      const response = await axios.get(`${API}/student/my-courses`, axiosConfig);
      setMyCourses(response.data);
    } catch (err) {
      showMessage('Failed to load courses', true);
    }
  };

  return (
    <div className="card">
      <h2 data-testid="mycourses-heading">My Registered Courses</h2>
      {myCourses.length === 0 ? (
        <div className="empty-state" data-testid="no-registered-courses">
          <div className="empty-state-icon">📚</div>
          <p>No courses registered yet</p>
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
              </tr>
            </thead>
            <tbody>
              {myCourses.map((course) => (
                <tr key={course.offering_id} data-testid={`mycourse-${course.course_code}`}>
                  <td>{course.course_code}</td>
                  <td>{course.course_name}</td>
                  <td>{course.credits}</td>
                  <td>{course.academic_year}</td>
                  <td>{course.semester_type}</td>
                  <td>{course.section}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

// Grades Tab
function GradesTab({ axiosConfig, API, showMessage }) {
  const [gradeSheet, setGradeSheet] = useState(null);

  useEffect(() => {
    loadGradeSheet();
  }, []);

  const loadGradeSheet = async () => {
    try {
      const response = await axios.get(`${API}/student/grade-sheet`, axiosConfig);
      setGradeSheet(response.data);
    } catch (err) {
      showMessage('Failed to load grade sheet', true);
    }
  };

  if (!gradeSheet) return <div className="loading" data-testid="loading">Loading...</div>;

  return (
    <div>
      <div className="card">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <div>
            <h2 data-testid="gradesheet-heading">Academic Grade Sheet</h2>
            <p style={{ color: '#6b7280', margin: '8px 0 0 0' }}>
              {gradeSheet.student.program} - {gradeSheet.student.department} | Roll: {gradeSheet.student.roll_no}
            </p>
          </div>
          {gradeSheet.cpi && (
            <div className="stat-card" style={{ minWidth: '150px' }}>
              <div className="stat-label">Cumulative CPI</div>
              <div className="stat-value" data-testid="cpi-value">{gradeSheet.cpi}</div>
            </div>
          )}
        </div>
      </div>

      {gradeSheet.semesters.length === 0 ? (
        <div className="card">
          <div className="empty-state" data-testid="no-grades">
            <div className="empty-state-icon">📊</div>
            <p>No grades available yet</p>
          </div>
        </div>
      ) : (
        gradeSheet.semesters.map((semester, idx) => (
          <div className="card" key={idx} data-testid={`semester-${semester.academic_year}-${semester.semester_type}`}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
              <h3>{semester.academic_year} - {semester.semester_type.toUpperCase()} Semester</h3>
              {semester.spi && (
                <div>
                  <span className="badge badge-info" style={{ fontSize: '14px', padding: '8px 16px' }} data-testid={`spi-${semester.academic_year}-${semester.semester_type}`}>
                    SPI: {semester.spi}
                  </span>
                </div>
              )}
            </div>

            <div className="table-container">
              <table>
                <thead>
                  <tr>
                    <th>Course Code</th>
                    <th>Course Name</th>
                    <th>Credits</th>
                    <th>Internal</th>
                    <th>End Sem</th>
                    <th>Total</th>
                    <th>Grade</th>
                  </tr>
                </thead>
                <tbody>
                  {semester.courses.map((course, cidx) => (
                    <tr key={cidx} data-testid={`grade-row-${course.course_code}`}>
                      <td>{course.course_code}</td>
                      <td>{course.course_name}</td>
                      <td>{course.credits}</td>
                      <td>{course.internal_marks !== null ? course.internal_marks : '-'}</td>
                      <td>{course.endsem_marks !== null ? course.endsem_marks : '-'}</td>
                      <td>{course.total_marks !== null ? course.total_marks : '-'}</td>
                      <td>
                        {course.grade ? (
                          <span className={`badge ${course.grade === 'F' ? 'badge-danger' : 'badge-success'}`} data-testid={`grade-${course.course_code}`}>
                            {course.grade}
                          </span>
                        ) : (
                          <span className="badge badge-warning" data-testid={`grade-${course.course_code}`}>Pending</span>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        ))
      )}
    </div>
  );
}

export default StudentDashboard;
