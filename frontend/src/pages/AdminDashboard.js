import React, { useState, useContext, useEffect } from 'react';
import { AuthContext } from '../App';
import axios from 'axios';

function AdminDashboard() {
  const { user, logout, token, API } = useContext(AuthContext);
  const [activeTab, setActiveTab] = useState('students');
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
    <div data-testid="admin-dashboard">
      <div className="header">
        <div className="header-content">
          <h1 data-testid="admin-header">Admin Dashboard - IIT Bhilai MIS</h1>
          <div className="user-info">
            <span className="user-email" data-testid="admin-email">{user.email}</span>
            <button className="btn btn-secondary btn-small" onClick={logout} data-testid="logout-button">Logout</button>
          </div>
        </div>
      </div>

      <div className="container">
        {message && <div className="alert alert-success" data-testid="success-message">{message}</div>}
        {error && <div className="alert alert-error" data-testid="error-message">{error}</div>}

        <div className="tabs">
          <button className={`tab ${activeTab === 'students' ? 'active' : ''}`} onClick={() => setActiveTab('students')} data-testid="tab-students">Students</button>
          <button className={`tab ${activeTab === 'faculty' ? 'active' : ''}`} onClick={() => setActiveTab('faculty')} data-testid="tab-faculty">Faculty</button>
          <button className={`tab ${activeTab === 'courses' ? 'active' : ''}`} onClick={() => setActiveTab('courses')} data-testid="tab-courses">Courses</button>
          <button className={`tab ${activeTab === 'offerings' ? 'active' : ''}`} onClick={() => setActiveTab('offerings')} data-testid="tab-offerings">Course Offerings</button>
          <button className={`tab ${activeTab === 'assign' ? 'active' : ''}`} onClick={() => setActiveTab('assign')} data-testid="tab-assign">Assign Faculty</button>
        </div>

        {activeTab === 'students' && <StudentsTab axiosConfig={axiosConfig} API={API} showMessage={showMessage} />}
        {activeTab === 'faculty' && <FacultyTab axiosConfig={axiosConfig} API={API} showMessage={showMessage} />}
        {activeTab === 'courses' && <CoursesTab axiosConfig={axiosConfig} API={API} showMessage={showMessage} />}
        {activeTab === 'offerings' && <OfferingsTab axiosConfig={axiosConfig} API={API} showMessage={showMessage} />}
        {activeTab === 'assign' && <AssignTab axiosConfig={axiosConfig} API={API} showMessage={showMessage} />}
      </div>
    </div>
  );
}

// Students Tab
function StudentsTab({ axiosConfig, API, showMessage }) {
  const [students, setStudents] = useState([]);
  const [showForm, setShowForm] = useState(false);
  const [formData, setFormData] = useState({
    email: '', password: '', roll_no: '', program: 'B.Tech',
    department: '', semester: 1, admission_year: new Date().getFullYear()
  });

  useEffect(() => {
    loadStudents();
  }, []);

  const loadStudents = async () => {
    try {
      const response = await axios.get(`${API}/admin/students`, axiosConfig);
      setStudents(response.data);
    } catch (err) {
      showMessage('Failed to load students', true);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      await axios.post(`${API}/admin/students`, formData, axiosConfig);
      showMessage('Student created successfully');
      setShowForm(false);
      setFormData({ email: '', password: '', roll_no: '', program: 'B.Tech', department: '', semester: 1, admission_year: new Date().getFullYear() });
      loadStudents();
    } catch (err) {
      showMessage(err.response?.data?.detail || 'Failed to create student', true);
    }
  };

  return (
    <div>
      <div className="card">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
          <h2 data-testid="students-heading">Students Management</h2>
          <button className="btn btn-primary" onClick={() => setShowForm(!showForm)} data-testid="add-student-button">
            {showForm ? 'Cancel' : '+ Add Student'}
          </button>
        </div>

        {showForm && (
          <form onSubmit={handleSubmit} style={{ marginBottom: '24px', padding: '20px', background: '#f9fafb', borderRadius: '8px' }} data-testid="student-form">
            <div className="grid grid-2">
              <div className="form-group">
                <label>Email</label>
                <input type="email" value={formData.email} onChange={(e) => setFormData({...formData, email: e.target.value})} required data-testid="student-email-input" />
              </div>
              <div className="form-group">
                <label>Password</label>
                <input type="password" value={formData.password} onChange={(e) => setFormData({...formData, password: e.target.value})} required data-testid="student-password-input" />
              </div>
              <div className="form-group">
                <label>Roll Number</label>
                <input type="text" value={formData.roll_no} onChange={(e) => setFormData({...formData, roll_no: e.target.value})} required data-testid="student-roll-input" />
              </div>
              <div className="form-group">
                <label>Program</label>
                <select value={formData.program} onChange={(e) => setFormData({...formData, program: e.target.value})} data-testid="student-program-select">
                  <option>B.Tech</option>
                  <option>M.Tech</option>
                  <option>PhD</option>
                </select>
              </div>
              <div className="form-group">
                <label>Department</label>
                <input type="text" value={formData.department} onChange={(e) => setFormData({...formData, department: e.target.value})} required data-testid="student-department-input" />
              </div>
              <div className="form-group">
                <label>Semester</label>
                <input type="number" min="1" max="12" value={formData.semester} onChange={(e) => setFormData({...formData, semester: parseInt(e.target.value)})} required data-testid="student-semester-input" />
              </div>
            </div>
            <button type="submit" className="btn btn-primary" data-testid="student-submit-button">Create Student</button>
          </form>
        )}

        <div className="table-container">
          <table>
            <thead>
              <tr>
                <th>Roll No</th>
                <th>Email</th>
                <th>Program</th>
                <th>Department</th>
                <th>Semester</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {students.map((student) => (
                <tr key={student.student_id} data-testid={`student-row-${student.roll_no}`}>
                  <td>{student.roll_no}</td>
                  <td>{student.email}</td>
                  <td>{student.program}</td>
                  <td>{student.department}</td>
                  <td>{student.semester}</td>
                  <td><span className="badge badge-success">{student.status}</span></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

// Faculty Tab
function FacultyTab({ axiosConfig, API, showMessage }) {
  const [faculty, setFaculty] = useState([]);
  const [showForm, setShowForm] = useState(false);
  const [formData, setFormData] = useState({
    email: '', password: '', employee_id: '',
    department: '', designation: 'Assistant Professor'
  });

  useEffect(() => {
    loadFaculty();
  }, []);

  const loadFaculty = async () => {
    try {
      const response = await axios.get(`${API}/admin/faculty`, axiosConfig);
      setFaculty(response.data);
    } catch (err) {
      showMessage('Failed to load faculty', true);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      await axios.post(`${API}/admin/faculty`, formData, axiosConfig);
      showMessage('Faculty created successfully');
      setShowForm(false);
      setFormData({ email: '', password: '', employee_id: '', department: '', designation: 'Assistant Professor' });
      loadFaculty();
    } catch (err) {
      showMessage(err.response?.data?.detail || 'Failed to create faculty', true);
    }
  };

  return (
    <div>
      <div className="card">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
          <h2 data-testid="faculty-heading">Faculty Management</h2>
          <button className="btn btn-primary" onClick={() => setShowForm(!showForm)} data-testid="add-faculty-button">
            {showForm ? 'Cancel' : '+ Add Faculty'}
          </button>
        </div>

        {showForm && (
          <form onSubmit={handleSubmit} style={{ marginBottom: '24px', padding: '20px', background: '#f9fafb', borderRadius: '8px' }} data-testid="faculty-form">
            <div className="grid grid-2">
              <div className="form-group">
                <label>Email</label>
                <input type="email" value={formData.email} onChange={(e) => setFormData({...formData, email: e.target.value})} required data-testid="faculty-email-input" />
              </div>
              <div className="form-group">
                <label>Password</label>
                <input type="password" value={formData.password} onChange={(e) => setFormData({...formData, password: e.target.value})} required data-testid="faculty-password-input" />
              </div>
              <div className="form-group">
                <label>Employee ID</label>
                <input type="text" value={formData.employee_id} onChange={(e) => setFormData({...formData, employee_id: e.target.value})} required data-testid="faculty-empid-input" />
              </div>
              <div className="form-group">
                <label>Department</label>
                <input type="text" value={formData.department} onChange={(e) => setFormData({...formData, department: e.target.value})} required data-testid="faculty-department-input" />
              </div>
              <div className="form-group">
                <label>Designation</label>
                <select value={formData.designation} onChange={(e) => setFormData({...formData, designation: e.target.value})} data-testid="faculty-designation-select">
                  <option>Assistant Professor</option>
                  <option>Associate Professor</option>
                  <option>Professor</option>
                </select>
              </div>
            </div>
            <button type="submit" className="btn btn-primary" data-testid="faculty-submit-button">Create Faculty</button>
          </form>
        )}

        <div className="table-container">
          <table>
            <thead>
              <tr>
                <th>Employee ID</th>
                <th>Email</th>
                <th>Department</th>
                <th>Designation</th>
              </tr>
            </thead>
            <tbody>
              {faculty.map((fac) => (
                <tr key={fac.faculty_id} data-testid={`faculty-row-${fac.employee_id}`}>
                  <td>{fac.employee_id}</td>
                  <td>{fac.email}</td>
                  <td>{fac.department}</td>
                  <td>{fac.designation}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

// Courses Tab
function CoursesTab({ axiosConfig, API, showMessage }) {
  const [courses, setCourses] = useState([]);
  const [showForm, setShowForm] = useState(false);
  const [formData, setFormData] = useState({
    course_code: '', course_name: '', credits: 3,
    semester: 1, department: ''
  });

  useEffect(() => {
    loadCourses();
  }, []);

  const loadCourses = async () => {
    try {
      const response = await axios.get(`${API}/admin/courses`, axiosConfig);
      setCourses(response.data);
    } catch (err) {
      showMessage('Failed to load courses', true);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      await axios.post(`${API}/admin/courses`, formData, axiosConfig);
      showMessage('Course created successfully');
      setShowForm(false);
      setFormData({ course_code: '', course_name: '', credits: 3, semester: 1, department: '' });
      loadCourses();
    } catch (err) {
      showMessage(err.response?.data?.detail || 'Failed to create course', true);
    }
  };

  return (
    <div>
      <div className="card">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
          <h2 data-testid="courses-heading">Courses Management</h2>
          <button className="btn btn-primary" onClick={() => setShowForm(!showForm)} data-testid="add-course-button">
            {showForm ? 'Cancel' : '+ Add Course'}
          </button>
        </div>

        {showForm && (
          <form onSubmit={handleSubmit} style={{ marginBottom: '24px', padding: '20px', background: '#f9fafb', borderRadius: '8px' }} data-testid="course-form">
            <div className="grid grid-2">
              <div className="form-group">
                <label>Course Code</label>
                <input type="text" value={formData.course_code} onChange={(e) => setFormData({...formData, course_code: e.target.value})} required data-testid="course-code-input" />
              </div>
              <div className="form-group">
                <label>Course Name</label>
                <input type="text" value={formData.course_name} onChange={(e) => setFormData({...formData, course_name: e.target.value})} required data-testid="course-name-input" />
              </div>
              <div className="form-group">
                <label>Credits</label>
                <input type="number" min="1" max="6" value={formData.credits} onChange={(e) => setFormData({...formData, credits: parseInt(e.target.value)})} required data-testid="course-credits-input" />
              </div>
              <div className="form-group">
                <label>Semester</label>
                <input type="number" min="1" max="12" value={formData.semester} onChange={(e) => setFormData({...formData, semester: parseInt(e.target.value)})} required data-testid="course-semester-input" />
              </div>
              <div className="form-group">
                <label>Department</label>
                <input type="text" value={formData.department} onChange={(e) => setFormData({...formData, department: e.target.value})} required data-testid="course-department-input" />
              </div>
            </div>
            <button type="submit" className="btn btn-primary" data-testid="course-submit-button">Create Course</button>
          </form>
        )}

        <div className="table-container">
          <table>
            <thead>
              <tr>
                <th>Course Code</th>
                <th>Course Name</th>
                <th>Credits</th>
                <th>Semester</th>
                <th>Department</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {courses.map((course) => (
                <tr key={course.course_id} data-testid={`course-row-${course.course_code}`}>
                  <td>{course.course_code}</td>
                  <td>{course.course_name}</td>
                  <td>{course.credits}</td>
                  <td>{course.semester}</td>
                  <td>{course.department}</td>
                  <td><span className="badge badge-success">{course.is_active ? 'Active' : 'Inactive'}</span></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

// Course Offerings Tab
function OfferingsTab({ axiosConfig, API, showMessage }) {
  const [offerings, setOfferings] = useState([]);
  const [courses, setCourses] = useState([]);
  const [showForm, setShowForm] = useState(false);
  const [formData, setFormData] = useState({
    course_id: '', academic_year: '2024-25',
    semester_type: 'odd', section: 'A', max_students: 60
  });

  useEffect(() => {
    loadOfferings();
    loadCourses();
  }, []);

  const loadOfferings = async () => {
    try {
      const response = await axios.get(`${API}/admin/course-offerings`, axiosConfig);
      setOfferings(response.data);
    } catch (err) {
      showMessage('Failed to load course offerings', true);
    }
  };

  const loadCourses = async () => {
    try {
      const response = await axios.get(`${API}/admin/courses`, axiosConfig);
      setCourses(response.data);
    } catch (err) {
      console.error('Failed to load courses');
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      await axios.post(`${API}/admin/course-offerings`, formData, axiosConfig);
      showMessage('Course offering created successfully');
      setShowForm(false);
      setFormData({ course_id: '', academic_year: '2024-25', semester_type: 'odd', section: 'A', max_students: 60 });
      loadOfferings();
    } catch (err) {
      showMessage(err.response?.data?.detail || 'Failed to create course offering', true);
    }
  };

  return (
    <div>
      <div className="card">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
          <h2 data-testid="offerings-heading">Course Offerings</h2>
          <button className="btn btn-primary" onClick={() => setShowForm(!showForm)} data-testid="add-offering-button">
            {showForm ? 'Cancel' : '+ Add Offering'}
          </button>
        </div>

        {showForm && (
          <form onSubmit={handleSubmit} style={{ marginBottom: '24px', padding: '20px', background: '#f9fafb', borderRadius: '8px' }} data-testid="offering-form">
            <div className="grid grid-2">
              <div className="form-group">
                <label>Course</label>
                <select value={formData.course_id} onChange={(e) => setFormData({...formData, course_id: e.target.value})} required data-testid="offering-course-select">
                  <option value="">Select Course</option>
                  {courses.map(c => <option key={c.course_id} value={c.course_id}>{c.course_code} - {c.course_name}</option>)}
                </select>
              </div>
              <div className="form-group">
                <label>Academic Year</label>
                <input type="text" value={formData.academic_year} onChange={(e) => setFormData({...formData, academic_year: e.target.value})} required data-testid="offering-year-input" />
              </div>
              <div className="form-group">
                <label>Semester Type</label>
                <select value={formData.semester_type} onChange={(e) => setFormData({...formData, semester_type: e.target.value})} data-testid="offering-semester-select">
                  <option>odd</option>
                  <option>even</option>
                  <option>summer</option>
                </select>
              </div>
              <div className="form-group">
                <label>Section</label>
                <input type="text" value={formData.section} onChange={(e) => setFormData({...formData, section: e.target.value})} required data-testid="offering-section-input" />
              </div>
              <div className="form-group">
                <label>Max Students</label>
                <input type="number" min="1" value={formData.max_students} onChange={(e) => setFormData({...formData, max_students: parseInt(e.target.value)})} required data-testid="offering-maxstudents-input" />
              </div>
            </div>
            <button type="submit" className="btn btn-primary" data-testid="offering-submit-button">Create Offering</button>
          </form>
        )}

        <div className="table-container">
          <table>
            <thead>
              <tr>
                <th>Course Code</th>
                <th>Course Name</th>
                <th>Academic Year</th>
                <th>Semester</th>
                <th>Section</th>
                <th>Enrolled/Max</th>
              </tr>
            </thead>
            <tbody>
              {offerings.map((offering) => (
                <tr key={offering.offering_id} data-testid={`offering-row-${offering.course_code}`}>
                  <td>{offering.course_code}</td>
                  <td>{offering.course_name}</td>
                  <td>{offering.academic_year}</td>
                  <td>{offering.semester_type}</td>
                  <td>{offering.section}</td>
                  <td>{offering.enrolled_count}/{offering.max_students}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

// Assign Faculty Tab
function AssignTab({ axiosConfig, API, showMessage }) {
  const [faculty, setFaculty] = useState([]);
  const [offerings, setOfferings] = useState([]);
  const [formData, setFormData] = useState({ faculty_id: '', course_offering_id: '' });

  useEffect(() => {
    loadFaculty();
    loadOfferings();
  }, []);

  const loadFaculty = async () => {
    try {
      const response = await axios.get(`${API}/admin/faculty`, axiosConfig);
      setFaculty(response.data);
    } catch (err) {
      console.error('Failed to load faculty');
    }
  };

  const loadOfferings = async () => {
    try {
      const response = await axios.get(`${API}/admin/course-offerings`, axiosConfig);
      setOfferings(response.data);
    } catch (err) {
      console.error('Failed to load offerings');
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      await axios.post(`${API}/admin/assign-faculty`, formData, axiosConfig);
      showMessage('Faculty assigned successfully');
      setFormData({ faculty_id: '', course_offering_id: '' });
    } catch (err) {
      showMessage(err.response?.data?.detail || 'Failed to assign faculty', true);
    }
  };

  return (
    <div>
      <div className="card">
        <h2 data-testid="assign-heading">Assign Faculty to Course Offerings</h2>
        <form onSubmit={handleSubmit} style={{ marginTop: '20px' }} data-testid="assign-form">
          <div className="form-group">
            <label>Select Faculty</label>
            <select value={formData.faculty_id} onChange={(e) => setFormData({...formData, faculty_id: e.target.value})} required data-testid="assign-faculty-select">
              <option value="">Choose Faculty</option>
              {faculty.map(f => <option key={f.faculty_id} value={f.faculty_id}>{f.email} ({f.designation})</option>)}
            </select>
          </div>
          <div className="form-group">
            <label>Select Course Offering</label>
            <select value={formData.course_offering_id} onChange={(e) => setFormData({...formData, course_offering_id: e.target.value})} required data-testid="assign-offering-select">
              <option value="">Choose Course Offering</option>
              {offerings.map(o => <option key={o.offering_id} value={o.offering_id}>{o.course_code} - {o.academic_year} ({o.semester_type}) Sec-{o.section}</option>)}
            </select>
          </div>
          <button type="submit" className="btn btn-primary" data-testid="assign-submit-button">Assign Faculty</button>
        </form>
      </div>
    </div>
  );
}

export default AdminDashboard;
