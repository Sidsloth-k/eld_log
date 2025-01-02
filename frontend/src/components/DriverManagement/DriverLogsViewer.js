import React from 'react';

const DriverLogsViewer = ({ 
  selectedDriver, 
  driverLogs, 
  loadingLogs, 
  logsError, 
  user, 
  onClose 
}) => {
  if (!selectedDriver) {
    return null;
  }

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString();
  };

  return (
    <div className="card" style={{ marginTop: '10px' }}>
      <div className="card-header">
        <div className="card-title">
          {selectedDriver.first_name} {selectedDriver.last_name} - ELD Logs ({driverLogs.length})
        </div>
        <div className="card-actions">
          <button
            onClick={onClose}
            className="btn btn-secondary"
          >
            CLOSE
          </button>
        </div>
      </div>
      
      {logsError && (
        <div className="error-message">
          {logsError}
        </div>
      )}

      {loadingLogs ? (
        <div className="terminal-output">
          <div className="loading-container">
            <span className="loading"></span>
            <span className="terminal-text">Loading driver logs...</span>
          </div>
        </div>
      ) : driverLogs.length === 0 ? (
        <div className="terminal-output">
          <div className="output-line">
            <span className="terminal-prompt">$</span> 
            <span className="terminal-text">No ELD logs found for this driver.</span>
          </div>
        </div>
      ) : (
        <div className="table-container">
          <table className="terminal-table">
            <thead>
              <tr>
                <th>Date</th>
                <th>Driving Hours</th>
                <th>On Duty Hours</th>
                <th>Status</th>
                <th>Carrier</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {driverLogs.map((log) => (
                <tr key={log.id}>
                  <td>
                    <div className="terminal-text">{formatDate(log.log_date)}</div>
                  </td>
                  <td>
                    <div className="terminal-text">{log.total_driving_hours || 0}</div>
                  </td>
                  <td>
                    <div className="terminal-text">{log.total_on_duty_hours || 0}</div>
                  </td>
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
                    <div className="terminal-text">{log.carrier_name || 'N/A'}</div>
                  </td>
                  <td>
                    <div className="card-actions">
                      <a
                        href={`/eld-logs/${log.id}`}
                        className="btn btn-primary"
                        style={{ padding: '2px 8px', fontSize: '12px' }}
                      >
                        VIEW
                      </a>
                      <button
                        onClick={() => {
                          const link = document.createElement('a');
                          link.href = `/eld-logs/${log.id}/pdf/`;
                          link.download = `eld-log-${log.id}.pdf`;
                          link.click();
                        }}
                        className="btn"
                        style={{ padding: '2px 8px', fontSize: '12px', marginLeft: '5px' }}
                        disabled={user?.role === 'driver' && !log.is_certified}
                        title={user?.role === 'driver' && !log.is_certified ? 'Only certified logs can be downloaded by drivers' : ''}
                      >
                        PDF
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};

export default DriverLogsViewer;
