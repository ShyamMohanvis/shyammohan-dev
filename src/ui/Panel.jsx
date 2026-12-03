import { useEffect, useRef, useState } from 'react';
import { closePanel, openPanel, story, useUI } from '../lib/store';
import { LINKS, MILESTONES, PROJECTS, SKILLS } from '../data/content';
import { ACHIEVEMENT as AWARD } from '../data/stories';
import { projectUrl } from '../lib/routes';

function Links({ github, live }) {
  return (
    <div className="panel__links">
      {live && (
        <a className="btn btn--solid" href={live} target="_blank" rel="noopener noreferrer">
          Live demo <span aria-hidden="true">↗</span>
        </a>
      )}
      {github && (
        <a className="btn" href={github} target="_blank" rel="noopener noreferrer">
          GitHub <span aria-hidden="true">↗</span>
        </a>
      )}
    </div>
  );
}

function ProjectBody({ p }) {
  const [shot, setShot] = useState(0);
  const current = p.shots[Math.min(shot, p.shots.length - 1)];
  return (
    <>
      <p className="panel__kicker">{p.tag} · {p.when}</p>
      <h2 className="panel__title" id="panel-title">{p.name}</h2>
      <p className="panel__lead">{p.oneLiner}</p>

      {current && (
        <figure className="panel__shot">
          <img src={current.src} alt={`${p.name}: ${current.caption}`} loading="lazy" />
          <figcaption>{current.caption}</figcaption>
          {p.shots.length > 1 && (
            <div className="panel__thumbs" role="group" aria-label="Screenshots">
              {p.shots.map((s, i) => (
                <button key={s.src} type="button" aria-label={`Show ${s.caption}`} aria-pressed={i === shot} onClick={() => setShot(i)}>
                  <img src={s.src} alt="" loading="lazy" />
                </button>
              ))}
            </div>
          )}
        </figure>
      )}

      <h3>Problem</h3>
      <p>{p.problem}</p>
      <h3>User frustration</h3>
      <p>{p.frustration}</p>
      <h3>Solution</h3>
      <p>{p.solution}</p>
      <h3>Workflow</h3>
      <ol>{p.workflow.map((a) => <li key={a}>{a}</li>)}</ol>
      <h3>Technical architecture</h3>
      <ul>{p.architecture.map((a) => <li key={a}>{a}</li>)}</ul>
      <h3>Tech stack</h3>
      <ul className="chips">{p.stack.map((s) => <li key={s}>{s}</li>)}</ul>
      <h3>Result and evidence</h3>
      <ul>{p.result.map((a) => <li key={a}>{a}</li>)}</ul>
      <h3>Scope</h3>
      <ul>{p.contribution.map((a) => <li key={a}>{a}</li>)}</ul>
      {p.caveat && <p className="panel__caveat">{p.caveat}</p>}
      <a href={projectUrl(p.id)}>Open shareable case file</a>
      <Links github={p.github} live={p.live} />
    </>
  );
}

function AchievementBody() {
  const civic = PROJECTS.find((p) => p.id === AWARD.link);
  return (
    <>
      <p className="panel__kicker">{AWARD.event} · {AWARD.date}</p>
      <h2 className="panel__title" id="panel-title">{AWARD.title}</h2>
      <p className="panel__lead">{AWARD.rank}</p>
      <div className="panel__row">
        <h3>Prize money</h3>
        <p className="panel__prize">{AWARD.prize} <small>{AWARD.prizeLabel.toLowerCase()}</small></p>
      </div>
      <div className="panel__row">
        <h3>Track</h3>
        <p>{AWARD.track}</p>
        <h3>Organisers</h3>
        <p>{AWARD.organisers.join(' × ')}</p>
      </div>
      <div className="panel__row">
        <h3>Team members</h3>
        <ul className="chips">{AWARD.team.map((n) => <li key={n}>{n}</li>)}</ul>
        <p>This was a team achievement, not an individual one.</p>
      </div>
      <div className="panel__row">
        <h3>The winning project</h3>
        <p>{civic.name}: {civic.oneLiner}</p>
        <div className="panel__links">
          <button type="button" className="btn btn--solid" onClick={() => openPanel(civic)}>Explore the winning project</button>
        </div>
      </div>
    </>
  );
}

function ResumeBody() {
  return (
    <>
      <p className="panel__kicker">Résumé</p>
      <h2 className="panel__title" id="panel-title">Take it with you.</h2>
      <p className="panel__lead">One page: education, internship, projects, certifications, skills.</p>
      <div className="panel__links">
        <a className="btn btn--solid" href={LINKS.resume} download>Download PDF</a>
        <a className="btn" href={LINKS.resume} target="_blank" rel="noopener noreferrer">Open in a new tab ↗</a>
      </div>
    </>
  );
}

function SkillBody({ s }) {
  return (
    <>
      <p className="panel__kicker" style={{ color: s.color }}>Tool from the lab</p>
      <h2 className="panel__title" id="panel-title">{s.name}</h2>
      <p className="panel__lead">{s.tagline}</p>
      <p>{s.body}</p>
      <h3>Where I used it</h3>
      <ul className="chips">{s.usedIn.map((u) => <li key={u}>{u}</li>)}</ul>
    </>
  );
}

function SkillSetBody() {
  return (
    <>
      <p className="panel__kicker">Toolbox</p>
      <h2 className="panel__title" id="panel-title">Skills</h2>
      <p className="panel__lead">What I reach for, and where I have used it.</p>
      {SKILLS.map((s) => (
        <div key={s.id} className="panel__row">
          <h3 style={{ color: s.color }}>{s.name}</h3>
          <p>{s.body}</p>
          <ul className="chips">{s.usedIn.map((u) => <li key={u}>{u}</li>)}</ul>
        </div>
      ))}
    </>
  );
}

function JourneyBody() {
  return (
    <>
      <p className="panel__kicker">2023 → 2026</p>
      <h2 className="panel__title" id="panel-title">Journey</h2>
      {MILESTONES.map((m) => (
        <div key={m.id} className="panel__row">
          <h3>{m.date}</h3>
          <p><strong>{m.title}.</strong> {m.body}</p>
        </div>
      ))}
    </>
  );
}

function MilestoneBody({ m }) {
  return (
    <>
      <p className="panel__kicker">{m.date}</p>
      <h2 className="panel__title" id="panel-title">{m.title}</h2>
      <p>{m.body}</p>
    </>
  );
}

// Detail drawer for projects, skills and milestones. A real dialog-style
// region: labelled, focus moves in, Escape or the close button dismisses it.
export default function Panel() {
  const panel = useUI((s) => s.panel);
  const closeRef = useRef(null);

  const isOpen = Boolean(panel);

  // Hand focus back to whatever opened the drawer so keyboard users keep their place. This is
  // tied to opening and closing, not to switching between panels, and waits a moment because the
  // overlay behind (for example the achievement call-to-action) fades back in and cannot take
  // focus while it is still hidden.
  useEffect(() => {
    if (!isOpen) return undefined;
    const opener = story.panelOpener;
    return () => {
      if (!opener) return;
      setTimeout(() => {
        const free = !document.activeElement || document.activeElement === document.body;
        if (free && opener instanceof HTMLElement && opener.isConnected && !opener.matches(':disabled')) {
          opener.focus({ preventScroll: true });
        }
      }, 80);
    };
  }, [isOpen]);

  useEffect(() => {
    if (panel) closeRef.current?.focus({ preventScroll: true });
  }, [panel]);

  if (!panel) return null;

  return (
    <aside className="panel" role="dialog" aria-modal="false" aria-labelledby="panel-title" key={panel.id}>
      <button ref={closeRef} type="button" className="panel__close" onClick={closePanel} aria-label="Close details">
        <span aria-hidden="true">×</span>
      </button>
      <div className="panel__scroll">
        {panel.type === 'project' && <ProjectBody p={panel} />}
        {panel.type === 'skill' && <SkillBody s={panel} />}
        {panel.type === 'milestone' && <MilestoneBody m={panel} />}
        {panel.type === 'skillset' && <SkillSetBody />}
        {panel.type === 'journey' && <JourneyBody />}
        {panel.type === 'resume' && <ResumeBody />}
        {panel.type === 'achievement' && <AchievementBody />}
      </div>
    </aside>
  );
}
