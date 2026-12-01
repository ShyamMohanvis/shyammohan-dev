// Single source of truth for all copy. Everything here comes from the resume
// (resume.tex), the previous portfolio, or the public READMEs of the repos.

const BASE = import.meta.env.BASE_URL;
const shot = (name) => `${BASE}shots/${name}`;

export const PROFILE = {
  name: 'Shyam Mohan Vishwakarma',
  brand: 'SHYAM',
  role: 'Full-stack developer · AI & ML undergraduate',
  school: 'NIET, Greater Noida',
  degree: 'B.Tech in CSE (AI & ML)',
  graduation: '2027',
};

export const LINKS = {
  github: 'https://github.com/ShyamMohanvis',
  linkedin: 'https://linkedin.com/in/shyam-mohan-vishwakarma',
  leetcode: 'https://leetcode.com/u/shyamm__1/',
  email: 'shyammohanvis@gmail.com',
  resume: `${BASE}resume.pdf`,
};

// Beats are the short lines that follow the character through a chapter.
// `at` is the fraction (0..1) of the chapter at which the beat appears.
// Short captions that follow the character. `at` is the share of the scene.
export const CHAPTER_COPY = [
  {
    kicker: 'Scene 01',
    heading: 'The arrival',
    beats: [
      { at: 0, title: 'SHYAM', body: 'Full-stack developer and AI & ML undergraduate. Four real projects, each explained from the problem it solves.' },
    ],
  },
  {
    kicker: 'Scene 02',
    heading: 'Achievement chamber',
    beats: [
      { at: 0, title: 'The hall goes dark.', body: 'A spotlight finds the stage.' },
      { at: 0.55, title: 'Second Runner-Up.', body: 'Global AI Summit Hackathon, 1,000+ teams.' },
    ],
  },
  {
    kicker: 'Scene 03',
    heading: 'Healthcare world',
    beats: [{ at: 0, title: 'AI MediBridge', body: 'Fragmented records, one evidence-grounded view.' }],
  },
  {
    kicker: 'Scene 04',
    heading: 'Civic city',
    beats: [{ at: 0, title: 'CivicLens AI', body: 'One issue. One report. Transparent action.' }],
  },
  {
    kicker: 'Scene 05',
    heading: 'Transportation world',
    beats: [{ at: 0, title: 'DigiMARG', body: 'Smarter, connected, greener journeys.' }],
  },
  {
    kicker: 'Scene 06',
    heading: 'Hospitality world',
    beats: [{ at: 0, title: 'NamasteStay', body: 'Stays and honest reviews, in one place.' }],
  },
  {
    kicker: 'Scene 07',
    heading: 'Final destination',
    beats: [
      { at: 0, title: 'The next chapter is open.', body: 'Looking for a Software Development Engineer role to build scalable applications.' },
    ],
  },
];

export const MILESTONES = [
  {
    id: 'm-degree',
    type: 'milestone',
    date: '2023',
    title: 'The degree begins',
    body: 'Started B.Tech in Computer Science & Engineering (AI & ML) at NIET, Greater Noida. Strong foundations in data structures, algorithms and OOP.',
  },
  {
    id: 'm-namaste',
    type: 'milestone',
    date: 'May – Jul 2024',
    title: 'First full-stack platform',
    body: 'Built NamasteStay: an accommodation listing platform with authentication, CRUD, image uploads and REST APIs, deployed on Render.',
  },
  {
    id: 'm-intern',
    type: 'milestone',
    date: 'Jul – Aug 2025',
    title: 'Machine Learning Intern',
    body: 'EliteTech Intern. Data preprocessing, feature engineering and supervised model training in Python, then built and evaluated models with Scikit-learn.',
  },
  {
    id: 'm-digimarg',
    type: 'milestone',
    date: 'Nov – Dec 2025',
    title: 'DigiMARG',
    body: 'Real-time bus tracking with React, Firebase and Leaflet, plus AI-powered modules for seat availability and carbon footprint estimation.',
  },
  {
    id: 'm-hackathon',
    type: 'milestone',
    date: 'Jan 2026',
    title: 'Global AI Summit Hackathon: Second Runner-Up',
    body: 'A team of four (Shyam Mohan Vishwakarma, Arpit, Prakhar and Pranav) ranked Top 3 among 1,000+ teams in the AI for Social Good track and won ₹15,000 in team prize money. Organised by GLA University and TATA Advanced Systems Limited. The team built CIVIC LENS AI.',
  },
];

export const EDUCATION = {
  id: 'education',
  type: 'milestone',
  date: '2023 – 2027',
  title: 'Education',
  body: 'B.Tech in CSE (AI & ML), Noida Institute of Engineering and Technology, Greater Noida. CGPA 8.0. Earlier: CBSE Class XII at Urmil Unique Central Academy (2021–22) and CBSE Class X at Don Bosco School (2019–20).',
};

export const SKILLS = [
  {
    id: 'java',
    type: 'skill',
    name: 'Java',
    tagline: 'The language I think in for DSA',
    body: 'Core language for data structures and algorithms practice and object-oriented design.',
    usedIn: ['DSA_V1 (public repo)'],
    color: '#d98a52',
  },
  {
    id: 'javascript',
    type: 'skill',
    name: 'JavaScript',
    tagline: 'Front end and back end',
    body: 'The common thread across every project here, from React front ends to Node.js servers.',
    usedIn: ['Civic Lens AI', 'NamasteStay', 'DigiMARG', 'Ocean Rare'],
    color: '#e6c84a',
  },
  {
    id: 'react',
    type: 'skill',
    name: 'React',
    tagline: 'Component-driven interfaces',
    body: 'My default for interactive front ends. Holds a ReactJS certification (Infosys Springboard, Aug 2025).',
    usedIn: ['Civic Lens AI', 'DigiMARG', 'Resume Builder', 'Ocean Rare', 'This site'],
    color: '#68c7e8',
  },
  {
    id: 'node',
    type: 'skill',
    name: 'Node.js + Express',
    tagline: 'REST APIs and real-time servers',
    body: 'Designed REST APIs, session auth and file-upload pipelines, and added Socket.IO for live updates.',
    usedIn: ['Civic Lens AI', 'NamasteStay', 'Ocean Rare'],
    color: '#7db35f',
  },
  {
    id: 'mongodb',
    type: 'skill',
    name: 'MongoDB',
    tagline: 'Document data with Mongoose',
    body: 'Modelled complaints, listings and reviews as documents, with Mongoose schemas and Atlas hosting.',
    usedIn: ['Civic Lens AI', 'NamasteStay'],
    color: '#4aa361',
  },
  {
    id: 'aiml',
    type: 'skill',
    name: 'AI / ML',
    tagline: 'Specialisation at NIET',
    body: 'Supervised learning with Scikit-learn during my ML internship, plus AI features in my products: classification, ETA prediction, seat availability and carbon estimates.',
    usedIn: ['EliteTech internship', 'Civic Lens AI', 'DigiMARG'],
    color: '#e8a05a',
  },
];


export { PROJECTS, CERTIFICATIONS } from './projects';
