import { Component, lazy, memo, Suspense, useCallback, useState } from 'react';
import { story, setUI, useUI, resetStory } from './lib/store';
import { detectTier, hasWebGL, prefersReducedMotion } from './lib/device';
import ScrollDriver from './ui/ScrollDriver';
import Loader from './ui/Loader';
import Intro from './ui/Intro';
import Hud from './ui/Hud';
import ChapterText from './ui/ChapterText';
import CaseCard from './ui/CaseCard';
import Achievement from './ui/Achievement';
import Panel from './ui/Panel';
import ContactCard from './ui/ContactCard';
import StaticSite from './ui/StaticSite';
import Credits from './ui/Credits';
import Recruiter from './ui/Recruiter';
import { readRoute } from './lib/routes';

const Experience = memo(lazy(() => import('./scene/Experience')));
const AICity = lazy(() => import('./city/AICity'));

class StageBoundary extends Component {
  state = { failed: false };
  static getDerivedStateFromError() {
    return { failed: true };
  }
  componentDidCatch(error) {
    console.error('3D scene failed, showing the lite version:', error);
    this.props.onFail?.(error?.message || 'The 3D scene crashed');
  }
  render() {
    return this.state.failed ? null : this.props.children;
  }
}

function pickInitialMode() {
  const route = readRoute(window.location.pathname);
  if (route.type === 'credits') return { mode: 'credits' };
  if (route.type !== 'home') return { mode: 'static', reason: 'chosen' };
  const view = new URLSearchParams(window.location.search).get('view');
  if (view === 'professional' || view === 'recruiter') return { mode: 'professional' };
  if (view === 'city') {
    if (!hasWebGL()) return { mode: 'static', reason: 'webgl' };
    return { mode: 'city' };
  }
  if (view === 'lite') return { mode: 'static', reason: 'chosen' };
  if (prefersReducedMotion()) return { mode: 'static', reason: 'motion' };
  if (!hasWebGL()) return { mode: 'static', reason: 'webgl' };
  return { mode: '3d', reason: null };
}

function setLiteUrl(lite) {
  const url = new URL(window.location.href);
  if (lite) url.searchParams.set('view', 'lite');
  else {
    url.searchParams.delete('view');
    url.hash = '';
    url.pathname = import.meta.env.BASE_URL;
  }
  window.history.replaceState(window.history.state, '', url);
}

export default function App() {
  const [{ mode, reason }, setMode] = useState(() => {
    story.tier = detectTier();
    return pickInitialMode();
  });
  const chapter = useUI((s) => s.chapter);
  const entered = useUI((s) => s.entered);

  const fail = useCallback(() => setMode((cur) => (cur.mode === 'static' ? cur : { mode: 'static', reason: 'failed' })), []);
  const enter3d = useCallback(() => {
    if (!hasWebGL()) return;
    setLiteUrl(false);
    resetStory();
    window.scrollTo(0, 0);
    setMode({ mode: '3d', reason: null });
  }, []);
  const goStatic = useCallback(() => {
    setUI({ ready: false, entered: false, panel: null });
    story.entered = false;
    setLiteUrl(true);
    window.scrollTo(0, 0);
    setMode({ mode: 'static', reason: 'chosen' });
  }, []);

  if (mode === 'credits') return <Credits />;
  if (mode === 'professional') return <Recruiter />;
  if (mode === 'city') return (
    <StageBoundary onFail={fail}>
      <Suspense fallback={<p role="status" style={{ padding: '2rem' }}>Loading AI City…</p>}>
        <AICity />
      </Suspense>
    </StageBoundary>
  );
  if (mode === 'static') {
    const route = readRoute(window.location.pathname);
    return <StaticSite reason={reason} projectId={route.id} onEnter3d={reason !== 'webgl' ? enter3d : null} />;
  }

  return (
    <div className="app" data-chapter={chapter} data-entered={entered}>
      <section className="stage-region" aria-label="3D world">
        <StageBoundary onFail={fail}>
          <Suspense fallback={null}>
            <Experience onFail={fail} />
          </Suspense>
        </StageBoundary>
      </section>
      <ScrollDriver />
      <ChapterText />
      <CaseCard />
      <Achievement />
      <ContactCard />
      <Panel />
      <Hud onLite={goStatic} />
      <Intro onLite={goStatic} />
      <Loader onSkipToLite={goStatic} />
    </div>
  );
}
