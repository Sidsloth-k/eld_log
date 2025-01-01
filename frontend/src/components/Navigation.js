import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';

const Navigation = () => {
  const { user, logout } = useAuth();
  const location = useLocation();

  const isActive = (path) => {
    return location.pathname === path;
  };

  const handleLogout = () => {
    logout();
  };

  return (
    <div className="nav">
      <Link 
        to="/dashboard" 
        className={`nav-item ${isActive('/dashboard') ? 'active' : ''}`}
      >
        DASHBOARD
      </Link>
      
      <Link 
        to="/eld-logs" 
        className={`nav-item ${isActive('/eld-logs') ? 'active' : ''}`}
      >
        ELD LOGS
      </Link>
      
      <Link 
        to="/eld-logs/new" 
        className={`nav-item ${isActive('/eld-logs/new') ? 'active' : ''}`}
      >
        NEW LOG
      </Link>
      

      {(user?.role === 'admin' || user?.role === 'fleet_manager') && (
        <Link 
          to="/drivers" 
          className={`nav-item ${isActive('/drivers') ? 'active' : ''}`}
        >
          DRIVERS
        </Link>
      )}

      {user?.role === 'fleet_manager' && (
        <Link 
          to="/fleet-manager" 
          className={`nav-item ${isActive('/fleet-manager') ? 'active' : ''}`}
        >
          FLEET MANAGER
        </Link>
      )}

      <div style={{ marginLeft: 'auto', display: 'flex', alignItems: 'center', gap: '20px' }}>
        <span className="terminal-info">
          USER: {user?.username?.toUpperCase()} ({user?.role?.toUpperCase()})
        </span>
        <button 
          onClick={handleLogout}
          className="btn btn-danger"
          style={{ padding: '5px 10px', fontSize: '12px' }}
        >
          LOGOUT
        </button>
      </div>
    </div>
  );
};

export default Navigation;
