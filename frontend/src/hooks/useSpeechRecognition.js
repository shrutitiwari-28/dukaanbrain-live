import { useCallback, useEffect, useRef, useState } from 'react';

const SR = typeof window !== 'undefined' ? window.SpeechRecognition || window.webkitSpeechRecognition : null;

export function useSpeechRecognition({ onFinal }) {
  const [listening, setListening] = useState(false);
  const [interim, setInterim] = useState('');
  const [error, setError] = useState('');
  const recRef = useRef(null);
  const finalRef = useRef(onFinal);
  finalRef.current = onFinal;

  const start = useCallback((lang) => {
    if (!SR) return setError('Voice input is not supported in this browser. Use Chrome, or type below.');
    setError('');
    const rec = new SR();
    rec.lang = lang;
    rec.interimResults = true;
    rec.onresult = (e) => {
      let text = '';
      for (const r of e.results) text += r[0].transcript;
      setInterim(text);
      if (e.results[e.results.length - 1].isFinal) finalRef.current?.(text.trim());
    };
    rec.onerror = (e) => setError(e.error === 'not-allowed' ? 'Microphone access is blocked. Allow it in the browser address bar.' : `Voice error: ${e.error}`);
    rec.onend = () => { setListening(false); setInterim(''); };
    recRef.current = rec;
    rec.start();
    setListening(true);
  }, []);

  const stop = useCallback(() => recRef.current?.stop(), []);
  useEffect(() => () => recRef.current?.abort(), []);
  return { supported: !!SR, listening, interim, error, start, stop };
}
