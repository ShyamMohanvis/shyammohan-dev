import { useEffect, useRef } from 'react';
import { useGSAP } from '@gsap/react';
import { gsap, ScrollTrigger, setScrollLocked } from '../lib/scroll';
import { closePanel, story, useUI } from '../lib/store';

// Owns the page's scroll height and turns scroll position into
// `story.target`. This is the only place scroll is read.
export default function ScrollDriver() {
  const scroller = useRef(null);
  const entered = useUI((s) => s.entered);

  useGSAP(
    () => {
      const trigger = ScrollTrigger.create({
        trigger: scroller.current,
        start: 'top top',
        end: 'bottom bottom',
        onUpdate: (self) => {
          story.target = self.progress;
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
      gsap.killTweensOf(window);
    };
  }, []);

  return <div ref={scroller} className="scroller" aria-hidden="true" />;
}
