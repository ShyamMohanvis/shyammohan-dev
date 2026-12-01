import { useUI } from '../lib/store';
import { LINKS, PROFILE } from '../data/content';
import ContactForm from './ContactForm';

export function ContactLinks() {
  return (
    <ul className="contact__links">
      <li><a className="btn btn--solid" href={LINKS.resume} download>Download résumé</a></li>
      <li><a className="btn" href={LINKS.github} target="_blank" rel="noopener noreferrer">GitHub ↗</a></li>
      <li><a className="btn" href={LINKS.linkedin} target="_blank" rel="noopener noreferrer">LinkedIn ↗</a></li>
      <li><a className="btn" href={LINKS.leetcode} target="_blank" rel="noopener noreferrer">LeetCode ↗</a></li>
      <li><a className="btn" href={`mailto:${LINKS.email}`}>{LINKS.email}</a></li>
    </ul>
  );
}

// Chapter 05: the destination.
export default function ContactCard() {
  const chapter = useUI((s) => s.chapter);
  const entered = useUI((s) => s.entered);
  const panel = useUI((s) => s.panel);
  const show = entered && chapter === 6 && !panel;

  return (
    <section className={`contact${show ? ' contact--on' : ''}`} aria-label="Contact" aria-hidden={!show}>
      <p className="panel__kicker">Chapter 05 · The next chapter</p>
      <h2 className="panel__title">Let us build it together.</h2>
      <p className="panel__lead">
        {PROFILE.name} · seeking a Software Development Engineer role. Say hello, or take the résumé with you.
      </p>
      <ContactLinks />
      <ContactForm />
    </section>
  );
}
