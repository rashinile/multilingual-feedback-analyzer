import { useState } from "react";
import { FileUp, Send } from "lucide-react";
import { api } from "../api/client";
import AlertBanner from "../components/AlertBanner";
import SentimentBadge from "../components/SentimentBadge";

export default function SubmitReviews({ onSubmitted }) {
  const [text, setText] = useState("");
  const [source, setSource] = useState("");
  const [loading, setLoading] = useState(false);
  const [batchLoading, setBatchLoading] = useState(false);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(null);
  const [result, setResult] = useState(null);
  const [batchResult, setBatchResult] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!text.trim()) return;
    setLoading(true);
    setError(null);
    setSuccess(null);
    setResult(null);
    try {
      const res = await api.analyze(text.trim(), source.trim() || null);
      setResult(res);
      setSuccess("Review analyzed and stored successfully.");
      setText("");
      onSubmitted?.();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleBatch = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setBatchLoading(true);
    setError(null);
    setSuccess(null);
    setBatchResult(null);
    try {
      const res = await api.analyzeBatch(file);
      setBatchResult(res);
      setSuccess(`Batch complete: ${res.processed} processed, ${res.failed} failed.`);
      onSubmitted?.();
    } catch (err) {
      setError(err.message);
    } finally {
      setBatchLoading(false);
      e.target.value = "";
    }
  };

  return (
    <div className="submit-reviews">
      <h2 className="section-title">Submit Reviews</h2>

      <AlertBanner message={error} type="error" onClose={() => setError(null)} />
      {success && (
        <AlertBanner
          message={success}
          type="warning"
          onClose={() => setSuccess(null)}
        />
      )}

      <div className="submit-grid">
        <section className="panel">
          <h3>
            <Send size={16} /> Single Review
          </h3>
          <form onSubmit={handleSubmit}>
            <textarea
              placeholder="Enter customer feedback in any language..."
              value={text}
              onChange={(e) => setText(e.target.value)}
              rows={5}
              required
            />
            <input
              type="text"
              placeholder="Source (optional, e.g. amazon, support)"
              value={source}
              onChange={(e) => setSource(e.target.value)}
            />
            <button type="submit" disabled={loading || !text.trim()}>
              {loading ? "Analyzing..." : "Analyze Review"}
            </button>
          </form>

          {result && (
            <div className="result-card">
              <div className="result-header">
                <SentimentBadge sentiment={result.sentiment} />
                <span>{result.language_name}</span>
                <span className="topic">{result.topic}</span>
                <span className="score">
                  Score: {result.sentiment_score > 0 ? "+" : ""}
                  {result.sentiment_score.toFixed(3)}
                </span>
              </div>
              <p>{result.text}</p>
              <div className="kw-list">
                {result.keywords?.map((k) => (
                  <span key={k} className="kw">{k}</span>
                ))}
              </div>
            </div>
          )}
        </section>

        <section className="panel">
          <h3>
            <FileUp size={16} /> Batch CSV Upload
          </h3>
          <p className="hint">
            CSV must include a <code>text</code> column. Optional <code>source</code> column.
          </p>
          <label className="upload-btn">
            <FileUp size={18} />
            {batchLoading ? "Processing..." : "Choose CSV File"}
            <input
              type="file"
              accept=".csv"
              onChange={handleBatch}
              disabled={batchLoading}
              hidden
            />
          </label>

          {batchResult && (
            <div className="batch-summary">
              <p>
                Processed: <strong>{batchResult.processed}</strong> · Failed:{" "}
                <strong>{batchResult.failed}</strong>
              </p>
              {batchResult.results?.length > 0 && (
                <ul>
                  {batchResult.results.slice(0, 5).map((r) => (
                    <li key={r.id}>
                      <SentimentBadge sentiment={r.sentiment} /> {r.text.slice(0, 80)}
                      {r.text.length > 80 ? "..." : ""}
                    </li>
                  ))}
                  {batchResult.results.length > 5 && (
                    <li className="more">+{batchResult.results.length - 5} more</li>
                  )}
                </ul>
              )}
            </div>
          )}
        </section>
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
        .submit-grid {
          display: grid;
          grid-template-columns: 1fr 1fr;
          gap: 1.25rem;
        }
        @media (max-width: 768px) {
          .submit-grid { grid-template-columns: 1fr; }
        }
        .panel {
          background: var(--bg-secondary);
          border: 1px solid var(--border);
          border-radius: 4px;
          padding: 1.25rem;
        }
        .panel h3 {
          display: flex;
          align-items: center;
          gap: 0.5rem;
          font-size: 0.85rem;
          font-family: var(--font-mono);
          color: var(--amber);
          text-transform: uppercase;
          letter-spacing: 0.05em;
          margin-bottom: 1rem;
        }
        .panel textarea,
        .panel input[type="text"] {
          width: 100%;
          background: var(--bg-tertiary);
          border: 1px solid var(--border);
          border-radius: 4px;
          color: var(--text-primary);
          padding: 0.75rem;
          margin-bottom: 0.75rem;
          outline: none;
        }
        .panel textarea:focus,
        .panel input:focus { border-color: var(--amber); }
        .panel button[type="submit"] {
          background: var(--amber);
          color: var(--bg-primary);
          border: none;
          border-radius: 4px;
          padding: 0.6rem 1.25rem;
          font-weight: 600;
          font-size: 0.9rem;
        }
        .panel button:disabled { opacity: 0.5; }
        .hint {
          font-size: 0.8rem;
          color: var(--text-muted);
          margin-bottom: 1rem;
        }
        .hint code {
          background: var(--bg-tertiary);
          padding: 0.1rem 0.35rem;
          border-radius: 3px;
          color: var(--amber);
          font-family: var(--font-mono);
        }
        .upload-btn {
          display: inline-flex;
          align-items: center;
          gap: 0.5rem;
          background: var(--bg-tertiary);
          border: 1px dashed var(--amber-dim);
          color: var(--amber);
          padding: 1rem 1.5rem;
          border-radius: 4px;
          cursor: pointer;
          font-weight: 500;
        }
        .upload-btn:hover { background: var(--amber-glow); }
        .result-card, .batch-summary {
          margin-top: 1rem;
          padding: 1rem;
          background: var(--bg-tertiary);
          border: 1px solid var(--border);
          border-radius: 4px;
        }
        .result-header {
          display: flex;
          gap: 0.75rem;
          align-items: center;
          margin-bottom: 0.5rem;
          flex-wrap: wrap;
          font-size: 0.8rem;
          color: var(--text-muted);
        }
        .topic { color: var(--amber); }
        .score { margin-left: auto; font-family: var(--font-mono); }
        .kw-list { display: flex; flex-wrap: wrap; gap: 0.35rem; margin-top: 0.5rem; }
        .kw {
          background: var(--bg-secondary);
          border: 1px solid var(--border);
          padding: 0.15rem 0.5rem;
          border-radius: 3px;
          font-size: 0.7rem;
          font-family: var(--font-mono);
          color: var(--amber);
        }
        .batch-summary ul {
          list-style: none;
          margin-top: 0.75rem;
        }
        .batch-summary li {
          padding: 0.4rem 0;
          border-bottom: 1px solid var(--border);
          font-size: 0.85rem;
          display: flex;
          align-items: center;
          gap: 0.5rem;
        }
        .batch-summary .more { color: var(--text-muted); font-style: italic; }
      `}</style>
    </div>
  );
}
