import { useEffect, useRef, useState } from 'react';
import { CHAPTERS } from '../lib/world';
import { goToChapter, maxScroll } from '../lib/scroll';
import { closePanel, useUI } from '../lib/store';
import { LINKS, PROFILE, PROJECTS } from '../data/content';

export default function Hud({ onLite }) {
  const chapter = useUI((s) => s.chapter);
  const entered = useUI((s) => s.entered);
  const [menuOpen, setMenuOpen] = useState(false);
  const [holding, setHolding] = useState(0);
  const [atStart, setAtStart] = useState(true);
  const [atEnd, setAtEnd] = useState(false);
  const menu = useRef(null);
  const trigger = useRef(null);
  const hold = useRef(null);

  // Controller hold-to-travel: drives the same window scroll the swipe /
  // wheel uses, so character gait + camera respond via scroll velocity.
  const stopHold = () => {
    const state = hold.current;
    if (!state) return;
    hold.current = null;
    cancelAnimationFrame(state.raf);
    setHolding(0);
    // A short tap still moves a sensible step.
    const travelled = Math.abs(window.scrollY - state.startY);
    const minStep = maxScroll() * 0.035;
    if (performance.now() - state.startedAt < 300 && travelled < minStep) {
      const from = window.scrollY;
      const to = Math.min(maxScroll(), Math.max(0, from + state.dir * minStep));
      const t0 = performance.now();
      const stepAnim = (now) => {
        const t = Math.min(1, (now - t0) / 320);
        window.scrollTo(0, from + (to - from) * (1 - (1 - t) ** 3));
        if (t < 1 && !hold.current) requestAnimationFrame(stepAnim);
      };
      requestAnimationFrame(stepAnim);
    }
  };

  const startHold = (dir) => {
    if (hold.current || !entered) return;
    closePanel();
    const state = { dir, raf: 0, last: performance.now(), startedAt: performance.now(), startY: window.scrollY };
    hold.current = state;
    setHolding(dir);
    const tick = (now) => {
      if (hold.current !== state) return;
      const dt = Math.min(0.05, (now - state.last) / 1000);
      state.last = now;
      const heldFor = (now - state.startedAt) / 1000;
      const ramp = Math.min(1, 0.45 + heldFor * 0.9); // gentle start, then cruise
      const speed = maxScroll() * 0.085 * ramp; // full journey ≈ 13s held
      const next = Math.min(maxScroll(), Math.max(0, window.scrollY + dir * speed * dt));
      window.scrollTo(0, next);
      if ((dir > 0 && next >= maxScroll()) || (dir < 0 && next <= 0)) { stopHold(); return; }
      state.raf = requestAnimationFrame(tick);
    };
    state.raf = requestAnimationFrame(tick);
  };

  useEffect(() => () => { if (hold.current) cancelAnimationFrame(hold.current.raf); }, []);

  useEffect(() => {
    let raf = 0;
    const onScroll = () => {
      cancelAnimationFrame(raf);
      raf = requestAnimationFrame(() => {
        setAtStart(window.scrollY <= 4);
        setAtEnd(window.scrollY >= maxScroll() - 4);
      });
    };
    onScroll();
    window.addEventListener('scroll', onScroll, { passive: true });
    window.addEventListener('resize', onScroll);
    return () => { cancelAnimationFrame(raf); window.removeEventListener('scroll', onScroll); window.removeEventListener('resize', onScroll); };
  }, [entered]);

  const holdProps = (dir) => ({
    onPointerDown: (e) => { e.preventDefault(); try { e.currentTarget.setPointerCapture(e.pointerId); } catch { /* synthetic events */ } startHold(dir); },
    onPointerUp: stopHold,
    onPointerCancel: stopHold,
    onLostPointerCapture: stopHold,
    onContextMenu: (e) => e.preventDefault(),
    onKeyDown: (e) => { if ((e.key === ' ' || e.key === 'Enter') && !e.repeat) { e.preventDefault(); startHold(dir); } },
    onKeyUp: (e) => { if (e.key === ' ' || e.key === 'Enter') { e.preventDefault(); stopHold(); } },
    onBlur: stopHold,
  });

  useEffect(() => {
    if (entered) trigger.current?.focus({ preventScroll: true });
  }, [entered]);

  useEffect(() => {
    if (!menuOpen) return;
    const dismissOutside = (event) => {
      if (!menu.current?.contains(event.target)) setMenuOpen(false);
    };
    document.addEventListener('pointerdown', dismissOutside);
    return () => document.removeEventListener('pointerdown', dismissOutside);
  }, [menuOpen]);

  const CHAPTER_SHORT_NAMES = [
    'Arrival',
    'Award',
    'MediBridge',
    'CivicLens',
    'DigiMARG',
    'NamasteStay',
    'Contact',
  ];

  return (
    <div className={`hud${entered ? ' hud--on' : ''}`} inert={!entered}>
      <header className="hud__top">
        <div className="hud__brand-group">
          <a
            className="brand"
            href="#top"
            onClick={(e) => {
              e.preventDefault();
              goToChapter(0);
            }}
            aria-label={`${PROFILE.brand} — back to start`}
          >
            <span className="brand__mark" aria-hidden="true">S</span>
            <span className="brand__name">{PROFILE.brand}</span>
          </a>
          <span className="hud__brand-sep" aria-hidden="true">/</span>
          <span className="hud__role-tag">Full-Stack &amp; AI</span>
        </div>

        {/* Center Chapter Ribbon */}
        <nav className="hud__chapters" aria-label="Chapter navigation">
          {CHAPTERS.map((c, idx) => {
            const isActive = chapter === c.index;
            return (
              <button
                key={c.id}
                type="button"
                className={`hud__chapter-btn${isActive ? ' is-active' : ''}`}
                aria-label={`Chapter ${c.index}: ${c.label}`}
                aria-current={isActive ? 'step' : undefined}
                onClick={() => goToChapter(c.index)}
              >
                <span className="hud__chapter-num">0{c.index}</span>
                <span className="hud__chapter-name">{CHAPTER_SHORT_NAMES[idx] || c.label}</span>
                <span className="hud__chapter-pip" />
              </button>
            );
          })}
        </nav>

        {/* Right Actions */}
        <div className="hud__actions">
          {/* Recruiter Quick Skip to Projects dropdown */}
          <div
            className="hud__projects-dropdown"
            ref={menu}
            onBlur={(event) => {
              if (!event.currentTarget.contains(event.relatedTarget)) setMenuOpen(false);
            }}
            onKeyDown={(event) => {
              if (event.key === 'Escape' && menuOpen) {
                event.stopPropagation();
                setMenuOpen(false);
                trigger.current?.focus();
              }
            }}
          >
            <button
              ref={trigger}
              type="button"
              className="chip chip--gold"
              onClick={() => setMenuOpen((open) => !open)}
              aria-expanded={menuOpen}
              aria-controls="portfolio-shortcuts"
            >
              <span>Projects</span>
            </button>
              <div className="hud__projects-menu" id="portfolio-shortcuts" hidden={!menuOpen}>
                {PROJECTS.map((p, i) => (
                  <button
                    key={p.id}
                    type="button"
                    className="hud__project-item"
                    onClick={() => {
                      trigger.current?.focus({ preventScroll: true });
                      setMenuOpen(false);
                      goToChapter(i + 2, p);
                    }}
                  >
                    <div className="hud__project-info">
                      <strong>{p.name}</strong>
                      <small>{p.tag.split('·')[0].trim()}</small>
                    </div>
                  </button>
                ))}
                <div className="hud__mobile-destinations">
                  {[[1, 'Achievement'], [6, 'Contact']].map(([index, label]) => (
                    <button key={index} type="button" className="hud__project-item" onClick={() => {
                      trigger.current?.focus({ preventScroll: true });
                      setMenuOpen(false);
                      goToChapter(index);
                    }}>{label}</button>
                  ))}
                </div>
              </div>
          </div>

          <a className="chip chip--glass" href={LINKS.resume} download>
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
              <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
              <polyline points="7 10 12 15 17 10" />
              <line x1="12" y1="15" x2="12" y2="3" />
            </svg>
            <span>Resume</span>
          </a>

          <button type="button" className="chip chip--ghost" onClick={onLite} title="Switch to low-resource 2D view">
            <span>Lite</span>
          </button>
        </div>
      </header>

      {/* Persistent Cinematic Timeline Progress */}
      <div className="progress-bar" aria-hidden="true">
        <span className="progress-bar__fill" />
      </div>

      <div className="hud__bottom-info">
        <p className="hud__hint" aria-hidden="true">
          <span className="hud__hint-dot" />
          <span className="hud__hint-desktop">Hold ▲ to travel · Scroll · Click glowing nodes</span>
          <span className="hud__hint-touch">Hold ▲ to travel · Tap glowing nodes</span>
        </p>
      </div>

      {/* Controller: hold ▲/▼ to travel, ⏮/⏭ jump chapters. One bar on
          every screen size — big and obvious on phones, compact on desktop. */}
      <nav className="mobile-nav controller" aria-label="Travel controller">
        <button
          type="button"
          className="controller__btn controller__btn--chapter"
          aria-label="Previous chapter"
          disabled={chapter <= 0}
          onClick={() => goToChapter(chapter - 1)}
        >
          <span aria-hidden="true">⏮</span>
        </button>
        <button
          type="button"
          className={`controller__btn controller__btn--move${holding === -1 ? ' is-holding' : ''}`}
          aria-label="Hold to travel back"
          disabled={atStart}
          {...holdProps(-1)}
        >
          <span aria-hidden="true">▼</span>
        </button>
        <div className="mobile-nav__center">
          <span className="mobile-nav__label">
            0{chapter} · {CHAPTER_SHORT_NAMES[chapter] || CHAPTERS[chapter]?.label}
          </span>
          <span className="mobile-nav__dots" aria-hidden="true">
            {CHAPTERS.map((c) => (
              <span key={c.id} className={`mobile-nav__dot${chapter === c.index ? ' is-active' : ''}`} />
            ))}
          </span>
        </div>
        <button
          type="button"
          className={`controller__btn controller__btn--move controller__btn--forward${holding === 1 ? ' is-holding' : ''}`}
          aria-label="Hold to travel forward"
          disabled={atEnd}
          {...holdProps(1)}
        >
          <span aria-hidden="true">▲</span>
        </button>
        <button
          type="button"
          className="controller__btn controller__btn--chapter"
          aria-label="Next chapter"
          disabled={chapter >= CHAPTERS.length - 1}
          onClick={() => goToChapter(chapter + 1)}
        >
          <span aria-hidden="true">⏭</span>
        </button>
      </nav>
    </div>
  );
}
