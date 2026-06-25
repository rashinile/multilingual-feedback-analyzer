export default function SentimentBadge({ sentiment }) {
  const colors = {
    positive: { bg: "rgba(34,197,94,0.15)", text: "#22c55e", border: "#22c55e" },
    negative: { bg: "rgba(239,68,68,0.15)", text: "#ef4444", border: "#ef4444" },
    neutral: { bg: "rgba(245,158,11,0.15)", text: "#f59e0b", border: "#f59e0b" },
  };
  const c = colors[sentiment] || colors.neutral;

  return (
    <span className="sentiment-badge" style={{ background: c.bg, color: c.text, borderColor: c.border }}>
      {sentiment}
      <style>{`
        .sentiment-badge {
          display: inline-block;
          padding: 0.15rem 0.5rem;
          border-radius: 3px;
          font-size: 0.7rem;
          font-family: var(--font-mono);
          text-transform: uppercase;
          letter-spacing: 0.05em;
          border: 1px solid;
          font-weight: 600;
        }
      `}</style>
    </span>
  );
}
