import React from 'react';

const ELDLogFields = ({ 
  formData, 
  loading, 
  isEdit, 
  isEditing, 
  onChange 
}) => {
  return (
    <>
      <div className="form-group">
        <label className="form-label" htmlFor="log_date">
          Log Date: *
        </label>
        <input
          type="date"
          id="log_date"
          name="log_date"
          className="form-input"
          value={formData.log_date}
          onChange={onChange}
          required
          disabled={loading || (isEdit && !isEditing)}
        />
      </div>

      <div className="form-group">
        <label className="form-label" htmlFor="driver_name">
          Driver Name: *
        </label>
        <input
          type="text"
          id="driver_name"
          name="driver_name"
          className="form-input"
          value={formData.driver_name}
          onChange={onChange}
          required
          disabled={loading || (isEdit && !isEditing)}
        />
      </div>

      <div className="form-group">
        <label className="form-label" htmlFor="driver_license_number">
          Driver License Number:
        </label>
        <input
          type="text"
          id="driver_license_number"
          name="driver_license_number"
          className="form-input"
          value={formData.driver_license_number}
          onChange={onChange}
          disabled={loading || (isEdit && !isEditing)}
        />
      </div>

      <div className="form-group">
        <label className="form-label" htmlFor="carrier_name">
          Carrier Name: *
        </label>
        <input
          type="text"
          id="carrier_name"
          name="carrier_name"
          className="form-input"
          value={formData.carrier_name}
          onChange={onChange}
          required
          disabled={loading || (isEdit && !isEditing)}
        />
      </div>

      <div className="form-group">
        <label className="form-label" htmlFor="carrier_address">
          Carrier Address: *
        </label>
        <textarea
          id="carrier_address"
          name="carrier_address"
          className="form-textarea"
          value={formData.carrier_address}
          onChange={onChange}
          required
          disabled={loading || (isEdit && !isEditing)}
        />
      </div>

      <div className="form-group">
        <label className="form-label" htmlFor="home_terminal_address">
          Home Terminal Address: *
        </label>
        <textarea
          id="home_terminal_address"
          name="home_terminal_address"
          className="form-textarea"
          value={formData.home_terminal_address}
          onChange={onChange}
          required
          disabled={loading || (isEdit && !isEditing)}
        />
      </div>

      <div className="form-group">
        <label className="form-label" htmlFor="truck_tractor_number">
          Truck/Tractor Number:
        </label>
        <input
          type="text"
          id="truck_tractor_number"
          name="truck_tractor_number"
          className="form-input"
          value={formData.truck_tractor_number}
          onChange={onChange}
          disabled={loading || (isEdit && !isEditing)}
        />
      </div>

      <div className="form-group">
        <label className="form-label" htmlFor="trailer_number">
          Trailer Number:
        </label>
        <input
          type="text"
          id="trailer_number"
          name="trailer_number"
          className="form-input"
          value={formData.trailer_number}
          onChange={onChange}
          disabled={loading || (isEdit && !isEditing)}
        />
      </div>

      <div className="form-group">
        <label className="form-label" htmlFor="license_plate_state">
          License Plate State:
        </label>
        <input
          type="text"
          id="license_plate_state"
          name="license_plate_state"
          className="form-input"
          value={formData.license_plate_state}
          onChange={onChange}
          maxLength="2"
          disabled={loading || (isEdit && !isEditing)}
        />
      </div>

      <div className="form-group">
        <label className="form-label" htmlFor="total_miles_driving_today">
          Total Miles Driving Today:
        </label>
        <input
          type="number"
          id="total_miles_driving_today"
          name="total_miles_driving_today"
          className="form-input"
          value={formData.total_miles_driving_today}
          onChange={onChange}
          min="0"
          disabled={loading || (isEdit && !isEditing)}
        />
      </div>

      <div className="form-group">
        <label className="form-label" htmlFor="total_mileage_today">
          Total Mileage Today:
        </label>
        <input
          type="number"
          id="total_mileage_today"
          name="total_mileage_today"
          className="form-input"
          value={formData.total_mileage_today}
          onChange={onChange}
          min="0"
          disabled={loading || (isEdit && !isEditing)}
        />
      </div>

      <div className="form-group">
        <label className="form-label" htmlFor="dvl_manifest_number">
          DVL/Manifest Number:
        </label>
        <input
          type="text"
          id="dvl_manifest_number"
          name="dvl_manifest_number"
          className="form-input"
          value={formData.dvl_manifest_number}
          onChange={onChange}
          disabled={loading || (isEdit && !isEditing)}
        />
      </div>

      <div className="form-group">
        <label className="form-label" htmlFor="shipper_commodity">
          Shipper/Commodity:
        </label>
        <input
          type="text"
          id="shipper_commodity"
          name="shipper_commodity"
          className="form-input"
          value={formData.shipper_commodity}
          onChange={onChange}
          disabled={loading || (isEdit && !isEditing)}
        />
      </div>

      <div className="form-group">
        <label className="form-label" htmlFor="remarks">
          Remarks:
        </label>
        <textarea
          id="remarks"
          name="remarks"
          className="form-textarea"
          value={formData.remarks}
          onChange={onChange}
          disabled={loading || (isEdit && !isEditing)}
        />
      </div>
    </>
  );
};

export default ELDLogFields;
