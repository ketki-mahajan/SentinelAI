
import {
  Search,
  ChevronRight,
  AlertCircle,
  ShieldCheck,
  Clock,
  Activity
} from "lucide-react";

export default function IncidentTable({
  incidents,
  search,
  setSearch,
  severityFilter,
  setSeverityFilter,
  statusFilter,
  setStatusFilter,
  onSelect
}) {
  const formatDate = (date) =>
    date
      ? new Date(date).toLocaleDateString("en-IN", {
          day: "2-digit",
          month: "short",
          year: "numeric"
        })
      : "Not available";

  const getClass = (value) =>
    (value || "unknown").toLowerCase();

  const filtered = (incidents || []).filter((item) => {
    const text = (search || "").toLowerCase();

    return (
      (String(item.id).includes(text) ||
        (item.title || "").toLowerCase().includes(text) ||
        (item.service_name || "").toLowerCase().includes(text)) &&
      (severityFilter === "ALL" ||
        item.severity?.toUpperCase() === severityFilter) &&
      (statusFilter === "ALL" ||
        item.status?.toUpperCase() === statusFilter)
    );
  });

  return (
    <section id="incidents" className="panel incidents-panel redesigned-incidents">

      <div className="panel-header redesigned-panel-header">
        <div>
          <div className="section-eyebrow">
            <Activity size={14} />
            INCIDENT OPERATIONS
          </div>
          <h3>Incident Management</h3>
          <p>Monitor, investigate and resolve system incidents.</p>
        </div>

        <span className="redesigned-incident-count">
          {filtered.length} Records
        </span>
      </div>

      <div className="incident-filters redesigned-filters">

        <div className="search-box redesigned-search">
          <Search size={18} />
          <input
            type="text"
            placeholder="Search by incident, service or ID..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>

        <select
          value={severityFilter}
          onChange={(e) => setSeverityFilter(e.target.value)}
        >
          <option value="ALL">All Severities</option>
          {["CRITICAL", "HIGH", "MEDIUM", "LOW"].map((s) => (
            <option key={s} value={s}>{s}</option>
          ))}
        </select>

        <select
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
        >
          <option value="ALL">All Statuses</option>
          {["OPEN", "INVESTIGATING", "RESOLVED"].map((s) => (
            <option key={s} value={s}>{s}</option>
          ))}
        </select>

      </div>

      <div className="table-wrapper redesigned-table-wrapper">
        <table className="redesigned-incident-table">
          <thead>
            <tr>
              <th>ID</th>
              <th>Incident Details</th>
              <th>Service</th>
              <th>Severity</th>
              <th>Priority</th>
              <th>Status</th>
              <th>Created</th>
              <th>Action</th>
            </tr>
          </thead>

          <tbody>
            {filtered.map((item) => (
              <tr key={item.id}>
                <td>
                  <span className="redesigned-incident-id">
                    #{item.id}
                  </span>
                </td>

                <td className="incident-title">
                  <div className="redesigned-incident-details">
                    <AlertCircle size={16} />
                    <span>{item.title || "Untitled Incident"}</span>
                  </div>
                </td>

                <td>
                  <span className="redesigned-service">
                    {item.service_name || "N/A"}
                  </span>
                </td>

                <td>
                  <span className={`severity-tag redesigned-badge ${getClass(item.severity)}`}>
                    {item.severity || "UNKNOWN"}
                  </span>
                </td>

                <td>
                  <span className={`priority-tag redesigned-badge ${getClass(item.priority)}`}>
                    {item.priority || "UNASSIGNED"}
                  </span>
                </td>

                <td>
                  <span className={`status-tag redesigned-badge ${getClass(item.status)}`}>
                    {item.status === "resolved" ? (
                      <ShieldCheck size={13} />
                    ) : (
                      <Clock size={13} />
                    )}
                    {item.status || "UNKNOWN"}
                  </span>
                </td>

                <td>
                  <span className="created-date redesigned-date">
                    {formatDate(item.created_at)}
                  </span>
                </td>

                <td>
                  <button
                    className="view-incident-button redesigned-investigate"
                    onClick={() => onSelect(item)}
                  >
                    Investigate
                    <ChevronRight size={15} />
                  </button>
                </td>
              </tr>
            ))}

            {filtered.length === 0 && (
              <tr>
                <td colSpan="8" className="empty-state">
                  No matching incidents found.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>

    </section>
  );
}
