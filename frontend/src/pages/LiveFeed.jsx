import { useCallback, useEffect, useState } from "react";
import { ChevronLeft, ChevronRight, Search, Trash2 } from "lucide-react";
import { api } from "../api/client";
import AlertBanner from "../components/AlertBanner";
import LoadingSpinner from "../components/LoadingSpinner";
import SentimentBadge from "../components/SentimentBadge";

export default function LiveFeed() {
  const [reviews, setReviews] = useState([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [search, setSearch] = useState("");
  const [sentiment, setSentiment] = useState("");
  const [language, setLanguage] = useState("");
  const [topic, setTopic] = useState("");
  const [searchInput, setSearchInput] = useState("");

  const fetchReviews = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await api.getReviews({
        page,
        page_size: 15,
        search: search || undefined,
        sentiment: sentiment || undefined,
        language: language || undefined,
        topic: topic || undefined,
      });
      setReviews(data.items);
      setTotal(data.total);
      setTotalPages(data.total_pages);
    } catch (err) {
      setError(err.message);
      setReviews([]);
    } finally {
      setLoading(false);
    }
  }, [page, search, sentiment, language, topic]);

  useEffect(() => {
    fetchReviews();
  }, [fetchReviews]);

  const handleSearch = (e) => {
    e.preventDefault();
    setSearch(searchInput);
    setPage(1);
  };

  const handleDelete = async (id) => {
    if (!confirm("Delete this review?")) return;
    try {
      await api.deleteReview(id);
      fetchReviews();
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div className="live-feed">
      <div className="page-header">
        <h2>Review Explorer</h2>
        <span className="count">{total} reviews</span>
      </div>

      <AlertBanner message={error} type="error" onClose={() => setError(null)} />

      <div className="filters">
        <form onSubmit={handleSearch} className="search-form">
          <Search size={16} />
          <input
            type="text"
            placeholder="Search reviews, topics, sources..."
            value={searchInput}
            onChange={(e) => setSearchInput(e.target.value)}
          />
          <button type="submit">Search</button>
        </form>
        <select value={sentiment} onChange={(e) => { setSentiment(e.target.value); setPage(1); }}>
          <option value="">All Sentiments</option>
          <option value="positive">Positive</option>
          <option value="negative">Negative</option>
          <option value="neutral">Neutral</option>
        </select>
        <input
          type="text"
          placeholder="Language code (e.g. en)"
          value={language}
          onChange={(e) => { setLanguage(e.target.value); setPage(1); }}
        />
        <input
          type="text"
          placeholder="Topic filter"
          value={topic}
          onChange={(e) => { setTopic(e.target.value); setPage(1); }}
        />
      </div>

      {loading ? (
        <LoadingSpinner message="Loading reviews..." />
      ) : reviews.length === 0 ? (
        <div className="empty">No reviews found.</div>
      ) : (
        <div className="review-list">
          {reviews.map((r) => (
            <article key={r.id} className="review-card">
              <div className="review-header">
                <SentimentBadge sentiment={r.sentiment} />
                <span className="lang">{r.language_name}</span>
                <span className="topic">{r.topic}</span>
                <span className="score">
                  {r.sentiment_score > 0 ? "+" : ""}
                  {r.sentiment_score.toFixed(2)}
                </span>
                <button className="delete-btn" onClick={() => handleDelete(r.id)} title="Delete">
                  <Trash2 size={14} />
                </button>
              </div>
              <p className="review-text">{r.text}</p>
              <div className="review-meta">
                {r.keywords?.length > 0 && (
                  <div className="keywords">
                    {r.keywords.map((kw) => (
                      <span key={kw} className="kw-tag">{kw}</span>
                    ))}
                  </div>
                )}
                {r.entities?.length > 0 && (
                  <div className="entities">
                    {r.entities.map((e, i) => (
                      <span key={i} className="entity-tag">
                        {e.text} <small>({e.label})</small>
                      </span>
                    ))}
                  </div>
                )}
                <span className="source">
                  {r.source && `Source: ${r.source} · `}
                  {new Date(r.created_at).toLocaleString()}
                </span>
              </div>
            </article>
          ))}
        </div>
      )}

      <div className="pagination">
        <button disabled={page <= 1} onClick={() => setPage((p) => p - 1)}>
          <ChevronLeft size={16} /> Prev
        </button>
        <span>Page {page} of {totalPages}</span>
        <button disabled={page >= totalPages} onClick={() => setPage((p) => p + 1)}>
          Next <ChevronRight size={16} />
        </button>
      </div>

      <style>{`
        .page-header {
          display: flex;
          align-items: baseline;
          gap: 1rem;
          margin-bottom: 1rem;
        }
        .page-header h2 {
          font-size: 1.1rem;
          font-family: var(--font-mono);
          color: var(--amber);
          text-transform: uppercase;
          letter-spacing: 0.05em;
        }
        .count { font-size: 0.8rem; color: var(--text-muted); font-family: var(--font-mono); }
        .filters {
          display: flex;
          gap: 0.75rem;
          margin-bottom: 1rem;
          flex-wrap: wrap;
        }
        .search-form {
          display: flex;
          align-items: center;
          gap: 0.5rem;
          flex: 1;
          min-width: 200px;
          background: var(--bg-secondary);
          border: 1px solid var(--border);
          border-radius: 4px;
          padding: 0 0.75rem;
          color: var(--text-muted);
        }
        .search-form input {
          flex: 1;
          background: none;
          border: none;
          color: var(--text-primary);
          padding: 0.6rem 0;
          outline: none;
        }
        .search-form button,
        .filters select,
        .filters > input {
          background: var(--bg-tertiary);
          border: 1px solid var(--border);
          border-radius: 4px;
          color: var(--text-primary);
          padding: 0.5rem 0.75rem;
          font-size: 0.85rem;
        }
        .search-form button {
          background: var(--amber);
          color: var(--bg-primary);
          border: none;
          font-weight: 600;
          font-size: 0.8rem;
        }
        .review-list { display: flex; flex-direction: column; gap: 0.75rem; }
        .review-card {
          background: var(--bg-secondary);
          border: 1px solid var(--border);
          border-radius: 4px;
          padding: 1rem;
        }
        .review-header {
          display: flex;
          align-items: center;
          gap: 0.75rem;
          margin-bottom: 0.5rem;
          flex-wrap: wrap;
        }
        .lang, .topic {
          font-size: 0.75rem;
          font-family: var(--font-mono);
          color: var(--text-muted);
        }
        .topic { color: var(--amber); }
        .score {
          margin-left: auto;
          font-family: var(--font-mono);
          font-size: 0.85rem;
          color: var(--text-secondary);
        }
        .delete-btn {
          background: none;
          border: none;
          color: var(--text-muted);
          padding: 0.25rem;
        }
        .delete-btn:hover { color: var(--negative); }
        .review-text { font-size: 0.95rem; line-height: 1.6; margin-bottom: 0.75rem; }
        .keywords, .entities { display: flex; flex-wrap: wrap; gap: 0.35rem; margin-bottom: 0.5rem; }
        .kw-tag {
          background: var(--bg-tertiary);
          border: 1px solid var(--border);
          padding: 0.15rem 0.5rem;
          border-radius: 3px;
          font-size: 0.7rem;
          font-family: var(--font-mono);
          color: var(--amber);
        }
        .entity-tag {
          background: rgba(59, 130, 246, 0.1);
          border: 1px solid #3b82f6;
          padding: 0.15rem 0.5rem;
          border-radius: 3px;
          font-size: 0.7rem;
          color: #60a5fa;
        }
        .entity-tag small { opacity: 0.7; }
        .source { font-size: 0.7rem; color: var(--text-muted); font-family: var(--font-mono); }
        .pagination {
          display: flex;
          align-items: center;
          justify-content: center;
          gap: 1.5rem;
          margin-top: 1.5rem;
          font-family: var(--font-mono);
          font-size: 0.85rem;
        }
        .pagination button {
          display: flex;
          align-items: center;
          gap: 0.25rem;
          background: var(--bg-secondary);
          border: 1px solid var(--border);
          color: var(--text-primary);
          padding: 0.4rem 0.75rem;
          border-radius: 4px;
        }
        .pagination button:disabled { opacity: 0.4; cursor: not-allowed; }
        .empty { text-align: center; padding: 3rem; color: var(--text-muted); }
      `}</style>
    </div>
  );
}
