import { useEffect, useMemo, useState } from 'react';
import { api } from '../api';
import { rupee } from '../config/businessConfig';
const blank = { name: '', unit: 'kg', stock: 0, reorder_level: 0, price: 0, cost: 0 };
export default function InventoryPage({ refreshKey, notify }) {
  const [items,setItems]=useState([]);const [form,setForm]=useState(blank);const [query,setQuery]=useState('');const [filter,setFilter]=useState('all');
  const load=()=>api.getInventory().then(setItems).catch((e)=>notify?.(e.message,'error'));
  useEffect(()=>{load();},[refreshKey]);
  const low=items.filter(i=>i.low).length;
  const visible=useMemo(()=>items.filter(i=>(filter==='all'||(filter==='low'?i.low:!i.low))&&i.name.toLowerCase().includes(query.toLowerCase())),[items,filter,query]);
  const save=async(e)=>{e.preventDefault();try{await api.saveItem({...form,stock:+form.stock,reorder_level:+form.reorder_level,price:+form.price,cost:+form.cost});notify(`${form.name} saved.`,'success');setForm(blank);load();}catch(err){notify(err.message,'error')}};
  const set=(k)=>(e)=>setForm({...form,[k]:e.target.value});
  return <>
    <div className="section-title"><div><div className="eyebrow">Stockroom</div><h1>Inventory</h1><p>Keep products, quantities and prices in one place.</p></div><span className="date-label">{items.length} products tracked</span></div>
    <div className="mini-stats"><div className="mini-stat"><span>Total products</span><strong>{items.length}</strong></div><div className="mini-stat"><span>Need restocking</span><strong className={low?'neg':'pos'}>{low}</strong></div><div className="mini-stat"><span>Stock status</span><strong>{low?'Needs attention':'Looking good'}</strong></div></div>
    <section className="panel"><div className="panel-head"><h2 style={{margin:0}}>Product list</h2><span className="pill ok">{visible.length} shown</span></div><div className="toolbar"><input value={query} onChange={e=>setQuery(e.target.value)} placeholder="Search products…" aria-label="Search products"/><select style={{width:'auto'}} value={filter} onChange={e=>setFilter(e.target.value)} aria-label="Filter stock"><option value="all">All stock</option><option value="low">Low stock</option><option value="healthy">Healthy stock</option></select></div>
      <table><thead><tr><th>Product</th><th className="num">In stock</th><th className="num">Reorder at</th><th className="num">Selling price</th><th>Status</th></tr></thead><tbody>{visible.map(i=><tr key={i.id} onClick={()=>setForm({...i})} className="clickable"><td><strong>{i.name}</strong></td><td className="num">{i.stock} {i.unit}</td><td className="num">{i.reorder_level}</td><td className="num">{rupee(i.price)}</td><td><span className={i.low?'pill low':'pill ok'}>{i.low?'Restock':'In range'}</span></td></tr>)}</tbody></table>
      {!visible.length&&<p className="empty">{items.length?'No products match this search.':'No products yet. Add your first product below.'}</p>}
      <p className="hint" style={{color:'var(--muted)',marginTop:12}}>Tip: Select a product row to edit its details.</p>
    </section>
    <section className="panel"><div className="eyebrow">Product details</div><h2>{form.id?`Edit ${form.name}`:'Add a product'}</h2><form className="formgrid" onSubmit={save}><label>Product name<input required value={form.name} onChange={set('name')} placeholder="e.g. Basmati rice"/></label><label>Unit<input value={form.unit} onChange={set('unit')}/></label><label>Current stock<input type="number" min="0" step="any" value={form.stock} onChange={set('stock')}/></label><label>Restock level<input type="number" min="0" step="any" value={form.reorder_level} onChange={set('reorder_level')}/></label><label>Selling price (₹)<input type="number" min="0" step="any" value={form.price} onChange={set('price')}/></label><label>Buying price (₹)<input type="number" min="0" step="any" value={form.cost} onChange={set('cost')}/></label><button className="primary">{form.id?'Update product':'Save product'}</button>{form.id&&<button type="button" className="ghost" onClick={()=>setForm(blank)}>Cancel edit</button>}</form></section>
  </>;
}
