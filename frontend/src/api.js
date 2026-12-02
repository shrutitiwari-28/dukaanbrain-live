const BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000';

async function request(path, options = {}) {
  let res;
  try {
    res = await fetch(`${BASE}${path}`, options);
  } catch {
    throw new Error('Cannot reach the DukaanBrain server. Start the backend with "python run.py".');
  }
  const body = await res.json().catch(() => ({}));
  if (!res.ok) {
    const d = body.detail;
    throw new Error(Array.isArray(d) ? d.join(' ') : d || `Request failed (${res.status})`);
  }
  return body;
}
const json = (method, data) => ({ method, headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data) });

export const api = {
  health: () => request('/health'),
  getDashboard: () => request('/dashboard'),
  getProfiles: () => request('/business/profiles'),
  updateBusiness: (data) => request('/business', json('PUT', data)),
  interpretVoice: (transcript, language) => request('/ai/interpret', json('POST', { transcript, language })),
  scanBillImage: (file) => {
    const form = new FormData();
    form.append('file', file);
    return request('/ai/scan-bill', { method: 'POST', body: form });
  },
  confirmTransaction: (payload) => request('/ai/confirm', json('POST', payload)),
  askQuestion: (question) => request('/ai/ask', json('POST', { question })),
  getInventory: () => request('/inventory'),
  saveItem: (item) => request('/inventory', json('POST', item)),
  getKhata: () => request('/khata'),
  getTransactions: () => request('/transactions'),
};
