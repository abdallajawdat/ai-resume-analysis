export default function BulletList({ bullets }) {
  if (!bullets?.length) return null;
  return (
    <div className="bg-panel border border-line rounded-2xl p-6">
      <h3 className="font-display font-semibold mb-4">CV Bullet Rewrites</h3>
      <div className="flex flex-col gap-4">
        {bullets.map((b, i) => (
          <div key={i} className="border border-line rounded-xl overflow-hidden">
            <div className="px-4 py-3 bg-ink/40 border-b border-line">
              <p className="text-[10px] uppercase tracking-wider text-ash mb-1">Original</p>
              <p className="text-sm text-ash line-through decoration-coral/50">{b.original}</p>
            </div>
            <div className="px-4 py-3">
              <p className="text-[10px] uppercase tracking-wider text-mint mb-1">Improved</p>
              <p className="text-sm text-white">{b.improved}</p>
              <p className="text-xs text-ash mt-2 italic">{b.why}</p>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
