import { useEffect, useRef, useState } from 'react';
import { CHAPTERS } from '../lib/world';
import { goToChapter } from '../lib/scroll';
import { useUI } from '../lib/store';
import { LINKS, PROFILE, PROJECTS } from '../data/content';

export default function Hud({ onLite }) {
  const chapter = useUI((s) => s.chapter);
  const entered = useUI((s) => s.entered);
  const [menuOpen, setMenuOpen] = useState(false);
  const menu = useRef(null);
  const trigger = useRef(null);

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
          <span className="hud__hint-desktop">Scroll to travel · Click glowing nodes to inspect</span>
          <span className="hud__hint-touch">Swipe up to travel · Tap glowing nodes</span>
        </p>
      </div>

      {/* Mobile chapter navigation: prev / next + dots (chapter ribbon is hidden on small screens) */}
      <nav className="mobile-nav" aria-label="Chapter navigation">
        <button
          type="button"
          className="mobile-nav__btn"
          aria-label="Previous chapter"
          disabled={chapter <= 0}
          onClick={() => goToChapter(chapter - 1)}
        >
          <span aria-hidden="true">‹</span> Prev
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
          className="mobile-nav__btn"
          aria-label="Next chapter"
          disabled={chapter >= CHAPTERS.length - 1}
          onClick={() => goToChapter(chapter + 1)}
        >
          Next <span aria-hidden="true">›</span>
        </button>
      </nav>
    </div>
  );
}
