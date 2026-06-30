const PRIORITY_STYLES = {
  High: "bg-coral/15 text-coral border-coral/30",
  Medium: "bg-glow/15 text-glow border-glow/30",
  Low: "bg-ash/15 text-ash border-ash/30",
};

export default function SkillsTable({ present, partial, missing }) {
  return (
    <div className="bg-panel border border-line rounded-2xl p-6">
      <h3 className="font-display font-semibold mb-4">Skill Gap Analysis</h3>

      <div className="grid md:grid-cols-2 gap-6">
        <div>
          <p className="text-xs uppercase tracking-wider text-ash mb-2">
            Present ({present.length})
          </p>
          <div className="flex flex-wrap gap-2">
            {present.length ? (
              present.map((s) => (
                <span
                  key={s}
                  className="text-xs px-2.5 py-1 rounded-full bg-mint/15 text-mint border border-mint/30"
                >
                  {s}
                </span>
              ))
            ) : (
              <span className="text-xs text-ash">None detected</span>
            )}
          </div>

          {partial.length > 0 && (
            <>
              <p className="text-xs uppercase tracking-wider text-ash mt-4 mb-2">
                Partially Demonstrated ({partial.length})
              </p>
              <div className="flex flex-wrap gap-2">
                {partial.map((s) => (
                  <span
                    key={s}
                    className="text-xs px-2.5 py-1 rounded-full bg-glow/15 text-glow border border-glow/30"
                  >
                    {s}
                  </span>
                ))}
              </div>
            </>
          )}
        </div>

        <div>
          <p className="text-xs uppercase tracking-wider text-ash mb-2">
            Missing ({missing.length})
          </p>
          <div className="flex flex-col gap-2">
            {missing.length ? (
              missing.map((m) => (
                <div
                  key={m.skill}
                  className="flex items-start justify-between gap-3 bg-ink/40 border border-line rounded-xl px-3 py-2"
                >
                  <div>
                    <p className="text-sm text-white">{m.skill}</p>
                    <p className="text-xs text-ash">{m.why}</p>
                  </div>
                  <span
                    className={`text-[10px] font-mono uppercase shrink-0 px-2 py-1 rounded-full border ${PRIORITY_STYLES[m.priority]}`}
                  >
                    {m.priority}
                  </span>
                </div>
              ))
            ) : (
              <span className="text-xs text-ash">No missing required skills detected 🎉</span>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
