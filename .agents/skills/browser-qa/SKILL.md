---
name: browser-qa
description: Test the portfolio in a real browser using built-in browser tools or Playwright MCP. Use for end-to-end checks, responsive screenshots, navigation, project links, console/network errors, and regression verification.
---

# Browser QA

## Setup
- Inspect package scripts before assuming a dev-server or test command.
- Start the project using its existing documented command. Do not start duplicate dev servers on the same port.
- Use the built-in Antigravity browser or Playwright MCP. Do not run both tools against the same browser session unless necessary.

## Core test matrix
- Initial load, refresh, direct URL entry, and navigation between all main sections.
- Scroll narrative: forward, backward, rapid scroll, resize while pinned, and return to top.
- Character and scene loading: success, delayed asset, missing asset, and fallback.
- Project cards/details, external links, resume download, and contact links.
- Keyboard navigation, visible focus, reduced motion, and mobile viewport.
- Check browser console errors, failed network requests, missing textures, shader errors, and WebGL context loss.

## Evidence standards
- Capture screenshots at consistent viewport sizes.
- Record the exact URL, viewport, steps, expected result, actual result, and console/network evidence.
- Classify issues as blocker, high, medium, or low; do not mark cosmetic issues as blockers without a user impact.
- QA agents should default to read-only and must not silently modify files.

## Completion gate
A test run is complete only when the actual commands and browser checks have been executed. Report untested cases explicitly.
