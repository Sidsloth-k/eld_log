import { useState, useEffect } from 'react';
import { useAuth } from '../contexts/AuthContext';
import { authAPI, eldLogsAPI } from '../services/api';

export const useDriverManagement = () => {
  const { user } = useAuth();
  const [drivers, setDrivers] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [showCreateForm, setShowCreateForm] = useState(false);
  const [selectedDriver, setSelectedDriver] = useState(null);
  const [driverLogs, setDriverLogs] = useState([]);
  const [loadingLogs, setLoadingLogs] = useState(false);
  const [logsError, setLogsError] = useState('');
  const [driverLogCounts, setDriverLogCounts] = useState({});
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

  useEffect(() => {
    loadDrivers();
  }, []);

  const loadDrivers = async () => {
    try {
      setLoading(true);
      const response = await authAPI.getDrivers();
      const driversData = response.data.results || response.data;
      setDrivers(driversData);
      
      // Load log counts for each driver
      const logCounts = {};
      for (const driver of driversData) {
        try {
          const logsResponse = await eldLogsAPI.getDriverLogs(driver.id);
          // Handle the response structure: { driver: {...}, logs: [...] }
          const logs = logsResponse.data.logs || logsResponse.data;
          logCounts[driver.id] = Array.isArray(logs) ? logs.length : 0;
        } catch (err) {
          console.error(`Failed to load logs for driver ${driver.id}:`, err);
          logCounts[driver.id] = 0;
        }
      }
      setDriverLogCounts(logCounts);
    } catch (err) {
      setError('Failed to load drivers');
      console.error('Failed to load drivers:', err);
    } finally {
      setLoading(false);
    }
  };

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
      setLoading(true);
      const response = await authAPI.createDriver(driverFormData);
      console.log('Driver created:', response.data);
      
      // Add the new driver to the list
      setDrivers(prev => [response.data, ...prev]);
      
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
      setShowCreateForm(false);
      setSuccess('Driver created successfully');
    } catch (err) {
      setError('Failed to create driver');
      console.error('Driver creation error:', err);
    } finally {
      setLoading(false);
    }
  };

  const loadDriverLogs = async (driverId) => {
    try {
      setLoadingLogs(true);
      setLogsError('');
      const response = await eldLogsAPI.getDriverLogs(driverId);
      // Handle the response structure: { driver: {...}, logs: [...] }
      const logs = response.data.logs || response.data;
      setDriverLogs(Array.isArray(logs) ? logs : []);
    } catch (err) {
      setLogsError('Failed to load driver logs');
      console.error('Failed to load driver logs:', err);
    } finally {
      setLoadingLogs(false);
    }
  };

  const selectDriver = (driver) => {
    setSelectedDriver(driver);
    loadDriverLogs(driver.id);
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString();
  };

  return {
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
    setDriverFormData,
    handleDriverChange,
    handleCreateDriver,
    selectDriver,
    formatDate,
    setError,
    setSuccess
  };
};
