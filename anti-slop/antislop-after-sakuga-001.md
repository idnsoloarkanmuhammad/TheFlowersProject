# Antislop AFTER — Sakuga VFX prototype

**Tanggal:** 30 November 2026  
**Ruang lingkup audit:** diff source final, runtime browser, layout, artwork, accessibility checks, dan lifecycle.

## Source audit

- Existing source modified: `index.html`, `site.js`, `apple.css`.
- Third-party additions: upstream copy, runtime copy, MIT license, notice, README.
- `engine.js`, `bouquet.js`, `studies.js`, `cover.js`, `peony.js`, `violet.js`, dan seluruh `flowers/` identik dengan baseline.
- Upstream `core.upstream.js` identik byte-for-byte dengan lampiran.
- Runtime `core.js` hanya berisi dua hunk patch lokal yang didokumentasikan.

## Visual dan interaction audit

| Pemeriksaan AFTER | Status |
|---|---|
| 16/16 flower canvas byte-identical pada state setara | `PASS` |
| Screenshot before/after idle identik (0 pixel berbeda) | `PASS` |
| Replay dan Palette tetap native | `PASS` |
| 14 studi lain tetap menggunakan handler asli | `PASS` |
| Cover canvas tetap sama | `PASS` |
| Tidak ada layout shift dari canvas VFX | `PASS` |
| Tidak ada horizontal overflow sampai 320 px | `PASS` |
| Nav / study rail / modal di atas canvas VFX | `PASS` |
| Keyboard, Enter, Space, focus-visible | `PASS` |
| Reduced motion awal dan perubahan saat efek aktif | `PASS` |
| RAF VFX berhenti setelah efek dan saat idle | `PASS` |
| VFX failure injection tidak merusak Replay | `PASS` |
| Browser page errors / console warnings | `PASS` |

## Temuan dan disposisi

1. **Upstream canvas memakai z-index ekstrem.** Ditangani dengan aturan lokal `z-index: 10`, pointer-events none. Dialog dan navigasi diuji.
2. **Upstream tidak membersihkan efek aktif segera saat reduced motion berubah.** Runtime copy lokal menambahkan `clearEffects()`; source upstream asli tetap utuh.
3. **Lokasi Replay pada source berbeda dari deskripsi cover dalam mandat awal.** ID `#replay-hero` berada di Lily. Prototype mengikuti ID yang ditentukan dan tidak menambahkan kontrol ke cover.

Tidak ditemukan regresi visual atau fungsional di acceptance test prototype.

## Batas audit

Audit ini bukan sertifikasi browser/perangkat lengkap. Firefox, Safari, perangkat fisik, dan screen-reader manual berstatus `NOT TESTED`. Tidak ada perluasan integrasi yang dilakukan.
