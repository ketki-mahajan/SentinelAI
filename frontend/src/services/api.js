
import axios from "axios";

const API_URL = "http://127.0.0.1:8000";

export const api = {
  // Dashboard
  getAnalytics: () =>
    axios.get(`${API_URL}/analytics/summary`),

  // Incidents
  getIncidents: () =>
    axios.get(`${API_URL}/incidents/`),

  getIncidentHistory: (id) =>
    axios.get(`${API_URL}/incidents/${id}/history`),

  updateIncidentStatus: (id, status) =>
    axios.patch(`${API_URL}/incidents/${id}`, { status }),

  analyzeIncident: (id) =>
    axios.post(`${API_URL}/incidents/${id}/analyze`),

  // Log Monitoring
  getLogs: () =>
    axios.get(`${API_URL}/logs/`),

  detectAnomalies: () =>
    axios.post(`${API_URL}/ai/detect-anomalies`),

  processLogs: () =>
    axios.post(`${API_URL}/ai/process-logs`)
};
