import React from 'react';

const DutyEntriesManager = ({ 
  dutyEntries,
  loading,
  loadingEntries,
  isEdit,
  isEditing,
  canEdit,
  eldLogData,
  user,
  onAddDutyEntry,
  onUpdateDutyEntry,
  onRemoveDutyEntry,
  onSaveDutyEntries
}) => {
  if (!isEdit) {
    return null;
  }

  return (
    <div className="card">
      <div className="card-header">
        <div className="card-title">DUTY STATUS ENTRIES</div>
        {isEditing && (
          <div className="card-actions">
            <button 
              onClick={onAddDutyEntry}
              className="btn btn-success"
              disabled={loading || !isEditing}
            >
              ADD DUTY ENTRY
            </button>
          </div>
        )}
      </div>

      {!isEditing && (
        <div className="info-message">
          INFO: Duty status entries are in read-only mode. 
          {canEdit ? ' Click EDIT to modify entries.' : ' Only admins and fleet managers can edit entries.'}
        </div>
      )}

      {loadingEntries ? (
        <div className="terminal-output">
          <div className="output-line">
            <span className="terminal-prompt">$</span> 
            <span className="loading"></span>
            <span className="terminal-text">Loading duty status entries...</span>
          </div>
        </div>
      ) : (
        <>
          {console.log('Rendering duty entries:', dutyEntries)}
          {dutyEntries.length > 0 ? dutyEntries.map((entry, index) => (
            <div key={index} className="card" style={{ marginTop: '10px' }}>
              <div className="terminal-output">
                <div className="output-line terminal-info">
                  DUTY ENTRY #{index + 1}
                </div>
              </div>

              <div className="form-group">
                <label className="form-label">Duty Status:</label>
                {isEditing ? (
                  <select
                    className="form-select"
                    value={entry.duty_status}
                    onChange={(e) => onUpdateDutyEntry(index, 'duty_status', e.target.value)}
                    disabled={loading}
                  >
                    <option value="off_duty">Off Duty</option>
                    <option value="sleeper_berth">Sleeper Berth</option>
                    <option value="driving">Driving</option>
                    <option value="on_duty_not_driving">On Duty (Not Driving)</option>
                  </select>
                ) : (
                  <div className="terminal-output">
                    <div className="output-line">
                      <span className="terminal-prompt">$</span> 
                      <span className="terminal-text">
                        {entry.duty_status_display || entry.duty_status?.replace('_', ' ').replace(/\b\w/g, l => l.toUpperCase())}
                      </span>
                    </div>
                  </div>
                )}
              </div>

              <div className="form-group">
                <label className="form-label">Start Time:</label>
                {isEditing ? (
                  <input
                    type="datetime-local"
                    className="form-input"
                    value={entry.start_time}
                    onChange={(e) => onUpdateDutyEntry(index, 'start_time', e.target.value)}
                    disabled={loading}
                  />
                ) : (
                  <div className="terminal-output">
                    <div className="output-line">
                      <span className="terminal-prompt">$</span> 
                      <span className="terminal-text">
                        {new Date(entry.start_time).toLocaleString()}
                      </span>
                    </div>
                  </div>
                )}
              </div>

              <div className="form-group">
                <label className="form-label">End Time:</label>
                {isEditing ? (
                  <input
                    type="datetime-local"
                    className="form-input"
                    value={entry.end_time}
                    onChange={(e) => onUpdateDutyEntry(index, 'end_time', e.target.value)}
                    disabled={loading}
                  />
                ) : (
                  <div className="terminal-output">
                    <div className="output-line">
                      <span className="terminal-prompt">$</span> 
                      <span className="terminal-text">
                        {new Date(entry.end_time).toLocaleString()}
                      </span>
                    </div>
                  </div>
                )}
              </div>

              {!isEditing && (
                <div className="form-group">
                  <label className="form-label">Duration:</label>
                  <div className="terminal-output">
                    <div className="output-line">
                      <span className="terminal-prompt">$</span> 
                      <span className="terminal-text">
                        {entry.duration_hours || 'N/A'} hours
                      </span>
                    </div>
                  </div>
                </div>
              )}

              <div className="form-group">
                <label className="form-label">Location:</label>
                {isEditing ? (
                  <input
                    type="text"
                    className="form-input"
                    value={entry.location}
                    onChange={(e) => onUpdateDutyEntry(index, 'location', e.target.value)}
                    disabled={loading}
                  />
                ) : (
                  <div className="terminal-output">
                    <div className="output-line">
                      <span className="terminal-prompt">$</span> 
                      <span className="terminal-text">
                        {entry.location || 'N/A'}
                      </span>
                    </div>
                  </div>
                )}
              </div>

              <div className="form-group">
                <label className="form-label">Location Description:</label>
                {isEditing ? (
                  <textarea
                    className="form-textarea"
                    value={entry.location_description}
                    onChange={(e) => onUpdateDutyEntry(index, 'location_description', e.target.value)}
                    disabled={loading}
                  />
                ) : (
                  <div className="terminal-output">
                    <div className="output-line">
                      <span className="terminal-prompt">$</span> 
                      <span className="terminal-text">
                        {entry.location_description || 'N/A'}
                      </span>
                    </div>
                  </div>
                )}
              </div>

              <div className="form-group">
                <label className="form-label">Remarks:</label>
                {isEditing ? (
                  <textarea
                    className="form-textarea"
                    value={entry.remarks}
                    onChange={(e) => onUpdateDutyEntry(index, 'remarks', e.target.value)}
                    disabled={loading}
                  />
                ) : (
                  <div className="terminal-output">
                    <div className="output-line">
                      <span className="terminal-prompt">$</span> 
                      <span className="terminal-text">
                        {entry.remarks || 'N/A'}
                      </span>
                    </div>
                  </div>
                )}
              </div>

              {isEditing && (
                <div className="form-group">
                  <button 
                    type="button"
                    onClick={() => onRemoveDutyEntry(index)}
                    className="btn btn-danger"
                    disabled={loading}
                  >
                    REMOVE ENTRY
                  </button>
                </div>
              )}
            </div>
          )) : (
            <div className="terminal-output">
              <div className="output-line">
                <span className="terminal-prompt">$</span> 
                <span className="terminal-text">No duty status entries found.</span>
              </div>
            </div>
          )}
        </>
      )}

      {dutyEntries.length > 0 && (
        <div className="form-group">
          <button 
            onClick={onSaveDutyEntries}
            className="btn btn-success"
            disabled={loading || (isEdit && !isEditing)}
          >
            {loading ? (
              <>
                <span className="loading"></span> SAVING ENTRIES...
              </>
            ) : (
              'SAVE DUTY ENTRIES'
            )}
          </button>
        </div>
      )}
    </div>
  );
};

export default DutyEntriesManager;
