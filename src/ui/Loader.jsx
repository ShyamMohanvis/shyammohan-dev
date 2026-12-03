import { useEffect, useState } from 'react';
import { useUI } from '../lib/store';

export default function Loader({ onSkipToLite }) {
  const ready = useUI((s) => s.ready);
  const [gone, setGone] = useState(false);
  const [slow, setSlow] = useState(false);

  useEffect(() => {
    if (ready) {
      const fade = setTimeout(() => setGone(true), 650);
      return () => clearTimeout(fade);
    }
    const timer = setTimeout(() => setSlow(true), 5000);
    return () => clearTimeout(timer);
  }, [ready]);

  if (gone) return null;
  return (
    <div className={`loader${ready ? ' loader--done' : ''}`} inert={ready}>
      <div className="loader__content">
        <span className="loader__brand-main">SHYAM</span>
        <p role="status" className="loader__phase">
          {ready ? 'The 3D world is ready.' : slow ? 'The 3D world is taking longer to load.' : 'Loading the 3D world…'}
        </p>
        <button type="button" className="loader__skip" onClick={onSkipToLite}>Open Lite portfolio</button>
      </div>
    </div>
  );
}
