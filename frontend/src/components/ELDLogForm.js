import React from 'react';
import { useNavigate } from 'react-router-dom';
import { useELDLogForm } from '../hooks/useELDLogForm';
import TripSelector from './ELDLogForm/TripSelector';
import DriverSelector from './ELDLogForm/DriverSelector';
import ELDLogFields from './ELDLogForm/ELDLogFields';
import DutyEntriesManager from './ELDLogForm/DutyEntriesManager';

const ELDLogForm = () => {
  const navigate = useNavigate();
  const {
    // State
    formData,
    dutyEntries,
    trips,
    drivers,
    loading,
    loadingEntries,
    error,
    success,
    isEditing,
    eldLogData,
    isEdit,
    user,
    
    // Actions
    setFormData,
    handleChange,
    handleEditToggle,
    handleCancelEdit,
    handleSubmit,
    addDutyEntry,
    updateDutyEntry,
    removeDutyEntry,
    saveDutyEntries,
    canUserEditLog,
    loadTrips,
    loadDrivers,
    setError,
    setSuccess
  } = useELDLogForm();

  const handleDriverSelect = (selectedDriver) => {
    setFormData(prev => ({
      ...prev,
      selected_driver: selectedDriver.id,
      driver_name: `${selectedDriver.first_name} ${selectedDriver.last_name}`,
      driver_license_number: selectedDriver.license_number || '',
      carrier_name: selectedDriver.carrier_name || '',
      carrier_address: selectedDriver.carrier_address || '',
      home_terminal_address: selectedDriver.home_terminal_address || ''
    }));
  };

  const handleTripSelect = (tripId) => {
      setFormData(prev => ({
      ...prev,
      trip: tripId
    }));
  };

  const handleTripSuccess = (message) => {
    setSuccess(message);
    loadTrips(); // Reload trips to include the new one
  };

  const handleDriverSuccess = (message) => {
    setSuccess(message);
    loadDrivers(); // Reload drivers to include the new one
  };

  if (loading && isEdit) {
    return (
      <div className="terminal-output">
        <div className="loading-container">
          <span className="loading"></span>
          <span>Loading ELD log...</span>
        </div>
      </div>
    );
  }

  return (
    <div>
      <div className="card">
        <div className="card-header">
          <div className="card-title">
            {isEdit ? (isEditing ? 'EDIT ELD LOG' : 'VIEW ELD LOG') : 'CREATE NEW ELD LOG'}
          </div>
          {isEdit && canUserEditLog(eldLogData) && (
            <div className="card-actions">
              {!isEditing ? (
                <button
                  type="button"
                  className="btn btn-primary"
                  onClick={handleEditToggle}
                  disabled={loading}
                >
                  EDIT
                </button>
              ) : (
                <div className="edit-actions">
                  <button
                    type="button"
                    className="btn btn-secondary"
                    onClick={handleCancelEdit}
                    disabled={loading}
                  >
                    CANCEL
                  </button>
                </div>
              )}
            </div>
          )}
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

        {isEdit && !isEditing && (
          <div className="info-message">
            INFO: This log is in read-only mode. 
            {canUserEditLog(eldLogData) ? (
              user?.role === 'driver' ? (
                <>
                  Click EDIT to make changes. 
                  {eldLogData && (() => {
                    const logDate = new Date(eldLogData.created_at);
                    const now = new Date();
                    const hoursSinceCreation = (now - logDate) / (1000 * 60 * 60);
                    const hoursLeft = Math.max(0, 24 - hoursSinceCreation);
                    return hoursLeft > 0 ? ` (${hoursLeft.toFixed(1)} hours left to edit)` : '';
                  })()}
                </>
              ) : ' Click EDIT to make changes.'
            ) : ' Only admins and fleet managers can edit this log.'}
          </div>
        )}

        <form onSubmit={handleSubmit}>
          <TripSelector
            formData={formData}
            trips={trips}
            loading={loading}
            isEdit={isEdit}
            isEditing={isEditing}
            onTripChange={handleChange}
            onTripSelect={handleTripSelect}
            onSuccess={handleTripSuccess}
            onError={setError}
          />

          <DriverSelector
            formData={formData}
            drivers={drivers}
            loading={loading}
            isEdit={isEdit}
            isEditing={isEditing}
            onDriverChange={handleChange}
            onDriverSelect={handleDriverSelect}
            onSuccess={handleDriverSuccess}
            onError={setError}
            user={user}
          />

          <ELDLogFields
            formData={formData}
            loading={loading}
            isEdit={isEdit}
            isEditing={isEditing}
              onChange={handleChange}
            />

          {(isEdit && isEditing) || !isEdit ? (
            <div className="form-group">
              <button 
                type="submit" 
                className="btn btn-success"
                disabled={loading}
              >
                {loading ? (
                  <>
                    <span className="loading"></span> SAVING...
                  </>
                ) : (
                  isEdit ? 'UPDATE ELD LOG' : 'CREATE ELD LOG'
                )}
              </button>
            </div>
          ) : null}
            
          <button 
            type="button" 
            className="btn"
            onClick={() => navigate('/eld-logs')}
            disabled={loading || (isEdit && !isEditing)}
            style={{ marginLeft: '10px' }}
          >
            CANCEL
          </button>
        </form>
      </div>

      <DutyEntriesManager
        dutyEntries={dutyEntries}
        loading={loading}
        loadingEntries={loadingEntries}
        isEdit={isEdit}
        isEditing={isEditing}
        canEdit={canUserEditLog(eldLogData)}
        eldLogData={eldLogData}
        user={user}
        onAddDutyEntry={addDutyEntry}
        onUpdateDutyEntry={updateDutyEntry}
        onRemoveDutyEntry={removeDutyEntry}
        onSaveDutyEntries={saveDutyEntries}
      />
    </div>
  );
};

export default ELDLogForm;
