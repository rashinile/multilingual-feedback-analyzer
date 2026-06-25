import { useCallback, useEffect, useState } from "react";
import { api } from "./api/client";
import Layout from "./components/Layout";
import AnalyticsPage from "./pages/AnalyticsPage";
import AskAI from "./pages/AskAI";
import LiveFeed from "./pages/LiveFeed";
import SubmitReviews from "./pages/SubmitReviews";

export default function App() {
  const [activeTab, setActiveTab] = useState("feed");
  const [health, setHealth] = useState(null);
  const [refreshKey, setRefreshKey] = useState(0);

  const fetchHealth = useCallback(async () => {
    try {
      const data = await api.health();
      setHealth(data);
    } catch {
      setHealth({ status: "offline", ollama_available: false });
    }
  }, []);

  useEffect(() => {
    fetchHealth();
    const interval = setInterval(fetchHealth, 30000);
    return () => clearInterval(interval);
  }, [fetchHealth]);

  const handleSubmitted = () => {
    setRefreshKey((k) => k + 1);
    fetchHealth();
  };

  const renderPage = () => {
    switch (activeTab) {
      case "analytics":
        return <AnalyticsPage key={refreshKey} />;
      case "ask":
        return <AskAI ollamaAvailable={health?.ollama_available} />;
      case "submit":
        return <SubmitReviews onSubmitted={handleSubmitted} />;
      case "feed":
      default:
        return <LiveFeed key={refreshKey} />;
    }
  };

  return (
    <Layout activeTab={activeTab} onTabChange={setActiveTab} health={health}>
      {renderPage()}
    </Layout>
  );
}
