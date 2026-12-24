
import { useEffect, useState } from "react";
import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend
} from "recharts";
import {
  BrainCircuit,
  Target,
  Activity,
  Gauge,
  ShieldCheck,
  Database,
  TrendingUp
} from "lucide-react";

function EvaluationChart() {
  const [evaluation, setEvaluation] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    fetch("/evaluation_results.json")
      .then((response) => {
        if (!response.ok) {
          throw new Error("Unable to load evaluation results.");
        }
        return response.json();
      })
      .then((data) => setEvaluation(data))
      .catch((err) => setError(err.message));
  }, []);

  if (error) {
    return (
      <section className="evaluation-panel">
        <p className="evaluation-error">{error}</p>
      </section>
    );
  }

  if (!evaluation) {
    return (
      <section className="evaluation-panel">
        <p className="evaluation-loading">
          Loading AI evaluation results...
        </p>
      </section>
    );
  }

  const chartData = evaluation.comparison.map((item) => ({
    contamination: item.contamination,
    precision: item.precision,
    recall: item.recall,
    f1_score: item.f1_score
  }));

  const best = evaluation.best_result;

  const metrics = [
    {
      title: "Precision",
      value: best.precision,
      icon: Target,
      color: "blue",
      description: "Prediction accuracy"
    },
    {
      title: "Recall",
      value: best.recall,
      icon: Activity,
      color: "green",
      description: "Anomaly identification"
    },
    {
      title: "F1 Score",
      value: best.f1_score,
      icon: Gauge,
      color: "purple",
      description: "Balanced performance"
    },
    {
      title: "False Positive Rate",
      value: best.false_positive_rate,
      icon: ShieldCheck,
      color: "orange",
      description: "Incorrect alerts"
    }
  ];

  return (
    <section className="evaluation-dashboard">

      {/* Page Heading */}
      <div className="evaluation-page-heading">
        <div>
          <span className="evaluation-eyebrow">
            MODEL PERFORMANCE
          </span>

          <h2>AI Anomaly Detection Evaluation</h2>

          <p>
            Analyze Isolation Forest performance across
            different contamination configurations.
          </p>
        </div>

        <div className="evaluation-status">
          <span className="evaluation-status-dot" />
          Evaluation Complete
        </div>
      </div>

      {/* Performance Chart */}
      <div className="evaluation-chart-card">

        <div className="evaluation-card-heading">
          <div className="evaluation-heading-icon">
            <TrendingUp size={19} />
          </div>

          <div>
            <h3>Model Performance Comparison</h3>
            <p>Precision, recall and F1 score by contamination</p>
          </div>
        </div>

        <div className="evaluation-chart-wrapper">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart
              data={chartData}
              margin={{ top: 15, right: 18, left: 0, bottom: 12 }}
            >
              <CartesianGrid
                stroke="#26364c"
                strokeDasharray="4 5"
                vertical={false}
              />

              <XAxis
                dataKey="contamination"
                stroke="#8494aa"
                tick={{ fill: "#a9b8cc", fontSize: 12 }}
                tickLine={false}
                axisLine={{ stroke: "#34445b" }}
                label={{
                  value: "Contamination",
                  position: "insideBottom",
                  offset: -5,
                  fill: "#a9b8cc",
                  fontSize: 12
                }}
              />

              <YAxis
                domain={[0, 1]}
                stroke="#8494aa"
                tick={{ fill: "#a9b8cc", fontSize: 12 }}
                tickLine={false}
                axisLine={false}
                width={38}
              />

              <Tooltip
                contentStyle={{
                  background: "#17243a",
                  border: "1px solid #344965",
                  borderRadius: "10px",
                  color: "#edf3ff",
                  padding: "12px"
                }}
                labelStyle={{
                  color: "#ffffff",
                  marginBottom: "6px"
                }}
                itemStyle={{
                  fontSize: "12px"
                }}
              />

              <Legend
                verticalAlign="bottom"
                iconType="circle"
                wrapperStyle={{
                  color: "#b8c5d9",
                  fontSize: "12px",
                  paddingTop: "15px"
                }}
              />

              <Line
                type="monotone"
                dataKey="precision"
                name="Precision"
                stroke="#5688ff"
                strokeWidth={3}
                dot={{ r: 4, fill: "#5688ff" }}
                activeDot={{ r: 6 }}
              />

              <Line
                type="monotone"
                dataKey="recall"
                name="Recall"
                stroke="#31d6a0"
                strokeWidth={3}
                dot={{ r: 4, fill: "#31d6a0" }}
                activeDot={{ r: 6 }}
              />

              <Line
                type="monotone"
                dataKey="f1_score"
                name="F1 Score"
                stroke="#a56bff"
                strokeWidth={3}
                dot={{ r: 4, fill: "#a56bff" }}
                activeDot={{ r: 6 }}
              />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Best Configuration */}
      <div className="best-configuration-card">

        <div className="best-configuration-heading">
          <div className="best-configuration-icon">
            <BrainCircuit size={21} />
          </div>

          <div>
            <span className="evaluation-eyebrow">
              OPTIMIZED MODEL
            </span>
            <h3>Best Model Configuration</h3>
            <p>Selected evaluation configuration</p>
          </div>

          <div className="best-config-badge">
            Best Result
          </div>
        </div>

        <div className="best-config-primary">
          <span>Contamination Level</span>
          <strong>{best.contamination}</strong>
        </div>

        <div className="evaluation-metrics-grid">
          {metrics.map((metric) => {
            const Icon = metric.icon;

            return (
              <div
                className={`evaluation-metric-card metric-${metric.color}`}
                key={metric.title}
              >
                <div className="evaluation-metric-top">
                  <div className="evaluation-metric-icon">
                    <Icon size={18} />
                  </div>
                </div>

                <span className="evaluation-metric-title">
                  {metric.title}
                </span>

                <strong className="evaluation-metric-value">
                  {metric.value}
                </strong>

                <span className="evaluation-metric-description">
                  {metric.description}
                </span>
              </div>
            );
          })}
        </div>

        <div className="evaluation-sample-footer">
          <div className="sample-footer-icon">
            <Database size={18} />
          </div>

          <div>
            <strong>{evaluation.total_samples}</strong>
            <span>Total Evaluation Samples</span>
          </div>
        </div>

      </div>
    </section>
  );
}

export default EvaluationChart;
