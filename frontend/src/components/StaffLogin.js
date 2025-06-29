import React, { useState } from 'react';
import axios from 'axios';
import './StaffLogin.css';

const StaffLogin = ({ onLoginSuccess }) => {
  const [formData, setFormData] = useState({
    phone: '',
    password: ''
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      const response = await axios.post('http://localhost:8000/staff/login', formData);
      
      if (response.data.access_token) {
        localStorage.setItem('staffToken', response.data.access_token);
        localStorage.setItem('userType', 'staff');
        localStorage.setItem('userId', response.data.user_id);
        onLoginSuccess(response.data);
      }
    } catch (err) {
      setError(err.response?.data?.detail || 'Login failed. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="staff-login-container">
      <div className="staff-login-card">
        <div className="staff-login-header">
          <h2>🏫 Staff Portal</h2>
          <p>Principal & Staff Dashboard</p>
        </div>

        <form onSubmit={handleSubmit} className="staff-login-form">
          <div className="form-group">
            <label htmlFor="phone">Phone Number</label>
            <input
              type="tel"
              id="phone"
              name="phone"
              value={formData.phone}
              onChange={handleChange}
              placeholder="+919876543211"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="password">Password</label>
            <input
              type="password"
              id="password"
              name="password"
              value={formData.password}
              onChange={handleChange}
              placeholder="Enter your password"
              required
            />
          </div>

          {error && <div className="error-message">{error}</div>}

          <button 
            type="submit" 
            className="login-button"
            disabled={loading}
          >
            {loading ? 'Signing In...' : 'Sign In'}
          </button>
        </form>

        <div className="demo-credentials">
          <h4>Demo Credentials:</h4>
          <div className="credential-item">
            <strong>Principal:</strong> +919876543211 / principal123
          </div>
          <div className="credential-item">
            <strong>Admin:</strong> +919876543212 / admin123
          </div>
          <div className="credential-item">
            <strong>Staff:</strong> +919876543213 / staff123
          </div>
        </div>
      </div>
    </div>
  );
};

export default StaffLogin; 