import axios from 'axios';

// Use proxy configuration from package.json in development
const API_BASE_URL = process.env.REACT_APP_API_URL || '';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

/**
 * Upload and analyze a file
 * @param {File} file - The file to upload
 * @param {Function} onProgress - Progress callback
 * @returns {Promise} - Analysis results
 */
export const analyzeFile = async (file, onProgress) => {
  const formData = new FormData();
  formData.append('file', file);

  try {
    const response = await api.post('/api/analyze', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
      onUploadProgress: (progressEvent) => {
        const percentCompleted = Math.round(
          (progressEvent.loaded * 100) / progressEvent.total
        );
        if (onProgress) {
          onProgress(percentCompleted);
        }
      },
    });

    return response.data;
  } catch (error) {
    throw new Error(
      error.response?.data?.detail || 'Failed to analyze file'
    );
  }
};

/**
 * Get all analysis jobs
 * @param {number} limit - Maximum number of jobs to return
 * @param {number} offset - Number of jobs to skip
 * @returns {Promise} - List of jobs
 */
export const getJobs = async (limit = 50, offset = 0) => {
  try {
    const response = await api.get('/api/jobs', {
      params: { limit, offset },
    });
    return response.data;
  } catch (error) {
    throw new Error(
      error.response?.data?.detail || 'Failed to fetch jobs'
    );
  }
};

/**
 * Get a specific job by ID
 * @param {string} jobId - Job ID
 * @returns {Promise} - Job details
 */
export const getJob = async (jobId) => {
  try {
    const response = await api.get(`/api/jobs/${jobId}`);
    return response.data;
  } catch (error) {
    throw new Error(
      error.response?.data?.detail || 'Failed to fetch job'
    );
  }
};

/**
 * Delete a job
 * @param {string} jobId - Job ID
 * @returns {Promise} - Success message
 */
export const deleteJob = async (jobId) => {
  try {
    const response = await api.delete(`/api/jobs/${jobId}`);
    return response.data;
  } catch (error) {
    throw new Error(
      error.response?.data?.detail || 'Failed to delete job'
    );
  }
};

/**
 * Health check
 * @returns {Promise} - Health status
 */
export const healthCheck = async () => {
  try {
    const response = await api.get('/health');
    return response.data;
  } catch (error) {
    throw new Error('Service unavailable');
  }
};

export default api;


