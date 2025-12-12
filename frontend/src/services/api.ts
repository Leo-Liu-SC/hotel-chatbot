/**
 * API Client Configuration
 * Axios instance with base URL from environment
 */

import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 30000, // 30 seconds to allow for hotel data retrieval
});

// Request interceptor for debugging
apiClient.interceptors.request.use(
  (config) => {
    if (import.meta.env.VITE_ENABLE_DEBUG_MODE === 'true') {
      // eslint-disable-next-line no-console
      console.log('[API Request]', config.method?.toUpperCase(), config.url, config.data);
    }
    return config;
  },
  (error) => {
    console.error('[API Request Error]', error);
    return Promise.reject(error);
  }
);

// Response interceptor for debugging
apiClient.interceptors.response.use(
  (response) => {
    if (import.meta.env.VITE_ENABLE_DEBUG_MODE === 'true') {
      // eslint-disable-next-line no-console
      console.log('[API Response]', response.status, response.data);
    }
    return response;
  },
  (error) => {
    console.error('[API Response Error]', error.response?.data || error.message);
    return Promise.reject(error);
  }
);

export default apiClient;
