import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api';

// Create axios instance
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add token to requests
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access');
    console.log('API Request - Access token from localStorage:', token);
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
      console.log('API Request - Authorization header set:', config.headers.Authorization);
    } else {
      console.log('API Request - No access token found in localStorage');
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Handle token expiration and refresh
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;
    
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;
      
      const refreshToken = localStorage.getItem('refresh');
      if (refreshToken) {
        try {
          const response = await api.post('/api/eld-logs/auth/refresh/', {
            refresh: refreshToken
          });
          
          const { access } = response.data;
          localStorage.setItem('access', access);
          
          // Retry the original request with new token
          originalRequest.headers.Authorization = `Bearer ${access}`;
          return api(originalRequest);
        } catch (refreshError) {
          // Refresh failed, redirect to login
          console.log('Token refresh failed, redirecting to login');
          localStorage.removeItem('access');
          localStorage.removeItem('refresh');
          localStorage.removeItem('user');
          if (!window.location.pathname.includes('/login') && !window.location.pathname.includes('/register')) {
            window.location.href = '/login';
          }
        }
      } else {
        // No refresh token, redirect to login
        console.log('No refresh token, redirecting to login');
        localStorage.removeItem('access');
        localStorage.removeItem('refresh');
        localStorage.removeItem('user');
        if (!window.location.pathname.includes('/login') && !window.location.pathname.includes('/register')) {
          window.location.href = '/login';
        }
      }
    }
    return Promise.reject(error);
  }
);

// Auth API
export const authAPI = {
  login: (credentials) => api.post('/eld-logs/auth/login/', credentials),
  register: (userData) => api.post('/eld-logs/auth/register/', userData),
  logout: (refreshToken) => api.post('/eld-logs/auth/logout/', { refresh: refreshToken }),
  refresh: (refreshToken) => api.post('/eld-logs/auth/refresh/', { refresh: refreshToken }),
  getProfile: () => api.get('/eld-logs/auth/profile/'),
  updateProfile: (userData) => api.put('/eld-logs/auth/profile/', userData),
  getDrivers: () => api.get('/eld-logs/auth/drivers/'),
  createDriver: (userData) => api.post('/eld-logs/auth/drivers/', userData),
};

// ELD Logs API
export const eldLogsAPI = {
  // ELD Logs
  getELDLogs: (params = {}) => api.get('/eld-logs/', { params }),
  getELDLog: (id) => api.get(`/eld-logs/${id}/`),
  createELDLog: (data) => api.post('/eld-logs/', data),
  updateELDLog: (id, data) => api.put(`/eld-logs/${id}/`, data),
  deleteELDLog: (id) => api.delete(`/eld-logs/${id}/`),
  
  // Duty Status Entries
  getDutyEntries: (eldLogId) => api.get(`/eld-logs/${eldLogId}/entries/`),
  createDutyEntry: (eldLogId, data) => api.post(`/eld-logs/${eldLogId}/entries/create/`, data),
  updateDutyEntry: (eldLogId, entryId, data) => api.put(`/eld-logs/${eldLogId}/entries/${entryId}/`, data),
  deleteDutyEntry: (eldLogId, entryId) => api.delete(`/eld-logs/${eldLogId}/entries/${entryId}/`),
  
  // HOS Calculations
  calculateHOS: (eldLogId) => api.post(`/eld-logs/${eldLogId}/calculate-hos/`),
  
  // Certification
  certifyELDLog: (eldLogId) => api.post(`/eld-logs/${eldLogId}/certify/`, { is_certified: true }),
  
  // PDF Generation
  generatePDF: (eldLogId, options = {}) => api.get(`/eld-logs/${eldLogId}/pdf/`, { ...options, responseType: 'blob' }),
  viewPDF: (eldLogId) => api.get(`/eld-logs/${eldLogId}/view-pdf/`),
  downloadPDF: (filename) => api.get(`/eld-logs/pdfs/${filename}/`, { responseType: 'blob' }),
  listPDFs: () => api.get('/eld-logs/pdfs/'),
  
  // Statistics
  getStatistics: () => api.get('/eld-logs/statistics/'),
  getRecentLogs: () => api.get('/eld-logs/recent/'),
  getDriverAvailability: () => api.get('/eld-logs/driver/availability/'),
  
  // Driver-specific logs
  getDriverLogs: (driverId, params = {}) => api.get(`/eld-logs/driver/${driverId}/`, { params }),
};

// Trips API
export const tripsAPI = {
  getTrips: (params = {}) => api.get('/trips/', { params }),
  getTrip: (id) => api.get(`/trips/${id}/`),
  createTrip: (data) => api.post('/trips/', data),
  updateTrip: (id, data) => api.put(`/trips/${id}/`, data),
  deleteTrip: (id) => api.delete(`/trips/${id}/`),
};

// Fleet Manager API
export const fleetManagerAPI = {
  getDashboard: () => api.get('/eld-logs/fleet-manager/dashboard/'),
  getDrivers: () => api.get('/eld-logs/fleet-manager/drivers/'),
  assignDriver: (driverId) => api.post(`/eld-logs/fleet-manager/drivers/${driverId}/assign/`),
  unassignDriver: (driverId) => api.post(`/eld-logs/fleet-manager/drivers/${driverId}/unassign/`),
  getDriverLogs: (driverId) => api.get(`/eld-logs/fleet-manager/drivers/${driverId}/logs/`),
  getDriverStatistics: (driverId) => api.get(`/eld-logs/fleet-manager/drivers/${driverId}/statistics/`),
};

export default api;
