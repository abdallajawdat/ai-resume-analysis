import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { listAnalyses, deleteAnalysis } from "../services/api";

function scoreColor(score) {
  if (score >= 75) return "text-mint";
  if (score >= 50) return "text-glow";
  return "text-coral";
}

export default function History() {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);

  function load() {
    setLoading(true);
    listAnalyses()
      .then(setItems)
      .finally(() => setLoading(false));
  }

  useEffect(load, []);

  async function handleDelete(id) {
    await deleteAnalysis(id);
    load();
  }

  return (
    <div className="max-w-4xl mx-auto px-6 py-12">
      <h1 className="font-display text-2xl font-bold mb-6">Analysis History</h1>

      {loading && <p className="text-ash text-sm">Loading...</p>}
      {!loading && items.length === 0 && (
        <p className="text-ash text-sm">
          No analyses yet. <Link to="/" className="text-glow underline">Run your first one →</Link>
        </p>
      )}

      <div className="flex flex-col gap-3">
        {items.map((item) => (
          <div
            key={item.id}
            className="bg-panel border border-line rounded-2xl px-5 py-4 flex items-center justify-between hover:border-glow/30 transition-colors"
          >
            <div>
              <p className="font-display font-semibold text-sm">
                {item.job_title || "Untitled Job Description"}
                {item.company ? ` · ${item.company}` : ""}
              </p>
              <p className="text-xs text-ash mt-1">
                {new Date(item.created_at).toLocaleString()}
              </p>
            </div>
            <div className="flex items-center gap-4">
              <span className={`font-mono text-lg ${scoreColor(item.overall_score)}`}>
                {Math.round(item.overall_score)}
              </span>
              <Link
                to={`/report/${item.id}`}
                className="text-xs border border-line rounded-full px-3 py-1.5 hover:border-glow/40 hover:text-white text-ash transition-colors"
              >
                View
              </Link>
              <button
                onClick={() => handleDelete(item.id)}
                className="text-xs text-ash hover:text-coral transition-colors"
              >
                Delete
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
