import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { eldLogsAPI, tripsAPI, authAPI } from '../services/api';

export const useELDLogForm = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const { user } = useAuth();
  const isEdit = Boolean(id);
  
  const [formData, setFormData] = useState({
    trip: '',
    selected_driver: '',
    log_date: new Date().toISOString().split('T')[0],
    driver_name: user?.first_name && user?.last_name ? `${user.first_name} ${user.last_name}` : '',
    driver_license_number: user?.license_number || '',
    carrier_name: user?.carrier_name || '',
    carrier_address: user?.carrier_address || '',
    home_terminal_address: user?.home_terminal_address || '',
    truck_tractor_number: '',
    trailer_number: '',
    license_plate_state: user?.license_state || '',
    total_miles_driving_today: 0,
    total_mileage_today: 0,
    dvl_manifest_number: '',
    shipper_commodity: '',
    remarks: ''
  });
  
  const [dutyEntries, setDutyEntries] = useState([]);
  const [trips, setTrips] = useState([]);
  const [drivers, setDrivers] = useState([]);
  const [loading, setLoading] = useState(false);
  const [loadingEntries, setLoadingEntries] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [isEditing, setIsEditing] = useState(false);
  const [eldLogData, setEldLogData] = useState(null);

  useEffect(() => {
    loadTrips();
    if (user?.role === 'admin' || user?.role === 'fleet_manager') {
      loadDrivers();
    }
    if (isEdit) {
      loadELDLog();
    }
  }, [id]); // eslint-disable-line react-hooks/exhaustive-deps

  const loadTrips = async () => {
    try {
      const response = await tripsAPI.getTrips();
      console.log('Trips response:', response.data);
      const tripsData = response.data.results || response.data;
      setTrips(Array.isArray(tripsData) ? tripsData : []);
      console.log('Trips set:', tripsData);
    } catch (err) {
      console.error('Failed to load trips:', err);
    }
  };

  const loadDrivers = async () => {
    try {
      const response = await authAPI.getDrivers();
      console.log('Drivers response:', response.data);
      const driversData = response.data.results || response.data;
      setDrivers(Array.isArray(driversData) ? driversData : []);
      console.log('Drivers set:', driversData);
    } catch (err) {
      console.error('Failed to load drivers:', err);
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

  const loadELDLog = async () => {
    try {
      setLoading(true);
      const response = await eldLogsAPI.getELDLog(id);
      const log = response.data;
      
      // Store the full ELD log data
      setEldLogData(log);
      
      setFormData({
        trip: log.trip || '',
        selected_driver: log.driver || '',
        log_date: log.log_date,
        driver_name: log.driver_name || '',
        driver_license_number: log.driver_license_number || '',
        carrier_name: log.carrier_name || '',
        carrier_address: log.carrier_address || '',
        home_terminal_address: log.home_terminal_address || '',
        truck_tractor_number: log.truck_tractor_number || '',
        trailer_number: log.trailer_number || '',
        license_plate_state: log.license_plate_state || '',
        total_miles_driving_today: log.total_miles_driving_today || 0,
        total_mileage_today: log.total_mileage_today || 0,
        dvl_manifest_number: log.dvl_manifest_number || '',
        shipper_commodity: log.shipper_commodity || '',
        remarks: log.remarks || ''
      });
      
      // Load duty entries - try from main log data first, then API call
      setLoadingEntries(true);
      let entries = [];
      if (log.duty_entries && Array.isArray(log.duty_entries)) {
        entries = log.duty_entries;
        console.log('Duty entries from main log data:', entries);
      } else {
        try {
          const entriesResponse = await eldLogsAPI.getDutyEntries(id);
          console.log('Duty entries response:', entriesResponse.data);
          entries = entriesResponse.data.results || entriesResponse.data;
        } catch (err) {
          console.error('Failed to load duty entries:', err);
        }
      }
      setDutyEntries(Array.isArray(entries) ? entries : []);
      console.log('Duty entries set:', entries);
      setLoadingEntries(false);
      
      // Only auto-enable editing for new logs (not existing ones)
      setIsEditing(!isEdit);
    } catch (err) {
      setError('Failed to load ELD log');
      console.error('Load ELD log error:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  const handleEditToggle = () => {
    setIsEditing(!isEditing);
  };

  const handleCancelEdit = () => {
    // Reset form data to original values
    if (eldLogData) {
      setFormData({
        trip: eldLogData.trip || '',
        selected_driver: eldLogData.driver || '',
        log_date: eldLogData.log_date,
        driver_name: eldLogData.driver_name || '',
        driver_license_number: eldLogData.driver_license_number || '',
        carrier_name: eldLogData.carrier_name || '',
        carrier_address: eldLogData.carrier_address || '',
        home_terminal_address: eldLogData.home_terminal_address || '',
        truck_tractor_number: eldLogData.truck_tractor_number || '',
        trailer_number: eldLogData.trailer_number || '',
        license_plate_state: eldLogData.license_plate_state || '',
        total_miles_driving_today: eldLogData.total_miles_driving_today || 0,
        total_mileage_today: eldLogData.total_mileage_today || 0,
        dvl_manifest_number: eldLogData.dvl_manifest_number || '',
        shipper_commodity: eldLogData.shipper_commodity || '',
        remarks: eldLogData.remarks || ''
      });
    }
    setIsEditing(false);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    setSuccess('');

    try {
      if (isEdit) {
        await eldLogsAPI.updateELDLog(id, formData);
        setSuccess('ELD log updated successfully');
      } else {
        await eldLogsAPI.createELDLog(formData);
        setSuccess('ELD log created successfully');
        navigate('/eld-logs');
      }
    } catch (err) {
      if (err.response?.data) {
        const errors = err.response.data;
        if (typeof errors === 'object') {
          const errorMessages = Object.values(errors).flat();
          setError(errorMessages.join(', '));
        } else {
          setError(errors);
        }
      } else {
        setError('Failed to save ELD log');
      }
    } finally {
      setLoading(false);
    }
  };

  const addDutyEntry = () => {
    const newEntry = {
      duty_status: 'off_duty',
      start_time: new Date().toISOString().slice(0, 16),
      end_time: new Date().toISOString().slice(0, 16),
      location: '',
      location_description: '',
      remarks: '',
      sequence_order: dutyEntries.length + 1
    };
    setDutyEntries([...dutyEntries, newEntry]);
  };

  const updateDutyEntry = (index, field, value) => {
    const updated = [...dutyEntries];
    updated[index] = { ...updated[index], [field]: value };
    setDutyEntries(updated);
  };

  const removeDutyEntry = (index) => {
    const updated = dutyEntries.filter((_, i) => i !== index);
    setDutyEntries(updated);
  };

  const saveDutyEntries = async () => {
    try {
      setLoading(true);
      for (const entry of dutyEntries) {
        if (entry.id) {
          await eldLogsAPI.updateDutyEntry(id, entry.id, entry);
        } else {
          await eldLogsAPI.createDutyEntry(id, entry);
        }
      }
      setSuccess('Duty entries saved successfully');
    } catch (err) {
      setError('Failed to save duty entries');
    } finally {
      setLoading(false);
    }
  };

  return {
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
  };
};
