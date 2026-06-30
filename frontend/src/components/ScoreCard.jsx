function colorForScore(score) {
  if (score >= 75) return "#6FCF97"; // mint
  if (score >= 50) return "#F4B860"; // glow
  return "#E8694B"; // coral
}

export function ScoreRing({ score, size = 168 }) {
  const radius = (size - 16) / 2;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (score / 100) * circumference;
  const color = colorForScore(score);

  return (
    <div className="relative" style={{ width: size, height: size }}>
      <svg width={size} height={size} className="-rotate-90">
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          stroke="#272E38"
          strokeWidth="12"
          fill="none"
        />
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          stroke={color}
          strokeWidth="12"
          fill="none"
          strokeLinecap="round"
          strokeDasharray={circumference}
          strokeDashoffset={offset}
          className="score-ring"
        />
      </svg>
      <div className="absolute inset-0 flex flex-col items-center justify-center">
        <span className="font-mono text-4xl font-semibold" style={{ color }}>
          {Math.round(score)}
        </span>
        <span className="text-xs text-ash uppercase tracking-wider">/ 100</span>
      </div>
    </div>
  );
}

const CATEGORY_LABELS = {
  technical_skills: "Technical Skills",
  experience_relevance: "Experience Relevance",
  tools_platforms: "Tools / Platforms",
  education_certifications: "Education / Certs",
  soft_skills: "Soft Skills",
};

export function CategoryScoreCard({ id, data }) {
  const color = colorForScore(data.score);
  return (
    <div className="bg-panel border border-line rounded-2xl p-5 flex flex-col gap-3">
      <div className="flex items-center justify-between">
        <h4 className="font-display text-sm font-semibold text-white">
          {CATEGORY_LABELS[id] || id}
        </h4>
        <span className="font-mono text-sm" style={{ color }}>
          {data.score}
        </span>
      </div>
      <div className="w-full h-1.5 bg-line rounded-full overflow-hidden">
        <div
          className="h-full rounded-full"
          style={{ width: `${Math.min(100, data.score)}%`, backgroundColor: color }}
        />
      </div>
      <p className="text-xs text-ash leading-relaxed">{data.explanation}</p>
    </div>
  );
}
