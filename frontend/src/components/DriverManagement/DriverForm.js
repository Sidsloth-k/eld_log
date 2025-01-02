import React from 'react';

const DriverForm = ({ 
  driverFormData, 
  loading, 
  onChange, 
  onSubmit 
}) => {
  return (
    <div className="card" style={{ marginTop: '10px', backgroundColor: '#1a1a1a' }}>
      <div className="card-header">
        <div className="card-title">CREATE NEW DRIVER</div>
      </div>
      <form onSubmit={onSubmit}>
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
            onChange={onChange}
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
            onChange={onChange}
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
            onChange={onChange}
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
            onChange={onChange}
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
            onChange={onChange}
            required
            disabled={loading}
            placeholder="Enter password"
          />
        </div>

        <div className="form-group">
          <label className="form-label" htmlFor="driver_employee_id">
            Employee ID:
          </label>
          <input
            type="text"
            id="driver_employee_id"
            name="employee_id"
            className="form-input"
            value={driverFormData.employee_id}
            onChange={onChange}
            disabled={loading}
            placeholder="e.g., EMP001"
          />
        </div>

        <div className="form-group">
          <label className="form-label" htmlFor="driver_phone">
            Phone Number:
          </label>
          <input
            type="tel"
            id="driver_phone"
            name="phone_number"
            className="form-input"
            value={driverFormData.phone_number}
            onChange={onChange}
            disabled={loading}
            placeholder="e.g., 555-0123"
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
            onChange={onChange}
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
            onChange={onChange}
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
            onChange={onChange}
            disabled={loading}
            placeholder="e.g., Test Carrier Inc."
          />
        </div>

        <div className="form-group">
          <label className="form-label" htmlFor="driver_carrier_address">
            Carrier Address:
          </label>
          <textarea
            id="driver_carrier_address"
            name="carrier_address"
            className="form-textarea"
            value={driverFormData.carrier_address}
            onChange={onChange}
            disabled={loading}
            placeholder="e.g., 123 Main St, Test City, TC 12345"
          />
        </div>

        <div className="form-group">
          <label className="form-label" htmlFor="driver_terminal">
            Home Terminal Address:
          </label>
          <textarea
            id="driver_terminal"
            name="home_terminal_address"
            className="form-textarea"
            value={driverFormData.home_terminal_address}
            onChange={onChange}
            disabled={loading}
            placeholder="e.g., 456 Terminal Blvd, Test City, TC 12345"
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
  );
};

export default DriverForm;
