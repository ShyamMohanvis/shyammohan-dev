import { useRef } from 'react';
import { useGSAP } from '@gsap/react';
import { gsap } from '../lib/scroll';
import { useUI } from '../lib/store';
import { CHAPTER_COPY } from '../data/content';

// Cinematic caption that follows the character. One beat is visible at a
// time; GSAP only animates the swap, it never owns the scroll.
export default function ChapterText() {
  const chapter = useUI((s) => s.chapter);
  const beat = useUI((s) => s.beat);
  const entered = useUI((s) => s.entered);
  const root = useRef(null);

  const copy = CHAPTER_COPY[chapter];
  const current = copy.beats[Math.min(beat, copy.beats.length - 1)];

  useGSAP(
    () => {
      if (!root.current) return;
      gsap.fromTo(
        root.current.querySelectorAll('[data-reveal]'),
        { y: 26, opacity: 0, filter: 'blur(6px)' },
        { y: 0, opacity: 1, filter: 'blur(0px)', duration: 0.9, stagger: 0.12, ease: 'power3.out', overwrite: true },
      );
    },
    { scope: root, dependencies: [chapter, beat], revertOnUpdate: true },
  );

  if (!entered || chapter === 0) return null;

  return (
    <section ref={root} className="caption" aria-live="polite" aria-label={copy.heading}>
      <p className="caption__kicker" data-reveal>
        {copy.kicker} · {copy.heading}
      </p>
      <h2 className="caption__title" data-reveal>{current.title}</h2>
      <p className="caption__body" data-reveal>{current.body}</p>
    </section>
  );
}
