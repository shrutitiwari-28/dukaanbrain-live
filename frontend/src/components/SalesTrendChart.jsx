import { rupee } from '../config/businessConfig';

export default function SalesTrendChart({ trend = [] }) {
  const max = Math.max(1, ...trend.map((d) => Math.max(d.sales, d.expenses)));
  const W = 560, H = 190, pad = 28, bw = (W - pad * 2) / Math.max(trend.length, 1);
  return (
    <section className="panel">
      <h2>Last 7 days</h2>
      <svg viewBox={`0 0 ${W} ${H + 24}`} role="img" aria-label="Daily sales and expenses" className="chart">
        {trend.map((d, i) => {
          const x = pad + i * bw, h = (d.sales / max) * H, eh = (d.expenses / max) * H;
          return (
            <g key={d.date}>
              <title>{`${d.label}: sales ${rupee(d.sales)}, expenses ${rupee(d.expenses)}`}</title>
              <rect x={x + bw * 0.15} y={H - h} width={bw * 0.45} height={h} rx="4" fill="var(--saffron)" />
              <rect x={x + bw * 0.62} y={H - eh} width={bw * 0.2} height={eh} rx="3" fill="var(--slate-soft)" />
              <text x={x + bw / 2} y={H + 16} textAnchor="middle" fontSize="12" fill="var(--muted)">{d.label}</text>
            </g>
          );
        })}
      </svg>
      <p className="legend"><i className="dot s" /> Sales <i className="dot e" /> Expenses</p>
    </section>
  );
}
