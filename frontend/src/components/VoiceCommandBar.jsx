import { useRef, useState } from 'react';
import { SAMPLE_COMMANDS } from '../config/businessConfig';
import { useSpeechRecognition } from '../hooks/useSpeechRecognition';

export default function VoiceCommandBar({ businessName, language, onInterpret, onScanBill, loading }) {
  const [text, setText] = useState('');
  const fileRef = useRef(null);
  const { supported, listening, interim, error, start, stop } = useSpeechRecognition({
    onFinal: (t) => { setText(t); if (t) onInterpret(t, language); },
  });
  const submit = (e) => { e.preventDefault(); if (text.trim()) onInterpret(text.trim(), language); };

  return (
    <section className="voicebar" aria-label="Voice assistant">
      <div className="voice-head">
        <div>
          <h1>{businessName}</h1>
          <p>Say what happened in the shop. Nothing is saved until you confirm.</p>
        </div>
        <div className="voice-actions">
          <button className={listening ? 'mic live' : 'mic'} onClick={() => (listening ? stop() : start(language))}
            disabled={loading} aria-pressed={listening}>
            {listening ? 'Listening… tap to stop' : 'Tap and speak'}
          </button>
          <input ref={fileRef} type="file" accept="image/*" hidden onChange={(e) => { if (e.target.files[0]) onScanBill(e.target.files[0]); e.target.value = ''; }} />
          <button className="ghost" onClick={() => fileRef.current.click()} disabled={loading}>Scan a bill</button>
        </div>
      </div>
      <form className="typebox" onSubmit={submit}>
        <input value={listening ? interim : text} onChange={(e) => setText(e.target.value)}
          placeholder="Or type: Ramesh bought 2 kg rice for ₹120 on credit" aria-label="Instruction" />
        <button className="primary" disabled={loading || !text.trim()}>{loading ? 'Reading…' : 'Review'}</button>
      </form>
      {!supported && <p className="hint">This browser has no voice input; typing works the same.</p>}
      {error && <p className="hint warn">{error}</p>}
      <div className="chips">
        {(SAMPLE_COMMANDS[language] || []).map((s) => <button key={s} className="chip" onClick={() => { setText(s); onInterpret(s, language); }}>{s}</button>)}
      </div>
    </section>
  );
}
