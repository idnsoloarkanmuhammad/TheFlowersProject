# Antislop DURING — Sakuga VFX prototype

**Tanggal:** 30 November 2026  
**Mode:** `DURING`  
**Otoritas desain:** `DESIGN-DIRECTION.md` saja  
**Ruang lingkup:** `#replay-hero` dan `#palette-toggle` pada Lily

## Pemeriksaan saat perencanaan

- Tujuan dipersempit ke feedback responsif; bukan dekorasi atau redesign.
- Baseline dibaca dari arsip yang hash-nya cocok.
- Source upstream ditetapkan pada commit `c3dabb173928a3ad2372183103caf2e6f50953d0`.
- API dipilih berdasarkan source aktual: `SakugaFX.at()`, `SakugaFX.ticks()`, dan `SakugaFX.P.accent`.
- Komponen custom dan efek yang lebih agresif ditolak.

## Pemeriksaan selama perubahan

| Checkpoint | Hasil |
|---|---|
| Native `<button>` dipertahankan | `PASS` |
| ID dan handler asli tetap dipakai | `PASS` |
| Tidak ada perubahan layout, teks, tipografi, spacing | `PASS` |
| Aksen memakai `--blue` proyek | `PASS` |
| Hanya dua target yang memanggil API VFX | `PASS` |
| Efek transien 3 ticks, 0.24 detik | `PASS` |
| Tidak ada RAF VFX saat idle | `PASS` |
| FlowerEngine/scheduler bunga tidak disentuh | `PASS` |
| Canvas VFX dekoratif dan pointer-events none | `PASS` |
| Reduced motion dinamis dibersihkan | `PASS` |
| Kegagalan VFX terisolasi | `PASS` |

## Keputusan desain

- Tidak menambahkan tombol cover baru. Source aktual menempatkan `#replay-hero` di studi Lily (`#top`).
- Tidak mengadopsi palet atau tipografi Sakuga.
- Tidak memakai slash, burst besar, lettering, asap, glow, gradient, atau tema anime.
- Tidak mengubah artwork ASCII, bentuk bunga, generator, timing, maupun renderer.

## Hasil DURING

Tidak ditemukan penyimpangan desain yang membutuhkan keputusan redesign. Tidak ada keputusan visual baru yang dibuat di luar `DESIGN-DIRECTION.md`.
