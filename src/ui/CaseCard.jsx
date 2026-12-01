import { goToProgress } from '../lib/scroll';
import { openPanel, useUI } from '../lib/store';
import { SCENES } from '../lib/world';
import { PROJECTS } from '../data/content';
import { REPORT_SECTIONS, STAGES, STATUS, STORIES } from '../data/stories';

const SCENE_KEY = { 2: 'medibridge', 3: 'civic', 4: 'digimarg', 5: 'namaste' };

function Chips({ items, messy }) {
  return (
    <ul className={`vis-chips${messy ? ' vis-chips--messy' : ''}`}>
      {items.map((t, i) => (
        <li key={t} style={messy ? { transform: `rotate(${((i * 37) % 11) - 5}deg) translateY(${((i * 13) % 7) - 3}px)` } : undefined}>{t}</li>
      ))}
    </ul>
  );
}

function Flow({ nodes, active, note }) {
  return (
    <div>
      <ol className="vis-flow">
        {nodes.map((n, i) => (
          <li key={n} className={i === active ? 'is-active' : i < active ? 'is-done' : ''}>
            <span>{n}</span>
          </li>
        ))}
      </ol>
      {note && <p className="vis-note">{note}</p>}
    </div>
  );
}

function Grid({ filled }) {
  return (
    <ol className="vis-grid">
      {REPORT_SECTIONS.map((s, i) => (
        <li key={s} className={i < filled ? 'is-on' : ''}>
          <b>{String(i + 1).padStart(2, '0')}</b>
          {s}
        </li>
      ))}
    </ol>
  );
}

function Compare({ left, right, note }) {
  return (
    <div>
      <div className="vis-compare">
        {[left, right].map((c, i) => (
          <div key={c.label} className={i ? 'is-good' : ''}>
            <small>{c.label}</small>
            <strong>{c.value}</strong>
            <span>{c.sub}</span>
          </div>
        ))}
      </div>
      {note && <p className="vis-note">{note}</p>}
    </div>
  );
}

function Hub({ center, nodes }) {
  return (
    <div className="vis-hub">
      <div className="vis-hub__center">{center}</div>
      <ul>{nodes.map((n) => <li key={n}>{n}</li>)}</ul>
    </div>
  );
}

function Kpi({ items }) {
  return (
    <dl className="vis-kpi">
      {items.map((i) => (
        <div key={i.k}>
          <dt>{i.k}</dt>
          <dd>{i.v}</dd>
        </div>
      ))}
    </dl>
  );
}

function Timeline({ nodes, active }) {
  return (
    <ol className="vis-timeline">
      {nodes.map((n, i) => (
        <li key={n} className={i <= active ? 'is-on' : ''}>{n}</li>
      ))}
    </ol>
  );
}

function Visual({ v }) {
  switch (v.kind) {
    case 'chips': return <Chips {...v} />;
    case 'flow': return <Flow {...v} />;
    case 'grid': return <Grid {...v} />;
    case 'compare': return <Compare {...v} />;
    case 'hub': return <Hub {...v} />;
    case 'kpi': return <Kpi {...v} />;
    case 'timeline': return <Timeline {...v} />;
    default: return null;
  }
}

// The pain-point story card: problem -> frustration -> solution -> workflow -> architecture -> result.
export default function CaseCard() {
  const chapter = useUI((s) => s.chapter);
  const step = useUI((s) => s.step);
  const entered = useUI((s) => s.entered);
  const panel = useUI((s) => s.panel);
  const key = SCENE_KEY[chapter];
  const story = key ? STORIES[key] : null;
  const project = key ? PROJECTS.find((p) => p.id === key) : null;
  const show = entered && story && !panel;
  const current = story ? story.steps[Math.min(step, story.steps.length - 1)] : null;
  const stageIndex = current ? STAGES.findIndex((s) => s.id === current.stage) : 0;
  const last = story && step >= story.steps.length - 1;

  return (
    <aside className={`case${show ? ' case--on' : ''}`} aria-label={project ? `${project.name} story` : 'Project story'} aria-hidden={!show}>
      {show && (
        <>
          <header className="case__head">
            <div>
              <p className="case__kicker" style={{ color: project.color }}>{project.tag}</p>
              <h2 className="case__name">{project.name}</h2>
            </div>
            <div className="case__actions">
              <button type="button" className="chip chip--gold" onClick={() => openPanel(project)}>
                Case File ⚡
              </button>
              <button type="button" className="chip chip--ghost" onClick={() => goToProgress(SCENES[chapter].range[1] + 0.003)}>
                Skip →
              </button>
            </div>
          </header>
          <ol className="case__rail" aria-label="Story stages">
            {STAGES.map((s, i) => (
              <li key={s.id} className={i < stageIndex ? 'is-done' : i === stageIndex ? 'is-active' : ''}>
                {s.label}
              </li>
            ))}
          </ol>
          <h3 className="case__title" key={step}>{current.title}</h3>
          {current.quote && <p className="case__quote">{current.quote}</p>}
          <div className="case__visual" key={`v${step}`}>
            <Visual v={current.visual} />
          </div>
          <footer className="case__foot">
            <span className={`badge badge--${current.status}`} title={STATUS[current.status].hint}>
              {STATUS[current.status].label}
            </span>
            <div className="case__quick-links">
              {project.live && (
                <a className="case__quick-link" href={project.live} target="_blank" rel="noopener noreferrer">
                  Live Demo ↗
                </a>
              )}
              {project.github && (
                <a className="case__quick-link" href={project.github} target="_blank" rel="noopener noreferrer">
                  GitHub ↗
                </a>
              )}
            </div>
            <span className="case__count">{step + 1} / {story.steps.length}</span>
          </footer>
          {last && <p className="case__caveat">{story.caveat}</p>}
        </>
      )}
    </aside>
  );
}
