
import { useEffect, useState } from "react";
import {
  RefreshCw,
  AlertTriangle,
  CheckCircle,
  Activity,
  Terminal,
  Zap,
  Server,
  Clock,
  ScanSearch,
  Workflow
} from "lucide-react";

import { api } from "../services/api";

export default function LogMonitor() {
  const [logs, setLogs] = useState([]);
  const [anomalyData, setAnomalyData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [processing, setProcessing] = useState(false);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  const loadLogs = async () => {
    try {
      setLoading(true);
      setError("");

      const response = await api.getLogs();

      const data = Array.isArray(response.data)
        ? response.data
        : response.data?.logs || [];

      setLogs(data);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Unable to load application logs."
      );
    } finally {
      setLoading(false);
    }
  };

  const detectAnomalies = async () => {
    try {
      setLoading(true);
      setError("");
      setMessage("");

      const response = await api.detectAnomalies();

      setAnomalyData(response.data);
      setMessage("Anomaly detection completed successfully.");
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Anomaly detection failed."
      );
    } finally {
      setLoading(false);
    }
  };

  const processLogs = async () => {
    try {
      setProcessing(true);
      setError("");
      setMessage("");

      const response = await api.processLogs();

      setMessage(
        `${response.data.incidents_created} incident(s) created from detected anomalies.`
      );

      await loadLogs();
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Log processing failed."
      );
    } finally {
      setProcessing(false);
    }
  };

  useEffect(() => {
    loadLogs();
  }, []);

  const getLevelClass = (level) =>
    String(level || "info").toLowerCase();

  return (
    <section className="log-monitor redesigned-log-monitor">

      <div className="redesigned-log-heading">
        <div>
          <span className="log-eyebrow">
            <Terminal size={14} />
            SYSTEM OBSERVABILITY
          </span>
          <h2>Log Monitor</h2>
          <p>
            Monitor application activity, detect anomalies,
            and convert suspicious logs into actionable incidents.
          </p>
        </div>

        <button
          className="redesigned-refresh-button"
          onClick={loadLogs}
          disabled={loading}
        >
          <RefreshCw
            size={16}
            className={loading ? "log-spinning" : ""}
          />
          Refresh Logs
        </button>
      </div>

      {error && (
        <div className="redesigned-log-alert error">
          <AlertTriangle size={18} />
          {error}
        </div>
      )}

      {message && (
        <div className="redesigned-log-alert success">
          <CheckCircle size={18} />
          {message}
        </div>
      )}

      <div className="redesigned-log-stats">

        <div className="redesigned-log-stat">
          <div className="log-stat-icon blue">
            <Activity size={21} />
          </div>
          <div className="log-stat-info">
            <span>Total Logs</span>
            <strong>{logs.length}</strong>
            <small>Recorded application events</small>
          </div>
        </div>

        <div className="redesigned-log-stat">
          <div className="log-stat-icon red">
            <AlertTriangle size={21} />
          </div>
          <div className="log-stat-info">
            <span>Detected Anomalies</span>
            <strong>{anomalyData?.anomaly_count ?? "—"}</strong>
            <small>Unusual activity detected</small>
          </div>
        </div>

        <div className="redesigned-log-stat">
          <div className="log-stat-icon green">
            <CheckCircle size={21} />
          </div>
          <div className="log-stat-info">
            <span>Valid Logs Analyzed</span>
            <strong>{anomalyData?.total_logs ?? "—"}</strong>
            <small>Logs evaluated by AI</small>
          </div>
        </div>

      </div>

      <div className="redesigned-log-actions">

        <div className="log-action-description">
          <div className="log-action-icon">
            <Zap size={19} />
          </div>
          <div>
            <h3>AI Log Intelligence</h3>
            <p>
              Run anomaly detection or automatically generate
              incidents from suspicious activity.
            </p>
          </div>
        </div>

        <div className="log-action-buttons">
          <button
            className="log-detect-button"
            onClick={detectAnomalies}
            disabled={loading}
          >
            <ScanSearch size={17} />
            {loading ? "Analyzing..." : "Detect Anomalies"}
          </button>

          <button
            className="log-process-button"
            onClick={processLogs}
            disabled={processing}
          >
            <Workflow size={17} />
            {processing ? "Processing..." : "Create Incidents"}
          </button>
        </div>

      </div>

      {anomalyData?.anomalies?.length > 0 && (
        <div className="redesigned-anomaly-panel">

          <div className="redesigned-log-section-heading">
            <div>
              <span className="log-eyebrow">AI DETECTION RESULTS</span>
              <h3>Detected Anomalies</h3>
            </div>

            <span className="anomaly-count">
              {anomalyData.anomaly_count ?? anomalyData.anomalies.length}
              {" "}detected
            </span>
          </div>

          <div className="redesigned-anomaly-list">
            {anomalyData.anomalies.map((anomaly, index) => (
              <div className="redesigned-anomaly-item" key={index}>
                <div className="anomaly-warning-icon">
                  <AlertTriangle size={19} />
                </div>

                <div className="anomaly-content">
                  <strong>
                    {anomaly.level} · {anomaly.service_name}
                  </strong>
                  <p>{anomaly.message}</p>
                  <small>
                    <Clock size={12} />
                    {anomaly.timestamp
                      ? new Date(anomaly.timestamp).toLocaleString()
                      : "Timestamp unavailable"}
                  </small>
                </div>
              </div>
            ))}
          </div>

        </div>
      )}

      <div className="redesigned-logs-panel">

        <div className="redesigned-log-section-heading">
          <div>
            <span className="log-eyebrow">LIVE APPLICATION ACTIVITY</span>
            <h3>
              <Server size={18} />
              Application Logs
            </h3>
          </div>

          <span className="log-record-count">
            {logs.length} records
          </span>
        </div>

        {loading && logs.length === 0 ? (
          <div className="redesigned-log-empty">
            <RefreshCw size={25} className="log-spinning" />
            <p>Loading application logs...</p>
          </div>
        ) : logs.length === 0 ? (
          <div className="redesigned-log-empty">
            <Terminal size={30} />
            <p>No application logs found.</p>
          </div>
        ) : (
          <div className="redesigned-logs-table-wrapper">
            <table className="redesigned-logs-table">
              <thead>
                <tr>
                  <th>ID</th>
                  <th>LEVEL</th>
                  <th>SERVICE</th>
                  <th>MESSAGE</th>
                  <th>TIMESTAMP</th>
                </tr>
              </thead>

              <tbody>
                {logs.map((log) => (
                  <tr key={log.id}>
                    <td>
                      <span className="log-id">#{log.id}</span>
                    </td>

                    <td>
                      <span
                        className={`redesigned-log-level ${getLevelClass(
                          log.level
                        )}`}
                      >
                        {log.level}
                      </span>
                    </td>

                    <td>
                      <span className="log-service">
                        <Server size={14} />
                        {log.service_name}
                      </span>
                    </td>

                    <td className="log-message">
                      {log.message}
                    </td>

                    <td>
                      <span className="log-timestamp">
                        {log.timestamp
                          ? new Date(log.timestamp).toLocaleString()
                          : "—"}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

      </div>

    </section>
  );
}
