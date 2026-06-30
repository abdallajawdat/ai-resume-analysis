import { useEffect, useState } from "react";
import { useParams, Link } from "react-router-dom";
import { getAnalysis } from "../services/api";
import { ScoreRing, CategoryScoreCard } from "../components/ScoreCard";
import SkillsTable from "../components/SkillsTable";
import BulletList from "../components/BulletList";
import ProjectCards from "../components/ProjectCards";

export default function Report() {
  const { id } = useParams();
  const [data, setData] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    getAnalysis(id)
      .then(setData)
      .catch(() => setError("Could not load this analysis."));
  }, [id]);

  function copyReport() {
    if (!data) return;
    const text = `MATCH SCORE: ${data.overall_score}/100\n\n${data.explanation}\n\nMISSING SKILLS:\n${data.skills_missing
      .map((m) => `- ${m.skill} (${m.priority}): ${m.why}`)
      .join("\n")}`;
    navigator.clipboard.writeText(text);
  }

  if (error) return <div className="max-w-4xl mx-auto px-6 py-12 text-coral">{error}</div>;
  if (!data) return <div className="max-w-4xl mx-auto px-6 py-12 text-ash">Loading report...</div>;

  return (
    <div className="max-w-5xl mx-auto px-6 py-12 flex flex-col gap-8">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-xs font-mono uppercase tracking-[0.2em] text-glow mb-2">
            Match Report {data.ai_mode === "openai" ? "· AI-Enhanced" : "· Local Mode"}
          </p>
          <h1 className="font-display text-2xl font-bold">
            {data.job_title || "Job Description"}
            {data.company ? ` · ${data.company}` : ""}
          </h1>
        </div>
        <div className="flex gap-2">
          <button
            onClick={copyReport}
            className="text-xs border border-line rounded-full px-4 py-2 text-ash hover:text-white hover:border-glow/40 transition-colors"
          >
            Copy Report
          </button>
          <Link
            to="/"
            className="text-xs bg-glow text-ink rounded-full px-4 py-2 font-semibold hover:bg-glow2 transition-colors"
          >
            New Analysis
          </Link>
        </div>
      </div>

      <div className="bg-panel border border-line rounded-2xl p-8 flex flex-col md:flex-row items-center gap-8">
        <ScoreRing score={data.overall_score} />
        <p className="text-sm text-ash leading-relaxed">{data.explanation}</p>
      </div>

      <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
        {Object.entries(data.category_scores).map(([key, val]) => (
          <CategoryScoreCard key={key} id={key} data={val} />
        ))}
      </div>

      <SkillsTable
        present={data.skills_present}
        partial={data.skills_partial}
        missing={data.skills_missing}
      />

      <BulletList bullets={data.rewritten_bullets} />

      <ProjectCards projects={data.suggested_projects} />
    </div>
  );
}
