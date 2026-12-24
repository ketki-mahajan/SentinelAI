
import { lazy, Suspense, useEffect, useState } from "react";
import { Activity, Sparkles, Shield } from "lucide-react";

import Sidebar from "./components/Sidebar";
import Header from "./components/Header";
import StatsCards from "./components/StatsCards";

const Charts = lazy(() => import("./components/Charts"));
const IncidentTable = lazy(() => import("./components/IncidentTable"));
const IncidentModal = lazy(() => import("./components/IncidentModal"));
const LogMonitor = lazy(() => import("./components/LogMonitor"));
const EvaluationChart = lazy(() => import("./components/EvaluationChart"));

import { api } from "./services/api";
import "./App.css";
import "./Redesign.css";

function ComponentLoader() {
  return (
    <div className="loading-state">
      <Activity size={20} />
      Loading component...
    </div>
  );
}

export default function App() {
  const [analytics, setAnalytics] = useState(null);
  const [incidents, setIncidents] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const [activeSection, setActiveSection] = useState(
    window.location.hash.replace("#", "") || "overview"
  );

  const [search, setSearch] = useState("");
  const [severityFilter, setSeverityFilter] = useState("ALL");
  const [statusFilter, setStatusFilter] = useState("ALL");

  const [selectedIncident, setSelectedIncident] = useState(null);
  const [aiAnalysis, setAiAnalysis] = useState(null);
  const [analysisLoading, setAnalysisLoading] = useState(false);
  const [analysisError, setAnalysisError] = useState("");

  const [statusSaving, setStatusSaving] = useState(false);
  const [statusMessage, setStatusMessage] = useState("");

  const [incidentHistory, setIncidentHistory] = useState([]);
  const [historyLoading, setHistoryLoading] = useState(false);
  const [historyError, setHistoryError] = useState("");

  const fetchDashboardData = async () => {
    try {
      setLoading(true);
      setError("");

      const [analyticsResponse, incidentsResponse] = await Promise.all([
        api.getAnalytics(),
        api.getIncidents()
      ]);

      setAnalytics(analyticsResponse.data);

      setIncidents(
        Array.isArray(incidentsResponse.data)
          ? incidentsResponse.data
          : incidentsResponse.data?.incidents || []
      );
    } catch (err) {
      setError(
        err.response?.data?.detail || "Unable to load dashboard data."
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDashboardData();
  }, []);

  useEffect(() => {
    const syncSection = () => {
      const section = window.location.hash.replace("#", "") || "overview";

      setActiveSection(
        ["overview", "incidents", "logs", "analytics"].includes(section)
          ? section
          : "overview"
      );
    };

    window.addEventListener("hashchange", syncSection);

    return () => {
      window.removeEventListener("hashchange", syncSection);
    };
  }, []);

  const loadIncidentHistory = async (incidentId) => {
    try {
      setHistoryLoading(true);
      setHistoryError("");
      setIncidentHistory([]);

      const response = await api.getIncidentHistory(incidentId);

      setIncidentHistory(response.data?.history || []);
    } catch (err) {
      setHistoryError(
        err.response?.data?.detail || "Unable to load incident history."
      );
    } finally {
      setHistoryLoading(false);
    }
  };

  const openIncidentDetails = (incident) => {
    setSelectedIncident({ ...incident });
    setAiAnalysis(null);
    setAnalysisError("");
    setStatusMessage("");
    loadIncidentHistory(incident.id);
  };

  const closeIncidentDetails = () => {
    setSelectedIncident(null);
    setAiAnalysis(null);
    setAnalysisError("");
    setStatusMessage("");
    setIncidentHistory([]);
    setHistoryError("");
  };

  const handleStatusChange = (status) => {
    setSelectedIncident((previous) => ({
      ...previous,
      status
    }));

    setStatusMessage("");
  };

  const updateIncidentStatus = async () => {
    if (!selectedIncident) return;

    try {
      setStatusSaving(true);
      setStatusMessage("");

      await api.updateIncidentStatus(
        selectedIncident.id,
        selectedIncident.status
      );

      setStatusMessage("Incident status updated successfully.");

      await Promise.all([
        fetchDashboardData(),
        loadIncidentHistory(selectedIncident.id)
      ]);
    } catch (err) {
      setStatusMessage(
        err.response?.data?.detail || "Unable to update incident status."
      );
    } finally {
      setStatusSaving(false);
    }
  };

  const analyzeIncident = async () => {
    if (!selectedIncident) return;

    try {
      setAnalysisLoading(true);
      setAnalysisError("");
      setAiAnalysis(null);

      const response = await api.analyzeIncident(selectedIncident.id);

      setAiAnalysis(response.data);

      await Promise.all([
        fetchDashboardData(),
        loadIncidentHistory(selectedIncident.id)
      ]);
    } catch (err) {
      setAnalysisError(
        err.response?.data?.detail || "AI analysis failed. Please try again."
      );
    } finally {
      setAnalysisLoading(false);
    }
  };

  const renderLLMResponse = (response) => {
    if (!response) return null;

    return (
      <div className="llm-response">
        {response.split("\n").map((line, index) => {
          const value = line.trim();

          if (!value) {
            return <div key={index} className="response-space" />;
          }

          if (value.startsWith("### ")) {
            return <h5 key={index}>{value.slice(4)}</h5>;
          }

          if (value.startsWith("## ")) {
            return <h4 key={index}>{value.slice(3)}</h4>;
          }

          if (value.startsWith("# ")) {
            return <h3 key={index}>{value.slice(2)}</h3>;
          }

          if (/^[-*]\s/.test(value)) {
            return <p key={index}>• {value.slice(2)}</p>;
          }

          return <p key={index}>{value}</p>;
        })}
      </div>
    );
  };

  return (
    <div className="app-layout">
      <Sidebar activeSection={activeSection} />

      <main className="main-content">
        <Header
          onRefresh={fetchDashboardData}
          loading={loading}
          activeSection={activeSection}
        />

        {error && <div className="error-banner">{error}</div>}

        {loading && !analytics && (
          <div className="loading-state">
            <Activity size={20} />
            Loading SentinelAI dashboard...
          </div>
        )}

        <Suspense fallback={<ComponentLoader />}>
          {activeSection === "logs" && <LogMonitor />}

          {activeSection === "overview" && analytics && (
            <>
              <StatsCards analytics={analytics} />

              <section className="intelligence-banner">
                <div className="intelligence-icon">
                  <Sparkles size={22} />
                </div>

                <div>
                  <h3>SentinelAI Intelligence Engine</h3>
                  <p>
                    AI-powered anomaly detection, incident classification,
                    root cause analysis and intelligent recommendations.
                  </p>
                </div>

                <div className="engine-status">
                  <span className="online-dot" />
                  AI Engine Active
                </div>
              </section>

              <div className="overview-analytics">
                <Charts analytics={analytics} />
              </div>

              <IncidentTable
                incidents={incidents}
                search={search}
                setSearch={setSearch}
                severityFilter={severityFilter}
                setSeverityFilter={setSeverityFilter}
                statusFilter={statusFilter}
                setStatusFilter={setStatusFilter}
                onSelect={openIncidentDetails}
              />
            </>
          )}

          {activeSection === "incidents" && (
            <IncidentTable
              incidents={incidents}
              search={search}
              setSearch={setSearch}
              severityFilter={severityFilter}
              setSeverityFilter={setSeverityFilter}
              statusFilter={statusFilter}
              setStatusFilter={setStatusFilter}
              onSelect={openIncidentDetails}
            />
          )}

          {activeSection === "analytics" && analytics && (
            <>
              <Charts analytics={analytics} />
              <EvaluationChart />
            </>
          )}
        </Suspense>

        <footer className="dashboard-footer">
          <div>
            <Shield size={16} />
            SentinelAI Incident Intelligence Platform
          </div>

          <span>Version 1.0.0</span>
        </footer>
      </main>

      {selectedIncident && (
        <Suspense fallback={<ComponentLoader />}>
          <IncidentModal
            incident={selectedIncident}
            onClose={closeIncidentDetails}
            onSave={updateIncidentStatus}
            onAnalyze={analyzeIncident}
            aiAnalysis={aiAnalysis}
            analysisLoading={analysisLoading}
            analysisError={analysisError}
            statusSaving={statusSaving}
            statusMessage={statusMessage}
            onStatusChange={handleStatusChange}
            renderLLMResponse={renderLLMResponse}
            incidentHistory={incidentHistory}
            historyLoading={historyLoading}
            historyError={historyError}
          />
        </Suspense>
      )}
    </div>
  );
}
