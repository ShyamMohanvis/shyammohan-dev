import { useEffect } from 'react';
import { CERTIFICATIONS, EDUCATION, LINKS, MILESTONES, PROFILE, PROJECTS, SKILLS } from '../data/content';
import { ACHIEVEMENT as AWARD } from '../data/stories';
import ContactForm from './ContactForm';
import { ContactLinks } from './ContactCard';
import { creditsUrl, liteUrl, projectUrl } from '../lib/routes';

const NOTES = {
  webgl: 'Your browser could not start WebGL, so this is the lightweight version of the portfolio.',
  failed: 'The 3D scene could not continue. You can explore the portfolio here.',
  motion: 'Showing the calm version because your system prefers reduced motion.',
  chosen: 'You are viewing the lite version.',
};

// Accessible, no-WebGL, reduced-motion fallback with the same verified content.
export default function StaticSite({ reason, onEnter3d, projectId }) {
  const selected = PROJECTS.find((project) => project.id === projectId);
  useEffect(() => {
    document.getElementById(window.location.hash.slice(1))?.scrollIntoView();
  }, []);

  return (
    <div className="lite">
      <header className="lite__head">
        <p className="panel__kicker">{PROFILE.role}</p>
        <h1>{selected ? selected.name : PROFILE.name}</h1>
        <p className="lite__note">{NOTES[reason] || NOTES.chosen}</p>
        <div className="panel__links">
          {onEnter3d && (
            <button type="button" className="btn btn--solid" onClick={onEnter3d}>Enter the 3D world</button>
          )}
          <a className="btn" href={LINKS.resume} download>Résumé</a>
          <a className="btn btn--solid" href="?view=city">Explore AI City</a>
          <a className="btn" href="?view=professional">Professional portfolio</a>
          <a className="btn" href="#l-projects">Projects</a>
          <a className="btn" href="#l-contact">Contact</a>
          <a className="btn" href={creditsUrl}>Credits</a>
          <a className="btn" href={LINKS.github} target="_blank" rel="noopener noreferrer">GitHub ↗</a>
          <a className="btn" href={LINKS.linkedin} target="_blank" rel="noopener noreferrer">LinkedIn ↗</a>
        </div>
      </header>

      <main>
        {!selected && <>
        <section aria-labelledby="l-about">
          <h2 id="l-about">About</h2>
          <p>
            B.Tech in CSE (AI &amp; ML) at NIET, Greater Noida, graduating {PROFILE.graduation} (CGPA 8.25). 300+ LeetCode problems solved. Seeking a Software
            Development Engineer role to build scalable applications.
          </p>
        </section>

        <section aria-labelledby="l-award">
          <h2 id="l-award">Achievement</h2>
          <article className="lite__card">
            <h3>{AWARD.title} · {AWARD.event}</h3>
            <p>{AWARD.rank} in the {AWARD.track} track. {AWARD.prize} {AWARD.prizeLabel.toLowerCase()}. Organised by {AWARD.organisers.join(' and ')}, {AWARD.date}.</p>
            <p><strong>Team:</strong> {AWARD.team.join(' · ')}.</p>
          </article>
        </section>

        <section aria-labelledby="l-journey">
          <h2 id="l-journey">Journey</h2>
          <ol className="lite__timeline">
            {[...MILESTONES, EDUCATION].map((m) => (
              <li key={m.id}>
                <span>{m.date}</span>
                <h3>{m.title}</h3>
                <p>{m.body}</p>
              </li>
            ))}
          </ol>
          <ul className="chips">{CERTIFICATIONS.map((c) => <li key={c}>{c}</li>)}</ul>
        </section>

        <section aria-labelledby="l-skills">
          <h2 id="l-skills">Developer lab</h2>
          <div className="lite__grid">
            {SKILLS.map((s) => (
              <article key={s.id} className="lite__card">
                <h3>{s.name}</h3>
                <p>{s.body}</p>
                <ul className="chips">{s.usedIn.map((u) => <li key={u}>{u}</li>)}</ul>
              </article>
            ))}
          </div>
        </section>
        </>}

        <section aria-labelledby="l-projects">
          <h2 id="l-projects">{selected ? 'Case file' : 'Projects'}</h2>
          {(selected ? [selected] : PROJECTS).map((p) => (
            <article key={p.id} className="lite__project">
              <p className="panel__kicker">{p.tag} · {p.when}</p>
              <h3>{p.name}</h3>
              {p.shots[0] && <img src={p.shots[0].src} alt={`${p.name}: ${p.shots[0].caption}`} loading="lazy" />}
              <p><strong>Problem.</strong> {p.problem}</p>
              <p><strong>Frustration.</strong> {p.frustration}</p>
              <p><strong>Solution.</strong> {p.solution}</p>
              <p><strong>Workflow.</strong> {p.workflow.join(' → ')}</p>
              <ul>{p.architecture.map((a) => <li key={a}>{a}</li>)}</ul>
              <ul className="chips">{p.stack.map((s) => <li key={s}>{s}</li>)}</ul>
              <ul>{p.result.map((c) => <li key={c}>{c}</li>)}</ul>
              {p.caveat && <p className="panel__caveat">{p.caveat}</p>}
              <div className="panel__links">
                {!selected && <a className="btn" href={projectUrl(p.id)}>Open case file</a>}
                {p.live && <a className="btn btn--solid" href={p.live} target="_blank" rel="noopener noreferrer">Live demo ↗</a>}
                {p.github && <a className="btn" href={p.github} target="_blank" rel="noopener noreferrer">GitHub ↗</a>}
              </div>
            </article>
          ))}
          {selected && <a href={`${liteUrl}#l-projects`}>Explore all projects</a>}
        </section>

        <section aria-labelledby="l-contact">
          <h2 id="l-contact">Contact</h2>
          <ContactLinks />
          <ContactForm />
        </section>
      </main>
    </div>
  );
}
