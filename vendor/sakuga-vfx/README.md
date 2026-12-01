# Sakuga VFX vendor source

- `core.upstream.js`: exact upstream file supplied for the pinned revision. Do not edit.
- `core.js`: runtime copy with the reduced-motion cleanup patch documented in `THIRD-PARTY-NOTICES.md`.
- `LICENSE`: MIT license copied from the pinned upstream revision.

The project consumes the pinned drawing primitives `burst()`, `puff()`, `ring()`, `kira()`, `wob()`, `lines()`, `ticks()`, and `sfx('don')`, together with `at()`, the `P` palette object, `Spring`, and `calm`. A local `sakuga-feedback.js` adapter routes only Replay, Pause/Resume, and Palette button clicks for the 15 studies.

See `LOCAL-PATCH.md` for the exact reduced-motion and RAF cleanup adaptations and rationale. `core.upstream.js` is never modified.
