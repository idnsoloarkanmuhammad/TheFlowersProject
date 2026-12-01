# The Flowers Project v4 — Sakuga VFX Stage 2 Report

**Status:** `PASS` untuk cakupan integrasi dan pengujian yang dijalankan di Chromium; pengujian browser/perangkat lain tetap `NOT TESTED`.

**Mandat:** `INSTRUKSI-TAHAP-2-SAKUGA-VFX-EXPANSION.md`  
**Antislop:** DURING + audit AFTER  
**Baseline:** `THE_FLOWERS_PROJECT_SAKUGA_VFX.zip`  
**Sakuga revision:** `c3dabb173928a3ad2372183103caf2e6f50953d0`

---

## 1. Ringkasan eksekutif

Tahap 2 memperluas bahasa interaksi dari prototype `ticks()` menjadi beberapa keluarga respons yang berbeda. Sebelum perubahan production, dibuat audition board lokal dan dilakukan perbandingan primitive, lettering, spring, serta komposisi Replay, Palette, Pause, dan Resume. Pilihan production menggunakan tujuh primitive gambar (`burst`, `puff`, `ring`, `kira`, `wob`, `lines`, `ticks`), satu lettering upstream (`sfx('don')`) untuk Replay utama Lily, dan spring berbasis `SakugaFX.Spring` melalui satu manager transien.

Integrasi diterapkan kepada 15 studi × 3 kontrol native, yaitu 45 tombol Replay/Pause/Palette. Ketika tombol Pause mengaktifkan state paused, efek Pause digunakan; ketika tombol yang sama mengembalikan animasi berjalan, efek Resume digunakan. Tidak ada kontrol baru, custom element, route publik, atau fitur eksperimen tambahan.

Hasil penting: 45/45 kontrol menjalankan aksi native dan memicu keluarga feedback yang sesuai; seluruh 15 jalur Resume diuji; 15/15 pemetaan palette diuji; seluruh 16 canvas bunga mempunyai hash PNG identik pada perbandingan kondisi yang setara. Tidak ada perubahan pada renderer bunga, FlowerEngine, BouquetScene, algoritma generatif, artwork ASCII, atau timing bunga.

## 2. Verifikasi baseline dan provenance

### Baseline ZIP

- SHA-256 baseline yang diwajibkan: `61f4e7c2bb26e158b779d2c13de78e208a3d13aaa562cb46e71a5d9fc3fa0d8f`
- SHA-256 aktual: cocok.
- ZIP CRC test: `PASS`, seluruh 123 entri arsip dapat dibaca.
- Manifest aktif `MANIFEST-SHA256.txt`: 122/122 entri cocok sebelum perubahan Tahap 2.
- Arsip baseline dipertahankan sebagai input read-only; hash diverifikasi kembali setelah pekerjaan.

`verification/MANIFEST-SHA256-BASELINE.txt` adalah manifest historis dari state lebih awal. Enam perbedaan terhadap paket Tahap 1 yang sudah diterima merupakan perubahan yang telah terjadi sebelum Tahap 2. Manifest aktif pada root paket Tahap 1 adalah manifest pembanding yang benar untuk pekerjaan ini.

### Sakuga upstream

- Repository: `https://github.com/finktheartist/sakuga-vfx`
- Commit: `c3dabb173928a3ad2372183103caf2e6f50953d0`
- `vendor/sakuga-vfx/core.upstream.js` SHA-256: `f0518dd7d4dd1986eab2c9c76796421f4c827e91eac627f4c91a63c362c79419`
- Git blob SHA-1: `0d13688c2d254a35f4662194b0b845216e14ddb1`
- `vendor/sakuga-vfx/core.js` runtime copy SHA-256: `441c8a652a9dc6fad86c127b63be0f9babf93f8d055be4c966d8c0988e5d7795`
- License: MIT; copyright Justin Finkelman, 2026.
- MIT license file SHA-256: `056e3d84530a1353df8ccad533823e2fd3a8cd94bec7dac2342b1d33eb60d624`.

`core.upstream.js` tidak dimodifikasi. Runtime `core.js` hanya mempertahankan patch lifecycle yang sudah didokumentasikan: membersihkan semua layer saat reduced motion berubah ke `reduce`, melacak dan membatalkan token shared RAF ketika queue efek kosong, serta mengembalikan guard clock agar interaksi berikutnya dapat memulai clock lagi. Tidak ada algoritma gambar, `Spring`, `squashy()`, glyph lettering, atau struktur palette upstream yang ditulis ulang.

## 3. Audit desain dan antislop DURING

`DESIGN-DIRECTION.md` tetap menjadi satu-satunya otoritas desain. Bahasa visual editorial-botani, tingkat ENERGY/RHYTHM/MOTION yang rendah, dan bunga ASCII sebagai fokus tetap dijaga. Sakuga dipakai sebagai feedback transien terhadap aksi, bukan tema halaman atau dekorasi permanen.

Selama pekerjaan, setiap keluarga efek diuji pada kontrol native di konteks halaman, dengan screenshot before/after pada viewport sebanding. Intensitas Subtle, Balanced, dan Expressive dibandingkan untuk primitive gambar. Lettering asli diuji pada tombol Replay. Komposisi awal yang menempatkan Resume terlalu dekat dengan swatches ditandai saat DURING dan dipindahkan ke ruang di atas tombol sebelum screenshot final diambil.

Tidak ada redesign, perubahan layout utama, font, palet inti, struktur cover, artwork, timing bunga, atau fitur baru.

## 4. Inventaris dan hasil audition

Audition board berada di `verification/audition-board.html`, tidak ditautkan dari navigasi produksi, dan menggunakan core lokal yang dipin.

Bukti render:

- 11 primitive gambar × 3 intensitas di desktop: 33 sampel.
- 11 primitive gambar pada intensitas Balanced di mobile: 11 sampel.
- Enam lettering upstream di desktop dan mobile: 12 sampel.
- 11 komposisi kontrol di desktop dan mobile: 22 screenshot.
- Kandidat `squashy()` dan `Spring` pada native button, termasuk frame aktif dan settled.
- Log terstruktur: `verification/logs/audition-primitives.json`, `audition-compositions.json`, `audition-spring-pointer.json`, `audition-spring-api.json`.
- Temuan audition terperinci: `verification/AUDITION-FINDINGS.md`.

### Keputusan primitive

| Primitive | Keputusan production | Alasan berdasarkan audition |
|---|---|---|
| `burst()` | Replay | Impact jelas dan dapat dijaga ringkas di samping kontrol |
| `puff()` | Replay | Follow-through lembut setelah impact |
| `ring()` | Palette dan Pause | Pulse state yang jelas tanpa sebaran besar |
| `kira()` | Palette | Glint singkat sebagai aksen kedua |
| `wob()` | Pause | Gerak settle cocok untuk state berhenti |
| `lines()` | Resume | Arah gerak membedakan Resume dari Pause |
| `ticks()` | Resume | Aksen pendamping motion lines; bukan satu-satunya primitive |
| `shards()` | Tidak dikirim | Pada skala kontrol dibaca sebagai serpihan keras/chips |
| `splash()` | Tidak dikirim | Sebaran partikel mendekati label dan swatches |
| `slash()` | Audition saja | Sapuan tajam terbaca seperti serangan, kurang sesuai konteks botani |
| `donut()` | Tidak dikirim | Ring lebih langsung menyampaikan state; drift smoke ring tidak menambah makna |

Tujuh primitive gambar berbeda dipakai dalam production. Kategori yang tidak dipilih tidak dilarang secara permanen; keputusan ini khusus untuk frame dan konteks kontrol pada revision dan desain proyek saat ini.

### Sound-effect lettering

`WORDS` pada core menyediakan enam key: `don`, `gogo`, `kachi`, `pon`, `shu`, `zuza`. Keenamnya dirender dan dibandingkan pada desktop/mobile. Komposisi Replay A3 membandingkan `DON` dan `GOGO`; `DON` terbaca paling cepat pada ukuran yang diuji. Production membatasi `sfx('don')` hanya untuk Replay utama Lily (`#replay-hero`), maksimal sekali per 900 ms. Tombol Replay 14 studi lain memakai impact tanpa lettering. Lettering bersifat dekoratif; label dan state native tetap otoritatif.

### Spring

`squashy()` diuji melalui pointer nyata, tetapi menulis langsung ke `style.transform`, yang berkonflik dengan aturan pressed state `.button-primary:active` milik proyek. Helper tersebut tidak digunakan tanpa perubahan. `SakugaFX.Spring` diuji pada tombol native melalui properti individual CSS `scale`, dengan manager RAF terpusat yang hidup hanya ketika spring bergerak. Ini mempertahankan `transform`, focus, hover, dan pressed style asli. Runtime test melihat scale transien kembali ke nilai inline semula dan tidak meninggalkan callback RAF setelah settle.

## 5. Komposisi production

| Aksi | Komposisi | Semantik |
|---|---|---|
| Replay | `burst()` + `puff()` + Spring; Lily utama menambah `sfx('don')` | Impact dan follow-through; signature lettering dibatasi pada aksi utama |
| Palette | `ring()` + `kira()` | Perubahan state/warna, tidak memakai impact keras |
| Pause | `wob()` + `ring()` | Settle menuju kondisi berhenti |
| Resume | `lines()` + `ticks()` | Gerak kembali dengan bahasa visual berbeda |

Setiap respons menggunakan maksimum dua primitive gambar dan maksimum satu lettering. Throttle/coalescing mencegah klik cepat menumpuk visual tanpa membatasi aksi native.

### Warna

Adapter membaca tiga swatches yang telah dirender pada dock Palette dan menyinkronkan `P.fill`, `P.shade`, `P.line`, `P.accent`, `P.ink`, dan `P.sfx` sebelum efek. Pemetaan renderer lulus 14 studi yang menyediakan swatches. Lily tidak mengekspos swatches lewat event state dan tidak memiliki elemen swatch renderer; fallback yang digunakan adalah token proyek `--blue` (`#2997FF`). Tidak ada daftar warna bunga yang diduplikasi atau diubah.

## 6. Arsitektur dan file yang berubah

### File production yang berubah

1. `index.html` — memuat `sakuga-feedback.js` dengan `defer`.
2. `site.js` — menghapus helper Stage 1 khusus Lily agar tidak terjadi feedback ganda; handler native Replay/Palette tetap menjadi pemilik aksi.
3. `sakuga-feedback.js` — adapter terpusat dengan satu delegated click listener untuk 45 kontrol.
4. `vendor/sakuga-vfx/core.js` — runtime copy dengan patch lifecycle reduced-motion/RAF yang terdokumentasi; upstream copy tetap terpisah.
5. `vendor/sakuga-vfx/README.md` — dokumentasi vendor.
6. `vendor/sakuga-vfx/LOCAL-PATCH.md` — rincian patch lokal dan provenance.
7. `THIRD-PARTY-NOTICES.md` — revision, hash, MIT attribution dan detail adaptasi.

Dari tujuh item di atas, enam file adalah file lama yang dimodifikasi dan `sakuga-feedback.js` adalah satu file production baru. Tidak ada CSS production yang perlu diubah pada Tahap 2; canvas dan layering z-index 10 berasal dari baseline Tahap 1.

### File terlindungi yang tidak berubah

`engine.js`, `bouquet.js`, `studies.js`, `experiments.js`, `flower-explorer.js`, `cover.js`, `peony.js`, `violet.js`, `apple.css`, `studies.css`, `styles.css`, direktori `flowers/`, dan semua artwork ASCII/renderer dibandingkan dengan baseline dan tetap identik. FlowerEngine, BouquetScene, scheduler Lily, algoritma generatif, dan timing bunga tidak diubah.

### Perilaku adapter

- Satu delegated listener mengenali Replay/Pause/Palette dari ID Lily dan suffix kontrol registry.
- Tombol tetap native `<button>`; tidak ada custom element Sakuga.
- Native handler tetap berjalan meskipun Sakuga tidak ada atau melempar error.
- `disabled` tidak memicu aksi VFX.
- Klik visual per tombol dikoaleskan dan diberi batas overlap global.
- Tidak ada VFX untuk search keystroke, hover, navigation, experiment open/rate/reset, atau audio.
- Canvas `pointer-events: none`, z-index 10; nav dan study rail tetap di atas, dialog menggunakan top layer.
- Spring memakai CSS individual `scale`, satu RAF manager, dan mengembalikan nilai awal setelah settle.
- Perubahan ke reduced motion langsung membersihkan efek core dan spring; kembali ke no-preference tidak memulai efek secara otomatis.

## 7. Hasil pengujian

Semua pengujian runtime berikut memakai Chromium `144.0.7559.96`. Log mentah disimpan pada `verification/logs/`.

| Pengujian | Hasil |
|---|---|
| Inventaris 15 studi × 3 kontrol native | `PASS` — 45 kontrol |
| Replay / Palette / Pause / Resume mapping | `PASS` |
| Semua 45 kontrol memicu aksi native + feedback yang ditetapkan | `PASS` — 45/45 |
| Semua jalur Resume | `PASS` — 15/15 |
| Palette swatch mapping | `PASS` — 15/15; Lily memakai fallback token |
| Audition primitive | `PASS` — 44 sampel gambar |
| Audition lettering | `PASS` — 12 sampel glyph |
| Komposisi audition desktop/mobile | `PASS` — 22 screenshot |
| Spring API desktop/mobile | `PASS` |
| Disabled button | `PASS` — aksi/VFX tidak terpicu |
| Klik cepat dan coalescing | `PASS` — aksi native tidak hilang |
| Kegagalan primitive terisolasi | `PASS` |
| Keyboard Enter/Space dan focus-visible | `PASS` |
| Coarse pointer/touch | `PASS` |
| Dialog, nav, Study Rail dan canvas layering | `PASS` |
| Responsive 1440, 768, 390, 320 px | `PASS` — tidak ada horizontal overflow |
| Reduced motion sejak initial load | `PASS` — tanpa canvas/RAF VFX |
| Reduced motion saat efek sedang berjalan | `PASS` — canvas clear dan kedua loop VFX berhenti |
| Kembali ke no-preference | `PASS` — tidak otomatis memulai efek |
| Idle RAF VFX | `PASS` — pending callback VFX 0 |
| 16 canvas pixel regression | `PASS` — 16/16 PNG hash identik, 0 diff |
| Browser page errors / console errors | `PASS` — tidak ada error pada rangkaian test |

Log khusus:
- `stage2-production-tests.json` — 19 pengujian integrasi utama.
- `stage2-additional-tests.json` — 4 pengujian tambahan.
- `stage2-all-control-vfx-coverage.json` — 45/45 kontrol dan 15 jalur Resume.
- `stage2-palette-mapping-all-studies.json` — 15/15 swatch mapping.
- `stage2-16-canvas-pixel-regression.json` — hash 16 canvas.
- `stage2-production-screenshots.json` — 15 screenshot production (lima konteks aksi × desktop/tablet/mobile).

### Smoke test setelah ekstraksi

Setelah ZIP diekstrak ke direktori kosong, HTML/CSS/JavaScript dibaca dari hasil ekstraksi dan dimuat ke Chromium melalui `set_content`. Runtime Sakuga terinisialisasi, 45 kontrol ditemukan, dan Replay/Palette/Pause/Resume menjalankan primitive yang sesuai tanpa page error atau console error. Log: `verification/logs/final-extracted-smoke.json`.

Navigasi ke HTTP localhost untuk smoke test ditolak oleh kebijakan lingkungan Chromium (`ERR_BLOCKED_BY_ADMINISTRATOR`). Karena itu tidak ada klaim bahwa uji HTTP server berhasil; fallback di atas menguji source yang benar-benar berasal dari hasil ekstraksi.

### Batas pengujian

`PASS` hanya berlaku untuk Chromium 144 yang dijalankan di lingkungan browser automation. Firefox, Safari, perangkat fisik, screen reader manual, dan uji performa pada perangkat kelas rendah berstatus `NOT TESTED`. Tidak ada klaim lintas-browser atau hasil pada perangkat fisik.

## 8. Audit antislop AFTER

1. **Resume dekat swatches pada komposisi awal — diperbaiki.** Screenshot DURING menunjukkan area Resume terlalu dekat dengan kontrol Palette. Posisi efek dipindah di atas tombol; screenshot desktop/tablet/mobile terbaru tidak menutupi label atau swatches.
2. **Konflik `squashy()` dengan native transform — dihindari.** Bukan mengubah style tombol, implementasi berpindah ke `Spring` + CSS individual `scale`; focus/pressed transform asli tetap utuh.
3. **Potensi RAF tertinggal saat reduced motion — ditangani dan diuji.** Patch core membersihkan seluruh layer dan membatalkan shared clock; adapter membatalkan spring manager. Uji perubahan preferensi saat dua loop berjalan menunjukkan keduanya berhenti.
4. **Efek terlalu menyebar/terlalu tajam — tidak masuk production.** `splash`, `shards`, dan `slash` tetap tercatat pada board; ditolak berdasarkan hasil frame aktual untuk konteks kontrol ini.
5. **Lettering berpotensi terlalu sering — dibatasi.** Hanya Replay utama Lily, satu kata, dengan throttle 900 ms.
6. **Interaksi kontrol non-target — diisolasi.** Search, nav, experiment, audio, hover, dan rate input tidak memicu efek.
7. **Protected source — tidak ada regresi yang ditemukan.** Diff baseline mengonfirmasi renderer, engine, generative code, dan artwork tidak berubah.

Tidak ditemukan penyimpangan desain yang tersisa dalam acceptance scope yang diuji. Temuan lintas-browser/perangkat tetap menjadi keterbatasan, bukan dianggap lulus.

## 9. Acceptance checklist Tahap 2

### Efek dan pengalaman
- [x] Production memakai lebih dari `ticks()` saja.
- [x] Lebih dari empat primitive diuji dalam audition board.
- [x] Sedikitnya tiga primitive gambar yang berbeda dipakai dalam production (tujuh dipakai).
- [x] Spring diuji dan keputusan implementasinya memiliki bukti.
- [x] `slash()` dan `sfx()` diaudisi.
- [x] Dua atau lebih kandidat lettering dibandingkan; seluruh enam glyph diuji.
- [x] Replay, Palette, Pause dan Resume memiliki reaksi berbeda.
- [x] Maksimum dua primitive gambar dan satu lettering per reaksi.
- [x] Bunga ASCII tetap menjadi pusat perhatian.
- [x] Warna mengikuti swatches/token proyek.

### Cakupan dan fungsi
- [x] 15 studi memiliki Replay/Pause/Palette native.
- [x] Adapter VFX mencakup 15 × 3 kontrol.
- [x] Tidak ada perubahan renderer, generative algorithm, artwork, atau timing.
- [x] Eksperimen tetap bisa dibuka, input rate, reset, dan ditutup; tidak memicu VFX.
- [x] Search/filter tidak memicu VFX pada keystroke.
- [x] Tidak ada kontrol baru.

### Engineering
- [x] Idle VFX RAF = 0.
- [x] Efek berakhir dan queue kembali kosong.
- [x] Reduced motion initial load meniadakan efek/loop.
- [x] Reduced motion dynamic membersihkan layer dan loop.
- [x] Kegagalan VFX tidak mengganggu aksi native.
- [x] Layering tidak menutupi dialog/nav/Study Rail.
- [x] Tidak ada layout/hit-target regression atau overflow pada viewport test.
- [x] Satu delegated listener, tidak ada listener per tombol yang diduplikasi.

### Bukti
- [x] Audition board dan screenshot primitive.
- [x] Screenshot Replay/Palette/Pause/Resume.
- [x] Lettering pada kontrol asli.
- [x] Desktop/tablet/mobile viewport test.
- [x] Log lifecycle/reduced motion/RAF.
- [x] Pixel hash 16 canvas sama.
- [x] Raw logs dan status test tersedia.
- [ ] Firefox, Safari, perangkat fisik dan screen-reader manual — `NOT TESTED`.

## 10. Artefak dan checksum

Paket mencakup source website/aset, adapter, upstream Sakuga immutable, runtime copy, dokumentasi third-party, audition board, seluruh screenshot, log mentah, laporan DURING/AFTER, README pengujian, dan `MANIFEST-SHA256.txt` terbaru.

SHA-256 ZIP final dihitung setelah laporan dan manifest difinalkan dan disampaikan bersama tautan unduhan. Nilai tersebut tidak ditanam dalam laporan yang berada di dalam ZIP untuk menghindari checksum sirkular.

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
