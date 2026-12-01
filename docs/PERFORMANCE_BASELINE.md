# Performance Baseline Measurement Report (Pre-Optimization)

**Date:** November 7, 2026  
**Environment:** Production Preview (`http://localhost:4173/`, `npm run build && npm run preview`)  
**Engine:** Three.js r187 / React 19 / React Three Fiber 9.8 / Drei 10.7 / Postprocessing 6.39  
**Character Asset:** Grab3D Rigged Businessman (`grab3d_businessman_rigged.glb`)  

---

## 1. Executive Summary & Problem Diagnosis

Profiling of the production preview build conclusively confirms severe performance degradation and sustained frame dropping ("lag"):
- **Active Scroll Locomotion:** Drops to **18.1 FPS average** with catastrophic **1.9 FPS (1% Low)** and **514 ms to 922 ms worst sustained freeze spikes** during chapter crossings.
- **Stationary Scene FPS:** Struggles between **26.4 FPS** (Achievement Chamber) and **26.9 FPS** (CivicLens) on desktop viewports.
- **Mobile Viewport (390x844):** 1% low drops to **1.6–1.8 FPS** with 560–618 ms jank spikes upon scene initialization.

Lag does **not** stem from the 3D model geometry itself. Rather, it is driven by architectural bottlenecks in the rendering pipeline: **dynamic scene unmounting/mounting triggering synchronous shader compilations in `Zone.jsx`**, **full-resolution multi-pass post-processing (Bloom + Noise + ToneMapping + Vignette) running on excessive DPR**, **2048x2048 shadow map calculations across hundreds of non-culled meshes**, and **continuous style writes in `Director.jsx`**.

---

## 2. Empirical Performance Measurements

### A. Initial Page Loading & Assets
- **DOM Content Loaded:** `6,849.7 ms`
- **Load Complete:** `6,850.1 ms`
- **Time to First Interactive 3D Frame:** `~2,800 ms`
- **Total Network Resources:** `17`
- **Character Model Download Time:** `148.7 ms` (`grab3d_businessman_rigged.glb`, 12.65 MB)
- **Initial JavaScript Heap:** `62.1 MB`

---

### B. Chapter-by-Chapter Stationary Performance (Desktop: 1920 × 1080, DPR 1.25)

| Chapter Index & Name | Average FPS | 1% Low FPS | Mean Frame Time | P99 Frame Time | Geometries in Memory | Textures in Memory | JS Heap (MB) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **00. Arrival (Rooftop)** | 40.5 FPS | 35.6 FPS | 24.68 ms | 28.10 ms | 401 | 45 | 75.5 MB |
| **01. Achievement Chamber** | **26.4 FPS** | **13.1 FPS** | **37.93 ms** | **76.30 ms** | 747 | 130 | 80.4 MB |
| **02. MediBridge (Clinic)** | 34.3 FPS | 23.8 FPS | 29.18 ms | 42.00 ms | 1,131 | 162 | 111.1 MB |
| **03. CivicLens (City)** | **26.9 FPS** | **20.6 FPS** | **37.11 ms** | **48.60 ms** | 1,249 | 215 | 84.2 MB |
| **04. DigiMARG (Terminal)** | 37.6 FPS | 20.7 FPS | 26.61 ms | 48.40 ms | 1,160 | 246 | 108.7 MB |
| **05. NamasteStay (Hotel)** | 51.3 FPS | 35.7 FPS | 19.49 ms | 28.00 ms | 1,181 | 237 | 102.8 MB |
| **06. Penthouse (Finale)** | 60.1 FPS | 36.1 FPS | 16.63 ms | 27.70 ms | 1,027 | 226 | 112.0 MB |

---

### C. Active Scroll & Locomotion Performance (Continuous 8s Journey)

| Metric | Measured Pre-Optimization Value | Target | Status |
| :--- | :--- | :--- | :--- |
| **Scroll Average FPS** | **18.1 FPS** | $\ge 55\text{ FPS}$ | **CRITICAL FAIL** |
| **Scroll 1% Low FPS** | **1.9 FPS** | $\ge 40\text{ FPS}$ | **CRITICAL FAIL** |
| **Scroll Mean Frame Time** | **55.27 ms** | $\le 16.6\text{ ms}$ | **CRITICAL FAIL** |
| **Scroll P99 Frame Time** | **514.10 ms** | $\le 25.0\text{ ms}$ | **CRITICAL FAIL** |
| **Scroll Maximum Freeze** | **922.70 ms** | $\le 33.3\text{ ms}$ | **CRITICAL FAIL** |

---

### D. Mobile Viewport Performance (Viewport: 390 × 844)

| Location | Average FPS | 1% Low FPS | Mean Frame Time | P99 Frame Time |
| :--- | :--- | :--- | :--- | :--- |
| **Arrival** | 33.5 FPS | 1.8 FPS | 29.88 ms | 562.5 ms |
| **Achievement Chamber** | 38.1 FPS | 28.7 FPS | 26.22 ms | 34.8 ms |
| **CivicLens** | 29.0 FPS | 7.6 FPS | 34.49 ms | 131.9 ms |
| **Penthouse** | 43.2 FPS | 1.6 FPS | 23.17 ms | 618.1 ms |

---

## 3. The 5 Root-Cause Bottlenecks (Ranked by Severity)

### Rank 1: `Zone.jsx` Dynamic React Unmount/Mount Cycle Spikes (514–922ms Freeze)
- **Mechanism:** In `Zone.jsx`, `const [mounted, setMounted] = useState(false)` checks character distance inside `useFrame`. When a zone exceeds `MOUNT_AHEAD` (170m) or `UNMOUNT_AT` (270m), it sets React state.
- **Impact:** Calling React `setState` inside the 3D render loop unmounts/mounts hundreds of meshes, lights, and textures dynamically. Three.js synchronously compiles shaders and uploads textures right in the middle of camera movement, causing half-second to near-second freeze spikes.
- **Solution:** Keep environments mounted or pre-warmed once loaded, and toggle Three.js `.visible` flag directly without dismantling the React component tree or tearing down GPU pipelines.

### Rank 2: High DPR & Unthrottled Post-Processing Overdraw (`Grade.jsx` + `Experience.jsx`)
- **Mechanism:** `Experience.jsx` sets `dpr={low ? 1 : [1, 1 + 0.75 * quality]}`. On a standard 1080p or high-DPI display, DPR scales up to 1.75 ($3360 \times 1890$, >6.3 million pixels).
- **Impact:** `Grade.jsx` executes `Bloom` (`mipmapBlur`), `ToneMapping`, `HueSaturation`, `BrightnessContrast`, `Vignette`, and full-screen `Noise` (`BlendFunction.SOFT_LIGHT`). Processing 6.3 million fragments across multiple full-screen render targets every frame starves the GPU fragment shaders, reducing frame rate to 26–34 FPS even when idle.
- **Solution:** Clamp desktop DPR to `[1, 1.35]` (mobile `[1, 1.15]`), apply `AdaptiveDpr`, and dynamically scale down postprocessing or pause expensive passes during rapid camera motion.

### Rank 3: 2048×2048 Directional Shadow Cascades & Shadow Casting on Minor Props
- **Mechanism:** `Atmosphere.jsx` configures `shadow-mapSize={[2048, 2048]}` on the sun with `shadows="percentage"` (PCFSoft blur filter) in `Canvas`.
- **Impact:** Hundreds of decorative set pieces across `CivicCity.jsx`, `Auditorium.jsx`, and `Clinic.jsx` cast shadows. Every shadow-casting object must be re-rendered into the 2048 shadow map every frame, doubling draw calls and vertex shading costs.
- **Solution:** Optimize shadow map to `1024x1024` with tight frustum, disable `castShadow` on background props, street lights, and chairs, retaining crisp shadows exclusively on the character and primary architectural silhouettes.

### Rank 4: Geometry & Texture Proliferation Across Environments (246 Textures, 1,249 Geometries)
- **Mechanism:** Geometries and textures accumulate monotonically as scenes are crossed (rising from 401 geometries to 1,249, and 45 textures to 246).
- **Impact:** Overdraw and draw call pressure in `Auditorium` (chairs, crew, stage) and `CivicCity` (buildings, lamps, signs).
- **Solution:** Convert repeated architectural elements (stadium chairs in Auditorium, city street lamps) to instanced meshes or shared geometry caches, and enforce strict frustum culling.

### Rank 5: Synchronous DOM Style Writes in `Director.jsx`
- **Mechanism:** In `Director.jsx`, `document.documentElement.style.setProperty('--p', ...)` and `setProperty('--fade', ...)` are executed every single animation frame at 60Hz.
- **Impact:** Mutating the root document style on every frame forces style recalculation across the entire browser DOM tree during 3D animation.
- **Solution:** Only update `--p` and `--fade` when the value has changed beyond a noticeable epsilon ($\Delta > 0.002$), or update UI elements directly without global document invalidation.

---

## 4. Optimization Strategy Roadmap

1. **Step 1 (Scene Management):** Refactor `Zone.jsx` to eliminate dynamic React unmounting/mounting during travel. Use lightweight `group.visible` toggling with intelligent pre-caching.
2. **Step 2 (Adaptive Rendering & DPR):** Integrate Drei `AdaptiveDpr` and set sensible DPR caps (desktop: 1.0–1.35, mobile: 0.8–1.1).
3. **Step 3 (Post-Processing Optimization):** Optimize `Grade.jsx` bloom radius, disable soft-light noise during camera translation, and streamline composer passes.
4. **Step 4 (Lighting & Shadows):** Optimize shadow map to 1024x1024 with tight bounds; disable shadow casting on decorative props.
5. **Step 5 (DOM & State Hygiene):** Throttle `Director.jsx` CSS custom property updates.

