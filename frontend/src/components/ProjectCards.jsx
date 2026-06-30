const DIFFICULTY_COLOR = {
  Beginner: "text-mint",
  Intermediate: "text-glow",
  Advanced: "text-coral",
};

export default function ProjectCards({ projects }) {
  if (!projects?.length) return null;
  return (
    <div>
      <h3 className="font-display font-semibold mb-4">Suggested Portfolio Projects</h3>
      <div className="grid md:grid-cols-2 gap-4">
        {projects.map((p, i) => (
          <div
            key={i}
            className="bg-panel border border-line rounded-2xl p-5 flex flex-col gap-3 hover:border-glow/40 transition-colors"
          >
            <div className="flex items-start justify-between gap-2">
              <h4 className="font-display text-sm font-semibold">{p.title}</h4>
              <span
                className={`text-[10px] font-mono uppercase shrink-0 ${DIFFICULTY_COLOR[p.difficulty] || "text-ash"}`}
              >
                {p.difficulty}
              </span>
            </div>
            <p className="text-xs text-ash leading-relaxed">{p.description}</p>
            <div className="flex flex-wrap gap-1.5">
              {(p.tech_stack || []).map((t) => (
                <span
                  key={t}
                  className="text-[10px] px-2 py-0.5 rounded-full bg-ink/60 border border-line text-ash"
                >
                  {t}
                </span>
              ))}
            </div>
            <div className="flex items-center justify-between text-xs text-ash mt-1">
              <span>⏱ {p.estimated_time}</span>
            </div>
            <div className="border-t border-line pt-3 mt-1">
              <p className="text-[10px] uppercase tracking-wider text-glow mb-1">
                CV Bullet After Completion
              </p>
              <p className="text-xs text-white italic">"{p.cv_bullet}"</p>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
