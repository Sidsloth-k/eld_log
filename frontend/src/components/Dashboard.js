import React, { useState, useEffect, useCallback } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { eldLogsAPI } from '../services/api';
import ConfettiAnimation from './ConfettiAnimation';

const Dashboard = () => {
  const { user } = useAuth();
  const [stats, setStats] = useState(null);
  const [recentLogs, setRecentLogs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [dataLoaded, setDataLoaded] = useState(false);
  const [showConfetti, setShowConfetti] = useState(false);

  const loadDashboardData = useCallback(async () => {
    // Skip loading if data is already loaded
    if (dataLoaded) return;
    
    try {
      setLoading(true);
      const [statsResponse, recentLogsResponse] = await Promise.all([
        eldLogsAPI.getStatistics().catch(err => {
          console.warn('Stats API error:', err);
          return { data: null };
        }),
        eldLogsAPI.getRecentLogs().catch(err => {
          console.warn('Recent logs API error:', err);
          return { data: [] };
        })
      ]);
      
      setStats(statsResponse.data);
      setRecentLogs(recentLogsResponse.data || []);
      setDataLoaded(true);
    } catch (err) {
      setError('Failed to load dashboard data');
      console.error('Dashboard error:', err);
    } finally {
      setLoading(false);
    }
  }, [dataLoaded]);

  useEffect(() => {
    if (user) {
      loadDashboardData();
    }
  }, [user]); // eslint-disable-line react-hooks/exhaustive-deps

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString();
  };


  if (!user) {
    return (
      <div className="terminal-output">
        <div className="loading-container">
          <span className="loading"></span>
          <span>Loading user data...</span>
        </div>
      </div>
    );
  }

  const handleConfettiComplete = () => {
    setShowConfetti(false);
  };

  if (loading) {
    return (
      <div className="terminal-output">
        <div className="loading-container">
          <span className="loading"></span>
          <span>Loading dashboard data...</span>
        </div>
      </div>
    );
  }

  return (
    <div>
      <ConfettiAnimation 
        show={showConfetti} 
        onComplete={handleConfettiComplete} 
      />
      <div className="terminal-output">
        <div className="output-line terminal-success">
          <span className="terminal-prompt">$</span> Welcome back, {user?.first_name} {user?.last_name}
        </div>
        <div className="output-line terminal-info">
          <span className="terminal-prompt">$</span> Role: {user?.role?.toUpperCase()}
        </div>
        <div className="output-line terminal-info">
          <span className="terminal-prompt">$</span> Last login: {new Date().toLocaleString()}
        </div>
      </div>

      {error && (
        <div className="error-message">
          ERROR: {error}
        </div>
      )}

      {/* Statistics Cards - Only for Fleet Managers and Admins */}
      {stats && (user?.role === 'fleet_manager' || user?.role === 'admin') && (
        <div className="card">
          <div className="card-header">
            <div className="card-title">SYSTEM STATISTICS</div>
          </div>
          
          <div className="terminal-output">
            <div className="output-line">
              <span className="terminal-prompt">$</span> Total ELD Logs: {stats.total_logs || 0}
            </div>
            <div className="output-line">
              <span className="terminal-prompt">$</span> Total Drivers: {stats.total_drivers || 0}
            </div>
            <div className="output-line">
              <span className="terminal-prompt">$</span> Certified Logs: {stats.certified_logs || 0}
            </div>
            <div className="output-line">
              <span className="terminal-prompt">$</span> Pending Logs: {(stats.total_logs || 0) - (stats.certified_logs || 0)}
            </div>
            <div className="output-line">
              <span className="terminal-prompt">$</span> HOS Violations: {stats.violations_count || 0}
            </div>
          </div>
        </div>
      )}

      {/* Recent ELD Logs */}
      <div className="card">
        <div className="card-header">
          <div className="card-title">RECENT ELD LOGS</div>
        </div>
        
        {recentLogs.length > 0 ? (
          <div className="terminal-output">
            <table className="table">
              <thead>
                <tr>
                  <th>Date</th>
                  <th>Driver</th>
                  <th>Driving Hours</th>
                  <th>On Duty Hours</th>
                  <th>Status</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {recentLogs.slice(0, 10).map((log) => (
                  <tr key={log.id}>
                    <td>{formatDate(log.log_date)}</td>
                    <td>{log.driver_name}</td>
                    <td>{log.total_driving_hours || 0}</td>
                    <td>{log.total_on_duty_hours || 0}</td>
                    <td>
                      <span className={log.is_certified ? 'terminal-success' : 'terminal-warning'}>
                        {log.is_certified ? 'CERTIFIED' : 'PENDING'}
                      </span>
                      {log.is_certified && log.certifier_name && (
                        <div className="terminal-text" style={{ fontSize: '10px', color: '#888', marginTop: '2px' }}>
                          by {log.certifier_name}
                        </div>
                      )}
                    </td>
                    <td>
                      <Link 
                        to={`/eld-logs/${log.id}`}
                        className="btn"
                        style={{ padding: '2px 8px', fontSize: '12px' }}
                      >
                        VIEW
                      </Link>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="terminal-output">
            <div className="output-line terminal-warning">
              <span className="terminal-prompt">$</span> No recent logs found
            </div>
          </div>
        )}
      </div>

      {/* Quick Actions */}
      <div className="card">
        <div className="card-header">
          <div className="card-title">QUICK ACTIONS</div>
        </div>
        
        <div className="terminal-output">
          <div className="output-line">
            <span className="terminal-prompt">$</span> 
            <Link to="/eld-logs/new" className="btn btn-success" style={{ marginLeft: '10px' }}>
              CREATE NEW ELD LOG
            </Link>
          </div>
          <div className="output-line">
            <span className="terminal-prompt">$</span> 
            <Link to="/eld-logs" className="btn" style={{ marginLeft: '10px' }}>
              VIEW ALL LOGS
            </Link>
          </div>
          <div className="output-line">
            <span className="terminal-prompt">$</span> 
            <Link to="/pdfs" className="btn" style={{ marginLeft: '10px' }}>
              GENERATE PDF REPORTS
            </Link>
          </div>
        </div>
      </div>

      {/* Driver-specific information */}
      {user?.role === 'driver' && (
        <div className="card">
          <div className="card-header">
            <div className="card-title">DRIVER INFORMATION</div>
          </div>
          
          <div className="terminal-output">
            <div className="output-line">
              <span className="terminal-prompt">$</span> License Number: {user.license_number || 'Not provided'}
            </div>
            <div className="output-line">
              <span className="terminal-prompt">$</span> License State: {user.license_state || 'Not provided'}
            </div>
            <div className="output-line">
              <span className="terminal-prompt">$</span> Carrier: {user.carrier_name || 'Not provided'}
            </div>
            <div className="output-line">
              <span className="terminal-prompt">$</span> Employee ID: {user.employee_id || 'Not provided'}
            </div>
          </div>
        </div>
      )}

      {/* Fleet Manager specific information */}
      {user?.role === 'fleet_manager' && (
        <div className="card">
          <div className="card-header">
            <div className="card-title">FLEET MANAGER DASHBOARD</div>
          </div>
          
          <div className="terminal-output">
            <div className="output-line">
              <span className="terminal-prompt">$</span> 
              <Link to="/fleet-manager" className="btn" style={{ marginLeft: '10px' }}>
                MANAGE DRIVERS
              </Link>
            </div>
            <div className="output-line">
              <span className="terminal-prompt">$</span> 
              <Link to="/eld-logs" className="btn" style={{ marginLeft: '10px' }}>
                VIEW ALL DRIVER LOGS
              </Link>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default Dashboard;
