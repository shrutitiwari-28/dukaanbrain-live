export default function ProactiveInsightsPanel({ insights = [] }) {
  return (
    <section className="panel">
      <h2>Needs your attention</h2>
      {insights.length === 0 && <p className="empty">Nothing urgent. Record a sale to see insights here.</p>}
      <ul className="insights">
        {insights.map((i, n) => (
          <li key={n} className={`insight ${i.kind}`}>
            <strong>{i.title}</strong>
            <span>{i.detail}</span>
          </li>
        ))}
      </ul>
    </section>
  );
}
