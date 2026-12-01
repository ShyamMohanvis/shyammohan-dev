import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import { ScrollToPlugin } from 'gsap/ScrollToPlugin';
import { CHAPTERS } from './world';
import { story } from './store';

gsap.registerPlugin(ScrollTrigger, ScrollToPlugin);
// UI reveals should finish on time even when a slow device drops frames.
gsap.ticker.lagSmoothing(0);

export { gsap, ScrollTrigger };

const maxScroll = () => document.documentElement.scrollHeight - window.innerHeight;

// Click navigation reuses the scroll position, so the one scroll-driven
// controller stays the single source of truth for the whole experience.
export function goToChapter(index) {
  if (!story.entered) return;
  const [start, end] = CHAPTERS[index].range;
  const progress = index === 0 ? 0 : index === CHAPTERS.length - 1 ? 0.97 : start + (end - start) * 0.12;
  gsap.to(window, { scrollTo: { y: progress * maxScroll(), autoKill: true }, duration: 2.2, ease: 'power2.inOut' });
}

export function setScrollLocked(locked) {
  document.documentElement.style.overflow = locked ? 'hidden' : '';
  document.body.style.overflow = locked ? 'hidden' : '';
}

export function goToProgress(progress) {
  if (!story.entered) return;
  gsap.to(window, { scrollTo: { y: progress * maxScroll(), autoKill: true }, duration: 1.6, ease: 'power2.inOut' });
}
