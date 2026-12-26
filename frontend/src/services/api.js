
import axios from "axios";

// Use deployed backend URL in production.
// Fall back to localhost during local development.
const API_URL = (
  import.meta.env.VITE_API_URL || "http://127.0.0.1:8000"
).replace(/\/$/, "");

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
