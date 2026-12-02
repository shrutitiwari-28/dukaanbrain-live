import KpiOverview from '../components/KpiOverview';
import SalesTrendChart from '../components/SalesTrendChart';
import ProactiveInsightsPanel from '../components/ProactiveInsightsPanel';
import AskDukaanBrain from '../components/AskDukaanBrain';
import { INTENT_LABELS, rupee } from '../config/businessConfig';

function DailyBriefing({ dashboard }) {
  const k = dashboard?.kpis || {};
  const insights = dashboard?.insights || [];
  const notes = [];
  if (Number(k.low_stock_count) > 0) notes.push(`${k.low_stock_count} product${k.low_stock_count === 1 ? '' : 's'} need a stock check.`);
  if (Number(k.credit_customers) > 0) notes.push(`${k.credit_customers} customer${k.credit_customers === 1 ? '' : 's'} have an outstanding Khata balance of ${rupee(k.outstanding_credit || 0)}.`);
  if (!notes.length && insights.length) notes.push(insights[0].detail || insights[0].title);
  if (!notes.length) notes.push('You are all caught up. Record your next sale to keep your business picture up to date.');
  return <section className="panel ai"><div className="eyebrow">Your business at a glance</div><div className="panel-head"><h2 style={{margin:0}}>A quick daily briefing</h2><span className="pill ok">Live data</span></div><p style={{color:'#58675d',margin:'0 0 12px',fontSize:'.86rem'}}>Here are a few things worth keeping an eye on.</p><ul className="insights">{notes.slice(0,3).map((n,i)=><li className="insight trend" key={i}><strong>{i===0?'Priority':i===1?'Keep in mind':'Also'}</strong><span>{n}</span></li>)}</ul></section>;
}

export default function DashboardPage({ dashboard, notify, onTabChange }) {
  if (!dashboard) return <p className="empty">Loading your business overview…</p>;
  return <>
    <div className="dashboard-intro"><div><div className="eyebrow">Your workspace</div><h1>Good to see you.</h1><p>Here’s what’s happening with your business today.</p></div><span className="date-label">{new Date().toLocaleDateString('en-IN',{weekday:'long',day:'numeric',month:'long',year:'numeric'})}</span></div>
    <KpiOverview kpis={dashboard.kpis} />
    <div className="grid-2"><SalesTrendChart trend={dashboard.trend} /><DailyBriefing dashboard={dashboard} /></div>
    <div className="grid-2"><AskDukaanBrain notify={notify} /><ProactiveInsightsPanel insights={dashboard.insights} /></div>
    <section className="panel"><div className="panel-head"><div><div className="eyebrow">Move things along</div><h2 style={{margin:0}}>Quick actions</h2></div></div><div className="quick-actions"><button onClick={()=>window.scrollTo({top:0,behavior:'smooth'})}>＋ Record a sale with voice</button><button onClick={()=>onTabChange('inventory')}>＋ Add inventory</button><button onClick={()=>onTabChange('khata')}>View customer Khata →</button><button onClick={()=>onTabChange('transactions')}>See transactions →</button></div></section>
    <section className="panel"><div className="panel-head"><h2 style={{margin:0}}>Recent activity</h2><button className="ghost" onClick={()=>onTabChange('transactions')}>View all</button></div>
      {dashboard.recent_transactions?.length ? <ul className="plain">{dashboard.recent_transactions.map((t)=><li key={t.id}><span>{INTENT_LABELS[t.type] || t.type}{t.customer_name ? ` · ${t.customer_name}` : ''}</span><strong>{rupee(t.total)}</strong></li>)}</ul> : <p className="empty">Your recent sales and expenses will appear here.</p>}
    </section>
  </>;
}
