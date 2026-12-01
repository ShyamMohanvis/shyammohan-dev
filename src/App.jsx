import { Component, lazy, Suspense, useCallback, useState } from 'react';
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

const Experience = lazy(() => import('./scene/Experience'));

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
  if (!hasWebGL()) return { mode: 'static', reason: 'webgl' };
  if (prefersReducedMotion()) return { mode: 'static', reason: 'motion' };
  return { mode: '3d', reason: null };
}

export default function App() {
  const [{ mode, reason }, setMode] = useState(() => {
    story.tier = detectTier();
    return pickInitialMode();
  });
  const chapter = useUI((s) => s.chapter);
  const entered = useUI((s) => s.entered);

  const fail = useCallback(() => setMode((cur) => (cur.mode === 'static' ? cur : { mode: 'static', reason: 'webgl' })), []);
  const enter3d = useCallback(() => {
    if (!hasWebGL()) return;
    resetStory();
    setMode({ mode: '3d', reason: null });
  }, []);
  const goStatic = useCallback(() => {
    setUI({ ready: false, entered: false, panel: null });
    story.entered = false;
    setMode({ mode: 'static', reason: 'chosen' });
  }, []);

  if (mode === 'static') {
    return <StaticSite reason={reason} onEnter3d={hasWebGL() ? enter3d : null} />;
  }

  return (
    <div className="app" data-chapter={chapter} data-entered={entered}>
      <StageBoundary onFail={fail}>
        <Suspense fallback={null}>
          <Experience onFail={fail} />
        </Suspense>
      </StageBoundary>
      <ScrollDriver />
      <ChapterText />
      <CaseCard />
      <Achievement />
      <ContactCard />
      <Panel />
      <Hud onLite={goStatic} />
      <Intro onLite={goStatic} />
      <Loader />
    </div>
  );
}
