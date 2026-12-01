# Local patch — Sakuga VFX `core.js`

Pinned upstream:
- Repository: https://github.com/finktheartist/sakuga-vfx
- Revision: `c3dabb173928a3ad2372183103caf2e6f50953d0`
- Upstream file SHA-256: `f0518dd7d4dd1986eab2c9c76796421f4c827e91eac627f4c91a63c362c79419`
- Upstream Git blob: `0d13688c2d254a35f4662194b0b845216e14ddb1`

`core.upstream.js` is preserved byte-for-byte. The runnable `core.js` is a local runtime copy with narrowly scoped lifecycle adaptations:

1. The `prefers-reduced-motion` change listener calls `clearEffects()` when the preference changes to `reduce`.
2. `clearEffects()` empties every transient effect layer and clears the associated canvas pixels.
3. The shared RAF token is tracked and cancelled immediately when no Sakuga component-frame callbacks or timers remain. The `running` guard is reset so the next interaction can start the clock again.

No primitive drawing algorithm, `Spring`, `squashy()`, `WORDS` lettering path, palette shape, or upstream component code has been rewritten. The project does not instantiate Sakuga custom elements or register permanent `Base` frame callbacks.

The patch is limited to deterministic cleanup. It does not access or alter FlowerEngine, BouquetScene, Lily timing, flower renderers, ASCII artwork, or generative algorithms.
