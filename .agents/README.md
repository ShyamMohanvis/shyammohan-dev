# Antigravity Cinematic Portfolio Skill Kit

This is a focused workspace skill/rule starter for the React + Three.js/React Three Fiber + GSAP + Blender portfolio. It is not an MCP server and does not launch agents by itself.

## Install

1. Close or pause active Antigravity tasks.
2. Extract the archive into the repository root (for example `D:\shyammohan-dev`). Merge the included `.agents` directory with any existing `.agents` directory; do not replace an existing `mcp_config.json` or other user files.
3. Reopen the workspace or reload Antigravity's customizations/skills panel.
4. In Antigravity IDE, open the Agent panel `...` > Customizations and confirm the skills/rule are discovered.
5. Ask the agent to use `/portfolio-architect`, `/react-r3f-engineering`, `/blender-asset-pipeline`, `/cinematic-ui-motion`, `/webgl-performance`, or `/browser-qa` when needed.

Antigravity IDE workspace skill path: `.agents/skills/<skill-name>/SKILL.md`.
Rule path: `.agents/rules/*.md`.

## MCP configuration example

`tools/mcp_config.example.json` is an example only. Do not overwrite your existing MCP config. Merge only the server entries you need into `.agents/mcp_config.json`.

- `context7`: fetch current versioned library documentation.
- `playwright`: automate browser flows and collect browser evidence.
- `blender`: connect Antigravity to the local Blender MCP server. It requires the Blender Lab add-on to be enabled in Blender as well as the Python server dependencies installed.

The Blender MCP server executes generated Python inside Blender. Use a duplicate project and versioned working files. Do not keep sensitive data accessible to the Blender session.

## Recommended installation order

1. Skills/rules in this kit.
2. Vercel's `vercel-react-best-practices` and `web-design-guidelines` skills (choose only those two from the Vercel skill pack).
3. MCPs: Context7, Blender, then Playwright. Verify each server separately before adding another.
4. Optional later: Chrome DevTools MCP for performance profiling. Do not install it immediately alongside every browser tool; Playwright plus Antigravity's built-in browser is enough to begin.

## Important

Skills provide instructions and repeatable process. MCPs provide tools and access. Neither automatically gives unlimited concurrency. Parallel execution depends on the Antigravity surface and plan. In Antigravity IDE, multiple agent conversations can be run in parallel; the documented `/teamwork` orchestrator is available on paid plans in the Antigravity App and CLI. See Google's current docs before changing plans or moving to a different surface.
