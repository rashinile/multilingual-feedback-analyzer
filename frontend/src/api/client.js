const API_BASE = import.meta.env.VITE_API_URL || "";

async function request(path, options = {}) {
  const url = `${API_BASE}${path}`;
  try {
    const response = await fetch(url, {
      ...options,
      headers: {
        ...(options.body instanceof FormData
          ? {}
          : { "Content-Type": "application/json" }),
        ...options.headers,
      },
    });
    if (!response.ok) {
      const err = await response.json().catch(() => ({}));
      throw new Error(err.detail || `Request failed: ${response.status}`);
    }
    return response.json();
  } catch (error) {
    if (error.message === "Failed to fetch") {
      throw new Error("Backend unavailable. Start the API server on port 8000.");
    }
    throw error;
  }
}

export const api = {
  health: () => request("/api/health"),

  analyze: (text, source) =>
    request("/api/analyze", {
      method: "POST",
      body: JSON.stringify({ text, source: source || null }),
    }),

  analyzeBatch: (file) => {
    const form = new FormData();
    form.append("file", file);
    return request("/api/analyze/batch", { method: "POST", body: form });
  },

  getReviews: (params = {}) => {
    const qs = new URLSearchParams();
    Object.entries(params).forEach(([k, v]) => {
      if (v !== undefined && v !== null && v !== "") qs.set(k, v);
    });
    return request(`/api/reviews?${qs}`);
  },

  deleteReview: (id) =>
    request(`/api/reviews/${id}`, { method: "DELETE" }),

  getAnalytics: () => request("/api/analytics"),

  ask: (question) =>
    request("/api/ask", {
      method: "POST",
      body: JSON.stringify({ question }),
    }),
};
