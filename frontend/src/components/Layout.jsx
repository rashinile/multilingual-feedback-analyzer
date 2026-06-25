import {
  BarChart3,
  MessageSquare,
  Radio,
  Send,
  Activity,
} from "lucide-react";
import StatusBar from "./StatusBar";

const TABS = [
  { id: "feed", label: "Live Feed", icon: Radio },
  { id: "analytics", label: "Analytics", icon: BarChart3 },
  { id: "ask", label: "Ask AI", icon: MessageSquare },
  { id: "submit", label: "Submit Reviews", icon: Send },
];

export default function Layout({ activeTab, onTabChange, children, health }) {
  return (
    <div className="layout">
      <header className="header">
        <div className="header-brand">
          <Activity className="brand-icon" size={22} />
          <div>
            <h1>MFA</h1>
            <span className="header-subtitle">Multilingual Feedback Analyzer</span>
          </div>
        </div>
        <nav className="nav-tabs">
          {TABS.map(({ id, label, icon: Icon }) => (
            <button
              key={id}
              className={`nav-tab ${activeTab === id ? "active" : ""}`}
              onClick={() => onTabChange(id)}
            >
              <Icon size={16} />
              {label}
            </button>
          ))}
        </nav>
      </header>
      <StatusBar health={health} />
      <main className="main-content">{children}</main>
      <style>{`
        .layout {
          min-height: 100vh;
          display: flex;
          flex-direction: column;
          background: var(--bg-primary);
        }
        .header {
          display: flex;
          align-items: center;
          justify-content: space-between;
          padding: 0.75rem 1.5rem;
          background: var(--bg-secondary);
          border-bottom: 1px solid var(--border);
          gap: 1rem;
          flex-wrap: wrap;
        }
        .header-brand {
          display: flex;
          align-items: center;
          gap: 0.75rem;
        }
        .brand-icon {
          color: var(--amber);
        }
        .header-brand h1 {
          font-family: var(--font-mono);
          font-size: 1.25rem;
          font-weight: 600;
          color: var(--amber);
          letter-spacing: 0.05em;
        }
        .header-subtitle {
          font-size: 0.7rem;
          color: var(--text-muted);
          text-transform: uppercase;
          letter-spacing: 0.08em;
        }
        .nav-tabs {
          display: flex;
          gap: 0.25rem;
        }
        .nav-tab {
          display: flex;
          align-items: center;
          gap: 0.5rem;
          padding: 0.5rem 1rem;
          background: transparent;
          border: 1px solid transparent;
          border-radius: 4px;
          color: var(--text-secondary);
          font-size: 0.85rem;
          font-weight: 500;
          transition: all 0.15s;
        }
        .nav-tab:hover {
          color: var(--text-primary);
          background: var(--bg-tertiary);
        }
        .nav-tab.active {
          color: var(--amber);
          background: var(--amber-glow);
          border-color: var(--amber-dim);
        }
        .main-content {
          flex: 1;
          padding: 1.25rem 1.5rem;
          overflow-y: auto;
        }
        @media (max-width: 768px) {
          .header {
            flex-direction: column;
            align-items: flex-start;
          }
          .nav-tabs {
            flex-wrap: wrap;
            width: 100%;
          }
        }
      `}</style>
    </div>
  );
}
