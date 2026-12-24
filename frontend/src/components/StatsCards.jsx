
import {
  Activity,
  AlertTriangle,
  Clock,
  CheckCircle,
  TrendingUp
} from "lucide-react";

const cards = [
  {
    title: "Total Incidents",
    key: "total_incidents",
    subtitle: "All recorded incidents",
    icon: Activity,
    color: "purple",
    gradient: "linear-gradient(135deg, #7856e8, #a17bff)"
  },
  {
    title: "Open Incidents",
    key: "open",
    subtitle: "Awaiting investigation",
    icon: AlertTriangle,
    color: "red",
    gradient: "linear-gradient(135deg, #e84c69, #ff8293)"
  },
  {
    title: "Investigating",
    key: "investigating",
    subtitle: "Currently being investigated",
    icon: Clock,
    color: "orange",
    gradient: "linear-gradient(135deg, #e99436, #ffc16b)"
  },
  {
    title: "Resolved",
    key: "resolved",
    subtitle: "Successfully resolved",
    icon: CheckCircle,
    color: "green",
    gradient: "linear-gradient(135deg, #19ae82, #4be0b2)"
  }
];

export default function StatsCards({ analytics }) {
  const status = analytics?.status_summary || {};

  return (
    <section id="overview" className="stats-grid redesigned-stats-grid">
      {cards.map(({ title, key, subtitle, icon: Icon, color, gradient }) => {
        const value =
          key === "total_incidents"
            ? analytics?.total_incidents ?? 0
            : status[key] ?? 0;

        return (
          <div className={`stat-card redesigned-stat-card ${color}`} key={key}>
            <div className="stat-top redesigned-stat-top">
              <span>{title}</span>

              <div
                className="redesigned-stat-icon"
                style={{ background: gradient }}
              >
                <Icon size={21} color="#ffffff" />
              </div>
            </div>

            <div className="redesigned-stat-value">
              {value}
            </div>

            <div className="redesigned-stat-bottom">
              <small>{subtitle}</small>
              <TrendingUp size={15} />
            </div>
          </div>
        );
      })}
    </section>
  );
}
