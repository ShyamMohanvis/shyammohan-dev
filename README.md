# SHYAM — interactive 3D portfolio

A cinematic, scroll-driven 3D story of **Shyam Mohan Vishwakarma**: full-stack developer and B.Tech CSE (AI & ML) undergraduate at NIET, Greater Noida (2027).

Scroll to walk a stylised character through seven connected scenes. In each project scene the character stops, the set plays the project's story, and a card walks through **Problem → Frustration → Solution → Workflow → Architecture → Result**, tagging every step as *Built*, *Demo data* or *Documented*.

| Scene | Set | What happens |
| --- | --- | --- |
| 01 Arrival | Rooftop at blue hour | Cinematic dolly-in, wave, **Enter my world**; skills, education and journey objects |
| 02 Achievement | Awards auditorium | Spotlight, trophy rises, confetti, **Second Runner-Up · Global AI Summit Hackathon · 1000+ teams**, link to Civic Lens AI |
| 03 Healthcare | Clinic | **AI MediBridge**: scattered records → upload → OCR → seven-stage reasoning → 16-section cited report → generic medicine prices → four portals |
| 04 Civic city | Street at dusk | **Civic Lens AI**: pothole → fragmented channels → photo → classification → duplicate check → routing → field worker → proof → status |
| 05 Transport | Bus terminal | **DigiMARG**: no information → live map → bus → ETA → seats → conductor → manager → Green Points (all marked demo data) |
| 06 Hospitality | Hotel lobby | **NamasteStay**: browse → sign up → list with photos → review → owner-only edit (no AI, none claimed) |
| 07 Final | Penthouse | Résumé, GitHub, LinkedIn, LeetCode, email, contact form |

Every project also has a full **Case file** panel and a **Skip** button, and a **Lite version** gives the same content as plain HTML.

## Stack

React 19 · Vite · Three.js · React Three Fiber v9 · Drei · GSAP + ScrollTrigger + `@gsap/react` · plain CSS · Vercel.

## How it works

- **One controller.** `ScrollTrigger` is the only thing that reads scroll. It writes `story.target`; `src/scene/Director.jsx` damps it into `story.progress` and derives character position, heading, speed, scene, the scene's *sequence* progress (`story.seq`), scripted gestures and the story-card step. Scrolling backwards plays everything in reverse.
- **Stand and walk.** `src/lib/world.js` maps progress to a path with flat stretches. While the visitor scrolls through a flat stretch the character holds still and the set plays; between them he walks.
- **Authored camera.** `src/scene/shots.js` holds absolute camera keys and per-scene character beats (point, present, celebrate, wave).
- **Sets** (`src/scene/sets/`) are procedural: PBR materials, canvas-painted signage and screens, instanced seats and confetti, procedural reflections. Props read `story.seq` and are pure functions of it.
- **Character.** Quaternius "Hoodie Character" (CC0). Idle, walk, run, wave and present are blended clips; pointing, celebrating, looking and nodding are procedural bone aiming (`src/scene/Character.jsx`).
- **Performance.** Sets mount about one scene ahead and unmount behind, a fixed pool of point lights follows the character, DPR adapts, and phones get a low tier.
- **Fallbacks.** No WebGL, a lost context, a crash or `prefers-reduced-motion` show an accessible HTML version.

See [docs/REDESIGN_AND_PERFORMANCE.md](docs/REDESIGN_AND_PERFORMANCE.md) for the review and audit, and [docs/ASSETS.md](docs/ASSETS.md) for licences and content provenance.

## Run it

```bash
npm install
npm run dev        # http://localhost:5173
npm run build      # production build in dist/
npm run preview    # serve the production build
npm test           # unit tests (the achievement team data and formation)
```

### Contact form

Works without configuration: it opens the visitor's email client with the message prefilled. To send through EmailJS, copy `.env.example` to `.env.local` and fill the three `VITE_EMAILJS_*` values (public client keys).

## Deploy to Vercel

`vercel.json` is configured (Vite framework, `dist` output, SPA rewrite, cache and security headers).

```bash
npm i -g vercel
vercel login
vercel --prod
```

The canonical URL and Open Graph tags are filled in at build time from `VERCEL_PROJECT_PRODUCTION_URL` (override with `SITE_URL`).

## Content

Copy lives in `src/data/content.js`, `src/data/projects.js` and `src/data/stories.js`. To add a project, append to `PROJECTS`, add a story to `STORIES`, and build a set in `src/scene/sets/`.
