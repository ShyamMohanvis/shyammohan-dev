
import { LINKS } from '../data/content';
import './recruiter.css';
const PROJECTS=[
['MediBridge AI','Healthcare platform — case study, synthetic data','Role portals, Express gateway + FastAPI microservices, OCR + hybrid RAG with source-cited reports, Argon2id/RBAC/CSRF, STRIDE threat modelling, automated testing.','TypeScript · React · Python · FastAPI · MongoDB · ChromaDB',null],
['Civic Lens AI','Hackathon-winning civic platform','Photo-based civic issue reporting, AI-assisted classification, duplicate detection, department routing and human verification.','React · FastAPI · PostgreSQL · PyTorch',null],
['NamasteStay','Public full-stack hotel platform','Authentication, listing CRUD, Cloudinary uploads, reviews, deployed on Render; AI assistant documented in resume.','Node.js · Express · MongoDB · EJS','https://github.com/ShyamMohanvis/NamasteStay'],
['Arohi AI','Research prototype — experimental','Conversational AI, speech pipelines, safety routing and evaluation research. Unfinished; no benchmarks claimed.','Python · LLM APIs · Speech · Evaluation',null],
['AnimationSLM','Research prototype — experimental','Manim/Remotion code-generation and rendering-evaluation experiments. Prototype, not production.','Python · Manim · Remotion',null]];
export default function Recruiter(){
 return <div className="pro">
  <header className="pro__hero"><p className="pro__kicker">AI Engineer · Software Developer</p>
   <h1>Shyam Mohan Vishwakarma</h1>
   <p className="pro__lead">Final-year B.Tech CSE (AI &amp; ML) student building LLM tool-calling systems, secure Python/FastAPI backends, RAG pipelines and full-stack products.</p>
   <div className="pro__actions"><a className="pro__btn pro__btn--solid" href="?view=city">Explore AI City</a>
   <a className="pro__btn" href={LINKS.resume} download>Download resume (PDF)</a>
   <a className="pro__btn" href="./">Cinematic portfolio</a><a className="pro__btn" href="?view=lite">Lite version</a></div>
  </header>
  <main>
   <section aria-labelledby="pro-projects"><h2 id="pro-projects">Featured projects</h2><div className="pro__grid">
    {PROJECTS.map(p=><article key={p[0]} className="pro__card"><p className="pro__kicker">{p[1]}</p><h3>{p[0]}</h3><p>{p[2]}</p><p className="pro__stack">{p[3]}</p>{p[4]&&<a href={p[4]} target="_blank" rel="noopener noreferrer">Public repository ↗</a>}</article>)}
   </div></section>
   <section aria-labelledby="pro-skills"><h2 id="pro-skills">Technical skills</h2>
    <ul className="pro__chips">{['Python','FastAPI','LLM tool calling','RAG','REST APIs','TypeScript','React','Node.js','Java','PostgreSQL','MongoDB','Docker','Git','Automated testing'].map(s=><li key={s}>{s}</li>)}</ul></section>
   <section aria-labelledby="pro-edu"><h2 id="pro-edu">Education &amp; achievements</h2>
    <p><strong>NIET, Greater Noida</strong> — B.Tech CSE (AI &amp; ML), graduating 2027, CGPA 8.25.</p>
    <ul><li>Second Runner-Up (third on theme), Global AI Summit Hackathon — 1,000+ teams.</li>
    <li>Oracle Certified Foundations Associate — Agentic AI (2026).</li>
    <li>Deep Learning for Developers, Infosys Springboard (2025).</li></ul></section>
   <section aria-labelledby="pro-contact"><h2 id="pro-contact">Contact</h2>
    <p><a href={`mailto:${LINKS.email}`}>{LINKS.email}</a> · <a href={LINKS.github} target="_blank" rel="noopener noreferrer">GitHub ↗</a> · Greater Noida, India</p></section>
  </main></div>;
}
