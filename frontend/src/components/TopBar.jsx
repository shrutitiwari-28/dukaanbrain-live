import { LANGUAGES } from '../config/businessConfig';

const TABS = [['dashboard', 'Overview'], ['khata', 'Khata'], ['inventory', 'Inventory'], ['transactions', 'Transactions']];

export default function TopBar({ business, profiles, activeTab, onTabChange, language, onLanguageChange, onBusinessTypeChange, health }) {
  return (
    <header className="topbar">
      <div className="brand">
        <span className="logo" aria-hidden="true">द</span>
        <div><strong>dukaan<span style={{color:'#236b4b'}}>brain</span></strong><small>Business, made simpler</small></div>
      </div>
      <nav className="tabs" aria-label="Main navigation">
        {TABS.map(([id, label]) => <button key={id} className={activeTab === id ? 'tab active' : 'tab'} onClick={() => onTabChange(id)}>{label}</button>)}
      </nav>
      <div className="controls">
        <select aria-label="Language" value={language} onChange={(e) => onLanguageChange(e.target.value)}>
          {LANGUAGES.map((l) => <option key={l.code} value={l.code}>{l.label}</option>)}
        </select>
        <select aria-label="Business type" value={business?.business_type || 'kirana'} onChange={(e) => onBusinessTypeChange(e.target.value)}>
          {Object.entries(profiles || {}).map(([k, p]) => <option key={k} value={k}>{p.label}</option>)}
        </select>
        <span className={health ? 'status ok' : 'status off'} title={health ? `Storage: ${health.storage}` : 'Server offline'}>{health ? (health.gemini ? 'AI connected' : 'Basic mode') : 'Offline'}</span>
      </div>
    </header>
  );
}
