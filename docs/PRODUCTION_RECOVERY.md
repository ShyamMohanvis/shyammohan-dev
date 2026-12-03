# Portfolio release and rollback

The production origin is [GitHub Pages](https://shyammohanvis.github.io/shyammohan-dev/). GitHub reported workflow-based publishing and a production environment limited to `main`. The previous deployed source was `61d7d1c9b60e16405218571a645cfcdf11379e1d` on `main`.

## Release

1. Review the recovery branch and run the **Portfolio release** checks for the pull request. The job verifies a clean install, lint, unit tests, dependencies, the Pages-subpath build, and browser tests including axe.
2. Merge through GitHub after verification. The `main` workflow rebuilds, runs the same checks again, then publishes the generated site. Preview checks on pull requests have no deploy permission.
3. Check the workflow’s public verification step for the deployed revision, project and Lite routes, canonical tags, résumé, preview card, sitemap, robots file, and selected GLBs. The revision is published at `/shyammohan-dev/build-revision.txt`.

The release maps the existing EmailJS settings into the Vite client build. Local builds without those settings use the portfolio’s email draft fallback. Resumé and project content work with JavaScript disabled. A GitHub Pages project can publish its own robots file, while origin-wide robots policy remains with the account hostname.

## Changes against the original audit

| Findings | Release change |
|---|---|
| DEP-1, CI-1, SEO-1 | Verified Pages configuration, gated release workflow, pre-rendered project and Lite routes, route-specific canonicals, and sitemap. |
| UX-1, UX-2, UX-3, PERF-2 | Responsive HUD, loader waits for the hero render, direct chapter navigation, case files opened at the destination, and scroll progress preserved on resize. |
| SEC-1 | Patched cross-spawn and replaced the glTF CLI dependency with the packages the asset scripts use directly. |
| PERF-1, ASSET-1, ANIM-1, MAINT-1 | Meshopt avatar variants, deduplicated candidate bytes, chapter-level loading, rig motion and ground clearance, adaptive shadow and effects budgets, Dev-only renderer globals. |
| A11Y-1, CONTACT-1 | Keyboard disclosure and focus return, visible chapter controls, validation focus, and accessible Lite content. |
| LINKS-1 | Removed the unavailable NamasteStay demo button and kept the verified repository link. LeetCode continues to reject automated probes. The existing profile URL remains available to readers. |

## Asset and bundle comparison

| Measure | Audit baseline | Recovery build |
|---|---:|---:|
| Default desktop hero | 12,649,300 bytes, 233,099 triangles | 1,402,660 bytes, 76,920 triangles |
| Default mobile hero | 12,649,300 bytes, 233,099 triangles | 929,168 bytes, 41,957 triangles |
| Largest minified JavaScript chunk | 1,291.65 kB | 917.21 kB |
| Model bytes requested before entry | 14,767,512 | 1,121,084 |
| Loader dismissal in the matched software run | 6.04 s | 4.66 s |

Avatar sizes are file bytes and triangle counts come from the GLBs. The browser sample used a cold local preview, Chrome software WebGL, a forced mobile graphics profile, and a viewport of 850 × 520. The baseline loader could dismiss before geometry was ready, so dismissal times capture visitor-visible behavior under different readiness rules. Physical mobile and integrated graphics remain separate performance checks.

## Rollback

Create a revert pull request for the release merge commit and merge it through GitHub. This restores the previous application and its previous Pages workflow. Keep the GitHub Pages source set to GitHub Actions. After the rollback workflow finishes, verify that the public home and résumé return and that Pages records the rollback deployment.

The local checkpoint branch `codex/portfolio-recovery-a38c1e8` points to the audited cinematic commit. The checkpoint patch and untracked model copy record the working tree before release changes. To recover the local work for comparison, apply that patch in a separate checkout of the checkpoint branch and restore its untracked files there.
