export function hasWebGL() {
  try {
    const c = document.createElement('canvas');
    const context = c.getContext('webgl2');
    context?.getExtension('WEBGL_lose_context')?.loseContext();
    return Boolean(context);
  } catch {
    return false;
  }
}

export const prefersReducedMotion = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches;

export function detectTier() {
  if (typeof window === 'undefined') return 'high';
  // A query override makes each profile testable on the same machine.
  const forced = typeof window.location !== 'undefined' ? new URLSearchParams(window.location.search).get('tier') : null;
  if (['high', 'balanced', 'low'].includes(forced)) return forced;
  const coarse = typeof window.matchMedia === 'function' ? window.matchMedia('(pointer: coarse)').matches : false;
  const small = typeof window.innerWidth === 'number' ? window.innerWidth < 820 : false;
  if (coarse || small) return 'low';
  const cores = navigator.hardwareConcurrency || 4;
  const memory = navigator.deviceMemory || 8;
  return cores <= 4 || memory <= 4 ? 'balanced' : 'high';
}
