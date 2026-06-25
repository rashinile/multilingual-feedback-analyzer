import { useState } from "react";
import { Bot, Send, User } from "lucide-react";
import { api } from "../api/client";
import AlertBanner from "../components/AlertBanner";

const SUGGESTIONS = [
  "What are customers complaining about most?",
  "Which language has the most negative reviews?",
  "What topics are trending?",
  "Summarize overall customer sentiment.",
];

export default function AskAI({ ollamaAvailable }) {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const sendQuestion = async (question) => {
    if (!question.trim() || loading) return;
    const q = question.trim();
    setInput("");
    setError(null);
    setMessages((prev) => [...prev, { role: "user", content: q }]);
    setLoading(true);

    try {
      const res = await api.ask(q);
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: res.answer,
          ollama: res.ollama_available,
        },
      ]);
    } catch (err) {
      setError(err.message);
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: "Unable to reach the backend. Please ensure the API server is running.",
          ollama: false,
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="ask-ai">
      <h2 className="section-title">Ask AI — Local Mistral via Ollama</h2>

      {!ollamaAvailable && (
        <AlertBanner
          type="warning"
          message="Ollama is not available. Install Ollama and run 'ollama pull mistral' for AI insights. Analytics context is still used when available."
        />
      )}

      <AlertBanner message={error} type="error" onClose={() => setError(null)} />

      <div className="suggestions">
        {SUGGESTIONS.map((s) => (
          <button key={s} onClick={() => sendQuestion(s)} disabled={loading}>
            {s}
          </button>
        ))}
      </div>

      <div className="chat-window">
        {messages.length === 0 && (
          <div className="chat-empty">
            <Bot size={48} strokeWidth={1} />
            <p>Ask questions about your feedback data.</p>
            <p className="sub">Powered by local Mistral via Ollama — no cloud APIs.</p>
          </div>
        )}
        {messages.map((msg, i) => (
          <div key={i} className={`message ${msg.role}`}>
            <div className="msg-icon">
              {msg.role === "user" ? <User size={16} /> : <Bot size={16} />}
            </div>
            <div className="msg-content">
              <pre>{msg.content}</pre>
              {msg.role === "assistant" && msg.ollama === false && (
                <span className="fallback-note">Responded without Ollama</span>
              )}
            </div>
          </div>
        ))}
        {loading && (
          <div className="message assistant">
            <div className="msg-icon"><Bot size={16} /></div>
            <div className="msg-content typing">Analyzing feedback data...</div>
          </div>
        )}
      </div>

      <form
        className="chat-input"
        onSubmit={(e) => {
          e.preventDefault();
          sendQuestion(input);
        }}
      >
        <input
          type="text"
          placeholder="Ask about your customer feedback..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          disabled={loading}
        />
        <button type="submit" disabled={loading || !input.trim()}>
          <Send size={18} />
        </button>
      </form>

      <style>{`
        .section-title {
          font-size: 1.1rem;
          font-family: var(--font-mono);
          color: var(--amber);
          text-transform: uppercase;
          letter-spacing: 0.05em;
          margin-bottom: 1rem;
        }
        .suggestions {
          display: flex;
          flex-wrap: wrap;
          gap: 0.5rem;
          margin-bottom: 1rem;
        }
        .suggestions button {
          background: var(--bg-secondary);
          border: 1px solid var(--border);
          color: var(--text-secondary);
          padding: 0.4rem 0.75rem;
          border-radius: 4px;
          font-size: 0.8rem;
          transition: all 0.15s;
        }
        .suggestions button:hover:not(:disabled) {
          border-color: var(--amber);
          color: var(--amber);
        }
        .suggestions button:disabled { opacity: 0.5; }
        .chat-window {
          background: var(--bg-secondary);
          border: 1px solid var(--border);
          border-radius: 4px;
          min-height: 400px;
          max-height: 55vh;
          overflow-y: auto;
          padding: 1rem;
          margin-bottom: 1rem;
        }
        .chat-empty {
          display: flex;
          flex-direction: column;
          align-items: center;
          justify-content: center;
          height: 360px;
          color: var(--text-muted);
          gap: 0.5rem;
        }
        .chat-empty .sub { font-size: 0.8rem; }
        .message {
          display: flex;
          gap: 0.75rem;
          margin-bottom: 1rem;
        }
        .msg-icon {
          width: 32px;
          height: 32px;
          border-radius: 4px;
          display: flex;
          align-items: center;
          justify-content: center;
          flex-shrink: 0;
        }
        .message.user .msg-icon {
          background: var(--amber-glow);
          color: var(--amber);
        }
        .message.assistant .msg-icon {
          background: var(--bg-tertiary);
          color: var(--text-secondary);
        }
        .msg-content pre {
          white-space: pre-wrap;
          font-family: var(--font-sans);
          font-size: 0.9rem;
          line-height: 1.6;
        }
        .fallback-note {
          display: block;
          margin-top: 0.5rem;
          font-size: 0.7rem;
          color: var(--text-muted);
          font-family: var(--font-mono);
        }
        .typing { color: var(--amber); font-style: italic; }
        .chat-input {
          display: flex;
          gap: 0.5rem;
        }
        .chat-input input {
          flex: 1;
          background: var(--bg-secondary);
          border: 1px solid var(--border);
          border-radius: 4px;
          color: var(--text-primary);
          padding: 0.75rem 1rem;
          outline: none;
        }
        .chat-input input:focus { border-color: var(--amber); }
        .chat-input button {
          background: var(--amber);
          border: none;
          border-radius: 4px;
          color: var(--bg-primary);
          padding: 0 1rem;
          display: flex;
          align-items: center;
        }
        .chat-input button:disabled { opacity: 0.5; }
      `}</style>
    </div>
  );
}
