import React, { useState } from 'react';
import { authAPI } from '../../services/api';

const DriverSelector = ({ 
  formData, 
  drivers, 
  loading, 
  isEdit, 
  isEditing, 
  onDriverChange, 
  onDriverSelect,
  onSuccess,
  onError,
  user 
}) => {
  const [showDriverForm, setShowDriverForm] = useState(false);
  const [driverFormData, setDriverFormData] = useState({
    username: '',
    email: '',
    first_name: '',
    last_name: '',
    password: '',
    employee_id: '',
    phone_number: '',
    license_number: '',
    license_state: '',
    carrier_name: '',
    carrier_address: '',
    home_terminal_address: ''
  });

  const handleDriverChange = (e) => {
    const { name, value } = e.target;
    setDriverFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleCreateDriver = async (e) => {
    e.preventDefault();
    try {
      const response = await authAPI.createDriver(driverFormData);
      console.log('Driver created:', response.data);
      
      // Reset form and hide it
      setDriverFormData({
        username: '',
        email: '',
        first_name: '',
        last_name: '',
        password: '',
        employee_id: '',
        phone_number: '',
        license_number: '',
        license_state: '',
        carrier_name: '',
        carrier_address: '',
        home_terminal_address: ''
      });
      setShowDriverForm(false);
      onSuccess('Driver created successfully');
      
      // Reload drivers to include the new one
      // This would be handled by the parent component
    } catch (err) {
      onError('Failed to create driver');
      console.error('Driver creation error:', err);
    }
  };

  if (!(user?.role === 'admin' || user?.role === 'fleet_manager')) {
    return null;
  }

  return (
    <>
      <div className="form-group">
        <label className="form-label" htmlFor="driver_select">
          Select Driver: *
        </label>
        <select
          id="driver_select"
          name="selected_driver"
          className="form-select"
          value={formData.selected_driver || ''}
          onChange={(e) => {
            const selectedDriver = drivers.find(d => d.id === e.target.value);
            if (selectedDriver) {
              onDriverSelect(selectedDriver);
            }
          }}
          required
          disabled={loading || (isEdit && !isEditing)}
        >
          <option value="">Select a driver</option>
          {drivers.map((driver) => (
            <option key={driver.id} value={driver.id}>
              {driver.first_name} {driver.last_name} ({driver.username})
            </option>
          ))}
        </select>
      </div>

      <div className="form-group">
        <div className="card-actions">
          <button
            type="button"
            onClick={() => setShowDriverForm(!showDriverForm)}
            className="btn btn-primary"
            disabled={loading || (isEdit && !isEditing)}
          >
            {showDriverForm ? 'CANCEL NEW DRIVER' : 'CREATE NEW DRIVER'}
          </button>
        </div>
      </div>

      {showDriverForm && (
        <div className="card" style={{ marginTop: '10px', backgroundColor: '#1a1a1a' }}>
          <div className="card-header">
            <div className="card-title">CREATE NEW DRIVER</div>
          </div>
          <form onSubmit={handleCreateDriver}>
            <div className="form-group">
              <label className="form-label" htmlFor="driver_username">
                Username: *
              </label>
              <input
                type="text"
                id="driver_username"
                name="username"
                className="form-input"
                value={driverFormData.username}
                onChange={handleDriverChange}
                required
                disabled={loading}
                placeholder="e.g., driver001"
              />
            </div>

            <div className="form-group">
              <label className="form-label" htmlFor="driver_email">
                Email: *
              </label>
              <input
                type="email"
                id="driver_email"
                name="email"
                className="form-input"
                value={driverFormData.email}
                onChange={handleDriverChange}
                required
                disabled={loading}
                placeholder="e.g., driver001@company.com"
              />
            </div>

            <div className="form-group">
              <label className="form-label" htmlFor="driver_first_name">
                First Name: *
              </label>
              <input
                type="text"
                id="driver_first_name"
                name="first_name"
                className="form-input"
                value={driverFormData.first_name}
                onChange={handleDriverChange}
                required
                disabled={loading}
                placeholder="e.g., John"
              />
            </div>

            <div className="form-group">
              <label className="form-label" htmlFor="driver_last_name">
                Last Name: *
              </label>
              <input
                type="text"
                id="driver_last_name"
                name="last_name"
                className="form-input"
                value={driverFormData.last_name}
                onChange={handleDriverChange}
                required
                disabled={loading}
                placeholder="e.g., Doe"
              />
            </div>

            <div className="form-group">
              <label className="form-label" htmlFor="driver_password">
                Password: *
              </label>
              <input
                type="password"
                id="driver_password"
                name="password"
                className="form-input"
                value={driverFormData.password}
                onChange={handleDriverChange}
                required
                disabled={loading}
                placeholder="Enter password"
              />
            </div>

            <div className="form-group">
              <label className="form-label" htmlFor="driver_license">
                License Number:
              </label>
              <input
                type="text"
                id="driver_license"
                name="license_number"
                className="form-input"
                value={driverFormData.license_number}
                onChange={handleDriverChange}
                disabled={loading}
                placeholder="e.g., DL123456789"
              />
            </div>

            <div className="form-group">
              <label className="form-label" htmlFor="driver_license_state">
                License State:
              </label>
              <input
                type="text"
                id="driver_license_state"
                name="license_state"
                className="form-input"
                value={driverFormData.license_state}
                onChange={handleDriverChange}
                disabled={loading}
                maxLength="2"
                placeholder="e.g., NY"
              />
            </div>

            <div className="form-group">
              <label className="form-label" htmlFor="driver_carrier">
                Carrier Name:
              </label>
              <input
                type="text"
                id="driver_carrier"
                name="carrier_name"
                className="form-input"
                value={driverFormData.carrier_name}
                onChange={handleDriverChange}
                disabled={loading}
                placeholder="e.g., Test Carrier Inc."
              />
            </div>

            <div className="form-group">
              <button 
                type="submit" 
                className="btn btn-success"
                disabled={loading}
              >
                {loading ? 'CREATING...' : 'CREATE DRIVER'}
              </button>
            </div>
          </form>
        </div>
      )}
    </>
  );
};

export default DriverSelector;
