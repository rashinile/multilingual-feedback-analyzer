import { useEffect, useState } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { api } from "../api/client";
import AlertBanner from "../components/AlertBanner";
import LoadingSpinner from "../components/LoadingSpinner";
import StatCard from "../components/StatCard";

const TOOLTIP_STYLE = {
  background: "#18181b",
  border: "1px solid #3f3f46",
  borderRadius: 4,
  fontFamily: "IBM Plex Mono, monospace",
  fontSize: 12,
};

export default function AnalyticsPage() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    api
      .getAnalytics()
      .then(setData)
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <LoadingSpinner message="Loading analytics..." />;
  if (error) return <AlertBanner message={error} type="error" />;
  if (!data) return null;

  const { summary } = data;

  return (
    <div className="analytics-page">
      <h2 className="section-title">Analytics Dashboard</h2>

      <div className="stat-grid">
        <StatCard label="Total Reviews" value={summary.total_reviews} accent />
        <StatCard label="Positive" value={summary.positive_reviews} sub="reviews" />
        <StatCard label="Negative" value={summary.negative_reviews} sub="reviews" />
        <StatCard label="Languages" value={summary.languages_detected} sub="detected" />
        <StatCard label="Topics" value={summary.topics_identified} sub="identified" />
        <StatCard
          label="Net Sentiment"
          value={summary.net_sentiment_score.toFixed(3)}
          accent
        />
      </div>

      <div className="charts-grid">
        <div className="chart-panel">
          <h3>Sentiment Distribution</h3>
          <ResponsiveContainer width="100%" height={260}>
            <PieChart>
              <Pie
                data={data.sentiment_distribution}
                dataKey="value"
                nameKey="name"
                cx="50%"
                cy="50%"
                outerRadius={90}
                label={({ name, value }) => `${name}: ${value}`}
              >
                {data.sentiment_distribution.map((entry, i) => (
                  <Cell key={i} fill={entry.fill || "#f59e0b"} />
                ))}
              </Pie>
              <Tooltip contentStyle={TOOLTIP_STYLE} />
            </PieChart>
          </ResponsiveContainer>
        </div>

        <div className="chart-panel">
          <h3>Language Distribution</h3>
          <ResponsiveContainer width="100%" height={260}>
            <BarChart data={data.language_distribution} layout="vertical">
              <CartesianGrid strokeDasharray="3 3" stroke="#27272a" />
              <XAxis type="number" stroke="#71717a" fontSize={11} />
              <YAxis type="category" dataKey="name" stroke="#71717a" fontSize={11} width={80} />
              <Tooltip contentStyle={TOOLTIP_STYLE} />
              <Bar dataKey="value" radius={[0, 4, 4, 0]}>
                {data.language_distribution.map((entry, i) => (
                  <Cell key={i} fill={entry.fill || "#f59e0b"} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div className="chart-panel wide">
          <h3>Topic Distribution</h3>
          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={data.topic_distribution}>
              <CartesianGrid strokeDasharray="3 3" stroke="#27272a" />
              <XAxis dataKey="name" stroke="#71717a" fontSize={10} angle={-20} textAnchor="end" height={60} />
              <YAxis stroke="#71717a" fontSize={11} />
              <Tooltip contentStyle={TOOLTIP_STYLE} />
              <Bar dataKey="value" fill="#f59e0b" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div className="chart-panel wide">
          <h3>Daily Sentiment Trends</h3>
          <ResponsiveContainer width="100%" height={280}>
            <LineChart data={data.daily_sentiment_trends}>
              <CartesianGrid strokeDasharray="3 3" stroke="#27272a" />
              <XAxis dataKey="date" stroke="#71717a" fontSize={11} />
              <YAxis stroke="#71717a" fontSize={11} />
              <Tooltip contentStyle={TOOLTIP_STYLE} />
              <Legend />
              <Line type="monotone" dataKey="positive" stroke="#22c55e" strokeWidth={2} dot={false} />
              <Line type="monotone" dataKey="negative" stroke="#ef4444" strokeWidth={2} dot={false} />
              <Line type="monotone" dataKey="neutral" stroke="#f59e0b" strokeWidth={2} dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </div>

        <div className="chart-panel wide">
          <h3>Net Sentiment Score Over Time</h3>
          <ResponsiveContainer width="100%" height={240}>
            <LineChart data={data.daily_sentiment_trends}>
              <CartesianGrid strokeDasharray="3 3" stroke="#27272a" />
              <XAxis dataKey="date" stroke="#71717a" fontSize={11} />
              <YAxis stroke="#71717a" fontSize={11} domain={[-1, 1]} />
              <Tooltip contentStyle={TOOLTIP_STYLE} />
              <Line type="monotone" dataKey="net_score" stroke="#f59e0b" strokeWidth={2} dot={{ fill: "#f59e0b" }} />
            </LineChart>
          </ResponsiveContainer>
        </div>

        <div className="chart-panel">
          <h3>Top Keywords</h3>
          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={data.top_keywords} layout="vertical">
              <CartesianGrid strokeDasharray="3 3" stroke="#27272a" />
              <XAxis type="number" stroke="#71717a" fontSize={11} />
              <YAxis type="category" dataKey="keyword" stroke="#71717a" fontSize={10} width={100} />
              <Tooltip contentStyle={TOOLTIP_STYLE} />
              <Bar dataKey="count" fill="#d97706" radius={[0, 4, 4, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <style>{`
        .section-title {
          font-size: 1.1rem;
          font-family: var(--font-mono);
          color: var(--amber);
          text-transform: uppercase;
          letter-spacing: 0.05em;
          margin-bottom: 1.25rem;
        }
        .stat-grid {
          display: grid;
          grid-template-columns: repeat(auto-fill, minmax(160px, 1fr));
          gap: 0.75rem;
          margin-bottom: 1.5rem;
        }
        .charts-grid {
          display: grid;
          grid-template-columns: repeat(2, 1fr);
          gap: 1rem;
        }
        .chart-panel {
          background: var(--bg-secondary);
          border: 1px solid var(--border);
          border-radius: 4px;
          padding: 1rem;
        }
        .chart-panel.wide { grid-column: 1 / -1; }
        .chart-panel h3 {
          font-size: 0.75rem;
          font-family: var(--font-mono);
          text-transform: uppercase;
          letter-spacing: 0.06em;
          color: var(--text-muted);
          margin-bottom: 0.75rem;
        }
        @media (max-width: 900px) {
          .charts-grid { grid-template-columns: 1fr; }
        }
      `}</style>
    </div>
  );
}
