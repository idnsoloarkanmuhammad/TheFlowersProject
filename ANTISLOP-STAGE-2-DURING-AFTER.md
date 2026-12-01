# Antislop Audit — Stage 2 Sakuga VFX Expansion

**Mode:** DURING + AFTER  
**Design source of truth:** `DESIGN-DIRECTION.md`  
**Baseline:** Stage 1 accepted ZIP (`61f4e7c2bb26e158b779d2c13de78e208a3d13aaa562cb46e71a5d9fc3fa0d8f`)

## DURING — decisions enforced while building

1. Audition dilakukan pada kontrol asli dan core lokal, bukan membuat ulang desain tombol untuk menyesuaikan efek.
2. Primitive diuji dalam tiga intensitas dan dibandingkan pada desktop/mobile sebelum dipilih.
3. Replay, Palette, Pause, dan Resume memperoleh keluarga respons yang berbeda; tidak semua primitive ditumpuk pada satu event.
4. Lettering dibandingkan sebagai glyph upstream dalam konteks Replay button. Hanya satu kata (`DON`) digunakan pada aksi Replay utama; tidak ada glyph baru yang dibuat.
5. `slash`, `splash`, `shards`, dan `donut` tetap dirender dan dinilai sebelum diputuskan tidak dipakai dalam production.
6. `squashy()` diuji pada native button. Karena konflik transform terbukti, spring production menggunakan `Spring` dan CSS individual `scale` tanpa menimpa native transform.
7. Resume placement awal terlalu dekat dengan swatches. Temuan ditangani sebelum integrasi final dan screenshot terbaru diambil ulang.
8. Reduced-motion, idle RAF, click coalescing, error isolation, swatch mapping, modal, viewport sempit, dan pixel regression diuji sebelum memperluas adapter ke 15 studi.
9. Protected source dibandingkan dengan baseline secara byte-level; tidak ada perubahan pada renderer, engine, algoritma bunga, timing, atau ASCII artwork.

## AFTER — temuan dan status

| # | Temuan audit | Status | Bukti/penyelesaian |
|---|---|---|---|
| 1 | Resume feedback pada komposisi awal berdekatan dengan Palette swatches | `PASS — FIXED` | Diposisikan di atas Pause button; screenshot final desktop/tablet/mobile |
| 2 | `squashy()` menulis `style.transform` dan konflik dengan pressed state native | `PASS — AVOIDED` | Spring API + CSS individual `scale`; transform/focus native tetap utuh |
| 3 | Reduced motion perlu mengosongkan semua efek aktif dan kedua loop VFX | `PASS — FIXED/TESTED` | Core queue/canvas dibersihkan; shared RAF dan spring RAF dibatalkan |
| 4 | Lettering berisiko mendominasi atau terlalu sering muncul | `PASS — CONTROLLED` | Hanya `DON` di Replay utama Lily, maksimum sekali per 900 ms |
| 5 | Splash menyebar ke label/swatches; slash terasa terlalu tajam; shards terbaca keras | `PASS — NOT SHIPPED` | Ketiganya diuji pada konteks tombol dan ditolak berdasarkan screenshot |
| 6 | Klik berulang berpotensi menumpuk efek | `PASS — COALESCED` | Per-button throttle dan global visual coalescing; native actions tetap diproses |
| 7 | VFX bisa menutup modal atau menangkap pointer | `PASS — ISOLATED` | Canvas z-index 10, `pointer-events:none`; modal top-layer, nav/rail di atas |
| 8 | Adapter dapat mengubah fungsi kontrol atau menambah handler ganda | `PASS — NO REGRESSION FOUND` | Delegated listener tunggal; 45/45 native control action lolos |
| 9 | Palette effect dapat memakai warna Sakuga default, bukan warna studi | `PASS — SYNCED` | 14 studi mengambil renderer swatches; Lily memakai `--blue` fallback |
| 10 | Integrasi dapat mengubah hasil render bunga | `PASS — NO REGRESSION FOUND` | 16/16 canvas PNG hash identik pada kondisi setara |
| 11 | Layout dapat overflow pada viewport kecil | `PASS — NO REGRESSION FOUND` | 1440/768/390/320 px, scrollWidth sama dengan viewport |
| 12 | Runtime lintas browser dan perangkat fisik belum diverifikasi | `NOT TESTED` | Hanya Chromium 144 tersedia pada pengujian ini |

## Status audit

Tidak ada temuan AFTER yang masih terbuka dalam cakupan yang telah diuji. Keterbatasan browser/perangkat dicatat `NOT TESTED` dan tidak diklaim sebagai PASS. `DESIGN-DIRECTION.md` tetap menjadi otoritas visual tunggal; tidak ada redesign atau perubahan karakter bunga.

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
