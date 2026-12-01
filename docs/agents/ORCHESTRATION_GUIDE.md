# AI Agent Team Orchestration & Execution Protocol

## 1. Team Hierarchy & Roles

| Agent | Role | Capability | Write Tools | Primary File Ownership |
|---|---|---|---|---|
| **Agent 1** | **Lead Architect / Integrator** | Subagent Orchestration & Code Review | Yes | `src/App.jsx`, `src/scene/Experience.jsx`, integration points |
| **Agent 2** | **Frontend Engineer** | React 19, R3F, Drei, GSAP, UI Motion | Yes | `src/ui/*`, `src/styles.css`, `src/story.css`, `src/scene/CameraRig.jsx`, `src/scene/Director.jsx` |
| **Agent 3** | **3D Engineer** | Blender, Blender MCP, GLB Pipeline | Yes | `assets/character/*`, `public/models/*`, versioned `.blend` and `.glb` files |
| **Agent 4** | **Performance Engineer** | WebGL Profiling, Bundling, Memory | Yes | `vite.config.js`, `src/scene/Grade.jsx`, LODs, lazy loaders |
| **Agent 5** | **QA Engineer** | Playwright MCP, Browser Checks | **No (Read-Only)** | Test reports, screenshots, issue reproduction |

---

## 2. RAM and Parallel Execution Constraints (4.3 GB Free RAM Guard)

1. **Max 2 Simultaneous Coding Agents:** Never run more than 2 code-writing agents concurrently to prevent memory pressure and process thrashing.
2. **Read-Only QA:** QA operates in read-only mode, executing tests against running preview/dev servers without file churn.
3. **No Redundant `node_modules`:** When creating Git worktrees for parallel branches, create a directory junction (`mklink /J node_modules ..\node_modules`) to share the single `node_modules` store rather than running parallel `npm install` processes.
4. **Strict File Ownership:** No two agents may edit the same file in the same cycle. Integrations are merged by the Lead Architect.

---

## 3. Git Worktree Pattern for Concurrent Tasks

When isolating concurrent coding streams:

```powershell
# 1. From workspace root, verify branch and disk space
git status --short
Get-PSDrive D

# 2. Add an isolated worktree for a specific task
git worktree add ..\portfolio-frontend-wt -b feat/cinematic-hud-refresh

# 3. Link node_modules to avoid duplicating 200MB+ dependencies
cmd /c mklink /J ..\portfolio-frontend-wt\node_modules D:\shyammohan-dev\node_modules

# 4. Agent works strictly inside ..\portfolio-frontend-wt
# 5. Lead reviews and merges to feat/cinematic-3d-portfolio
git merge feat/cinematic-hud-refresh

# 6. Cleanup worktree after verification
git worktree remove ..\portfolio-frontend-wt
git branch -d feat/cinematic-hud-refresh
```

---

## 4. How to Launch Agents

### Method A: Native Subagents in Current Turn / Antigravity Session
The orchestrator invokes configured subagents directly using `invoke_subagent`:
- `frontend-engineer`
- `threed-engineer`
- `performance-engineer`
- `qa-engineer`

### Method B: Parallel Antigravity Conversation Sessions
Open a new conversation tab in Antigravity IDE pointing to `D:\shyammohan-dev` and prepend the system prompt:
- For Frontend: "Act as Frontend Specialist Engineer using `.agents/skills/react-r3f-engineering` and `.agents/skills/cinematic-ui-motion`."
- For 3D: "Act as 3D Specialist Engineer using `.agents/skills/blender-asset-pipeline` and Blender MCP on port 9876."
- For QA: "Act as QA Specialist Engineer using `.agents/skills/browser-qa` and Playwright MCP."
