import { useEffect } from 'react';
import { story, setUI, useUI } from '../lib/store';
import { PROFILE, LINKS } from '../data/content';
import { goToChapter, setScrollLocked } from '../lib/scroll';

// Chapter 00: The Arrival. Cinematic title sequence and introduction.
export default function Intro({ onLite }) {
  const ready = useUI((s) => s.ready);
  const entered = useUI((s) => s.entered);

  useEffect(() => {
    if (ready && story.introStart === null) story.introStart = story.time;
  }, [ready]);

  const enter = () => {
    setScrollLocked(false);
    story.entered = true;
    story.faceUntil = story.time + 2.8;
    story.gesture = { type: 'wave', t0: story.time, dur: 2.6 };
    setUI({ entered: true });
  };

  const jumpToProjects = () => {
    enter();
    story.faceUntil = 0;
    story.gesture = null;
    goToChapter(2);
  };

  return (
    <section
      className={`intro${ready ? ' intro--ready' : ''}${entered ? ' intro--gone' : ''}`}
      aria-hidden={entered}
      inert={entered || !ready}
      aria-label="Introduction to Shyam Mohan Vishwakarma's 3D Portfolio"
    >
      <div className="intro__card">
        <div className="intro__kicker-badge">
          <span className="intro__kicker-dot" />
          <span className="intro__kicker-text">CHAPTER 00 · THE ARRIVAL</span>
        </div>

        <h1 className="intro__title">
          {PROFILE.brand}
          <span className="sr-only"> — {PROFILE.name}</span>
        </h1>

        <div className="intro__identity">
          <p className="intro__fullname">{PROFILE.name}</p>
          <p className="intro__creds">
            <strong>{PROFILE.degree}</strong> · {PROFILE.school} · Class of {PROFILE.graduation}
          </p>
          <p className="intro__tagline">
            Specializing in Full-Stack Web Architecture, Distributed Systems &amp; Practical AI Engineering
          </p>
        </div>

        <div className="intro__actions">
          <button
            type="button"
            className="enter enter--primary"
            onClick={enter}
            disabled={!ready || entered}
            tabIndex={entered ? -1 : 0}
          >
            <span>Enter My World</span>
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
              <line x1="5" y1="12" x2="19" y2="12" />
              <polyline points="12 5 19 12 12 19" />
            </svg>
          </button>

          <button
            type="button"
            className="enter enter--secondary"
            onClick={jumpToProjects}
            disabled={!ready || entered}
            tabIndex={entered ? -1 : 0}
            title="Skip directly to the engineering projects"
          >
            <span>Direct to Projects ⚡</span>
          </button>
        </div>

        <div className="intro__footer-row">
          <span className="intro__nav-hint">
            <kbd>Scroll</kbd> to explore the world
          </span>
          <span className="intro__sep" aria-hidden="true">·</span>
          <a className="intro__quick-link" href={LINKS.resume} download tabIndex={entered ? -1 : 0}>
            Download Resume (PDF)
          </a>
          <span className="intro__sep" aria-hidden="true">·</span>
          <button type="button" className="intro__quick-link" onClick={onLite} tabIndex={entered ? -1 : 0}>
            Lite Version
          </button>
          <span className="intro__sep" aria-hidden="true">·</span>
          <a className="intro__quick-link" href="?view=professional" tabIndex={entered ? -1 : 0}>Professional</a>
          <span className="intro__sep" aria-hidden="true">·</span>
          <a className="intro__quick-link" href="?view=city" tabIndex={entered ? -1 : 0}>Explore AI City</a>
        </div>
      </div>
    </section>
  );
}
