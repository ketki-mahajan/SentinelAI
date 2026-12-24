
import {
  RefreshCw,
  ChevronRight,
  ShieldCheck
} from "lucide-react";

export default function Header({ onRefresh, loading, activeSection }) {
  const pageDetails = {
    overview: {
      breadcrumb: "Overview",
      title: "Incident Dashboard",
      description: "Monitor, investigate and manage application incidents."
    },
    logs: {
      breadcrumb: "Logs",
      title: "Log Monitoring",
      description: "Monitor application logs and detect unusual activity."
    },
    incidents: {
      breadcrumb: "Incidents",
      title: "Incident Management",
      description: "Review, investigate and manage application incidents."
    },
    analytics: {
      breadcrumb: "Analytics",
      title: "Analytics & Insights",
      description: "Track incident trends and system performance."
    }
  };

  const page = pageDetails[activeSection] || pageDetails.overview;

  return (
    <header className="topbar redesigned-topbar">

      <div className="redesigned-header-content">

        <div className="redesigned-breadcrumb">
          <ShieldCheck size={14} />
          <span>Workspace</span>
          <ChevronRight size={13} />
          <strong>{page.breadcrumb}</strong>
        </div>

        <h1>{page.title}</h1>

        <p>{page.description}</p>

      </div>

      <div className="redesigned-header-actions">

        <div className="header-system-indicator">
          <span className="online-dot" />
          <span>System Active</span>
        </div>

        <button
          className="refresh-button redesigned-header-refresh"
          onClick={onRefresh}
          disabled={loading}
        >
          <RefreshCw
            size={16}
            className={loading ? "header-refresh-spinning" : ""}
          />
          {loading ? "Refreshing..." : "Refresh"}
        </button>

      </div>

    </header>
  );
}
