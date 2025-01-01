import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { authAPI } from '../services/api';

const Register = () => {
  const [formData, setFormData] = useState({
    username: '',
    email: '',
    password: '',
    password_confirm: '',
    first_name: '',
    last_name: '',
    role: 'driver',
    employee_id: '',
    phone_number: '',
    license_number: '',
    license_state: '',
    carrier_name: '',
    carrier_address: '',
    home_terminal_address: ''
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  
  const { login } = useAuth();
  const navigate = useNavigate();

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
      const response = await authAPI.register(formData);
      const { user, access, refresh } = response.data;
      
      login(user, access, refresh);
      navigate('/dashboard');
    } catch (err) {
      if (err.response?.data) {
        const errors = err.response.data;
        if (typeof errors === 'object') {
          const errorMessages = Object.values(errors).flat();
          setError(errorMessages.join(', '));
        } else {
          setError(errors);
        }
      } else {
        setError('Registration failed. Please try again.');
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="card">
      <div className="card-header">
        <div className="card-title">USER REGISTRATION</div>
      </div>
      
      <form onSubmit={handleSubmit}>
        <div className="form-group">
          <label className="form-label" htmlFor="username">
            Username: *
          </label>
          <input
            type="text"
            id="username"
            name="username"
            className="form-input"
            value={formData.username}
            onChange={handleChange}
            required
            disabled={loading}
          />
        </div>

        <div className="form-group">
          <label className="form-label" htmlFor="email">
            Email: *
          </label>
          <input
            type="email"
            id="email"
            name="email"
            className="form-input"
            value={formData.email}
            onChange={handleChange}
            required
            disabled={loading}
          />
        </div>

        <div className="form-group">
          <label className="form-label" htmlFor="first_name">
            First Name: *
          </label>
          <input
            type="text"
            id="first_name"
            name="first_name"
            className="form-input"
            value={formData.first_name}
            onChange={handleChange}
            required
            disabled={loading}
          />
        </div>

        <div className="form-group">
          <label className="form-label" htmlFor="last_name">
            Last Name: *
          </label>
          <input
            type="text"
            id="last_name"
            name="last_name"
            className="form-input"
            value={formData.last_name}
            onChange={handleChange}
            required
            disabled={loading}
          />
        </div>

        <div className="form-group">
          <label className="form-label" htmlFor="role">
            Role: *
          </label>
          <select
            id="role"
            name="role"
            className="form-select"
            value={formData.role}
            onChange={handleChange}
            required
            disabled={loading}
          >
            <option value="driver">Driver</option>
            <option value="fleet_manager">Fleet Manager</option>
            <option value="admin">Administrator</option>
          </select>
        </div>

        <div className="form-group">
          <label className="form-label" htmlFor="password">
            Password: *
          </label>
          <input
            type="password"
            id="password"
            name="password"
            className="form-input"
            value={formData.password}
            onChange={handleChange}
            required
            minLength="8"
            disabled={loading}
          />
        </div>

        <div className="form-group">
          <label className="form-label" htmlFor="password_confirm">
            Confirm Password: *
          </label>
          <input
            type="password"
            id="password_confirm"
            name="password_confirm"
            className="form-input"
            value={formData.password_confirm}
            onChange={handleChange}
            required
            minLength="8"
            disabled={loading}
          />
        </div>

        {/* Driver-specific fields */}
        {formData.role === 'driver' && (
          <>
            <div className="terminal-output">
              <div className="output-line terminal-info">
                DRIVER INFORMATION
              </div>
            </div>

            <div className="form-group">
              <label className="form-label" htmlFor="employee_id">
                Employee ID:
              </label>
              <input
                type="text"
                id="employee_id"
                name="employee_id"
                className="form-input"
                value={formData.employee_id}
                onChange={handleChange}
                disabled={loading}
              />
            </div>

            <div className="form-group">
              <label className="form-label" htmlFor="phone_number">
                Phone Number:
              </label>
              <input
                type="tel"
                id="phone_number"
                name="phone_number"
                className="form-input"
                value={formData.phone_number}
                onChange={handleChange}
                disabled={loading}
              />
            </div>

            <div className="form-group">
              <label className="form-label" htmlFor="license_number">
                License Number:
              </label>
              <input
                type="text"
                id="license_number"
                name="license_number"
                className="form-input"
                value={formData.license_number}
                onChange={handleChange}
                disabled={loading}
              />
            </div>

            <div className="form-group">
              <label className="form-label" htmlFor="license_state">
                License State:
              </label>
              <input
                type="text"
                id="license_state"
                name="license_state"
                className="form-input"
                value={formData.license_state}
                onChange={handleChange}
                maxLength="2"
                disabled={loading}
              />
            </div>

            <div className="form-group">
              <label className="form-label" htmlFor="carrier_name">
                Carrier Name:
              </label>
              <input
                type="text"
                id="carrier_name"
                name="carrier_name"
                className="form-input"
                value={formData.carrier_name}
                onChange={handleChange}
                disabled={loading}
              />
            </div>

            <div className="form-group">
              <label className="form-label" htmlFor="carrier_address">
                Carrier Address:
              </label>
              <textarea
                id="carrier_address"
                name="carrier_address"
                className="form-textarea"
                value={formData.carrier_address}
                onChange={handleChange}
                disabled={loading}
              />
            </div>

            <div className="form-group">
              <label className="form-label" htmlFor="home_terminal_address">
                Home Terminal Address:
              </label>
              <textarea
                id="home_terminal_address"
                name="home_terminal_address"
                className="form-textarea"
                value={formData.home_terminal_address}
                onChange={handleChange}
                disabled={loading}
              />
            </div>
          </>
        )}

        {error && (
          <div className="error-message">
            ERROR: {error}
          </div>
        )}

        <div className="form-group">
          <button 
            type="submit" 
            className="btn btn-success"
            disabled={loading}
          >
            {loading ? (
              <>
                <span className="loading"></span> CREATING ACCOUNT...
              </>
            ) : (
              'REGISTER'
            )}
          </button>
        </div>
      </form>

      <div className="terminal-output">
        <div className="output-line">
          <span className="terminal-prompt">$</span> Already have an account? 
          <a href="/login" className="nav-item" style={{ marginLeft: '10px' }}>
            LOGIN HERE
          </a>
        </div>
      </div>
    </div>
  );
};

export default Register;
