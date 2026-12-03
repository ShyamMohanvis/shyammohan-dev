# Portfolio project guardrails

- Inspect the repository and `git status` before every task. Preserve user changes and never reset/clean the working tree without explicit approval.
- Never commit directly to `main`. Do not assume the active branch; inspect it.
- Do not allow concurrent agents to write the same files. Assign file ownership and use isolated worktrees for parallel code-writing tasks when available.
- Do not rewrite project architecture, replace libraries, or change build tooling unless the task requires it and the tradeoff is explained.
- Preserve source `.blend`, `.glb`, reference images, and textures. Work on versioned copies; no destructive replacement without explicit approval.
- Keep personal photo metadata, GPS/EXIF, secrets, local machine paths, and API keys out of Git.
- The primary portfolio projects are AI MediBridge, CivicLens AI, DigiMARG, and AI-Powered NamasteStay. Do not invent capabilities, metrics, integrations, or production status.
- Keep recruiter usability intact: clear project descriptions, working navigation, responsive layout, resume/contact paths, and accessible fallbacks.
- Validate visual changes in the running browser and 3D changes in the actual scene. A successful build alone is not visual verification.
- Before declaring done, run the relevant build, lint, typecheck, and tests available in the repository. Report only checks actually run.
