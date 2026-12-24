
import {
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  Tooltip,
  Legend,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid
} from "recharts";

import {
  AlertTriangle,
  TrendingUp,
  Database,
  Clock,
  CheckCircle,
  Server,
  Activity,
  ShieldCheck,
  BarChart3
} from "lucide-react";

const severityColors = {
  CRITICAL: "#ff657c",
  HIGH: "#ffad66",
  MEDIUM: "#5688ff",
  LOW: "#31d6a0"
};

const priorityColors = {
  P1: "#ff657c",
  P2: "#ffad66",
  P3: "#5688ff",
  P4: "#31d6a0"
};

const defaultColors = [
  "#5688ff",
  "#9872ff",
  "#31d6a0",
  "#ffad66",
  "#ff657c"
];

export default function Charts({ analytics }) {
  if (!analytics) return null;

  const convert = (data) =>
    Object.entries(data || {}).map(([name, value]) => ({
      name,
      value: Number(value) || 0
    }));

  const severity = convert(analytics.severity_summary);
  const priority = convert(analytics.priority_summary);
  const categories = convert(analytics.category_summary);
  const services = convert(analytics.service_summary);

  const totalIncidents = Number(analytics.total_incidents) || 0;

  const resolvedWithTiming =
    Number(analytics.resolved_incidents_with_timing) || 0;

  const averageResolution = analytics.average_resolution_time_hours;

  const formatName = (name) =>
    String(name).replaceAll("_", " ");

  const getPercentage = (value) =>
    totalIncidents > 0
      ? Math.min((value / totalIncidents) * 100, 100)
      : 0;

  const getBarColor = (name, colorMap, index) =>
    colorMap[name.toUpperCase()] ||
    defaultColors[index % defaultColors.length];

  const renderEmptyState = (message) => (
    <div className="redesigned-empty-state">
      <Activity size={25} />
      <p>{message}</p>
    </div>
  );

  const summaryCards = [
    {
      title: "Total Incidents",
      value: totalIncidents,
      subtitle: "All recorded incidents",
      icon: Activity,
      color: "#5688ff",
      background: "rgba(86,136,255,0.13)"
    },
    {
      title: "Severity Levels",
      value: severity.length,
      subtitle: "Detected severity types",
      icon: AlertTriangle,
      color: "#ffad66",
      background: "rgba(255,173,102,0.13)"
    },
    {
      title: "Resolved With Timing",
      value: resolvedWithTiming,
      subtitle: "Resolved incidents tracked",
      icon: CheckCircle,
      color: "#31d6a0",
      background: "rgba(49,214,160,0.13)"
    },
    {
      title: "Avg. Resolution Time",
      value:
        averageResolution == null
          ? "N/A"
          : `${averageResolution}h`,
      subtitle: "Average resolution duration",
      icon: Clock,
      color: "#9872ff",
      background: "rgba(152,114,255,0.13)"
    }
  ];

  const chartTooltipStyle = {
    backgroundColor: "#17243a",
    border: "1px solid #354967",
    borderRadius: "10px",
    color: "#edf3ff"
  };

  return (
    <section id="analytics" className="analytics-dashboard redesigned-analytics">

      {/* Analytics Header */}
      <div className="analytics-heading">
        <div>
          <div className="analytics-eyebrow">
            <BarChart3 size={14} />
            INTELLIGENCE & INSIGHTS
          </div>

          <h2>Analytics Overview</h2>

          <p>
            Monitor incident trends, severity distribution and
            resolution performance.
          </p>
        </div>

        <div className="analytics-live-indicator">
          <span className="analytics-live-dot" />
          Live Analytics
        </div>
      </div>

      {/* Summary Cards */}
      <div className="analytics-summary-grid redesigned-analytics-summary">
        {summaryCards.map(
          ({ title, value, subtitle, icon: Icon, color, background }) => (
            <div
              className="panel analytics-summary-card redesigned-analytics-card"
              key={title}
            >
              <div className="analytics-card-top">
                <span>{title}</span>

                <div
                  className="analytics-summary-icon redesigned-analytics-icon"
                  style={{
                    color,
                    background
                  }}
                >
                  <Icon size={21} />
                </div>
              </div>

              <h2>{value}</h2>

              <p>{subtitle}</p>
            </div>
          )
        )}
      </div>

      {/* Charts */}
      <div className="charts-grid redesigned-charts-grid">

        {/* Severity Distribution */}
        <div className="panel chart-panel redesigned-chart-panel">
          <div className="panel-header redesigned-chart-header">
            <div>
              <div className="chart-eyebrow">INCIDENT ANALYSIS</div>
              <h3>Severity Distribution</h3>
              <p>Incidents grouped by severity</p>
            </div>

            <div className="chart-heading-icon red-icon">
              <AlertTriangle size={20} />
            </div>
          </div>

          <div className="chart-container redesigned-chart-container">
            {severity.length === 0 ? (
              renderEmptyState("No severity data available.")
            ) : (
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={severity}
                    dataKey="value"
                    nameKey="name"
                    cx="50%"
                    cy="48%"
                    innerRadius={65}
                    outerRadius={100}
                    paddingAngle={5}
                    stroke="none"
                  >
                    {severity.map((item, index) => (
                      <Cell
                        key={item.name}
                        fill={getBarColor(
                          item.name,
                          severityColors,
                          index
                        )}
                      />
                    ))}
                  </Pie>

                  <Tooltip contentStyle={chartTooltipStyle} />

                  <Legend
                    verticalAlign="bottom"
                    iconType="circle"
                    wrapperStyle={{
                      color: "#9aabc3",
                      fontSize: "12px"
                    }}
                  />
                </PieChart>
              </ResponsiveContainer>
            )}
          </div>
        </div>

        {/* Priority Distribution */}
        <div className="panel chart-panel redesigned-chart-panel">
          <div className="panel-header redesigned-chart-header">
            <div>
              <div className="chart-eyebrow">PRIORITY ANALYSIS</div>
              <h3>Priority Distribution</h3>
              <p>Incident priority levels</p>
            </div>

            <div className="chart-heading-icon purple-icon">
              <TrendingUp size={20} />
            </div>
          </div>

          <div className="chart-container redesigned-chart-container">
            {priority.length === 0 ? (
              renderEmptyState("No priority data available.")
            ) : (
              <ResponsiveContainer width="100%" height="100%">
                <BarChart
                  data={priority}
                  barSize={42}
                >
                  <CartesianGrid
                    strokeDasharray="3 3"
                    vertical={false}
                    stroke="#26364d"
                  />

                  <XAxis
                    dataKey="name"
                    axisLine={false}
                    tickLine={false}
                    tick={{ fill: "#9aabc3", fontSize: 12 }}
                  />

                  <YAxis
                    allowDecimals={false}
                    axisLine={false}
                    tickLine={false}
                    tick={{ fill: "#9aabc3", fontSize: 12 }}
                  />

                  <Tooltip contentStyle={chartTooltipStyle} />

                  <Bar
                    dataKey="value"
                    radius={[8, 8, 0, 0]}
                  >
                    {priority.map((item, index) => (
                      <Cell
                        key={item.name}
                        fill={getBarColor(
                          item.name,
                          priorityColors,
                          index
                        )}
                      />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            )}
          </div>
        </div>

        {/* Categories */}
        <div className="panel category-panel redesigned-category-panel">
          <div className="panel-header redesigned-chart-header">
            <div>
              <div className="chart-eyebrow">CLASSIFICATION</div>
              <h3>Incident Categories</h3>
              <p>Distribution by classification</p>
            </div>

            <div className="chart-heading-icon blue-icon">
              <Database size={20} />
            </div>
          </div>

          <div className="category-list redesigned-category-list">
            {categories.length === 0 ? (
              renderEmptyState("No category data available.")
            ) : (
              categories.map((item, index) => (
                <div className="category-row redesigned-category-row" key={item.name}>
                  <div className="category-info redesigned-category-info">
                    <span>{formatName(item.name)}</span>
                    <strong>{item.value}</strong>
                  </div>

                  <div className="progress-track redesigned-progress-track">
                    <div
                      className="progress-fill redesigned-progress-fill"
                      style={{
                        width: `${getPercentage(item.value)}%`,
                        background:
                          defaultColors[index % defaultColors.length]
                      }}
                    />
                  </div>
                </div>
              ))
            )}
          </div>
        </div>

        {/* Services */}
        <div className="panel category-panel redesigned-category-panel">
          <div className="panel-header redesigned-chart-header">
            <div>
              <div className="chart-eyebrow">SERVICE MONITORING</div>
              <h3>Service-wise Incidents</h3>
              <p>Incident distribution across services</p>
            </div>

            <div className="chart-heading-icon green-icon">
              <Server size={20} />
            </div>
          </div>

          <div className="category-list redesigned-category-list">
            {services.length === 0 ? (
              renderEmptyState(
                "Service-wise data is not available from the API yet."
              )
            ) : (
              services.map((item, index) => (
                <div className="category-row redesigned-category-row" key={item.name}>
                  <div className="category-info redesigned-category-info">
                    <span>{formatName(item.name)}</span>
                    <strong>{item.value}</strong>
                  </div>

                  <div className="progress-track redesigned-progress-track">
                    <div
                      className="progress-fill redesigned-progress-fill"
                      style={{
                        width: `${getPercentage(item.value)}%`,
                        background:
                          defaultColors[index % defaultColors.length]
                      }}
                    />
                  </div>
                </div>
              ))
            )}
          </div>
        </div>

        {/* Resolution Performance */}
        <div className="panel resolution-panel redesigned-resolution-panel">
          <div className="panel-header redesigned-chart-header">
            <div>
              <div className="chart-eyebrow">PERFORMANCE METRICS</div>
              <h3>Resolution Performance</h3>
              <p>Average incident resolution time</p>
            </div>

            <div className="chart-heading-icon green-icon">
              <Clock size={20} />
            </div>
          </div>

          <div className="resolution-content">
            <div className="resolution-value redesigned-resolution-value">
              {averageResolution == null
                ? "N/A"
                : `${averageResolution}h`}
            </div>

            <p className="resolution-caption">
              Average resolution time
            </p>

            <div className="resolved-count redesigned-resolved-count">
              <ShieldCheck size={19} />
              <span>
                {resolvedWithTiming} resolved incidents with timing data
              </span>
            </div>
          </div>
        </div>

      </div>
    </section>
  );
}
