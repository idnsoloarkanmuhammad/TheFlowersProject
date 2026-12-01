# Sakuga VFX Stage 2 — Minor throttle fix report

**Date:** 1 December 2026  
**Status:** `PASS` for the tested Chromium 144 scope  
**Antislop:** DURING + AFTER  
**Baseline ZIP SHA-256:** `b0bb428a8e2c487e061f954a07ef30cee3fc7e7ff16c05367fdb65d71001a9eb`

## Follow-up — cold-start throttle correction (1 December 2026)

### Finding and root cause

A first eligible interaction shortly after page startup could be suppressed by the Stage 2 visual and lettering throttle. The Stage 2 adapter initialized `lastVisualAt` and `lastLetteringAt` to `0`, while the per-button lookup used `lastByButton.get(button) || 0`. Near the beginning of the performance timeline, these zero sentinels made an interaction appear to be inside the throttle window even though no prior interaction had occurred.

The issue was reproduced against the unmodified input ZIP in Chromium by setting `performance.now()` to `1 ms` before the first `#replay-hero` click. The native Lily Replay action still emitted its `bouquet:state` event, but no `burst()`, `puff()`, or `sfx('don')` call occurred.

### Minimal correction

Only `sakuga-feedback.js` changed among production source files. Uninitialized global timestamps now use `Number.NEGATIVE_INFINITY`, and the per-button throttle checks `undefined` explicitly rather than coercing an unseen button to timestamp zero:

```js
// Negative infinity means the first eligible interaction is never throttled.
let lastVisualAt = Number.NEGATIVE_INFINITY;
let lastLetteringAt = Number.NEGATIVE_INFINITY;
```

```js
const previous = lastByButton.get(button);
if ((previous !== undefined && now - previous < 190) || now - lastVisualAt < 90) return;
```

After the first accepted action, existing intervals remain unchanged: per-button visual interval `190 ms`, global visual coalescing interval `90 ms`, and lettering interval `900 ms`. No effect primitive, composition, color, placement, duration, or production design was added or changed.

### Verification

Browser: Chromium 144 via Playwright. The actual project HTML, CSS, and JavaScript were loaded from the extracted project source with `page.set_content`; no remote runtime resource was introduced.

| Check | Result | Evidence |
|---|---|---|
| Original ZIP reproduces first-interaction bug at `performance.now() = 1 ms` | `PASS` | Native event = 1; no VFX primitive call |
| First eligible Replay on fresh load | `PASS` | `burst() = 1`, `puff() = 1`, `sfx('don') = 1`; native event = 1 |
| Initial reduced motion | `PASS` | No VFX canvas/calls; native Replay still fires |
| Rapid clicks | `PASS` | Six native Replay actions retained; visual effects coalesced to one burst/puff set |
| Subsequent throttle intervals | `PASS` | Visual response accepted after 90 ms global interval; lettering remains throttled until 900 ms interval elapses |
| 15 studies × Replay/Pause/Palette | `PASS` | 45/45 native controls and their expected VFX mappings |
| Pause → Resume | `PASS` | 15/15 native transitions and Resume mappings |
| Dynamic reduced motion | `PASS` | Active VFX cleared; spring scale reset; clock stops; no automatic restart; next explicit interaction works |
| VFX error isolation | `PASS` | Injected `burst()` error does not suppress native Replay |
| Idle Sakuga clock | `PASS` | Clock stops advancing after transients settle |
| Flower canvas pixel regression | `PASS` | 16/16 PNG hashes identical to immutable Stage 2 baseline and recorded Stage 2 hashes |
| Protected source | `PASS` | Renderer, FlowerEngine, generative, experiment, study, CSS, and flower source files byte-identical to input ZIP |
| Browser/console errors | `PASS` | 0 page errors; 0 console errors |

**Automated result:** 10/10 tests passed, 0 failed. Raw evidence: `verification/logs/throttle-fix/first-interaction-regression.json`. Screenshots: `verification/screenshots/throttle-fix/first-replay-don-desktop.png` and `first-replay-don-mobile.png`.

### Antislop DURING + AFTER

**DURING:** the cold-start condition was reproduced before selecting the correction. The fix addresses only the uninitialized throttle state and does not alter the Stage 2 Design Read, motion language, effect families, button structure, or visual composition. The first Replay and `DON` are checked in the native Lily control context at desktop and mobile sizes.

**AFTER findings:**

1. **Zero timestamp sentinel blocked a cold first interaction — `PASS / FIXED`.** Both global initial timestamps now begin at negative infinity.
2. **Unseen per-button state was coerced to zero — `PASS / FIXED`.** `WeakMap` absence is tested explicitly with `previous !== undefined`.
3. **Throttle protections could be weakened by the fix — `PASS / NO REGRESSION`.** Rapid-click coalescing, per-button visual interval, and lettering interval were retested.
4. **Native action could be coupled to VFX — `PASS / NO REGRESSION`.** Native action still fires under reduced motion and injected VFX failure; no delay or lost click was observed.
5. **Flower visuals or generative behavior could regress — `PASS / NO REGRESSION`.** 16/16 canvas PNG hashes match; protected source files remain byte-identical.
6. **Stage 2 composition/design scope could drift — `PASS / NO CHANGE`.** No new primitive, composition, control, style, or layout was added.

No open finding remains within this follow-up's tested acceptance scope. Firefox, Safari, physical devices, manual screen-reader testing, and low-end device performance remain `NOT TESTED`; this follow-up does not extend Stage 2's browser-coverage claims.

### Baseline integrity clarification

The uploaded Stage 2 ZIP was counted directly: it contains 280 ZIP records (258 file records and 22 directory records). This exact archive count supersedes the earlier report's abbreviated “123 entries” count. The uploaded SHA-256 matches its sidecar and the ZIP CRC scan found no corrupt member. The final byte-level comparison found five modified pre-existing files: `sakuga-feedback.js` (the only production source file), the Stage 2 and antislop reports, `verification/README.md`, and the regenerated `MANIFEST-SHA256.txt`. Six new follow-up resources were added (report, regression runner, test log, baseline-diff log, and two screenshots). No baseline file was missing; the remaining 253 common files were byte-identical. The four old manifest mismatches before regeneration were exactly the four non-manifest files edited by this follow-up. Detailed comparison: `verification/logs/throttle-fix/baseline-diff.json`.
