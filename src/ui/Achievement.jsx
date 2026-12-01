import { useRef } from 'react';
import { useGSAP } from '@gsap/react';
import { gsap } from '../lib/scroll';
import { openPanel, useUI } from '../lib/store';
import { PROJECTS } from '../data/content';
import { ACHIEVEMENT as A } from '../data/stories';
import { TEAM_MEMBERS } from '../data/team';

const civic = PROJECTS.find((p) => p.id === A.link);
const upper = (s) => s.toUpperCase();

// Scene 02 overlay: headline row on top, the four 3D characters in the middle, the
// team-credit panel below. One grid, so nothing can overlap. Steps come from the
// Director: 2 title, 3 prize, 4 details and name labels, 5 team panel and call to action.
export default function Achievement() {
  const chapter = useUI((s) => s.chapter);
  const step = useUI((s) => s.step);
  const entered = useUI((s) => s.entered);
  const panel = useUI((s) => s.panel);
  const root = useRef(null);
  const on = entered && chapter === 1 && !panel;
  const cls = (at) => `is-at-${at}${step >= at ? ' is-in' : ''}`;

  useGSAP(
    () => {
      if (!on || !root.current) return;
      const q = (sel) => root.current.querySelectorAll(sel);
      // Blocks above the current step are hidden, blocks below it are simply shown
      // (this also makes reverse scrolling work), and the current step animates in.
      [2, 3, 4, 5].forEach((at) => {
        const els = q(`[data-at="${at}"]`);
        gsap.killTweensOf(els);
        if (step < at) gsap.set(els, { opacity: 0, y: 0, scale: 1, letterSpacing: 'normal' });
        else if (step > at) gsap.set(els, { opacity: 1, y: 0, scale: 1, letterSpacing: 'normal' });
      });
      if (step === 2) gsap.fromTo(q('[data-at="2"]'), { y: 28, opacity: 0, letterSpacing: '0.3em' }, { y: 0, opacity: 1, letterSpacing: '0.06em', duration: 1, stagger: 0.12, ease: 'power3.out', overwrite: true });
      if (step === 3) {
        gsap.fromTo(q('[data-at="3"]'), { y: 20, opacity: 0, scale: 0.96 }, { y: 0, opacity: 1, scale: 1, duration: 0.8, ease: 'power3.out', overwrite: true });
        const counter = { v: 0 };
        const target = q('[data-count]')[0];
        if (target) gsap.to(counter, { v: 15000, duration: 1.4, ease: 'power2.out', onUpdate: () => (target.textContent = `₹${Math.round(counter.v).toLocaleString('en-IN')}`), onComplete: () => (target.textContent = A.prize) });
      }
      if (step === 4) gsap.fromTo(q('[data-at="4"]'), { y: 16, opacity: 0 }, { y: 0, opacity: 1, duration: 0.7, stagger: 0.1, ease: 'power3.out', overwrite: true });
      if (step === 5) {
        gsap.fromTo(q('.ach__team-label[data-at="5"]'), { y: 12, opacity: 0 }, { y: 0, opacity: 1, duration: 0.6, ease: 'power3.out', overwrite: true });
        gsap.fromTo(q('.ach__members li[data-at="5"]'), { y: 22, opacity: 0 }, { y: 0, opacity: 1, duration: 0.7, stagger: 0.14, delay: 0.25, ease: 'power3.out', overwrite: true });
        gsap.fromTo(q('.ach__cta[data-at="5"]'), { y: 12, opacity: 0 }, { y: 0, opacity: 1, duration: 0.6, delay: 0.9, ease: 'power3.out', overwrite: true });
      }
    },
    { scope: root, dependencies: [step, on], revertOnUpdate: false },
  );

  return (
    <section ref={root} className={`ach${on ? ' ach--on' : ''}`} aria-label="Achievement" aria-hidden={!on}>
      <div className="ach__top">
        <div className="ach__head">
          <h2 className={`ach__title ${cls(2)}`} data-at="2">{upper(A.title)}</h2>
          <p className={`ach__event ${cls(2)}`} data-at="2">{upper(A.event)}</p>
        </div>

        <p className={`ach__prize ${cls(3)}`} data-at="3">
          <strong data-count>{A.prize}</strong>
          <span>{upper(A.prizeLabel)}</span>
        </p>

        <div className="ach__facts">
          <p className={`ach__track ${cls(4)}`} data-at="4">
            <span>{upper(A.track)}</span>
            <span>{upper(A.rank)}</span>
          </p>
          <p className={`ach__org ${cls(4)}`} data-at="4">
            <span>{A.organisers.map(upper).join(' × ')}</span>
            <span>{upper(A.date)}</span>
          </p>
        </div>
      </div>

      <div className={`ach__team ${cls(5)}`} role="group" aria-label="The team behind the achievement">
        <p className="ach__team-label" data-at="5">THE TEAM BEHIND THE ACHIEVEMENT</p>
        <ul className="ach__members">
          {TEAM_MEMBERS.map((m) => (
            <li key={m.id} data-at="5" data-member={m.id}>
              <strong>{m.name}</strong>
              <span>{m.role}</span>
            </li>
          ))}
        </ul>
        <button type="button" className={`btn btn--solid ach__cta ${cls(5)}`} data-at="5" onClick={() => openPanel(civic)} disabled={step < 5} tabIndex={step < 5 ? -1 : 0}>
          EXPLORE THE WINNING PROJECT
        </button>
      </div>
    </section>
  );
}
