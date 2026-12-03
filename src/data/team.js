// Single source of truth for the four people on the achievement stage.
// Every consumer (3D characters, floating labels, the credit panel, the Lite version)
// looks members up by `id`. Nothing maps a name to a character by array position.
//
// `position` is the spot in the stage formation, as an offset from FORMATION_ORIGIN.
// The three teammates are generic stylised characters in distinct outfits; they are
// deliberately not likenesses (no reference photos were supplied).

const BASE = import.meta.env.BASE_URL;

export const FORMATION_ORIGIN = [0, 0, -98.6];

export const TEAM_MEMBERS = [
  {
    id: 'shyam',
    name: 'SHYAM MOHAN VISHWAKARMA',
    displayName: 'Shyam Mohan Vishwakarma',
    labelLines: ['SHYAM', 'MOHAN VISHWAKARMA'],
    role: 'PORTFOLIO OWNER',
    model: `${BASE}models/shyam_avatar.glb`,
    position: [-4.5, 0, 0],
    delay: 0,
    // Shyam is the scroll-driven main character (Character.jsx); his look is authored in the avatar GLB.
    mainCharacter: true,
  },
  {
    id: 'arpit',
    name: 'ARPIT',
    displayName: 'Arpit',
    labelLines: ['ARPIT'],
    role: 'TEAM MEMBER',
    model: `${BASE}models/team/arpit.glb`,
    position: [-1.5, 0, 0],
    delay: 0.2,
    idle: 'Idle',
    idleSpeed: 0.92,
    follow: [-3.2, 13],
    palette: { LightBrown: '#2f6f6a', LightBlue: '#2d3a55', Red_Dark: '#d9d2c2', White: '#f2efe6', Hair: '#1a120d', Skin: '#b97a4f', Skin_Darker: '#a56a42' },
  },
  {
    id: 'prakhar',
    name: 'PRAKHAR',
    displayName: 'Prakhar',
    labelLines: ['PRAKHAR'],
    role: 'TEAM MEMBER',
    model: `${BASE}models/team/prakhar.glb`,
    position: [1.5, 0, 0],
    delay: 0.4,
    idle: 'Idle_Neutral',
    idleSpeed: 1,
    follow: [3, 14.5],
    palette: { Purple: '#4a6a8f', LightBlue: '#2b2f3a', White: '#eeeae0', Hair: '#3a2a1c', Skin: '#d8a27a' },
  },
  {
    id: 'pranav',
    name: 'PRANAV',
    displayName: 'Pranav',
    labelLines: ['PRANAV'],
    role: 'TEAM MEMBER',
    model: `${BASE}models/team/pranav.glb`,
    position: [4.5, 0, 0],
    delay: 0.6,
    idle: 'Idle',
    idleSpeed: 1.08,
    follow: [6, 16],
    palette: { Suit: '#2a3550', Tie: '#b9722e', White: '#f4f1ea', Hair: '#15110f', Skin: '#8a5a3a' },
  },
];

export const memberById = (id) => TEAM_MEMBERS.find((m) => m.id === id);
