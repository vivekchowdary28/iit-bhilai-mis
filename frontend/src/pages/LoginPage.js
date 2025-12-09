import React, { useState, useContext } from 'react';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';
import { AuthContext } from '../App';

function LoginPage() {
  const { login, API } = useContext(AuthContext);
  const navigate = useNavigate();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleLogin = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      const response = await axios.post(`${API}/auth/login`, {
        email,
        password
      });

      const { access_token, user } = response.data;
      login(access_token, user);

      // Navigate based on role
      if (user.role === 'admin') {
        navigate('/admin');
      } else if (user.role === 'student') {
        navigate('/student');
      } else if (user.role === 'faculty') {
        navigate('/faculty');
      }
    } catch (err) {
      setError(err.response?.data?.detail || 'Login failed. Please check your credentials.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="login-container" data-testid="login-container">
      <div className="login-card">
        <h1 className="login-title" data-testid="login-title">IIT Bhilai MIS</h1>
        <p className="login-subtitle">Management Information System</p>

        {error && (
          <div className="alert alert-error" data-testid="login-error">{error}</div>
        )}

        <form onSubmit={handleLogin}>
          <div className="form-group">
            <label>Email</label>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
              placeholder="your.email@iitbh.ac.in"
              data-testid="login-email-input"
            />
          </div>

          <div className="form-group">
            <label>Password</label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
              placeholder="Enter your password"
              data-testid="login-password-input"
            />
          </div>

          <button
            type="submit"
            className="btn btn-primary"
            style={{ width: '100%', marginTop: '8px' }}
            disabled={loading}
            data-testid="login-submit-button"
          >
            {loading ? 'Logging in...' : 'Login'}
          </button>
        </form>

        <div style={{ marginTop: '24px', padding: '16px', background: '#f9fafb', borderRadius: '6px', fontSize: '13px' }}>
          <div style={{ fontWeight: '600', marginBottom: '8px' }}>Demo Credentials:</div>
          <div>Admin: admin@iitbh.ac.in</div>
          <div>Student: alice.sharma@iitbh.ac.in</div>
          <div>Faculty: dr.patel@iitbh.ac.in</div>
          <div style={{ marginTop: '8px', color: '#6b7280' }}>Password varies by user</div>
        </div>
      </div>
    </div>
  );
}

export default LoginPage;
