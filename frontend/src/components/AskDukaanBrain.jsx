import { useState } from 'react';
import { api } from '../api';
import { SAMPLE_QUESTIONS } from '../config/businessConfig';

export default function AskDukaanBrain({ notify }) {
  const [q, setQ] = useState('');
  const [answer, setAnswer] = useState('');
  const [busy, setBusy] = useState(false);

  const ask = async (question) => {
    if (!question.trim()) return;
    setBusy(true);
    try { setAnswer((await api.askQuestion(question)).answer); }
    catch (e) { notify(e.message, 'error'); }
    finally { setBusy(false); }
  };

  return (
    <section className="panel ai">
      <div className="eyebrow">Your shop assistant</div><h2>Ask DukaanBrain</h2>
      <p style={{color:"var(--muted)",fontSize:".82rem",marginTop:"-7px"}}>Get answers from your business records. Ask naturally in your preferred language.</p>
      <form onSubmit={(e) => { e.preventDefault(); ask(q); }} className="typebox">
        <input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Ask in Hindi, Marathi or English" aria-label="Question" />
        <button className="primary" disabled={busy || !q.trim()}>{busy ? 'Thinking…' : 'Ask'}</button>
      </form>
      <div className="chips">{SAMPLE_QUESTIONS.map((s) => <button key={s} className="chip" onClick={() => { setQ(s); ask(s); }}>{s}</button>)}</div>
      {answer && <p className="answer">{answer}</p>}
    </section>
  );
}
