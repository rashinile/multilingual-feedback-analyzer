import { Circle } from "lucide-react";

export default function StatusBar({ health }) {
  const apiOk = health?.status === "healthy";
  const ollamaOk = health?.ollama_available;

  return (
    <div className="status-bar">
      <div className="status-item">
        <Circle
          size={8}
          fill={apiOk ? "var(--positive)" : "var(--negative)"}
          color={apiOk ? "var(--positive)" : "var(--negative)"}
        />
        <span>API {apiOk ? "ONLINE" : "OFFLINE"}</span>
      </div>
      <div className="status-item">
        <Circle
          size={8}
          fill={ollamaOk ? "var(--positive)" : "var(--neutral)"}
          color={ollamaOk ? "var(--positive)" : "var(--neutral)"}
        />
        <span>OLLAMA {ollamaOk ? "READY" : "UNAVAILABLE"}</span>
      </div>
      <span className="status-time">
        {new Date().toLocaleString("en-US", {
          hour12: false,
          hour: "2-digit",
          minute: "2-digit",
          second: "2-digit",
        })}
      </span>
      <style>{`
        .status-bar {
          display: flex;
          align-items: center;
          gap: 1.5rem;
          padding: 0.35rem 1.5rem;
          background: var(--bg-tertiary);
          border-bottom: 1px solid var(--border);
          font-family: var(--font-mono);
          font-size: 0.7rem;
          color: var(--text-muted);
          text-transform: uppercase;
          letter-spacing: 0.06em;
        }
        .status-item {
          display: flex;
          align-items: center;
          gap: 0.4rem;
        }
        .status-time {
          margin-left: auto;
          color: var(--amber);
        }
      `}</style>
    </div>
  );
}
