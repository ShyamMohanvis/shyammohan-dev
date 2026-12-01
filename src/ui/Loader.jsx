import { useEffect, useState, useMemo } from 'react';
import { useProgress } from '@react-three/drei';
import { useUI, setUI } from '../lib/store';

// Premium AAA-inspired cinematic loader with phased status and instant entry.
export default function Loader({ onSkipToLite }) {
  const ready = useUI((s) => s.ready);
  const { progress, active, loaded, total } = useProgress();
  const [gone, setGone] = useState(false);

  useEffect(() => {
    if (ready) {
      const t = setTimeout(() => setGone(true), 600);
      return () => clearTimeout(t);
    }
  }, [ready]);

  // Safety fallback: if WebGL takes >5.5s, auto-dismiss the curtain so the user is never locked out
  useEffect(() => {
    const fallback = setTimeout(() => {
      setUI({ ready: true });
      setGone(true);
    }, 5500);
    return () => clearTimeout(fallback);
  }, []);

  const pct = ready ? 100 : Math.min(99, Math.round(progress));

  const phaseLabel = useMemo(() => {
    if (ready || pct >= 100) return 'Systems Initialized · World Ready';
    if (pct < 25) return 'Calibrating WebGL Engine & Canvas Pipeline…';
    if (pct < 55) return 'Compiling PBR Shaders & AgX Color Grade…';
    if (pct < 85) return 'Streaming Digital Human & 3D Environments…';
    return 'Finalizing Atmosphere, Lighting & Camera Rigs…';
  }, [pct, ready]);

  if (gone) return null;

  return (
    <div
      className={`loader${ready ? ' loader--done' : ''}`}
      role="status"
      aria-live="polite"
      aria-label="Loading interactive 3D experience"
    >
      <div className="loader__content">
        <div className="loader__badge" aria-hidden="true">
          <span className="loader__badge-dot" />
          <span className="loader__badge-text">AAA CINEMATIC PORTFOLIO</span>
        </div>

        <div className="loader__brand">
          <span className="loader__brand-main">SHYAM</span>
          <span className="loader__brand-sub">MOHAN VISHWAKARMA</span>
        </div>

        <div className="loader__meter" aria-hidden="true">
          <div className="loader__track">
            <div
              className="loader__fill"
              style={{ width: `${pct}%` }}
            />
          </div>
          <div className="loader__meta">
            <span className="loader__phase">{phaseLabel}</span>
            <span className="loader__pct">{pct}%</span>
          </div>
        </div>

        <div className="loader__footer">
          <span className="loader__hint">
            <kbd>Scroll</kbd> or <kbd>Drag</kbd> to explore · Click glowing objects
          </span>
          {onSkipToLite && (
            <button
              type="button"
              className="loader__skip"
              onClick={onSkipToLite}
            >
              Switch to Fast 2D Lite Mode →
            </button>
          )}
        </div>
      </div>
    </div>
  );
}
