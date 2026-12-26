# SHYAM — interactive 3D portfolio

A cinematic, scroll-driven 3D story of **Shyam Mohan Vishwakarma**: AI/full-stack developer and B.Tech CSE (AI & ML) undergraduate at NIET, Greater Noida (2027).

**Live:** [Cinematic portfolio](https://shyammohanvis.github.io/shyammohan-dev/) · [Professional mode](https://shyammohanvis.github.io/shyammohan-dev/?view=professional) · [Interactive AI City](https://shyammohanvis.github.io/shyammohan-dev/?view=city) · [Lite version](https://shyammohanvis.github.io/shyammohan-dev/?view=lite)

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

React 19 · Vite · Three.js · React Three Fiber v9 · Drei · GSAP + ScrollTrigger + `@gsap/react` · plain CSS · GitHub Pages.

## How it works

- **One controller.** `ScrollTrigger` is the only thing that reads scroll. It writes `story.target`; `src/scene/Director.jsx` damps it into `story.progress` and derives character position, heading, speed, scene, the scene's *sequence* progress (`story.seq`), scripted gestures and the story-card step. Scrolling backwards plays everything in reverse.
- **Stand and walk.** `src/lib/world.js` maps progress to a path with flat stretches. While the visitor scrolls through a flat stretch the character holds still and the set plays; between them he walks.
- **Authored camera.** `src/scene/shots.js` holds absolute camera keys and per-scene character beats (point, present, celebrate, wave).
- **Sets** (`src/scene/sets/`) are procedural: PBR materials, canvas-painted signage and screens, instanced seats and confetti, procedural reflections. Props read `story.seq` and are pure functions of it.
- **Character.** The Quaternius Business Man rig (CC0) ships self-hosted with compressed geometry. Idle, walk and run blend by travel speed, with acceleration and turning influencing posture. The lead can wave, point, celebrate, look and nod using procedural bone aiming (`src/scene/Character.jsx`).
- **Performance.** Chapters load near the visitor, a fixed light pool follows the character, and the renderer uses high, balanced desktop, or mobile profiles. Lite loads readable HTML without the 3D runtime.
- **Fallbacks.** No WebGL 2, a lost context, a scene error or `prefers-reduced-motion` show the HTML portfolio. Open it directly with `?view=lite`.

See [docs/REDESIGN_AND_PERFORMANCE.md](docs/REDESIGN_AND_PERFORMANCE.md) for the review and audit, and [docs/ASSETS.md](docs/ASSETS.md) for licences and content provenance.

## Run it

```bash
npm ci
npm run dev        # http://localhost:5173
npm run build      # production build in dist/
npm run preview    # serve the production build
npm test           # world and team unit tests
npm run lint
npx playwright install chromium
npm run test:browser  # build first
```

### Contact form

Works without configuration: it opens the visitor's email client with the message prefilled. To send through EmailJS, copy `.env.example` to `.env.local` and fill the three `VITE_EMAILJS_*` values (public client keys).

## Production

GitHub Pages serves the portfolio. The release workflow verifies the build before publishing from `main`. The build generates static HTML for the project, Lite, and credits routes, along with canonical URLs, social metadata, a sitemap, and robots.txt. [Release and rollback instructions](docs/PRODUCTION_RECOVERY.md)

## Content

Copy lives in `src/data/content.js`, `src/data/projects.js` and `src/data/stories.js`. To add a project, append to `PROJECTS`, add a story to `STORIES`, and build a set in `src/scene/sets/`.

## AI City + Professional mode (feature/ai-city)

- `?view=professional` — recruiter-facing portfolio (intro, projects, skills, education, achievements, resume, Explore AI City).
- `?view=city` — lazy-loaded Interactive AI City: five procedural project districts (Civic Tower, Arohi Intelligence Centre *experimental*, MediBridge Healthcare *synthetic data*, AnimationSLM Studio *prototype*, NamasteStay Hotel), orbit/zoom/pan, day/night, guided tour, minimap, keyboard district list, case-study panels.
- Cinematic portfolio (default) and Lite fallback (`?view=lite`, reduced-motion, no-WebGL) are preserved.
- Arohi/AnimationSLM are labelled research prototypes; no unverified benchmarks are claimed.
