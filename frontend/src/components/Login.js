import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { authAPI } from '../services/api';

const Login = () => {
  const [formData, setFormData] = useState({
    username: '',
    password: ''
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
      const response = await authAPI.login(formData);
      console.log('Login response:', response.data);
      const { user, access, refresh } = response.data;
      
      console.log('Storing access token:', access);
      console.log('Storing refresh token:', refresh);
      console.log('Storing user:', user);
      
      login(user, access, refresh);
      navigate('/dashboard');
    } catch (err) {
      console.error('Login error:', err);
      setError(err.response?.data?.detail || 'Login failed. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="card">
      <div className="card-header">
        <div className="card-title">USER LOGIN</div>
      </div>
      
      <form onSubmit={handleSubmit}>
        <div className="form-group">
          <label className="form-label" htmlFor="username">
            Username:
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
          <label className="form-label" htmlFor="password">
            Password:
          </label>
          <input
            type="password"
            id="password"
            name="password"
            className="form-input"
            value={formData.password}
            onChange={handleChange}
            required
            disabled={loading}
          />
        </div>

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
                <span className="loading"></span> AUTHENTICATING...
              </>
            ) : (
              'LOGIN'
            )}
          </button>
        </div>
      </form>

      <div className="terminal-output">
        <div className="output-line">
          <span className="terminal-prompt">$</span> New user? 
          <a href="/register" className="nav-item" style={{ marginLeft: '10px' }}>
            REGISTER HERE
          </a>
        </div>
      </div>
    </div>
  );
};

export default Login;
