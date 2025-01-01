import React from 'react';
import { useDriverManagement } from '../hooks/useDriverManagement';
import DriverList from './DriverManagement/DriverList';
import DriverForm from './DriverManagement/DriverForm';
import DriverLogsViewer from './DriverManagement/DriverLogsViewer';

const DriverManagement = () => {
  const {
    // State
    drivers,
    loading,
    error,
    success,
    showCreateForm,
    selectedDriver,
    driverLogs,
    loadingLogs,
    logsError,
    driverLogCounts,
    driverFormData,
    user,
    
    // Actions
    setShowCreateForm,
    setSelectedDriver,
    handleDriverChange,
    handleCreateDriver,
    selectDriver
  } = useDriverManagement();

  if (loading && drivers.length === 0) {
    return (
      <div className="terminal-output">
        <div className="loading-container">
          <span className="loading"></span>
          <span className="terminal-text">Loading drivers...</span>
        </div>
      </div>
    );
  }

  return (
    <div className="terminal">
      <div className="card">
        <div className="card-header">
          <div className="card-title">DRIVER MANAGEMENT</div>
          <div className="card-actions">
            <button
              onClick={() => setShowCreateForm(!showCreateForm)}
              className="btn btn-primary"
              disabled={loading}
            >
              {showCreateForm ? 'CANCEL' : 'CREATE NEW DRIVER'}
            </button>
          </div>
        </div>

        {error && (
          <div className="error-message">
            {error}
          </div>
        )}

        {success && (
          <div className="success-message">
            {success}
          </div>
        )}

        {showCreateForm && (
          <DriverForm
            driverFormData={driverFormData}
            loading={loading}
                  onChange={handleDriverChange}
            onSubmit={handleCreateDriver}
          />
        )}

        <DriverList
          drivers={drivers}
          driverLogCounts={driverLogCounts}
          onSelectDriver={selectDriver}
        />

        <DriverLogsViewer
          selectedDriver={selectedDriver}
          driverLogs={driverLogs}
          loadingLogs={loadingLogs}
          logsError={logsError}
          user={user}
          onClose={() => setSelectedDriver(null)}
        />
      </div>
    </div>
  );
};

export default DriverManagement;