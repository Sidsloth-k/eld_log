import React, { useState } from 'react';
import { tripsAPI } from '../../services/api';

const TripSelector = ({ 
  formData, 
  trips, 
  loading, 
  isEdit, 
  isEditing, 
  onTripChange, 
  onTripSelect,
  onSuccess,
  onError 
}) => {
  const [showTripForm, setShowTripForm] = useState(false);
  const [tripFormData, setTripFormData] = useState({
    pickup_location: '',
    dropoff_location: '',
    current_location: '',
    current_cycle_hours: '0.00',
    status: 'planned'
  });

  const handleTripChange = (e) => {
    const { name, value } = e.target;
    setTripFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleCreateTrip = async (e) => {
    e.preventDefault();
    try {
      const response = await tripsAPI.createTrip(tripFormData);
      console.log('Trip created:', response.data);
      
      // Reset form and hide it
      setTripFormData({
        pickup_location: '',
        dropoff_location: '',
        current_location: '',
        current_cycle_hours: '0.00',
        status: 'planned'
      });
      setShowTripForm(false);
      onSuccess('Trip created successfully');
      
      // Reload trips to include the new one
      // This would be handled by the parent component
    } catch (err) {
      onError('Failed to create trip');
      console.error('Trip creation error:', err);
    }
  };

  return (
    <>
      <div className="form-group">
        <label className="form-label" htmlFor="trip">
          Trip: *
        </label>
        <select
          id="trip"
          name="trip"
          className="form-select"
          value={formData.trip}
          onChange={(e) => {
            onTripChange(e);
            onTripSelect(e.target.value);
          }}
          required
          disabled={loading || (isEdit && !isEditing)}
        >
          <option value="">Select a trip</option>
          {trips.map((trip) => (
            <option key={trip.id} value={trip.id}>
              {trip.pickup_location} → {trip.dropoff_location}
            </option>
          ))}
        </select>
        {formData.trip && (
          <div className="terminal-output" style={{ marginTop: '5px' }}>
            <div className="output-line">
              <span className="terminal-prompt">$</span> 
              <span className="terminal-text">
                Trip Status: {trips.find(t => t.id === formData.trip)?.status_display || 'Unknown'}
              </span>
            </div>
          </div>
        )}
      </div>

      <div className="form-group">
        <div className="card-actions">
          <button
            type="button"
            onClick={() => setShowTripForm(!showTripForm)}
            className="btn btn-primary"
            disabled={loading || (isEdit && !isEditing)}
          >
            {showTripForm ? 'CANCEL NEW TRIP' : 'CREATE NEW TRIP'}
          </button>
        </div>
      </div>

      {showTripForm && (
        <div className="card" style={{ marginTop: '10px', backgroundColor: '#1a1a1a' }}>
          <div className="card-header">
            <div className="card-title">CREATE NEW TRIP</div>
          </div>
          <form onSubmit={handleCreateTrip}>
            <div className="form-group">
              <label className="form-label" htmlFor="trip_pickup">
                Pickup Location: *
              </label>
              <input
                type="text"
                id="trip_pickup"
                name="pickup_location"
                className="form-input"
                value={tripFormData.pickup_location}
                onChange={handleTripChange}
                required
                disabled={loading}
                placeholder="e.g., Houston, TX"
              />
            </div>

            <div className="form-group">
              <label className="form-label" htmlFor="trip_dropoff">
                Dropoff Location: *
              </label>
              <input
                type="text"
                id="trip_dropoff"
                name="dropoff_location"
                className="form-input"
                value={tripFormData.dropoff_location}
                onChange={handleTripChange}
                required
                disabled={loading}
                placeholder="e.g., Austin, TX"
              />
            </div>

            <div className="form-group">
              <label className="form-label" htmlFor="trip_current">
                Current Location: *
              </label>
              <input
                type="text"
                id="trip_current"
                name="current_location"
                className="form-input"
                value={tripFormData.current_location}
                onChange={handleTripChange}
                required
                disabled={loading}
                placeholder="e.g., Dallas, TX"
              />
            </div>

            <div className="form-group">
              <label className="form-label" htmlFor="trip_cycle_hours">
                Current Cycle Hours: *
              </label>
              <input
                type="number"
                id="trip_cycle_hours"
                name="current_cycle_hours"
                className="form-input"
                value={tripFormData.current_cycle_hours}
                onChange={handleTripChange}
                required
                disabled={loading}
                min="0"
                step="0.01"
                placeholder="0.00"
              />
            </div>

            <div className="form-group">
              <label className="form-label" htmlFor="trip_status">
                Trip Status: *
              </label>
              <select
                id="trip_status"
                name="status"
                className="form-select"
                value={tripFormData.status}
                onChange={handleTripChange}
                required
                disabled={loading}
              >
                <option value="planned">Planned</option>
                <option value="in_progress">In Progress</option>
                <option value="completed">Completed</option>
                <option value="cancelled">Cancelled</option>
              </select>
            </div>

            <div className="form-group">
              <button 
                type="submit" 
                className="btn btn-success"
                disabled={loading}
              >
                {loading ? 'CREATING...' : 'CREATE TRIP'}
              </button>
            </div>
          </form>
        </div>
      )}
    </>
  );
};

export default TripSelector;
