
import {
  X,
  BrainCircuit,
  RefreshCw,
  CheckCircle,
  AlertTriangle,
  Sparkles,
  Server,
  Lightbulb,
  Clock,
  Database,
  ShieldCheck,
  Activity,
  Cpu,
  GitBranch
} from "lucide-react";

function formatHistoryValue(value) {
  if (value === null || value === undefined) {
    return "Initial value";
  }

  const text = String(value);

  if (text.startsWith("{'") || text.length > 220) {
    return "Structured data updated";
  }

  return text;
}

export default function IncidentModal({
  incident,
  onClose,
  onSave,
  onAnalyze,
  aiAnalysis,
  analysisLoading,
  analysisError,
  statusSaving,
  statusMessage,
  onStatusChange,
  renderLLMResponse,
  incidentHistory = [],
  historyLoading,
  historyError
}) {
  if (!incident) return null;

  const rag = aiAnalysis?.rag_analysis?.knowledge || [];
  const related = aiAnalysis?.correlation?.related_incidents || [];

  const llm =
    aiAnalysis?.llm_analysis ||
    aiAnalysis?.root_cause_analysis?.llm_analysis;

  const Section = ({ title, icon: Icon, children }) => (
    <section className="modal-analysis-section">
      <div className="modal-section-heading">
        {Icon && (
          <div className="modal-section-icon">
            <Icon size={17} />
          </div>
        )}
        <h4>{title}</h4>
      </div>
      <div className="modal-section-content">
        {children}
      </div>
    </section>
  );

  const List = ({ items = [] }) => (
    <ul className="modal-result-list">
      {!Array.isArray(items) || items.length === 0
        ? <li>No information available.</li>
        : items.map((item, index) => (
            <li key={index}>{item}</li>
          ))}
    </ul>
  );

  const severity = (incident.severity || "unknown").toLowerCase();
  const priority = (incident.priority || "unassigned").toLowerCase();
  const status = (incident.status || "open").toLowerCase();

  return (
    <div className="modal-overlay redesigned-modal-overlay" onClick={onClose}>
      <div
        className="incident-modal redesigned-incident-modal"
        onClick={(event) => event.stopPropagation()}
      >

        {/* Header */}
        <div className="redesigned-modal-header">
          <div className="modal-title-area">
            <div className="modal-top-label">
              <span className="modal-live-dot" />
              INCIDENT INVESTIGATION
            </div>

            <span className="modal-incident-id">
              INCIDENT #{incident.id}
            </span>

            <h2>{incident.title}</h2>

            <p className="modal-service-name">
              <Server size={15} />
              {incident.service_name || "Unknown service"}
            </p>
          </div>

          <button
            className="modal-close redesigned-modal-close"
            onClick={onClose}
            aria-label="Close incident details"
          >
            <X size={20} />
          </button>
        </div>

        {/* Incident Overview */}
        <div className="modal-overview-heading">
          <Activity size={17} />
          INCIDENT OVERVIEW
        </div>

        <div className="incident-meta redesigned-incident-meta">

          <div className="modal-meta-card">
            <span>Severity</span>
            <strong className={`severity-tag ${severity}`}>
              {incident.severity || "UNKNOWN"}
            </strong>
          </div>

          <div className="modal-meta-card">
            <span>Priority</span>
            <strong className={`priority-tag ${priority}`}>
              {incident.priority || "UNASSIGNED"}
            </strong>
          </div>

          <div className="modal-meta-card modal-status-card">
            <span>Status</span>
            <select
              value={incident.status || "open"}
              onChange={(event) => onStatusChange(event.target.value)}
              disabled={statusSaving}
            >
              <option value="open">Open</option>
              <option value="investigating">Investigating</option>
              <option value="resolved">Resolved</option>
            </select>
          </div>
        </div>

        <div className="modal-status-actions">
          <button
            className="analyze-button redesigned-save-button"
            onClick={onSave}
            disabled={statusSaving}
          >
            {statusSaving
              ? <RefreshCw className="spin" size={17} />
              : <CheckCircle size={17} />}
            {statusSaving ? "Saving Status..." : "Save Status"}
          </button>

          {statusMessage && (
            <p className="status-feedback redesigned-status-feedback">
              {statusMessage}
            </p>
          )}
        </div>

        {/* Description */}
        <div className="incident-description redesigned-description">
          <div className="modal-overview-heading">
            <GitBranch size={17} />
            INCIDENT DESCRIPTION
          </div>

          <p>
            {incident.description || "No description available."}
          </p>
        </div>

        {/* AI Analysis */}
        <div className="redesigned-ai-banner">
          <div className="ai-banner-icon">
            <BrainCircuit size={25} />
          </div>

          <div className="ai-banner-content">
            <h3>SentinelAI Investigation</h3>
            <p>
              Run intelligent analysis to investigate the incident,
              identify root causes and generate recommendations.
            </p>
          </div>

          <Sparkles className="ai-banner-sparkle" size={22} />
        </div>

        <button
          className="analyze-button redesigned-analyze-button"
          onClick={onAnalyze}
          disabled={analysisLoading}
        >
          {analysisLoading
            ? <RefreshCw className="spin" size={18} />
            : <BrainCircuit size={18} />}

          {analysisLoading
            ? "Analyzing Incident..."
            : "Analyze with AI"}
        </button>

        {analysisError && (
          <div className="analysis-error redesigned-analysis-error">
            <AlertTriangle size={17} />
            {analysisError}
          </div>
        )}

        {/* AI Loading */}
        {analysisLoading && (
          <div className="analysis-loading redesigned-analysis-loading">
            <div className="loading-animation-icon">
              <Sparkles size={25} />
            </div>

            <strong>SentinelAI is investigating...</strong>

            <p>
              Running classification, root cause analysis,
              RAG retrieval and LLM analysis.
            </p>
          </div>
        )}

        {/* AI Results */}
        {aiAnalysis && (
          <div className="ai-results redesigned-ai-results">

            <div className="ai-results-heading redesigned-results-heading">
              <div className="results-heading-icon">
                <BrainCircuit size={23} />
              </div>

              <div>
                <span className="modal-top-label">INTELLIGENCE REPORT</span>
                <h3>AI Investigation Results</h3>
                <span>
                  Workflow: {aiAnalysis.workflow_status || "Completed"}
                </span>
              </div>
            </div>

            {/* LLM Analysis */}
            <Section title="LLM-Powered Incident Analysis" icon={Cpu}>
              <div className="model-information redesigned-model-information">
                <Sparkles size={17} />
                Model: <strong>{llm?.model || "Not available"}</strong>
              </div>

              {llm?.status === "completed" && llm?.response
                ? renderLLMResponse(llm.response)
                : (
                  <p>
                    {llm?.error ||
                      "LLM analysis is unavailable. Check Ollama."}
                  </p>
                )}
            </Section>

            {/* Classification */}
            <Section title="Incident Classification" icon={ShieldCheck}>
              <div className="result-grid redesigned-result-grid">
                <div>
                  <span>Category</span>
                  <strong>
                    {aiAnalysis.classification?.category || "N/A"}
                  </strong>
                </div>

                <div>
                  <span>Confidence</span>
                  <strong>
                    {aiAnalysis.classification?.confidence ?? "N/A"}
                  </strong>
                </div>

                <div>
                  <span>Priority</span>
                  <strong>
                    {aiAnalysis.priority_analysis?.priority || "N/A"}
                  </strong>
                </div>

                <div>
                  <span>Priority Score</span>
                  <strong>
                    {aiAnalysis.priority_analysis?.priority_score ?? "N/A"}
                  </strong>
                </div>
              </div>
            </Section>

            {/* Root Cause */}
            <Section title="Rule-Based Root Cause Analysis" icon={AlertTriangle}>
              <p>
                {aiAnalysis.root_cause_analysis?.root_cause ||
                  "Root cause information unavailable."}
              </p>

              <div className="modal-confidence">
                Confidence:{" "}
                <strong>
                  {aiAnalysis.root_cause_analysis?.confidence ?? "N/A"}
                </strong>
              </div>

              <div className="modal-recommendation">
                <strong>Recommendation</strong>
                <p>
                  {aiAnalysis.root_cause_analysis?.recommendation || "N/A"}
                </p>
              </div>
            </Section>

            {/* RAG Knowledge */}
            <Section title="Semantic RAG Knowledge" icon={Database}>
              <p className="section-description">
                Relevant knowledge retrieved using semantic similarity.
              </p>

              {rag.length === 0
                ? (
                  <p>No relevant knowledge retrieved.</p>
                )
                : rag.map((item, index) => (
                  <div className="knowledge-card redesigned-knowledge-card" key={index}>
                    <div className="knowledge-card-top">
                      <strong>{item.category}</strong>
                      <span>{item.relevance_score}% similarity</span>
                    </div>

                    <h5>{item.problem}</h5>
                    <p>{item.root_cause}</p>

                    <strong className="solution-heading">
                      Suggested solutions
                    </strong>

                    <List items={item.solution} />
                  </div>
                ))}
            </Section>

            {/* Related Incidents */}
            <Section title="Related Incidents" icon={GitBranch}>
              <div className="related-heading">
                <Database size={17} />
                Similar incidents identified by SentinelAI
              </div>

              {related.length === 0
                ? <p>No related incidents found.</p>
                : related.map((item) => (
                  <div
                    className="related-incident redesigned-related-incident"
                    key={item.incident_id}
                  >
                    <div>
                      <strong>
                        #{item.incident_id} — {item.title}
                      </strong>
                      <span>{item.service_name}</span>
                    </div>

                    <strong className="similarity-score">
                      {item.similarity_score}%
                    </strong>
                  </div>
                ))}
            </Section>

            {/* Recommendations */}
            <Section title="AI Recommendations" icon={Lightbulb}>
              <div className="recommendation-group redesigned-recommendation-group">
                <strong>
                  <Lightbulb size={16} />
                  Immediate Actions
                </strong>

                <List
                  items={aiAnalysis.recommendations?.immediate_actions}
                />
              </div>

              <div className="recommendation-group redesigned-recommendation-group">
                <strong>Preventive Actions</strong>

                <List
                  items={aiAnalysis.recommendations?.preventive_actions}
                />
              </div>

              <div className="recommendation-group redesigned-recommendation-group">
                <strong>Verification Steps</strong>

                <List
                  items={aiAnalysis.recommendations?.verification_steps}
                />
              </div>
            </Section>

          </div>
        )}

        {/* Incident History */}
        <div className="analysis-section history-section redesigned-history-section">
          <div className="modal-section-heading">
            <div className="modal-section-icon">
              <Clock size={17} />
            </div>

            <h4>Incident History & Audit Trail</h4>
          </div>

          {historyLoading && (
            <p>Loading incident history...</p>
          )}

          {historyError && (
            <p className="analysis-error">{historyError}</p>
          )}

          {!historyLoading &&
            !historyError &&
            incidentHistory.length === 0 && (
              <p>No history records available.</p>
            )}

          <div className="redesigned-history-list">
            {incidentHistory.map((entry) => (
              <div className="history-item redesigned-history-item" key={entry.id}>

                <div className="history-item-header">
                  <div>
                    <strong>
                      {entry.field_name?.replaceAll("_", " ")}
                    </strong>

                    <span>{entry.changed_by || "system"}</span>
                  </div>

                  <small>
                    {entry.changed_at
                      ? new Date(entry.changed_at).toLocaleString()
                      : "Date unavailable"}
                  </small>
                </div>

                <div className="history-change">
                  <p>
                    <span>{formatHistoryValue(entry.old_value)}</span>
                    <strong> → </strong>
                    <span>{formatHistoryValue(entry.new_value)}</span>
                  </p>

                  {(String(entry.old_value || "").length > 220 ||
                    String(entry.new_value || "").length > 220 ||
                    String(entry.old_value || "").startsWith("{'") ||
                    String(entry.new_value || "").startsWith("{'")) && (
                    <details>
                      <summary>View full change details</summary>

                      <pre>
                        OLD: {entry.old_value ?? "Initial value"}
                        {"\n\n"}
                        NEW: {entry.new_value ?? "N/A"}
                      </pre>
                    </details>
                  )}
                </div>

              </div>
            ))}
          </div>
        </div>

        {/* Footer */}
        <div className="redesigned-modal-footer">
          <span>
            <ShieldCheck size={15} />
            SentinelAI Incident Management
          </span>

          <button onClick={onClose}>
            Close Investigation
          </button>
        </div>

      </div>
    </div>
  );
}
