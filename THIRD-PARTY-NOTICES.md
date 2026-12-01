# Third-Party Notices

## Sakuga VFX

- Project: Sakuga VFX
- Author: Justin Finkelman
- Repository: https://github.com/finktheartist/sakuga-vfx
- Pinned revision: `c3dabb173928a3ad2372183103caf2e6f50953d0`
- Source file: `core.js`
- Upstream SHA-256: `f0518dd7d4dd1986eab2c9c76796421f4c827e91eac627f4c91a63c362c79419`
- Git blob SHA-1: `0d13688c2d254a35f4662194b0b845216e14ddb1`
- License: MIT, see `vendor/sakuga-vfx/LICENSE`
- License SHA-256: `056e3d84530a1353df8ccad533823e2fd3a8cd94bec7dac2342b1d33eb60d624`
- Runtime copy SHA-256: `441c8a652a9dc6fad86c127b63be0f9babf93f8d055be4c966d8c0988e5d7795`
- Usage: transient `burst()`, `puff()`, `ring()`, `kira()`, `wob()`, `lines()`, `ticks()`, and `sfx('don')` compositions for native Replay/Pause/Resume/Palette controls across 15 studies; spring motion is managed centrally through `SakugaFX.Spring`.
- Adaptation: effect accent is set to the existing project action token `--blue` (`#2997FF`); canvas stacking is lowered to z-index 10 via `apple.css`.

### Local patch

`vendor/sakuga-vfx/core.upstream.js` is the original upstream file and is kept byte-identical to the supplied revision.

`vendor/sakuga-vfx/core.js` is the runtime copy. It contains one documented behavior patch:

1. When `prefers-reduced-motion` changes to `reduce`, active transient VFX layers are cleared immediately.
2. The shared RAF token is tracked and cancelled immediately when the effects clock has no component-frame callbacks or timers; the `running` guard resets so a later interaction can start it again.
3. The project does not instantiate Sakuga custom elements or `Base` frame callbacks; spring feedback uses one separate, transient project-level manager. The effects clock and spring manager can therefore stop without touching FlowerEngine or Lily's scheduler.

No upstream effect drawing algorithms, spring physics, palette structure, lettering paths, or component code were changed.

### Required MIT notice

Copyright (c) 2026 Justin Finkelman

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
