export function hasWebGL() {
  try {
    const c = document.createElement('canvas');
    return Boolean(c.getContext('webgl2') || c.getContext('webgl'));
  } catch {
    return false;
  }
}

export const prefersReducedMotion = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches;

// 'low' on phones and small tablets: no shadows, fewer instances, dpr 1.
export function detectTier() {
  if (typeof window === 'undefined') return 'high';
  // `?tier=high|low` forces a quality tier (QA of both render paths on any machine).
  const forced = typeof window.location !== 'undefined' ? new URLSearchParams(window.location.search).get('tier') : null;
  if (forced === 'high' || forced === 'low') return forced;
  const coarse = typeof window.matchMedia === 'function' ? window.matchMedia('(pointer: coarse)').matches : false;
  const small = typeof window.innerWidth === 'number' ? window.innerWidth < 820 : false;
  const cores = typeof navigator !== 'undefined' ? navigator.hardwareConcurrency || 4 : 4;
  return coarse || small || cores <= 2 ? 'low' : 'high';
}
