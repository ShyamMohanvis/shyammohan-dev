---
name: portfolio-architect
description: Plan and coordinate work on Shyam's cinematic 3D developer portfolio. Use when decomposing large changes, deciding file ownership, coordinating parallel agents, reviewing architecture, or integrating work.
---

# Portfolio Architect

## Mission
Keep the portfolio coherent, recruiter-readable, technically stable, and visually intentional. Prefer a small number of independently verifiable workstreams over one giant rewrite.

## Before changing anything
1. Read `package.json`, the project tree, the current route/scene structure, and the relevant components.
2. Run `git status --short --branch`. Record the current branch and uncommitted changes. Never assume the branch name.
3. Identify the exact files each task needs. Do not assign overlapping write ownership to concurrent agents.
4. Read the project's own conventions and existing implementation before introducing libraries or architecture.
5. Use Context7 or official documentation for version-sensitive React, Three.js, React Three Fiber, Drei, GSAP, and browser APIs. Never guess APIs from memory when the installed version matters.

## Parallel execution rules
- Split only tasks that are genuinely independent.
- Good split: (A) read-only audit, (B) isolated UI component work, (C) isolated Blender/asset task.
- Bad split: multiple agents editing the same scene controller, route, global CSS, package manifest, or shared scene state.
- Assign explicit file allowlists and deny shared files to all but one integrator.
- Use separate Git worktrees/branches for concurrent code-writing agents when supported. The main agent integrates after review.
- Keep QA initially read-only. It reports exact reproduction steps, affected files, severity, and evidence.
- Never claim parallel execution unless separate agents were actually launched.

## Project content accuracy
The primary portfolio projects are:
- AI MediBridge
- CivicLens AI
- DigiMARG
- AI-Powered NamasteStay

Do not add PMart, GAMEIUM, or unrelated work as primary showcase projects unless the user explicitly changes the brief. Do not invent features, metrics, users, integrations, or production status. Mark simulated GPS, mocked AI, or prototype functionality honestly.

Achievement details, when shown, must remain accurate: Second Runner-Up at the Global AI Summit Hackathon, AI for Social Good; Top 3 among 1,000+ teams; team prize ₹15,000; GLA University × TATA Advanced Systems Limited; January 2026. Keep all four team members distinct and correctly named if the team is visualized.

## Visual direction
- Aim for premium, cinematic, realistic environments—not low-poly placeholder scenes, random neon, or a generic blue/gold color filter.
- Judge actual geometry, materials, textures, lighting, composition, scale, animation, and camera framing. CSS polish alone does not fix weak 3D assets.
- The experience must remain usable as a developer portfolio: readable project information, obvious navigation, working resume/contact paths, responsive layout, and accessible fallbacks.
- Treat the user's original photos as the facial-identity source. AI-generated completion images are estimates for unseen anatomy/clothing only; never claim those details are factual.

## Delivery requirements
For each task report:
- What changed and why.
- Exact files changed.
- Commands/tests run and their actual results.
- Known regressions, tradeoffs, and unfinished work.
- Screenshots or browser evidence for visual work.

Do not merge unreviewed work. Run the available build, lint, type-check, and relevant tests after integration. Do not claim checks passed if they were not run.
