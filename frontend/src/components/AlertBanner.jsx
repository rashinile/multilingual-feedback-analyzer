import { AlertTriangle, X } from "lucide-react";

export default function AlertBanner({ message, type = "warning", onClose }) {
  if (!message) return null;
  const isError = type === "error";

  return (
    <div className={`alert-banner ${isError ? "error" : "warning"}`}>
      <AlertTriangle size={16} />
      <span>{message}</span>
      {onClose && (
        <button className="alert-close" onClick={onClose} aria-label="Dismiss">
          <X size={14} />
        </button>
      )}
      <style>{`
        .alert-banner {
          display: flex;
          align-items: center;
          gap: 0.75rem;
          padding: 0.75rem 1rem;
          border-radius: 4px;
          font-size: 0.85rem;
          margin-bottom: 1rem;
        }
        .alert-banner.warning {
          background: var(--amber-glow);
          border: 1px solid var(--amber-dim);
          color: var(--amber);
        }
        .alert-banner.error {
          background: rgba(239, 68, 68, 0.1);
          border: 1px solid var(--negative);
          color: var(--negative);
        }
        .alert-close {
          margin-left: auto;
          background: none;
          border: none;
          color: inherit;
          opacity: 0.7;
        }
        .alert-close:hover { opacity: 1; }
      `}</style>
    </div>
  );
}
