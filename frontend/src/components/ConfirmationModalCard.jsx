import { useEffect, useState } from 'react';
import { api } from '../api';
import { INTENT_LABELS, PAY_LABELS, rupee } from '../config/businessConfig';

export default function ConfirmationModalCard({ draft, onConfirm, onCancel, confirming }) {
  const [customer, setCustomer] = useState(draft.customer?.name || '');
  const [lines, setLines] = useState(() => (draft.items || []).map((l) => ({ ...l })));
  const [inventoryItems, setInventoryItems] = useState([]);
  const [mode, setMode] = useState(draft.payment_mode);
  const [amount, setAmount] = useState(draft.total || '');
  const [paid, setPaid] = useState(draft.paid || '');
  const [note, setNote] = useState(draft.note || '');
  const isLines = draft.intent === 'sale' || draft.intent === 'purchase';
  const total = lines.reduce((s, l) => s + (Number(l.quantity) || 0) * (Number(l.unit_price) || 0), 0);

  useEffect(() => {
    if (!isLines) return;
    let active = true;
    api.getInventory().then((items) => { if (active) setInventoryItems(items); }).catch(() => {});
    return () => { active = false; };
  }, [isLines]);

  const editLine = (i, patch) => setLines((prev) => prev.map((l, j) => (j === i ? { ...l, ...patch } : l)));
  const removeLine = (i) => setLines((prev) => prev.filter((_, j) => j !== i));
  const addLine = () => setLines((prev) => [...prev, { name: '', item_id: null, quantity: 1, unit: 'piece', unit_price: '' }]);

  const handleNameChange = (i, value) => {
    const match = inventoryItems.find((item) => item.name.toLowerCase() === value.trim().toLowerCase());
    if (match) {
      const defaultPrice = draft.intent === 'purchase' ? match.cost : match.price;
      editLine(i, {
        name: match.name,
        item_id: match.id,
        unit: match.unit,
        unit_price: lines[i].unit_price || defaultPrice,
      });
    } else {
      editLine(i, { name: value, item_id: null });
    }
  };

  const submit = () => {
    const payload = { intent: draft.intent, customer_name: customer || null, customer_id: customer === draft.customer?.name ? draft.customer?.id : null,
      payment_mode: mode, note, category: draft.category, transcript: draft.transcript };
    if (isLines) {
      payload.items = lines.map((l) => ({ name: l.name, item_id: l.item_id, quantity: Number(l.quantity), unit: l.unit, unit_price: Number(l.unit_price) }));
      if (mode === 'partial') payload.amount_paid = Number(paid);
    } else payload.total_amount = Number(amount);
    onConfirm(payload);
  };

  return (
    <div className="overlay" role="dialog" aria-modal="true" aria-label="Confirm transaction">
      <div className="modal">
        <h2>Check before saving: {INTENT_LABELS[draft.intent] || draft.intent}</h2>
        {draft.transcript && <p className="heard">Heard: “{draft.transcript}”</p>}
        {draft.errors.map((e) => <p key={e} className="msg error">{e}</p>)}
        {draft.warnings.map((w) => <p key={w} className="msg warn">{w}</p>)}

        {draft.intent !== 'expense' && (
          <label>Customer{draft.customer && !draft.customer.is_new ? ` (owes ${rupee(draft.customer.balance)})` : ''}
            <input value={customer} onChange={(e) => setCustomer(e.target.value)} placeholder={draft.intent === 'sale' ? 'Walk-in (leave empty)' : 'Name'} />
          </label>
        )}
        {isLines ? (
          <div className="lines">
            <datalist id="inventory-products">
              {inventoryItems.map((it) => (
                <option key={it.id} value={it.name}>{`${it.unit} · ${rupee(draft.intent === 'purchase' ? it.cost : it.price)}`}</option>
              ))}
            </datalist>
            {lines.length === 0 && <p className="empty">No items yet. Click “+ Add item” below.</p>}
            {lines.map((l, i) => (
              <div className="line" key={i}>
                <input
                  aria-label="Product"
                  list="inventory-products"
                  placeholder="Product name"
                  value={l.name}
                  onChange={(e) => handleNameChange(i, e.target.value)}
                />
                <input aria-label="Quantity" type="number" min="0" step="any" value={l.quantity} onChange={(e) => editLine(i, { quantity: e.target.value })} />
                <span>{l.unit}</span>
                <input aria-label="Price per unit" type="number" min="0" step="any" placeholder="₹" value={l.unit_price} onChange={(e) => editLine(i, { unit_price: e.target.value })} />
                <strong>{rupee((Number(l.quantity) || 0) * (Number(l.unit_price) || 0))}</strong>
                <button
                  type="button"
                  className="remove-line"
                  aria-label={`Remove ${l.name || 'item'}`}
                  title="Remove item"
                  onClick={() => removeLine(i)}
                >
                  ×
                </button>
              </div>
            ))}
            <button type="button" className="ghost add-line" onClick={addLine}>+ Add item</button>
            <div className="line total"><span>Total</span><strong>{rupee(total)}</strong></div>
          </div>
        ) : (
          <label>Amount (₹)<input type="number" min="0" step="any" value={amount} onChange={(e) => setAmount(e.target.value)} /></label>
        )}
        {draft.intent === 'sale' && (
          <>
            <label>Payment
              <select value={mode} onChange={(e) => setMode(e.target.value)}>
                {Object.entries(PAY_LABELS).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
              </select>
            </label>
            {mode === 'partial' && <label>Amount paid now (₹)<input type="number" value={paid} onChange={(e) => setPaid(e.target.value)} /></label>}
          </>
        )}
        <label>Note<input value={note} onChange={(e) => setNote(e.target.value)} /></label>
        <div className="modal-actions">
          <button className="ghost" onClick={onCancel} disabled={confirming}>Discard</button>
          <button className="primary" onClick={submit} disabled={confirming}>{confirming ? 'Saving…' : 'Confirm and save'}</button>
        </div>
      </div>
    </div>
  );
}
