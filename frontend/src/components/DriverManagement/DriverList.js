import React from 'react';

const DriverList = ({ 
  drivers, 
  driverLogCounts, 
  onSelectDriver 
}) => {
  return (
    <>
      <div className="terminal-output">
        <div className="output-line">
          <span className="terminal-prompt">$</span> 
          <span className="terminal-text">Available Drivers ({drivers.length})</span>
        </div>
      </div>

      <div className="table-container">
        <table className="terminal-table">
          <thead>
            <tr>
              <th>Driver</th>
              <th>Email</th>
              <th>Employee ID</th>
              <th>License</th>
              <th>Carrier</th>
              <th>ELD Logs</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {drivers.map((driver) => (
              <tr key={driver.id}>
                <td>
                  <div className="terminal-text">
                    {driver.first_name} {driver.last_name}
                  </div>
                  <div className="terminal-text" style={{ fontSize: '12px', color: '#888' }}>
                    @{driver.username}
                  </div>
                </td>
                <td>
                  <div className="terminal-text">{driver.email}</div>
                </td>
                <td>
                  <div className="terminal-text">{driver.employee_id || 'N/A'}</div>
                </td>
                <td>
                  <div className="terminal-text">
                    {driver.license_number ? `${driver.license_number} (${driver.license_state || 'N/A'})` : 'N/A'}
                  </div>
                </td>
                <td>
                  <div className="terminal-text">{driver.carrier_name || 'N/A'}</div>
                </td>
                <td>
                  <div className="terminal-text">
                    <span className="terminal-prompt">$</span> 
                    <span className="terminal-text">{driverLogCounts[driver.id] || 0} logs</span>
                  </div>
                </td>
                <td>
                  <div className="card-actions">
                    <button
                      onClick={() => onSelectDriver(driver)}
                      className="btn btn-primary"
                      style={{ padding: '2px 8px', fontSize: '12px' }}
                    >
                      VIEW LOGS
                    </button>
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  );
};

export default DriverList;
