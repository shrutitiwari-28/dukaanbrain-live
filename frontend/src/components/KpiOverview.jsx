import { rupee } from '../config/businessConfig';

export default function KpiOverview({ kpis }) {
  if (!kpis) return null;
  return (
    <section className="kpis" aria-label="Business summary">
      <div className="kpi hero"><span>Outstanding Khata</span><strong>{rupee(kpis.outstanding_credit)}</strong><small>from {kpis.credit_customers} customers</small></div>
      <div className="kpi"><span>Sales today</span><strong>{rupee(kpis.sales_today)}</strong><small>{kpis.transactions_today} entries</small></div>
      <div className="kpi"><span>Sales, 7 days</span><strong>{rupee(kpis.sales_week)}</strong><small>Expenses {rupee(kpis.expenses_week)}</small></div>
      <div className="kpi"><span>Estimated profit, 7 days</span><strong className={kpis.est_profit_week < 0 ? 'neg' : 'pos'}>{rupee(kpis.est_profit_week)}</strong><small>Sales − stock cost − expenses</small></div>
      <div className="kpi"><span>Low stock</span><strong className={kpis.low_stock_count ? 'neg' : 'pos'}>{kpis.low_stock_count}</strong><small>items at or below reorder level</small></div>
    </section>
  );
}
