# Verification evidence

This directory contains the before/after screenshots and machine-readable test outputs generated during finalization.

- `screenshots/before/` contains the canonical Baseline B captures.
- `screenshots/after/` contains the final-build captures.
- `screenshots/experiments/` contains selected desktop and 320 px dialog states.
- `logs/browser-contexts/` contains per-context baseline/final observations.
- `logs/raw-results/` contains interaction, lifecycle, accessibility, artwork, and feature test outputs.
- `logs/failure-tests/` contains deliberate fault-injection results.
- `logs/http/` contains static-resource HTTP checks and the blocked Chromium navigation result.
- `logs/raw-results/post-extraction-smoke.json` records the smoke test run against the project after extracting the final ZIP into a clean directory.

Chromium was run through Playwright `page.set_content` for the main browser suites. Direct navigation to local HTTP was attempted and returned `ERR_BLOCKED_BY_ADMINISTRATOR`; it is explicitly recorded as BLOCKED. The static HTTP server itself responded successfully to 28/28 requested resources. Firefox, NVDA, and TalkBack were not tested.


## Sakuga VFX prototype evidence (30 November 2026)

The limited Lily prototype has an additional evidence set:

- `screenshots/sakuga/before-lily.png` — original baseline, reduced motion, Lily paused at time 20.
- `screenshots/sakuga/after-lily-idle.png` — prototype build under the same state.
- `screenshots/sakuga/after-palette-vfx.png` — transient Palette feedback with the flower held in the same rendered state.
- `logs/raw-results/sakuga-prototype.json` — source identity, lifecycle, reduced-motion, layout, keyboard, modal-layering, and regression observations.
- `logs/raw-results/post-extraction-sakuga-smoke.json` — browser smoke evidence after extracting a built package.
- `../SAKUGA-VFX-PROTOTYPE-REPORT.md` — full prototype report.
- `../anti-slop/antislop-during-sakuga-001.md` and `../anti-slop/antislop-after-sakuga-001.md` — DURING and AFTER audits.

The baseline and idle screenshots were captured at 1440 × 900, reduced motion, Lily paused at time 20, and scrollY 2317. The two screenshots are pixel-identical. This is an addendum; the historical baseline/test records above remain unchanged.

## Stage 2 cold-start throttle follow-up (1 December 2026)

- `logs/throttle-fix/first-interaction-regression.json` — reproduces the old ZIP's first-click suppression and records the fixed first Replay/DON, rapid-click throttling, 45 controls, 15 Resume paths, reduced motion, idle clock, error isolation, protected-source identity, and 16-canvas pixel comparison.
- `screenshots/throttle-fix/first-replay-don-desktop.png` — first eligible Lily Replay after a clean no-preference page load, showing impact/puff and `DON`.
- `screenshots/throttle-fix/first-replay-don-mobile.png` — first eligible Replay/DON after dynamic reduced-motion clear and explicit re-enable on a 390 × 844 viewport.
- `tools/test-first-interaction.py` — Playwright test runner for the first-interaction regression.
- `../SAKUGA-VFX-STAGE-2-THROTTLE-FIX-REPORT.md` — follow-up report, minimal source diff, verification, and DURING/AFTER audit.

Only `sakuga-feedback.js` changed among production source files. The Stage 2 primitive families and compositions remain unchanged.
