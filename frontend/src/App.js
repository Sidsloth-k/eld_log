import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from './contexts/AuthContext';
import Login from './components/Login';
import Register from './components/Register';
import Dashboard from './components/Dashboard';
import ELDLogForm from './components/ELDLogForm';
import ELDLogList from './components/ELDLogList';
import DriverManagement from './components/DriverManagement';
import Navigation from './components/Navigation';
import './App.css';

const AppContent = () => {
  const { user, setUser } = useAuth();
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // Check if user is logged in
    const accessToken = localStorage.getItem('access');
    const userData = localStorage.getItem('user');
    
    if (accessToken && userData) {
      try {
        const parsedUser = JSON.parse(userData);
        // Restore user session - just set the user state directly
        setUser(parsedUser);
      } catch (error) {
        console.error('App.js - error parsing user data:', error);
        localStorage.removeItem('access');
        localStorage.removeItem('refresh');
        localStorage.removeItem('user');
      }
    }
    
    setLoading(false);
  }, [setUser]); // Add setUser to dependencies

  if (loading) {
    return (
      <div className="terminal">
        <div className="terminal-output">
          <span className="loading"></span> Loading...
        </div>
      </div>
    );
  }

  return (
    <Router>
      <div className="terminal">
        <div className="terminal-header">
          <div className="terminal-title">ELD LOGS MANAGEMENT SYSTEM</div>
          <div className="terminal-subtitle">Electronic Logging Device - Terminal Interface</div>
        </div>
        
        {user && <Navigation />}
        
        <Routes>
          <Route 
            path="/login" 
            element={!user ? <Login /> : <Navigate to="/dashboard" />} 
          />
          <Route 
            path="/register" 
            element={!user ? <Register /> : <Navigate to="/dashboard" />} 
          />
          <Route 
            path="/dashboard" 
            element={user ? <Dashboard /> : <Navigate to="/login" />} 
          />
          <Route 
            path="/eld-logs" 
            element={user ? <ELDLogList /> : <Navigate to="/login" />} 
          />
          <Route 
            path="/eld-logs/new" 
            element={user ? <ELDLogForm /> : <Navigate to="/login" />} 
          />
          <Route 
            path="/eld-logs/:id" 
            element={user ? <ELDLogForm /> : <Navigate to="/login" />} 
          />
          <Route 
            path="/drivers" 
            element={user ? <DriverManagement /> : <Navigate to="/login" />} 
          />
          <Route 
            path="/" 
            element={<Navigate to={user ? "/dashboard" : "/login"} />} 
          />
        </Routes>
      </div>
    </Router>
  );
};

function App() {
  return (
    <AuthProvider>
      <AppContent />
    </AuthProvider>
  );
}

export default App;
