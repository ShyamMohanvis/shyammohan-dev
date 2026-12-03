import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import { CHAPTERS } from './world';
import { closePanel, story } from './store';

gsap.registerPlugin(ScrollTrigger);
// UI reveals should finish on time even when a slow device drops frames.
gsap.ticker.lagSmoothing(0);

export { gsap, ScrollTrigger };

export const maxScroll = () => Math.max(0, document.documentElement.scrollHeight - window.innerHeight);

// Click navigation reuses the scroll position, so the one scroll-driven
// controller stays the single source of truth for the whole experience.
export function goToChapter(index, panel) {
  const chapter = CHAPTERS[index];
  if (!story.entered || !chapter) return;
  const progress = index === 0 ? 0 : index === CHAPTERS.length - 1 ? 0.977
    : index === 1 ? 0.193 : chapter.stand[0] + 0.002;
  if (!panel) closePanel();
  story.target = progress;
  story.jump = { progress, panel };
  window.scrollTo({ top: Math.round(progress * maxScroll()), behavior: 'instant' });
}

export function setScrollLocked(locked) {
  document.documentElement.style.overflow = locked ? 'hidden' : '';
  document.body.style.overflow = locked ? 'hidden' : '';
}
