// The four projects, each written as a pain-point story. Facts come from the
// projects' own documentation and repositories (see stories.js for step-level tags).

const BASE = import.meta.env.BASE_URL;
const shot = (name) => `${BASE}shots/${name}`;

export const PROJECTS = [
  {
    id: 'medibridge',
    type: 'project',
    name: 'AI MediBridge',
    tag: 'Healthcare coordination · Clinical decision support',
    when: '2026',
    color: '#4aa7b5',
    oneLiner: 'Scattered medical records become one evidence-grounded, plain-language view.',
    problem:
      'In India, patients carry paper files, films and WhatsApp PDFs between visits. Doctors get unorganised histories in ten-minute slots, and families struggle with costs, government schemes and medicine prices.',
    frustration: 'Reports are full of jargon, costs are unclear, scheme rules are hard to follow and branded medicines are expensive.',
    solution:
      'One platform with four role portals (patient, doctor, nurse, hospital operations) and two private AI services: MedInsight turns uploaded records into a 16-section, source-cited report, and GenericMeds compares branded and generic medicine prices.',
    workflow: ['Upload PDFs, scans and photos', 'Dual OCR and entity extraction', 'Seven-stage clinical reasoning with guideline retrieval', 'Structured 16-section report with citations', 'Generic medicine equivalence and price comparison'],
    architecture: [
      'Monorepo: React 19 + TypeScript + Vite portals on shared UI, design-token, i18n and API-client packages',
      'Node 22 + Express 5 gateway with MongoDB, Argon2id sessions, role checks and an append-only audit log',
      'MedInsight (FastAPI): PyMuPDF and Tesseract OCR with Gemini vision fallback, hybrid RAG (ChromaDB + BM25 + RRF), seven-stage engine, schema-validated report',
      'GenericMeds (FastAPI): PMBJP Jan Aushadhi and NPPA data in SQLite, equivalence matching, narrow-therapeutic-index guardrails',
    ],
    result: [
      'Documented test baseline: 296 of 296 tests passing with strict TypeScript.',
      'Risk language is qualitative only (low, moderate, high, uncertain). Every finding must cite a source.',
      'AI assists; qualified clinicians keep diagnostic and prescribing authority.',
    ],
    stack: ['React 19', 'TypeScript', 'Node.js', 'Express 5', 'MongoDB', 'FastAPI', 'ChromaDB', 'Tesseract OCR', 'Gemini API'],
    contribution: ['The project documentation describes the full monorepo. Demo mode uses synthetic personas and simulated integrations.'],
    caveat:
      'Not cleared for clinical use. Demo mode simulates ABDM, digital signatures and ambulance telematics. A clinical safety audit, penetration test and legal review are still required.',
    shots: [],
    github: null,
    live: null,
  },
  {
    id: 'civic',
    type: 'project',
    name: 'Civic Lens AI',
    tag: 'Hackathon · AI for Social Good',
    when: 'Jan 2026',
    color: '#e0953f',
    oneLiner: 'One issue. One report. Transparent action.',
    problem:
      'Civic complaints arrive through phone calls, letters, email, social media and portals. The same issue is reported many times, goes to the wrong department, and the citizen never sees what happened.',
    frustration: 'Citizens do not know which office to approach or whether their report went through. Authorities see duplicates and no accountability.',
    solution:
      'A web and mobile platform where a citizen photographs an issue; location is attached, an AI-assisted classifier suggests a category, nearby duplicates are checked, the report is routed to a department queue and its status is tracked end to end. An SOS flow handles emergencies.',
    workflow: ['Photo and location', 'AI-assisted category', 'Duplicate check within 100 m', 'Department routing to an admin queue', 'Status tracking for the citizen'],
    architecture: [
      'React + Vite client with Tailwind, ShadCN UI and Leaflet maps',
      'Node.js + Express API, MongoDB, Multer and Cloudinary for images, Socket.IO for live status',
      'Pluggable AI classification service (the public repository ships a mock classifier; an image dataset lives in ai_detectron/)',
      'The documented v2.0 specification adds field-worker evidence validation, dual SLA timers and hardened security. Those are design targets, not claimed as built.',
    ],
    result: [
      'Second Runner-Up at the Global AI Summit Hackathon: Top 3 among 1,000+ teams and ₹15,000 team prize money (January 2026), won by a team of four: Shyam Mohan Vishwakarma, Arpit, Prakhar and Pranav.',
      'No resolution statistics are claimed; the specification’s targets are goals, not outcomes.',
    ],
    stack: ['React', 'Vite', 'Node.js', 'Express', 'MongoDB', 'Socket.IO', 'Leaflet', 'Cloudinary'],
    contribution: ['Team project with Arpit, Prakhar and Pranav. Shyam’s résumé scope: AI-assisted classification, routing, SOS emergency complaints and live tracking dashboards.'],
    caveat: 'The classifier is a mock by default in the public repository. Field-worker and evidence flows are specified in the v2.0 documentation.',
    shots: [{ src: shot('civic-hero.webp'), caption: 'Civic Lens AI home' }],
    github: 'https://github.com/ShyamMohanvis/CIVIC-LENS-AI',
    live: null,
  },
  {
    id: 'digimarg',
    type: 'project',
    name: 'DigiMARG',
    tag: 'Smart India Hackathon 2025 · Transport',
    when: 'Nov – Dec 2025',
    color: '#d6483b',
    oneLiner: 'Making every journey smarter, connected and greener.',
    problem:
      'Commuters in the Punjab region cannot tell where a bus is, when it will arrive, which route to take or whether there will be a seat. Operators have little connected visibility.',
    frustration: 'Waiting at a stop with no useful information, unsure whether the bus is late, full or gone.',
    solution:
      'Real-time bus tracking on a live map, route exploration, AI-powered ETA and seat forecasts, a conductor panel, a transport manager dashboard and a Carbon Reduction Initiative that rewards green trips with points.',
    workflow: ['Open the live map and route explorer', 'Bus position updates in real time', 'ETA and seat forecast', 'Conductor updates occupancy', 'Manager dashboard for the fleet', 'Carbon savings turn into Green Points'],
    architecture: [
      'React 19 + Tailwind CSS 4 front end with Framer Motion',
      'Firebase Realtime Database for live location and seat state',
      'Leaflet and OpenStreetMap for maps and route visualisation',
      'AI services for ETA, seat availability and carbon estimates (a local development server)',
    ],
    result: [
      'Live demo on Netlify with rider, conductor and transport manager experiences.',
      'Green Points rule: 100 g CO₂ saved = 1 point, with a leaderboard and rewards.',
    ],
    stack: ['React', 'Tailwind CSS', 'Firebase', 'Leaflet.js', 'Framer Motion', 'Netlify'],
    contribution: ['Built the tracking platform and its AI-powered modules for seat availability and carbon footprint estimation.'],
    caveat: 'DEMO / SIMULATED DATA: bus positions, ETAs and trip values are illustrative.',
    shots: [{ src: shot('digimarg-route.webp'), caption: 'DigiMARG route visual' }],
    github: 'https://github.com/ShyamMohanvis/DigiMARG',
    live: 'https://bus-tracking-systemm.netlify.app/',
  },
  {
    id: 'namaste',
    type: 'project',
    name: 'NamasteStay',
    tag: 'Full stack · Accommodation listings',
    when: 'May – Jul 2024',
    color: '#d1704f',
    oneLiner: 'Browse stays, list yours with photos, leave honest reviews.',
    problem: 'Small hosts need a simple way to publish a stay with photos, and travellers need to browse listings and read honest reviews.',
    frustration: 'Photos in chats, prices by phone, no reviews and no clear ownership of a listing.',
    solution:
      'A server-rendered full-stack app: sign up and log in, browse listings, create listings with image uploads, leave rated reviews, and let only owners edit or delete their own listings.',
    workflow: ['Browse listings', 'Sign up or log in', 'Create a listing with photos', 'Leave a rated review', 'Owner-only edit and delete'],
    architecture: [
      'MVC on Node.js + Express with EJS views and Bootstrap 5',
      'MongoDB with Mongoose; sessions stored with connect-mongo; Passport local authentication',
      'Multer + Cloudinary for uploads; Joi for server-side validation',
      'Deployed on Render',
    ],
    result: [
      'Live deployment with authentication, listing CRUD and reviews.',
      'The repository contains no AI features and no booking flow, so none are claimed.',
    ],
    stack: ['Node.js', 'Express', 'MongoDB', 'EJS', 'Passport', 'Cloudinary', 'Joi', 'Render'],
    contribution: ['Designed and built the full-stack platform, designed the REST APIs and deployed the app.'],
    caveat: 'No AI features and no booking flow exist in this project.',
    shots: [
      { src: shot('namaste-1.webp'), caption: 'Explore listings' },
      { src: shot('namaste-3.webp'), caption: 'Listing flow' },
      { src: shot('namaste-4.webp'), caption: 'Reviews' },
    ],
    github: 'https://github.com/ShyamMohanvis/NamasteStay',
    live: 'https://namastestay-qyfp.onrender.com',
  },
];

export const CERTIFICATIONS = ['Deep Learning for Developers (Sept 2025)', 'ReactJS Certification (Aug 2025)'];
