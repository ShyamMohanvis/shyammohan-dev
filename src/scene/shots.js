// Cinematography. Authoritative world-space camera keys along story progress,
// crafted for cinematic third-person framing where Shyam is heroically framed,
// clearly visible, and occupying ~40-55% of viewport height without being dwarfed.

export const SHOTS = [
  // 1 · Rooftop arrival (z = 0 to -46)
  // Dramatic front three-quarter hero establishing shot
  { p: 0, pos: [-0.95, 1.42, 2.85], look: [0.05, 1.25, 0], fov: 33 },
  // Subtle push-in as visitor initiates exploration
  { p: 0.02, pos: [-1.1, 1.48, -0.2], look: [0.0, 1.28, -3.2], fov: 35 },
  // Third-person over-the-shoulder tracking down the terrace
  { p: 0.045, pos: [1.2, 1.55, -19.5], look: [-0.2, 1.35, -24.5], fov: 37 },
  { p: 0.07, pos: [0.95, 1.58, -42.8], look: [-0.15, 1.38, -47.5], fov: 38 },

  // 2 · Achievement chamber (z = -98)
  // Transition through auditorium doors
  { p: 0.09, pos: [0.6, 1.7, -68.0], look: [-0.1, 1.45, -74.0], fov: 40 },
  { p: 0.11, pos: [0.0, 1.85, -88.5], look: [0.0, 1.55, -96.0], fov: 41 },
  // Stage reveal: closer group shot framing all 4 teammates & trophy
  { p: 0.13, pos: [0.0, 2.1, -91.2], look: [0.0, 1.62, -98.6], fov: 41, w: 10.5 },
  { p: 0.155, pos: [0.0, 2.12, -91.0], look: [0.0, 1.62, -98.6], fov: 41, w: 10.5 },
  { p: 0.18, pos: [0.0, 2.15, -90.8], look: [0.0, 1.64, -98.6], fov: 41, w: 10.5 },
  { p: 0.205, pos: [0.0, 2.15, -90.8], look: [0.0, 1.64, -98.6], fov: 41, w: 10.5 },
  // Exit stage and walk to clinical corridor
  { p: 0.22, pos: [1.1, 1.55, -118.5], look: [-0.15, 1.35, -123.5], fov: 39 },

  // 3 · Healthcare world / AI MediBridge (z = -165)
  // Approach clinic
  { p: 0.245, pos: [1.25, 1.52, -148.0], look: [-0.15, 1.32, -153.5], fov: 37 },
  // Presentation shot: Shyam framed in 3/4 medium shot on the left, hospital workspace on right
  { p: 0.27, pos: [-2.2, 1.52, -161.6], look: [0.35, 1.32, -165.2], fov: 36 },
  { p: 0.30, pos: [-2.1, 1.54, -161.8], look: [0.35, 1.32, -165.2], fov: 36 },
  { p: 0.33, pos: [-2.0, 1.56, -162.0], look: [0.35, 1.32, -165.2], fov: 36 },
  { p: 0.355, pos: [-2.1, 1.55, -161.8], look: [0.35, 1.32, -165.2], fov: 36 },
  { p: 0.375, pos: [-2.2, 1.52, -161.6], look: [0.35, 1.32, -165.2], fov: 36 },
  // Walk from clinic to urban environment
  { p: 0.40, pos: [1.15, 1.55, -194.5], look: [-0.15, 1.35, -199.5], fov: 38 },

  // 4 · Civic city / CivicLens AI (z = -240)
  // Enter city street
  { p: 0.425, pos: [1.2, 1.54, -222.0], look: [-0.15, 1.35, -227.0], fov: 38 },
  // Inspection & triage: medium hero framing beside the civic infrastructure scene
  { p: 0.45, pos: [-2.1, 1.55, -236.4], look: [0.4, 1.35, -240.2], fov: 37 },
  { p: 0.48, pos: [-2.0, 1.56, -236.6], look: [0.4, 1.35, -240.2], fov: 37 },
  { p: 0.51, pos: [-1.9, 1.58, -236.8], look: [0.4, 1.35, -240.2], fov: 37 },
  { p: 0.535, pos: [-2.0, 1.56, -236.6], look: [0.4, 1.35, -240.2], fov: 37 },
  { p: 0.555, pos: [-2.1, 1.55, -236.4], look: [0.4, 1.35, -240.2], fov: 37 },
  // Walk from city to transit terminal
  { p: 0.58, pos: [1.15, 1.55, -276.5], look: [-0.15, 1.35, -281.5], fov: 38 },

  // 5 · Transportation world / DigiMARG (z = -325)
  // Approaching transit bay
  { p: 0.60, pos: [1.2, 1.54, -308.0], look: [-0.15, 1.35, -313.0], fov: 38 },
  // Terminal presentation: hero medium shot framing Shyam and transit telemetry
  { p: 0.62, pos: [-2.05, 1.54, -321.4], look: [0.35, 1.35, -325.2], fov: 36 },
  { p: 0.65, pos: [-1.95, 1.56, -321.6], look: [0.35, 1.35, -325.2], fov: 36 },
  { p: 0.68, pos: [-1.9, 1.58, -321.8], look: [0.35, 1.35, -325.2], fov: 36 },
  { p: 0.70, pos: [-2.0, 1.56, -321.6], look: [0.35, 1.35, -325.2], fov: 36 },
  { p: 0.715, pos: [-2.05, 1.54, -321.4], look: [0.35, 1.35, -325.2], fov: 36 },
  // Walk toward hotel lobby
  { p: 0.74, pos: [1.15, 1.55, -356.5], look: [-0.15, 1.35, -361.5], fov: 38 },

  // 6 · Hospitality world / NamasteStay (z = -400)
  // Entrance into lobby
  { p: 0.76, pos: [1.2, 1.54, -384.0], look: [-0.15, 1.35, -389.0], fov: 38 },
  // Hotel presentation framing
  { p: 0.78, pos: [-2.05, 1.54, -396.4], look: [0.35, 1.35, -400.2], fov: 36 },
  { p: 0.81, pos: [-1.95, 1.56, -396.6], look: [0.35, 1.35, -400.2], fov: 36 },
  { p: 0.835, pos: [-1.9, 1.58, -396.8], look: [0.35, 1.35, -400.2], fov: 36 },
  { p: 0.855, pos: [-2.05, 1.54, -396.4], look: [0.35, 1.35, -400.2], fov: 36 },
  // Walk toward penthouse terrace
  { p: 0.88, pos: [1.15, 1.55, -432.5], look: [-0.15, 1.35, -437.5], fov: 38 },

  // 7 · Final destination / Penthouse (z = -476)
  // Ascending to sunrise balcony
  { p: 0.91, pos: [1.05, 1.55, -458.0], look: [-0.1, 1.35, -463.0], fov: 37 },
  { p: 0.94, pos: [0.85, 1.5, -471.5], look: [-0.05, 1.35, -475.5], fov: 35 },
  // Turn around & close-up hero reveal: golden sunrise, direct eye contact
  { p: 0.97, pos: [0.55, 1.42, -472.8], look: [0.0, 1.35, -476.0], fov: 32 },
  { p: 1.0, pos: [0.5, 1.42, -472.6], look: [0.0, 1.35, -476.0], fov: 31 },
];

// Gestures and look targets while the character stands in a scene. `at` is the
// share of the scene's stand stretch (story.seq).
export const BEATS = {
  1: [
    { at: 0, gesture: null, focus: null },
    { at: 0.2, gesture: null, focus: [0, 2.1, -98.6] },
    { at: 0.55, gesture: 'celebrate', focus: null },
    { at: 0.88, gesture: 'wave', focus: null },
  ],
  2: [
    { at: 0, gesture: 'point', focus: [2.2, 1.4, -165] },
    { at: 0.25, gesture: 'present', focus: [2.2, 1.4, -165] },
    { at: 0.55, gesture: 'point', focus: [2.2, 1.6, -165] },
    { at: 0.85, gesture: 'present', focus: null },
  ],
  3: [
    { at: 0, gesture: 'point', focus: [2.0, 0.8, -240] },
    { at: 0.25, gesture: 'present', focus: null },
    { at: 0.5, gesture: 'point', focus: [1.8, 1.5, -240] },
    { at: 0.75, gesture: 'point', focus: [2.0, 0.8, -240] },
    { at: 0.9, gesture: 'present', focus: null },
  ],
  4: [
    { at: 0, gesture: 'point', focus: [2.2, 1.5, -325] },
    { at: 0.3, gesture: 'point', focus: [2.2, 1.8, -325] },
    { at: 0.6, gesture: 'present', focus: null },
    { at: 0.88, gesture: 'celebrate', focus: null },
  ],
  5: [
    { at: 0, gesture: 'present', focus: null },
    { at: 0.3, gesture: 'point', focus: [2.0, 1.6, -400] },
    { at: 0.55, gesture: 'point', focus: [2.0, 1.9, -400] },
    { at: 0.85, gesture: 'present', focus: null },
  ],
  6: [
    { at: 0, gesture: null, focus: null },
    { at: 0.6, gesture: 'wave', focus: null },
  ],
};
