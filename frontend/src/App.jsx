import { useCallback, useEffect, useState } from 'react';
import { api } from './api';
import TopBar from './components/TopBar';
import VoiceCommandBar from './components/VoiceCommandBar';
import ConfirmationModalCard from './components/ConfirmationModalCard';
import DashboardPage from './pages/DashboardPage';
import KhataPage from './pages/KhataPage';
import InventoryPage from './pages/InventoryPage';
import TransactionsPage from './pages/TransactionsPage';

export default function App() {
  const [dashboard, setDashboard] = useState(null);
  const [profiles, setProfiles] = useState({});
  const [health, setHealth] = useState(null);
  const [activeTab, setActiveTab] = useState('dashboard');
  const [language, setLanguage] = useState('en-IN');
  const [pendingDraft, setPendingDraft] = useState(null);
  const [interpreting, setInterpreting] = useState(false);
  const [billScanning, setBillScanning] = useState(false);
  const [confirming, setConfirming] = useState(false);
  const [refreshKey, setRefreshKey] = useState(0);
  const [toast, setToast] = useState(null);

  const notify = useCallback((message, type = 'info') => {
    setToast({ message, type });
    setTimeout(() => setToast(null), 5000);
  }, []);

  const loadAllData = useCallback(async () => {
    try {
      const [dash, prof, h] = await Promise.all([api.getDashboard(), api.getProfiles(), api.health()]);
      setDashboard(dash); setProfiles(prof); setHealth(h);
      setRefreshKey((k) => k + 1);
    } catch (err) {
      setHealth(null);
      notify(err.message, 'error');
    }
  }, [notify]);

  useEffect(() => { loadAllData(); }, [loadAllData]);

  const handleInterpret = async (transcript, langHint = language) => {
    setInterpreting(true);
    try {
      const draft = await api.interpretVoice(transcript, langHint);
      if (draft.intent === 'question') {
        notify('That looks like a question. Try Ask DukaanBrain on the dashboard.', 'info');
        setActiveTab('dashboard');
        setPendingDraft(null);
      } else {
        setPendingDraft(draft);
      }
    } catch (err) {
      notify(err.message, 'error');
    } finally {
      setInterpreting(false);
    }
  };

  const handleScanBill = async (file) => {
    setBillScanning(true);
    try {
      const res = await api.scanBillImage(file);
      setPendingDraft(res.draft);
      notify('Bill scanned. Check each line before saving.', 'success');
    } catch (err) {
      notify(err.message, 'error');
    } finally {
      setBillScanning(false);
    }
  };

  const handleConfirmDraft = async (confirmedPayload) => {
    setConfirming(true);
    try {
      await api.confirmTransaction(confirmedPayload);
      setPendingDraft(null);
      notify('Saved. Stock and Khata are updated.', 'success');
      await loadAllData();
    } catch (err) {
      notify(err.message, 'error');
    } finally {
      setConfirming(false);
    }
  };

  const handleBusinessTypeChange = async (businessType) => {
    try {
      await api.updateBusiness({ business_type: businessType });
      notify(`Switched to ${profiles[businessType]?.label || businessType}.`, 'success');
      await loadAllData();
    } catch (err) {
      notify(err.message, 'error');
    }
  };

  const reviewRepayment = (customer, amount) =>
    handleInterpret(`${customer.name} paid back ₹${amount}`, language);

  return (
    <div className="app-shell">
      <TopBar business={dashboard?.business} profiles={profiles} activeTab={activeTab} onTabChange={setActiveTab}
        language={language} onLanguageChange={setLanguage} onBusinessTypeChange={handleBusinessTypeChange} health={health} />
      <main className="main-container">
        <VoiceCommandBar businessName={dashboard?.business?.name || 'Sharma Kirana & General Store'} language={language}
          onInterpret={handleInterpret} onScanBill={handleScanBill} loading={interpreting || billScanning} />
        {activeTab === 'dashboard' && <DashboardPage dashboard={dashboard} notify={notify} onTabChange={setActiveTab} />}
        {activeTab === 'khata' && <KhataPage refreshKey={refreshKey} onRepay={reviewRepayment} />}
        {activeTab === 'inventory' && <InventoryPage refreshKey={refreshKey} notify={notify} />}
        {activeTab === 'transactions' && <TransactionsPage refreshKey={refreshKey} />}
      </main>
      {pendingDraft && (
        <ConfirmationModalCard draft={pendingDraft} onConfirm={handleConfirmDraft} onCancel={() => setPendingDraft(null)} confirming={confirming} />
      )}
      {toast && <div className={`toast ${toast.type}`} role="status">{toast.message}</div>}
    </div>
  );
}
