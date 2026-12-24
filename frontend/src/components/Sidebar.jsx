
import {
  LayoutDashboard,
  AlertTriangle,
  TrendingUp,
  Shield,
  FileSearch,
  Activity,
  ChevronRight,
  Cpu
} from "lucide-react";

export default function Sidebar({ activeSection }) {
  const navigation = [
    {
      id: "overview",
      label: "Overview",
      description: "Dashboard",
      icon: LayoutDashboard
    },
    {
      id: "incidents",
      label: "Incidents",
      description: "Incident management",
      icon: AlertTriangle
    },
    {
      id: "logs",
      label: "Logs",
      description: "System monitoring",
      icon: FileSearch
    },
    {
      id: "analytics",
      label: "Analytics",
      description: "Performance insights",
      icon: TrendingUp
    }
  ];

  return (
    <aside className="sidebar redesigned-sidebar">

      <div className="redesigned-brand">
        <div className="redesigned-brand-icon">
          <Shield size={25} />
          <span className="brand-glow" />
        </div>

        <div className="redesigned-brand-text">
          <h2>Sentinel<span>AI</span></h2>
          <p>INTELLIGENT OPERATIONS</p>
        </div>
      </div>

      <div className="sidebar-divider" />

      <div className="redesigned-sidebar-label">
        <span>WORKSPACE</span>
        <span className="workspace-indicator">01</span>
      </div>

      <nav className="navigation redesigned-navigation">
        {navigation.map((item) => {
          const Icon = item.icon;
          const isActive = activeSection === item.id;

          return (
            <a
              key={item.id}
              href={`#${item.id}`}
              className={`nav-link redesigned-nav-link ${
                isActive ? "active" : ""
              }`}
            >
              <div className="nav-icon-wrapper">
                <Icon size={18} />
              </div>

              <div className="nav-link-content">
                <span className="nav-link-title">
                  {item.label}
                </span>
                <small>{item.description}</small>
              </div>

              {isActive && (
                <ChevronRight
                  size={16}
                  className="nav-active-arrow"
                />
              )}
            </a>
          );
        })}
      </nav>

      <div className="redesigned-sidebar-bottom">

        <div className="sidebar-system-card">
          <div className="sidebar-system-heading">
            <div className="sidebar-system-icon">
              <Activity size={17} />
            </div>

            <span>PLATFORM STATUS</span>
          </div>

          <div className="sidebar-online-status">
            <span className="online-dot" />
            <strong>System Online</strong>
          </div>

          <p>SentinelAI API operational</p>

          <div className="sidebar-status-line">
            <span />
          </div>
        </div>

        <div className="sidebar-version-row">
          <div className="sidebar-version-icon">
            <Cpu size={14} />
          </div>

          <span>SentinelAI v1.0.0</span>
          <span className="version-tag">BETA</span>
        </div>

      </div>

    </aside>
  );
}
