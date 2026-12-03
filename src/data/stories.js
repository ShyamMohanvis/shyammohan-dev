import { TEAM_MEMBERS } from './team';

// Pain-point stories. Each project plays as: problem -> frustration -> solution ->
// workflow -> architecture -> result. Every step is tagged with how real it is:
//   built      implemented in the project's repository
//   simulated  shown with demo / synthetic / mock data
//   spec       described in the project's documentation, not claimed as built
// Sources: MediBridge SYSTEM_DOCUMENTATION_AND_ARCHITECTURE.md + KNOWN_LIMITATIONS.md,
// CIVIC_LENS_DOCUMENTATION.md (v2.0 spec) + public repo README, DigiMARG README, NamasteStay README/DOCUMENTATION.md.

export const STAGES = [
  { id: 'problem', label: 'Problem' },
  { id: 'frustration', label: 'Frustration' },
  { id: 'solution', label: 'Solution' },
  { id: 'workflow', label: 'Workflow' },
  { id: 'architecture', label: 'Architecture' },
  { id: 'result', label: 'Result' },
];

export const STATUS = {
  built: { label: 'Built', hint: 'Implemented in the repository' },
  simulated: { label: 'Demo data', hint: 'Shown with simulated or synthetic data' },
  spec: { label: 'Documented', hint: 'Described in the project documentation, not claimed as built' },
};

export const REPORT_SECTIONS = [
  'Executive summary', 'Patient overview', 'Documents processed', 'Timeline',
  'Chronic conditions', 'Lab results', 'Trends', 'Potential risks',
  'Treatment options', 'Medication and allergies', 'Preventive care', 'Gaps and contradictions',
  'Questions for doctor', 'Urgent findings', 'References', 'Limitations',
];

export const STORIES = {
  medibridge: {
    steps: [
      { at: 0, stage: 'problem', title: 'Records scattered everywhere', quote: 'Paper files, films and WhatsApp PDFs across every visit.', status: 'built',
        visual: { kind: 'chips', messy: true, items: ['Lab report.pdf', 'Prescription (photo)', 'X-ray film', 'Discharge summary', 'WhatsApp PDF', 'Old clinic file'] } },
      { at: 0.12, stage: 'frustration', title: 'Reports nobody can read', quote: '“What does this say? Is it serious? What will it cost?”', status: 'built',
        visual: { kind: 'chips', messy: true, items: ['HbA1c 8.2 %', 'Creatinine ↑', 'eGFR?', 'ACEi + ARB?', 'Package inclusions?', 'Which scheme?'] } },
      { at: 0.24, stage: 'solution', title: 'Upload everything once', status: 'built',
        visual: { kind: 'flow', nodes: ['PDF', 'Scan', 'Photo', 'MedInsight'], active: 3 } },
      { at: 0.36, stage: 'workflow', title: 'OCR and extraction', status: 'built',
        visual: { kind: 'flow', nodes: ['Validate files', 'Digital PDF / Tesseract OCR', 'Gemini Vision fallback', 'Entities and units'], active: 1 } },
      { at: 0.48, stage: 'workflow', title: 'Seven-stage clinical reasoning', status: 'built',
        visual: { kind: 'flow', nodes: ['Summary', 'Timeline', 'Patterns', 'Risk', 'Treatment safety', 'Gaps', 'Evidence check'], active: 4 } },
      { at: 0.6, stage: 'result', title: 'An evidence-grounded 16-section report', status: 'built',
        visual: { kind: 'grid', filled: 16 } },
      { at: 0.72, stage: 'solution', title: 'Generic medicine price check', quote: 'Illustrative example from the documentation, not live prices.', status: 'built',
        visual: { kind: 'compare', left: { label: 'Branded', value: '₹160', sub: 'strip of 5' }, right: { label: 'Jan Aushadhi', value: '₹38', sub: 'strip of 10' }, note: 'Narrow-therapeutic-index drugs are flagged: no substitution without a doctor.' } },
      { at: 0.84, stage: 'architecture', title: 'Four portals, one patient record', status: 'simulated',
        visual: { kind: 'hub', center: 'Patient record', nodes: ['Patient', 'Doctor', 'Nurse', 'Hospital ops'] } },
      { at: 0.94, stage: 'result', title: 'AI assists. Clinicians decide.', status: 'built',
        visual: { kind: 'kpi', items: [{ k: 'Tests passing', v: '296 / 296' }, { k: 'Risk language', v: 'Qualitative only' }, { k: 'Claims', v: 'Source-cited' }] } },
    ],
    caveat:
      'Demo mode uses synthetic personas and simulated ABDM, signatures and ambulance data. Not cleared for clinical use: a safety audit, penetration test, ABDM sandbox review and DPDP legal review are still required.',
  },

  civic: {
    steps: [
      { at: 0, stage: 'problem', title: 'A pothole nobody owns', quote: 'Everyone drives past it. Nobody knows who should fix it.', status: 'built',
        visual: { kind: 'chips', messy: true, items: ['Pothole', 'No owner', 'No report'] } },
      { at: 0.1, stage: 'frustration', title: 'Four channels, no answer', quote: '“Which office? Which number? Did my complaint even go through?”', status: 'built',
        visual: { kind: 'chips', messy: true, items: ['Phone call', 'Letter', 'Email', 'Social media', 'Portal', 'In person'] } },
      { at: 0.2, stage: 'solution', title: 'Take one photograph', status: 'built',
        visual: { kind: 'flow', nodes: ['Camera', 'Location', 'Category', 'Submit'], active: 0 } },
      { at: 0.3, stage: 'workflow', title: 'AI assistance classifies the issue', status: 'simulated',
        visual: { kind: 'flow', nodes: ['Photo', 'Classifier', 'Category: road damage'], active: 1, note: 'The public repository ships a mock classifier; a real model plugs into the same service.' } },
      { at: 0.4, stage: 'workflow', title: 'Duplicate check within 100 m', status: 'built',
        visual: { kind: 'flow', nodes: ['New report', 'Nearby reports (100 m)', 'Merge or create'], active: 1 } },
      { at: 0.5, stage: 'workflow', title: 'Location attached, severity weighed', status: 'spec',
        visual: { kind: 'flow', nodes: ['GPS', 'Severity score', 'Critical → human review'], active: 1, note: 'Severity scoring and human review are in the v2.0 specification.' } },
      { at: 0.6, stage: 'workflow', title: 'Routed to the right authority queue', status: 'built',
        visual: { kind: 'flow', nodes: ['Report', 'Department routing', 'Admin queue'], active: 2 } },
      { at: 0.7, stage: 'workflow', title: 'A field worker gets the task', status: 'spec',
        visual: { kind: 'flow', nodes: ['Queue', 'Assign', 'Field worker app'], active: 2, note: 'Field-worker roles are specified in the v2.0 documentation.' } },
      { at: 0.8, stage: 'workflow', title: 'Geo-tagged proof of repair', status: 'spec',
        visual: { kind: 'flow', nodes: ['Photo within 50 m', 'Timestamp after assignment', 'AI resolution check'], active: 2, note: 'Evidence validation rules from the documentation (Appendix F).' } },
      { at: 0.9, stage: 'result', title: 'The citizen sees the status', quote: 'One issue. One report. Transparent action.', status: 'built',
        visual: { kind: 'timeline', nodes: ['Pending', 'In progress', 'Resolved'], active: 2 } },
    ],
    caveat:
      'The 40–60% faster resolution and 70% fewer duplicates in the documentation are targets, not results. No resolution statistics are claimed.',
  },

  digimarg: {
    steps: [
      { at: 0, stage: 'problem', title: 'Waiting with no information', quote: 'Where is the bus? Will it even come?', status: 'built',
        visual: { kind: 'kpi', items: [{ k: 'Bus location', v: 'Unknown' }, { k: 'Arrival', v: '???' }, { k: 'Seats', v: 'Unknown' }] } },
      { at: 0.1, stage: 'frustration', title: 'No routes, no times, no seats', quote: '“Is this the right stop? Will there be a seat?”', status: 'built',
        visual: { kind: 'chips', messy: true, items: ['Which route?', 'Late?', 'Full?', 'Wrong stop?'] } },
      { at: 0.2, stage: 'solution', title: 'Open the live map', status: 'built',
        visual: { kind: 'flow', nodes: ['Route explorer', 'Live map', 'Bus search'], active: 1 } },
      { at: 0.3, stage: 'workflow', title: 'A bus appears on its route', status: 'simulated',
        visual: { kind: 'flow', nodes: ['Firebase realtime location', 'Leaflet map', 'Bus marker'], active: 2, note: 'GPS positions are simulated in the demo.' } },
      { at: 0.4, stage: 'workflow', title: 'ETA prediction', status: 'simulated',
        visual: { kind: 'kpi', items: [{ k: 'ETA', v: '6 min' }, { k: 'Distance', v: '1.8 km' }, { k: 'Source', v: 'Dev AI service' }] } },
      { at: 0.5, stage: 'workflow', title: 'Seat forecast', status: 'simulated',
        visual: { kind: 'kpi', items: [{ k: 'Seats free', v: '14' }, { k: 'Forecast', v: 'Filling up' }, { k: 'Source', v: 'Conductor + AI' }] } },
      { at: 0.6, stage: 'workflow', title: 'The conductor updates occupancy', status: 'built',
        visual: { kind: 'flow', nodes: ['Conductor panel', 'Seat count', 'Rider app'], active: 0 } },
      { at: 0.7, stage: 'architecture', title: 'The fleet manager sees operations', status: 'built',
        visual: { kind: 'hub', center: 'Firebase', nodes: ['Rider', 'Conductor', 'Manager', 'AI services'] } },
      { at: 0.8, stage: 'workflow', title: 'Carbon savings, calculated', status: 'built',
        visual: { kind: 'kpi', items: [{ k: 'Rule', v: '100 g CO₂ = 1 point' }, { k: 'Trip saved', v: 'Demo value' }, { k: 'Status', v: 'Simulated' }] } },
      { at: 0.9, stage: 'result', title: 'Green Points go up', quote: 'Making every journey smarter, connected and greener.', status: 'built',
        visual: { kind: 'kpi', items: [{ k: 'Green Points', v: '+120' }, { k: 'Leaderboard', v: 'Eco warriors' }, { k: 'Rewards', v: 'Redeemable' }] } },
    ],
    caveat: 'DEMO / SIMULATED DATA: bus positions, ETAs and trip values on this stage are illustrative. The AI service runs as a local development server.',
  },

  namaste: {
    steps: [
      { at: 0, stage: 'problem', title: 'Hosts and travellers, no common place', quote: 'Small hosts need to publish a stay. Travellers need honest reviews.', status: 'built',
        visual: { kind: 'chips', messy: true, items: ['Photos in chats', 'Prices by phone', 'No reviews', 'No ownership'] } },
      { at: 0.16, stage: 'solution', title: 'Browse every listing', status: 'built',
        visual: { kind: 'flow', nodes: ['Explore', 'Listing page', 'Reviews'], active: 0 } },
      { at: 0.32, stage: 'workflow', title: 'Sign up and log in', status: 'built',
        visual: { kind: 'flow', nodes: ['Sign up', 'Passport login', 'Session'], active: 1 } },
      { at: 0.48, stage: 'workflow', title: 'List a stay with photos', status: 'built',
        visual: { kind: 'flow', nodes: ['New listing', 'Joi validation', 'Cloudinary upload', 'MongoDB'], active: 2 } },
      { at: 0.64, stage: 'workflow', title: 'Leave a rated review', status: 'built',
        visual: { kind: 'timeline', nodes: ['Open stay', 'Rate', 'Review'], active: 2 } },
      { at: 0.8, stage: 'architecture', title: 'Only owners can edit', status: 'built',
        visual: { kind: 'flow', nodes: ['Request', 'Auth middleware', 'Owner check', 'Edit / delete'], active: 2 } },
      { at: 0.92, stage: 'result', title: 'Live on Render. No AI, none claimed.', status: 'built',
        visual: { kind: 'kpi', items: [{ k: 'Architecture', v: 'MVC + EJS' }, { k: 'AI features', v: 'None' }, { k: 'Booking', v: 'Not implemented' }] } },
    ],
    caveat: 'NamasteStay is an accommodation listing platform. The repository contains no AI features and no booking flow, so none are shown.',
  },
};

export const ACHIEVEMENT = {
  title: 'Second Runner-Up',
  event: 'Global AI Summit Hackathon',
  prize: '₹15,000',
  prizeLabel: 'Team prize money',
  track: 'AI for Social Good',
  rank: 'Top 3 among 1,000+ teams',
  organisers: ['GLA University', 'TATA Advanced Systems Limited'],
  date: 'January 2026',
  team: TEAM_MEMBERS.map((m) => m.displayName),
  link: 'civic',
};
