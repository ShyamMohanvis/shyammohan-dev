# Redesign notes, visual review and performance audit

## What changed

| Area | Before | After |
| --- | --- | --- |
| Character | Mixamo grey mannequin, no face or clothes | Quaternius "Hoodie Character" (CC0): hair, face, hoodie, shoes; custom palette; walk, run, idle, wave, present, point, celebrate, nod, look-at, turn to camera |
| World | One procedural forest reused everywhere | Seven distinct sets: rooftop at blue hour, awards auditorium, clinic, city street, bus terminal, hotel lobby, penthouse |
| Storytelling | Captions and click-to-open cards | Each project is a scripted scroll sequence (props animate, the character gestures) plus a story card: **Problem → Frustration → Solution → Workflow → Architecture → Result**, every step tagged Built / Demo data / Documented |
| Achievement | A trophy on a trail | A dedicated sequence: dark hall, spotlight, trophy rising from the stage, medal, gold title, short confetti burst, link to Civic Lens AI |
| Projects | Civic Lens, NamasteStay, DigiMARG, Ocean Rare | AI MediBridge, Civic Lens AI, DigiMARG, NamasteStay (Ocean Rare dropped to match the brief) |
| Camera | Offsets from the character | Authored absolute shots per scene; the character stands still while a scene plays, then walks on |
| UI | Captions only | Story card with stage rail and per-step diagrams, achievement overlay, case-file panel, skip buttons |

The single-controller architecture is unchanged: `ScrollTrigger` writes `story.target`, `Director` derives everything else, and no GSAP tween drives a Three.js transform.

## Storyboard

The seven-scene storyboard was produced first as concept frames (rooftop, auditorium, clinic, civic street, terminal, lobby, penthouse) and the sets were built against it.

## Creative-director review (honest)

Screenshots are in `docs/screenshots/` (`before-*` and `after-*`).

What works:
- Achievement chamber is the strongest scene: spotlight cones, rising trophy, gold confetti, title overlay.
- Clinic, civic street and terminal now read as places, with props that carry the story (flying paper sheets, the 16-section report wall, classification tag, route line, bus arriving).
- The character is clearly a person and reads at every scale.
- Story cards keep each project understandable without reading paragraphs, and always say how real each step is.

Weak spots that remain:
- The character is stylised low-poly, not high-fidelity, and has no facial expressions (no morph targets in the free asset).
- The hotel lobby now has marble pillars, pendants, guest-room doors, lounge seating, a reception rug and flowers, but the room showcase is still a gallery wall of real NamasteStay screenshots, not modelled rooms.
- The terminal (commuters, platform signs, gates) and clinic (plants, blue guide line, staff) are richer, but vehicles and furniture are still primitives, not detailed models.
- Skylines are windowed boxes: fine at distance, flat up close.
- On wide screens the view is now shifted left while a story card is open, so the character stays clear of it. On narrow screens the card still covers the lower part of the view.
- Moving between sets now dips through warm black as the character crosses each door, which hides the cut but is a fade, not a designed transition.

## Performance audit

**Method and caveat.** Draw calls, triangles and memory come from `renderer.info` in the dev build at 1280×720. **Frame rate could not be measured**: the preview browser is software-rendered and throttled, so FPS figures from it would be meaningless. Test on real hardware before claiming 60 FPS.

| Measure | Result |
| --- | --- |
| Draw calls per frame | about 110–255 depending on scene (includes the shadow pass on desktop) |
| Triangles per frame | about 24,000–41,000 |
| Geometries resident | about 195 at start, peaking about 500 mid-journey (was 827 before lazy mounting) |
| Textures resident | grows with canvas textures; disposed when a set unmounts |
| JS (gzip) | about 439 KB total: 3D chunk 351 KB, GSAP 48 KB, app 17 KB, Experience 21 KB |
| CSS (gzip) | about 8 KB |
| Character model | about 500 KB |
| Production `dist/` | about 2.8 MB including fonts and images |
| Console errors | none |

**Techniques in use.** Sets mount about one scene ahead and unmount (R3F disposes geometry and materials, canvas textures are disposed explicitly) once far away. Mounted sets are only drawn when near. A fixed pool of 6 point lights (3 on phones) is reassigned to the nearest lanterns, so the light count never changes and shaders never recompile. Adaptive DPR via `PerformanceMonitor`. Low tier on phones and small screens: no shadows, DPR 1, fewer skyline towers. Meshopt-compressed model. Procedural reflections instead of an HDR download. Reduced-motion and no-WebGL users get an accessible HTML version, and a **Lite version** button is always available.

**Not done / known.**
- Initial JS is still large because the 3D chunk is loaded as soon as the page opens (behind the loader). Measured production build: the shared 3D chunk (`r3f`: three, react-three-fiber, drei, three-stdlib) is 1,291 kB raw / 354 kB gzip, plus the scene code 82 kB / 25 kB, GSAP 125 kB / 48 kB and the app shell 58 kB / 19 kB. Post-processing (bloom) is now a separate 91 kB / 24 kB chunk that only the high tier downloads (it was inside `r3f` before, which was 1,382 kB / 377 kB gzip). Most of the remaining weight is three.js itself, so a further cut would need a different approach, not more splitting.
- Model weight: the main character is 597 kB and each of the three teammates about 500 kB (meshopt-compressed), so roughly 2.1 MB of GLB in total. The teammates download in the background once the achievement set is close; they are not needed before the stage.
- Mounting a set on a long scroll jump can cause a brief hitch.
- No automated end-to-end tests.
- Outside the achievement chamber, mobile was checked at one viewport (375×812) on one scene. The chamber itself was checked at the sizes listed under "Four-character team stage" below.

## Achievement chamber redesign (second pass)

Verified content now shown: **Second Runner-Up**, Global AI Summit Hackathon, AI for Social Good, Top 3 among 1,000+ teams, **₹15,000 team prize money**, GLA University × TATA Advanced Systems Limited, January 2026, and all four team members (Shyam Mohan Vishwakarma, Arpit, Prakhar, Pranav). The copy says it was a team achievement; Civic Lens AI's contribution line was changed to match.

What changed:
- **Overlay:** one grid with fixed order (title, event, prize, track and ranking, organisers, team), so blocks cannot overlap; left column on wide screens over a soft scrim, stacked on phones. The prize counts up in a gold gradient. Overlap was checked by measuring element rectangles at 375×812.
- **Trophy:** turned gold cup with two handles and a finial star, tiered marble pedestal with an engraved plate, rising from the stage. Clickable: opens the award panel (details, prize, team, link to Civic Lens AI) with an **Explore the winning project** button, also in the overlay.
- **Lighting:** beams fade along their length, floor pools replace the blown-out flare, two softer spotlights with a 2048 shadow map, gold glow capped. Controlled bloom (`@react-three/postprocessing`, threshold 0.92) is mounted only in this scene on capable devices. The stage floor is a reflector on desktop.
- **Choreography:** walks onto the stage, looks at the trophy, points, celebrates facing the audience, then waves. Confetti is 140 pieces, one short burst after the team is revealed.
- **Camera:** tighter shots; the view shifts right on wide screens so the 3D focus stays clear of the text column.
- **Reduced motion and no WebGL:** the Lite version has an Achievement section with the same facts.

Limits: FPS for this scene is unmeasured (bloom and the reflector add GPU cost on desktop); on phones the reflector and bloom are off, and the in-world "Trophy" label is hidden on narrow screens so it cannot cover the text (the trophy stays tappable).

## Four-character team stage (third pass)

The stage now holds four separate 3D characters: Shyam (his own model) and Arpit, Prakhar and Pranav (three generic stylised Quaternius characters in distinct outfits, not likenesses; see `docs/ASSETS.md`). One `TEAM_MEMBERS` array in `src/data/team.js` drives the 3D characters, their floating name labels, the credit panel and the Lite version, always looked up by `id`.

- **Choreography:** Shyam walks down the aisle first. The three teammates start 13–16 units behind him, behind the camera and off to different sides, are revealed only while out of sight, then run in from the screen edges (p ≈ 0.105) and take their spots beside the trophy. All four then idle, celebrate together and wave while the labels appear one after another and the camera settles on a team-photo framing. (An earlier version had them appear mid-frame right behind Shyam, with one hiding him; a frame-by-frame probe of projected positions found it.) Every position is a pure function of scroll progress, so scrolling back reverses it; the reveal is the only stateful part and resets below p = 0.07.
- **Arrival probe at five sizes:** a smooth scroll through the arrival with each visible character's projected screen position logged, at 1440×810, 1920×1080, 768×1024, 812×375 and 375×812. At the reveal only Shyam is in frame (at 375×812 the reveal waits for p = 0.1 and one teammate is on the very right edge), and at the end all four are in frame and evenly spaced.
- **Closer team shot on large screens:** at 1440×810 the characters were only about 140px tall (17% of the screen) with lots of unused room, so on landscape screens at 16:9 or wider and at least ~760px tall the final camera sits about 20% closer (`teamShotDolly` in `src/lib/world.js`). Characters are now 183–196px tall at 1440×810 and about 245–263px at 1920×1080. It ramps down smoothly and is off for tablets (aspect under 1.5), so the labels cannot clip at the sides, and short windows move in less so the feet stay clear of the team panel. Measured at 1920×1080, 1440×810, 1366×768, 1280×800, 1280×720 and 1024×768: feet always clear the team panel (smallest margin 33px at 1280×720), labels stay below the headline and inside the screen, and the smallest gap between labels is 93px. Screenshot: `docs/screenshots/achievement-v6-closer-team-shot-desktop.jpg`.
- **Responsive:** the formation narrows on portrait screens (`formation.scale`) and the camera pulls back to fit its width. On short landscape screens (under 560px tall) the headline and prize share one row, the facts become a two-line strip, the team panel becomes a single row, and the camera moves closer so the stage band stays readable. Tablet widths use smaller name labels. The active chapter name in the right-hand nav is hidden in this scene below 1280px because it collided with the right-most label.
- **Checked by measuring label rectangles (no overlaps, all four visible):** 1440×810, 1024×768, 768×1024, 812×375, 667×375, 568×320 and 375×812. Screenshots are in `docs/screenshots/achievement-v5-*`.
- **Also checked:** a forward-and-back scroll tour through all seven scenes logged no errors; the only console output is a `THREE.Clock` deprecation warning from react-three-fiber. The stage now requests the standard (PCF) shadow map explicitly, because the soft one it used to ask for has been removed from this three version. The Lite version lists the achievement, the facts and all four names as a team prize.
- **Keyboard and assistive tech:** the trophy and the "Explore the winning project" button are real buttons. Opening a panel moves focus into it, Escape closes it, and focus now returns to whatever opened it (it used to drop to the page body). The floating 3D name labels are `aria-hidden` because the team panel in the overlay carries the same names.
- **Cleanup:** the teammates' cloned materials are disposed when the stage unmounts, and the celebration pose reuses four scratch vectors instead of allocating new ones every frame.
- **Automated tests:** `npm test` runs 25 vitest checks. Six in `src/lib/world.test.js` pin the team-photo camera distance rule above; the other 19, in `src/data/team.test.js`, cover: exactly four members with unique ids, the four verified names with Shyam first and the only main character, labels matching names, one distinct model file and outfit per person (files must exist), spots ordered left to right at least two units apart and centred on the trophy, everyone on the raised stage, the lead character arriving at Shyam's own spot, the Lite and panel names coming from the same array, and the verified award text and ₹15,000 unchanged. I confirmed they can fail by temporarily swapping a label, overlapping a position and duplicating a model (4 failures), then restored the data. They test the data, not the rendered scene; the rendered checks above were done by hand in the browser.
- **Production build:** everything above was first checked on the dev server, so I also served the built `dist/` (`vite preview`) and checked the achievement stage at 1440×810 and 375×812. All four models and, on desktop only, the bloom chunk loaded; there were no failed requests; the four labels, the celebration and the layout measurements matched the dev server; the only console output was the react-three-fiber `THREE.Clock` warning.
- **Cache headers:** `/models/*` was `immutable` for a year but the model filenames are not content-hashed, so replacing a model under the same name would have left returning visitors on the old one. It is now `max-age=86400, stale-while-revalidate=604800`; hashed `/assets/*` stay `immutable`. This lives in `vercel.json`, which the local preview server ignores, so it is only confirmable after a deploy.
- **Not checked:** frame rate (the preview is software-rendered), real touch devices, screen readers (only the DOM attributes and focus order were checked), and widths between the sizes above.

## Project story card on landscape phones (fourth pass)

Every earlier landscape-phone fix was for the achievement chamber. The four project scenes use a different story card, and on an 812×375 phone it was a full-width bottom sheet covering about 62% of the screen, hiding almost the whole 3D scene.

- **Layout:** on screens under 560px tall and at least 520px wide the card is a right-hand column (up to 25rem, 47% of the width) that clears the chapter dots, scrolls if its content is long, and has compact type. The two buttons move to their own row, and the project tag truncates to one line instead of wrapping to five. Under 640px wide only the active step of the six-step rail is named, because the labels do not fit. Portrait phones, tablets and desktop keep their existing layouts.
- **Camera:** on those screens the view shifts 20% of the width to the left (11% on wide screens, as before) so the character stands in the visible left half.
- **Checked:** 812×375, 667×375 and 568×320 (AI MediBridge and Civic Lens AI), plus 768×1024 and 1440×810 to confirm nothing else moved. At 812×375 the card fits without scrolling; at 667×375 it overflows by 8px; at 568×320 it scrolls (352px of content in 251px). Screenshots: `docs/screenshots/story-card-phone-landscape-*.jpg`.
- **Also checked:** the DigiMARG and NamasteStay cards at 667×375; both fit without scrolling and clear the chapter dots.

### The character was walking behind the card (found while checking the above)

Projecting Shyam's screen position through each project scene's stand showed that, on desktop, he slid behind the story card in two scenes: DigiMARG (20–40% through the stand, x up to 1270 against a card starting at 961) and NamasteStay (40–50%, x up to ~1400). The cause is the authored camera: at DigiMARG p = 0.65 and NamasteStay p = 0.815 it stood well to his left, close to him, looking left at the set, which put him about 40° off-axis. In portrait his feet and lower legs were behind the bottom sheet in all four scenes (by up to 58px) and he was pressed against the right edge. AI MediBridge and Civic Lens AI were already clear on desktop.

- **Framing guard (`CameraRig.jsx`, maths in `framingShift` / `shiftWithin` in `world.js`):** in project scenes the rig measures where he lands and shifts the view just enough to keep him clear of the card, which it reads from the page (re-read four times a second). On landscape screens that is a horizontal clamp (70px clear of the card, and off the left edge); in portrait it keeps his feet 24px above the bottom sheet, his head below the header, and him within a central band. The minimum shifts are hard floors applied immediately, so a fast scroll or a slow frame cannot leave him hidden; easing only applies when the shift is released.
- **Three keyframes moved toward the centre line** (`shots.js`: DigiMARG p = 0.65 and 0.695, NamasteStay p = 0.815), so the guard only has to make small corrections (shifts of 0.06–0.15 on desktop instead of the 0.4+ the old shots would have needed).
- **Measured after:** 1440×810 across the stands of all four scenes (he never lands behind the card; the worst case is x = 900 against a limit of 891); 1024×768 in NamasteStay (x 461–486 against a limit of about 482); 667×375 in NamasteStay and DigiMARG (x 158–239 against a limit of 239, except the DigiMARG 80% drift noted below); and 375×812 for feet and head height in all four scenes (feet 24–60px above the sheet) and sideways position in NamasteStay and DigiMARG (x 56–319). The achievement stage is unchanged (the guard does not run there). Screenshot: `docs/screenshots/namastestay-clear-of-card-desktop.jpg`.
- **Caveats:** at DigiMARG 80% on a landscape phone the card constraint wins and he drifts to the left edge (about x = 40). A view shift of 0.4–0.5 is a strongly off-axis projection; it looked natural in the frames I checked, but it is the thing to look at first on a real device. All the scans ran in a software-rendered preview with a small simulated time step, so the guard's easing at 60 fps is unmeasured (the hard floor does not depend on it).
- **Tests:** 6 more unit tests for the shift maths (31 in total).
- **Not checked:** real phones, and the card-height clamp in portrait when the sheet's content is unusually tall.
