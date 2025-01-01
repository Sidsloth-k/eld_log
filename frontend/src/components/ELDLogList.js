import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { eldLogsAPI } from '../services/api';
import { useAuth } from '../contexts/AuthContext';
import ConfettiAnimation from './ConfettiAnimation';

const ELDLogList = () => {
  const { user } = useAuth();
  const [logs, setLogs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [downloadingPDF, setDownloadingPDF] = useState(null);
  const [showConfetti, setShowConfetti] = useState(false);
  const [filters, setFilters] = useState({
    search: '',
    date_from: '',
    date_to: '',
    status: ''
  });

  useEffect(() => {
    loadELDLogs();
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

  const loadELDLogs = async () => {
    try {
      setLoading(true);
      const response = await eldLogsAPI.getELDLogs(filters);
      setLogs(response.data.results || response.data);
    } catch (err) {
      setError('Failed to load ELD logs');
      console.error('Load ELD logs error:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleFilterChange = (e) => {
    setFilters({
      ...filters,
      [e.target.name]: e.target.value
    });
  };

  const applyFilters = () => {
    loadELDLogs();
  };

  const clearFilters = () => {
    setFilters({
      search: '',
      date_from: '',
      date_to: '',
      status: ''
    });
    loadELDLogs();
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString();
  };


  const certifyLog = async (logId) => {
    try {
      await eldLogsAPI.certifyELDLog(logId);
      setSuccess('ELD log certified successfully');
      setShowConfetti(true); // Show confetti animation
      loadELDLogs();
    } catch (err) {
      setError('Failed to certify ELD log');
    }
  };

  const canUserEditLog = (log) => {
    if (!log || !user) return false;
    
    // Admins and fleet managers can always edit
    if (user.role === 'admin' || user.role === 'fleet_manager') {
      return true;
    }
    
    // Drivers can only edit their own logs within 24 hours
    if (user.role === 'driver') {
      const logDate = new Date(log.created_at);
      const now = new Date();
      const hoursSinceCreation = (now - logDate) / (1000 * 60 * 60);
      
      // Check if it's the driver's own log and within 24 hours
      return log.driver === user.id && hoursSinceCreation <= 24;
    }
    
    return false;
  };

  const generatePDF = async (logId) => {
    try {
      setDownloadingPDF(logId);
      const response = await eldLogsAPI.generatePDF(logId);
      // Handle PDF download
      const blob = new Blob([response.data], { type: 'application/pdf' });
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `eld_log_${logId}.pdf`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
      setSuccess('PDF downloaded successfully');
    } catch (err) {
      if (err.response?.status === 403) {
        setError('Only certified ELD logs can be downloaded by drivers');
      } else {
        setError('Failed to generate PDF');
      }
      console.error('PDF generation error:', err);
    } finally {
      setDownloadingPDF(null);
    }
  };

  if (loading) {
    return (
      <div className="terminal-output">
        <div className="loading-container">
          <span className="loading"></span>
          <span>Loading ELD logs...</span>
        </div>
      </div>
    );
  }

  const handleConfettiComplete = () => {
    setShowConfetti(false);
  };

  return (
    <div>
      <ConfettiAnimation 
        show={showConfetti} 
        onComplete={handleConfettiComplete} 
      />
      <div className="card">
        <div className="card-header">
          <div className="card-title">ELD LOGS MANAGEMENT</div>
        </div>

        <div className="terminal-output">
          <div className="output-line">
            <span className="terminal-prompt">$</span> 
            <Link to="/eld-logs/new" className="btn btn-success" style={{ marginLeft: '10px' }}>
              CREATE NEW LOG
            </Link>
          </div>
        </div>
      </div>

      {/* Filters */}
      <div className="card">
        <div className="card-header">
          <div className="card-title">FILTERS</div>
        </div>

        <div className="terminal-output">
          <div className="output-line">
            <span className="terminal-prompt">$</span> Search:
            <input
              type="text"
              name="search"
              className="form-input"
              value={filters.search}
              onChange={handleFilterChange}
              placeholder="Driver name, carrier, etc."
              style={{ width: '300px', marginLeft: '10px' }}
            />
          </div>

          <div className="output-line">
            <span className="terminal-prompt">$</span> From Date:
            <input
              type="date"
              name="date_from"
              className="form-input"
              value={filters.date_from}
              onChange={handleFilterChange}
              style={{ width: '150px', marginLeft: '10px' }}
            />
            To Date:
            <input
              type="date"
              name="date_to"
              className="form-input"
              value={filters.date_to}
              onChange={handleFilterChange}
              style={{ width: '150px', marginLeft: '10px' }}
            />
          </div>

          <div className="output-line">
            <span className="terminal-prompt">$</span> Status:
            <select
              name="status"
              className="form-select"
              value={filters.status}
              onChange={handleFilterChange}
              style={{ width: '150px', marginLeft: '10px' }}
            >
              <option value="">All</option>
              <option value="certified">Certified</option>
              <option value="pending">Pending</option>
            </select>
          </div>

          <div className="output-line">
            <span className="terminal-prompt">$</span> 
            <button onClick={applyFilters} className="btn" style={{ marginLeft: '10px' }}>
              APPLY FILTERS
            </button>
            <button onClick={clearFilters} className="btn" style={{ marginLeft: '10px' }}>
              CLEAR FILTERS
            </button>
          </div>
        </div>
      </div>

      {error && (
        <div className="error-message">
          ERROR: {error}
        </div>
      )}

      {success && (
        <div className="success-message">
          SUCCESS: {success}
        </div>
      )}

      {/* ELD Logs Table */}
      <div className="card">
        <div className="card-header">
          <div className="card-title">ELD LOGS ({logs.length})</div>
        </div>

        {logs.length > 0 ? (
          <div className="terminal-output">
            <table className="table">
              <thead>
                <tr>
                  <th>Date</th>
                  <th>Driver</th>
                  <th>Carrier</th>
                  <th>Driving Hours</th>
                  <th>On Duty Hours</th>
                  <th>Status</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {logs.map((log) => (
                  <tr key={log.id}>
                    <td>{formatDate(log.log_date)}</td>
                    <td>{log.driver_name}</td>
                    <td>{log.carrier_name}</td>
                    <td>{log.total_driving_hours || 0}</td>
                    <td>{log.total_on_duty_hours || 0}</td>
                    <td>
                      <span className={log.is_certified ? 'terminal-success' : 'terminal-warning'}>
                        {log.is_certified ? '★ CERTIFIED' : '✗ PENDING'}
                      </span>
                      {log.is_certified && log.certifier_name && (
                        <div className="terminal-text" style={{ fontSize: '10px', color: '#888', marginTop: '2px' }}>
                          by {log.certifier_name}
                        </div>
                      )}
                    </td>
                    <td>
                      <div style={{ display: 'flex', gap: '5px', flexWrap: 'wrap' }}>
                        <Link 
                          to={`/eld-logs/${log.id}`}
                          className="btn"
                          style={{ padding: '2px 8px', fontSize: '12px' }}
                        >
                          {canUserEditLog(log) ? 'EDIT' : 'VIEW'}
                        </Link>
                        
                        {!log.is_certified && (user?.role === 'fleet_manager' || user?.role === 'admin') && (
                          <button
                            onClick={() => certifyLog(log.id)}
                            className="btn btn-success"
                            style={{ padding: '2px 8px', fontSize: '12px' }}
                          >
                            CERTIFY
                          </button>
                        )}
                        
                        <button
                          onClick={() => generatePDF(log.id)}
                          className="btn"
                          style={{ padding: '2px 8px', fontSize: '12px' }}
                          disabled={downloadingPDF === log.id || (user?.role === 'driver' && !log.is_certified)}
                          title={user?.role === 'driver' && !log.is_certified ? 'Only certified logs can be downloaded by drivers' : ''}
                        >
                          {downloadingPDF === log.id ? 'DOWNLOADING...' : 'PDF'}
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="terminal-output">
            <div className="output-line terminal-warning">
              <span className="terminal-prompt">$</span> No ELD logs found
            </div>
          </div>
        )}
      </div>

      {/* Statistics */}
      {logs.length > 0 && (
        <div className="card">
          <div className="card-header">
            <div className="card-title">QUICK STATISTICS</div>
          </div>
          
          <div className="terminal-output">
            <div className="output-line">
              <span className="terminal-prompt">$</span> Total Logs: {logs.length}
            </div>
            <div className="output-line">
              <span className="terminal-prompt">$</span> Certified: {logs.filter(log => log.is_certified).length}
            </div>
            <div className="output-line">
              <span className="terminal-prompt">$</span> Pending: {logs.filter(log => !log.is_certified).length}
            </div>
            <div className="output-line">
              <span className="terminal-prompt">$</span> Total Driving Hours: {logs && Array.isArray(logs) ? logs.reduce((sum, log) => sum + (parseFloat(log.total_driving_hours) || 0), 0).toFixed(2) : '0.00'}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default ELDLogList;
