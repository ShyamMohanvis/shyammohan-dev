---
name: cinematic-ui-motion
description: Design and implement the cinematic portfolio interface, scroll narrative, typography, transitions, captions, project panels, responsive layouts, and GSAP motion.
---

# Cinematic UI and Motion

## Design objective
Build a premium cinematic developer portfolio that still behaves like a fast, legible, recruiter-facing website. Visual drama must not hide the work, damage readability, or block navigation.

## Before implementation
- Inspect the existing design system, tokens, typography, global CSS, UI components, and scene/story controller.
- Identify whether GSAP or CSS already owns a given animation. Never let two systems animate the same property.
- Confirm the installed GSAP and React integration versions in the lockfile.
- Capture a baseline screenshot at desktop and mobile widths before changing visual code.

## Interface principles
- Use deliberate hierarchy: one clear primary action per view, restrained supporting labels, readable project summaries, and predictable navigation.
- Use consistent spacing, type scale, alignment, contrast, focus states, and interaction states.
- Keep text contrast readable over moving/bright scenes; add stable backing surfaces or gradients where needed.
- Avoid random glows, excessive glassmorphism, gratuitous outlines, tiny uppercase text, and arbitrary blue/gold grading.
- Keep resume, GitHub, project detail, and contact actions discoverable and functional.
- Respect `prefers-reduced-motion`; provide a reduced-motion experience instead of simply disabling all content.

## Motion rules
- Prefer purposeful transitions tied to story beats, scroll progress, or user interaction.
- Avoid animating layout-heavy properties when transform/opacity will work.
- Use GSAP context or equivalent scoped cleanup. Kill timelines and ScrollTriggers on teardown.
- Do not pin long scenes without testing scroll behavior, mobile height, keyboard navigation, and back/forward navigation.
- Ensure scroll state, scene state, and active section cannot drift apart.
- Avoid scroll hijacking that prevents normal page navigation.

## Review
Check desktop, tablet, mobile, keyboard focus, reduced motion, loading state, no-WebGL fallback, and long/short viewport heights. Capture screenshots and identify what changed relative to baseline.
