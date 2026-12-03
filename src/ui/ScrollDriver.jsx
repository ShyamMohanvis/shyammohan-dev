import { useEffect, useRef } from 'react';
import { useGSAP } from '@gsap/react';
import { maxScroll, ScrollTrigger, setScrollLocked } from '../lib/scroll';
import { closePanel, story, useUI } from '../lib/store';

// Owns the page's scroll height and turns scroll position into
// `story.target`. This is the only place scroll is read.
export default function ScrollDriver() {
  const scroller = useRef(null);
  const entered = useUI((s) => s.entered);

  useGSAP(
    () => {
      let scrollRange = maxScroll();
      const trigger = ScrollTrigger.create({
        trigger: scroller.current,
        start: 'top top',
        end: 'bottom bottom',
        onUpdate: (self) => {
          if (maxScroll() === scrollRange) story.target = self.progress;
        },
        onRefresh: (self) => {
          const nextRange = maxScroll();
          if (scrollRange === nextRange) return;
          scrollRange = nextRange;
          if (story.entered) {
            window.scrollTo({ top: Math.round(story.target * scrollRange), behavior: 'instant' });
            self.update();
          }
        },
      });
      return () => trigger.kill();
    },
    { scope: scroller },
  );

  useEffect(() => {
    setScrollLocked(!entered);
    if (entered) ScrollTrigger.refresh();
    return () => setScrollLocked(false);
  }, [entered]);

  useEffect(() => {
    const onKey = (e) => {
      if (e.key === 'Escape') closePanel();
    };
    window.addEventListener('keydown', onKey);
    return () => {
      window.removeEventListener('keydown', onKey);
    };
  }, []);

  return <div ref={scroller} className="scroller" aria-hidden="true" />;
}
