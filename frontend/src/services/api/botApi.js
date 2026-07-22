import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000/api';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

const botApi = {
  deployConfig: async (configPayload) => {
    try {
      const response = await apiClient.post('/bots/config', configPayload);
      return response.data;
    } catch (error) {
      console.error('Failed to deploy bot config:', error);
      throw error;
    }
  },
  
  getBots: async () => {
    try {
      const response = await apiClient.get('/bots/config');
      return response.data;
    } catch (error) {
      console.error('Failed to fetch bots:', error);
      throw error;
    }
  }
};

export default botApi;
