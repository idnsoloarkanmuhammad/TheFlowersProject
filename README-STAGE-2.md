# The Flowers Project v4 — Sakuga VFX Stage 2

Stage 2 expands the interaction feedback for the existing 15 study controls while preserving the Stage 1 package as its baseline.

## Run locally

From this project directory:

```bash
python3 -m http.server 8080
```

Open `http://localhost:8080/` for the website. Open `http://localhost:8080/verification/audition-board.html` for the internal audition board. The board is not linked from the production navigation and is intended for review/testing only.

No package installation or build step is required for the browser implementation. The Sakuga runtime, adapter, CSS, scripts, and project assets are local files.

## Stage 2 integration

- `sakuga-feedback.js` is the single delegated adapter for native Replay, Pause/Resume, and Palette controls across 15 studies.
- `vendor/sakuga-vfx/core.upstream.js` is the byte-identical pinned upstream file.
- `vendor/sakuga-vfx/core.js` is the runnable local copy with the reduced-motion clearing and shared RAF cancellation patch documented in `vendor/sakuga-vfx/LOCAL-PATCH.md`.
- `THIRD-PARTY-NOTICES.md` records revision, source hash, runtime hash, MIT attribution, and local adaptation.

See `SAKUGA-VFX-STAGE-2-REPORT.md` and `verification/AUDITION-FINDINGS.md` for decisions and test evidence.
