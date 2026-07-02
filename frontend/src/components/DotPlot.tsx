export function DotPlot({ prices, median }: { prices: number[]; median: number | null }) {
  if (prices.length < 2 || median == null) return null;
  const min = Math.min(...prices);
  const max = Math.max(...prices);
  const span = max - min || 1;
  const x = (p: number) => 6 + ((p - min) / span) * 88; // percent, 6..94
  const cls = (p: number) => {
    const r = p / median;
    if (r >= 1.5) return "high";
    if (r <= 0.67) return "low";
    return "typical";
  };
  return (
    <svg className="dotplot" viewBox="0 0 100 20" preserveAspectRatio="none" aria-hidden="true">
      <line className="dot-axis" x1="2" y1="14" x2="98" y2="14" />
      <line className="dot-median-line" x1={x(median)} y1="2" x2={x(median)} y2="18" />
      {prices.map((p, i) => (
        <circle key={i} className={`dot ${cls(p)}`} cx={x(p)} cy="14" r="2.4" />
      ))}
    </svg>
  );
}
