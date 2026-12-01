# Sakuga VFX — laporan prototype terbatas

**Tanggal pemeriksaan:** 30 November 2026  
**Proyek:** The Flowers Project v4  
**Mode antislop:** `DURING`  
**Ruang lingkup:** hanya `#replay-hero` dan `#palette-toggle` pada studi Lily

## Ringkasan status

| Area | Status | Catatan |
|---|---|---|
| Baseline ZIP dan manifest | `PASS` | Hash ZIP sesuai mandat; arsip CRC valid; 107 checksum sumber cocok |
| Identitas `core.js` upstream | `PASS` | Git blob SHA-1 cocok byte-for-byte dengan commit yang dikunci |
| SHA-256 upstream | `PASS` | Dicatat di bawah |
| API `ticks()` dan `P.accent` | `PASS` | API ada pada revision terkunci; aksen memakai token biru proyek |
| Lifecycle RAF VFX | `PASS` | Satu clock bersama untuk efek; kembali idle dengan 0 RAF pending |
| Reduced motion | `PASS` | Efek aktif dibersihkan; tidak ada RAF VFX saat preferensi `reduce` |
| Layering / pointer | `PASS` | Canvas z-index 10, pointer-events none, di bawah nav/study rail; dialog tetap top-layer |
| MIT dan atribusi | `PASS` | Lisensi disertakan dan notice diperbarui |
| Prototype Replay + Palette Lily | `PASS` | Fungsi native tetap bekerja; VFX transien berhasil dipicu |
| Visual fidelity bunga | `PASS` | 16/16 canvas identik pada state pengujian setara |
| Keyboard / focus-visible | `PASS` | Native button tetap dalam urutan tab; Enter/Space berfungsi; outline focus-visible tetap ada |
| Responsive / overflow | `PASS` | 1440, 768, dan 320 px; horizontal overflow 0 |
| JavaScript syntax | `PASS` | 25/25 file `.js` lolos `node --check` |
| CSS parse | `PASS` | 3/3 stylesheet diparse tanpa ParseError |
| Error / warning browser | `PASS` | Tidak ada page error atau console warning pada suite prototype |
| Safari / Firefox / perangkat fisik | `NOT TESTED` | Pengujian dilakukan pada Chromium headless |

**Kesimpulan:** prototype terbatas memenuhi acceptance criteria yang diuji pada Chromium 144.0.7559.96. Ini bukan klaim bahwa seluruh proyek telah melewati semua pengujian lintas-browser atau perangkat fisik. Perluasan ke kontrol lain **belum dilakukan**.

---

## 1. Baseline dan integritas sumber

Arsip input `THE_FLOWERS_PROJECT_FINAL.zip` dipertahankan sebagai input read-only.

```text
SHA-256 ZIP input:
ad996edf95ab3178540749c294011d607764d68f2e98bd34d7e607da39a15d23

Hasil:
- CRC ZIP valid
- 107 dari 107 entri checksum manifest cocok
- source diekstrak ke workspace terpisah
```

`DESIGN-DIRECTION.md` tetap menjadi satu-satunya otoritas desain. Skill antislop `3.2.31` diterapkan dengan mode `DURING`.

### Verifikasi file Sakuga yang dilampirkan

```text
Repository : https://github.com/finktheartist/sakuga-vfx
Revision   : c3dabb173928a3ad2372183103caf2e6f50953d0
Path       : core.js
Ukuran     : 40.621 bytes
Panjang    : 258 baris fisik (249 LOC)

SHA-256:
f0518dd7d4dd1986eab2c9c76796421f4c827e91eac627f4c91a63c362c79419

Git blob SHA-1:
0d13688c2d254a35f4662194b0b845216e14ddb1

Runtime copy SHA-256:
7cee1febe233fb04243dfcd0cd297a6684cf842d3176af4394fc4e6717b7f98c

MIT LICENSE SHA-256:
056e3d84530a1353df8ccad533823e2fd3a8cd94bec7dac2342b1d33eb60d624
```

Git blob SHA-1 yang dihitung dari lampiran sama dengan blob baru `core.js` pada patch commit upstream yang dikunci. `vendor/sakuga-vfx/core.upstream.js` adalah salinan byte-identik dari lampiran, tanpa modifikasi.

Sumber:
- [Repository Sakuga VFX](https://github.com/finktheartist/sakuga-vfx)
- [core.js pada revision terkunci](https://github.com/finktheartist/sakuga-vfx/blob/c3dabb173928a3ad2372183103caf2e6f50953d0/core.js)
- [Commit terkunci](https://github.com/finktheartist/sakuga-vfx/commit/c3dabb173928a3ad2372183103caf2e6f50953d0)
- [LICENSE pada revision terkunci](https://github.com/finktheartist/sakuga-vfx/blob/c3dabb173928a3ad2372183103caf2e6f50953d0/LICENSE)

## 2. API dan keputusan teknis

### `SakugaFX.ticks()`

API upstream menyediakan tiga aksen secara default (`n = 3`), dengan durasi default `0.4s`. Prototype menggunakan parameter yang lebih ringkas:

```js
fx.ticks(point.x, point.y, {
  n: 3,
  r: 8,
  len: 5,
  dir: 0,
  life: 0.24,
  fan: 0.34
});
```

Tujuannya adalah aksen kecil di sisi kanan kontrol, tidak menutupi teks atau menggantikan feedback tombol asli.

### Palette

`SakugaFX.P` tersedia melalui getter API. Aksen `P.accent` diatur ke token interaksi proyek yang dibaca dari `--blue`, bernilai `#2997FF`. Warna default Sakuga tidak dipakai untuk tombol proyek.

### RAF dan lifecycle

- `core.js` upstream memakai satu clock RAF bersama.
- Prototype tidak menggunakan custom element Sakuga, `Base`, atau `squashy()`.
- Tidak ada RAF VFX saat halaman idle.
- RAF transien aktif hanya saat `ticks()` berjalan dan kembali ke 0 pending setelah efek selesai.
- FlowerEngine serta scheduler Lily tidak diubah.
- Efek Sakuga tidak membangunkan renderer bunga yang sedang paused.

### Reduced motion

Upstream mengubah flag `calm` ketika media preference berubah, tetapi efek yang sedang berjalan tidak langsung dibersihkan. Runtime copy lokal menambahkan `clearEffects()` untuk:
1. membersihkan semua layer efek transien;
2. mengosongkan daftar efek dan flag dirty;
3. menghapus pixel canvas VFX;
4. menghentikan clock VFX ketika tidak ada callback frame komponen atau timer.

Callback RAF yang sudah masuk antrean keluar pada guard `running` dan tidak menjadwalkan frame berikutnya. Dalam integrasi ini tidak ada Sakuga component callback atau timer yang terdaftar. Perubahan ini tidak menyentuh scheduler FlowerEngine.

### Layering

Upstream memakai `z-index: 2147483000` pada canvas global. Aturan lokal `body > canvas.sakuga-fx` menurunkannya ke `z-index: 10`, dengan `pointer-events: none`. Pengujian mengonfirmasi:
- `.global-nav` berada di z-index `100`;
- `.study-rail` berada di z-index `30`;
- dialog eksperimen tetap menjadi modal top-layer;
- elemen di dalam dialog tetap menerima hit-testing.

## 3. File yang berubah

| File | Perubahan | Alasan |
|---|---|---|
| `index.html` | Memuat `vendor/sakuga-vfx/core.js` sebelum `site.js` | Menyediakan API sebelum adapter interaksi dipasang |
| `site.js` | Menambahkan helper feedback dan pemanggilan pada dua handler Lily | Menjaga API Replay/Palette tetap menjadi sumber kebenaran; VFX hanya feedback tambahan |
| `apple.css` | Mengatur canvas VFX ke z-index 10 dan pointer-events none | Mencegah canvas menutup navigasi, study rail, dialog, atau kontrol |
| `vendor/sakuga-vfx/core.upstream.js` | Ditambahkan sebagai source upstream identik | Provenance dan audit third-party |
| `vendor/sakuga-vfx/core.js` | Runtime copy dengan patch reduced-motion cleanup minimal | Memenuhi syarat pembatalan efek transien saat preferensi berubah |
| `vendor/sakuga-vfx/LICENSE` | Lisensi MIT upstream | Memenuhi kewajiban redistribusi |
| `vendor/sakuga-vfx/README.md` | Catatan isi vendor | Menjelaskan upstream dan runtime copy |
| `THIRD-PARTY-NOTICES.md` | Notice repository, revision, hash, atribusi, dan patch | Dokumentasi third-party |

Tidak ada perubahan pada:
- `engine.js`
- `bouquet.js`
- `studies.js`
- `cover.js`
- `peony.js`
- `violet.js`
- seluruh file di `flowers/`
- algoritma generatif, ASCII artwork, atau timing renderer bunga.

Diff source proyek hanya menyentuh tiga file existing: `index.html`, `site.js`, dan `apple.css`.

## 4. Lokasi target yang ditemukan pada source aktual

`#replay-hero` dan `#palette-toggle` berada di section `#top`, yaitu studi Lily. `#cover-study` adalah section cover terpisah dengan canvas `#cover-screen`; tidak ada `#replay-hero` di cover.

Prototype mengikuti dua ID yang secara eksplisit ditetapkan untuk tahap ini. Tidak ada tombol baru yang ditambahkan ke cover dan tidak ada struktur cover yang diubah.

## 5. Acceptance test prototype

### Interaksi dan isolasi error

| Pengujian | Status | Bukti |
|---|---|---|
| Replay native | `PASS` | `BouquetScene.replay()` tetap mereset waktu Lily; efek ticks terpicu setelah aksi native |
| Palette native | `PASS` | Palette berpindah `Pink → Porcelain → Garden`; label tetap diperbarui |
| Aksen warna | `PASS` | `SakugaFX.P.accent` bernilai `#2997FF` |
| Efek transien | `PASS` | RAF pending kembali ke 0 setelah durasi efek |
| Reduced motion sejak awal | `PASS` | `calm=true`, tidak ada canvas VFX dan 0 RAF VFX |
| Reduced motion saat efek aktif | `PASS` | Layer dibersihkan, alpha canvas 0, pending RAF 0 |
| Klik saat reduced motion | `PASS` | Replay/Palette tetap mengubah state; jumlah RAF VFX tidak bertambah |
| Preferensi dipulihkan | `PASS` | Efek kembali tersedia pada interaksi berikutnya |
| Kegagalan `ticks()` disuntikkan | `PASS` | Replay tetap berjalan; tidak ada page error |
| Disabled state | `PASS` | Tombol native disabled tidak memicu aksi/callback VFX |

### Studi lain dan cover

- 16 canvas (cover + 15 studi) terdeteksi.
- 14 studi selain Lily diuji melalui Replay dan Palette masing-masing; seluruhnya mengubah state API aslinya.
- Tidak satu pun dari 14 studi tersebut memicu VFX.
- Canvas `#cover-screen` termasuk dalam perbandingan render 16/16.
- Tombol Replay dan Palette tetap merupakan elemen `<button>` native.

### Visual regression

Pengujian membandingkan baseline asli dan prototype dalam kondisi yang setara:
- Chromium `1440 × 900`;
- `prefers-reduced-motion: reduce`;
- Lily paused pada `time: 20`;
- posisi scroll `2317px`.

Hasil:
- 16/16 data URL canvas sama persis;
- screenshot before dan after idle berukuran `1440 × 900`;
- perbedaan pixel screenshot: `0`;
- bounding box Replay dan Palette sama sebelum/sesudah interaksi;
- tidak ada layout shift.

### Responsive, layering, dan aksesibilitas

| Viewport | Hasil overflow | Tinggi kontrol pada mobile |
|---|---:|---:|
| Desktop `1440 × 900` | 0 px | — |
| Tablet `768 × 1024` | 0 px | — |
| Mobile `320 × 780` | 0 px | 44 px / 44 px |

Uji tambahan:
- Replay dapat dicapai melalui Tab dan focus-visible menampilkan outline solid `2px`.
- Enter menjalankan Replay.
- Space menjalankan Palette.
- Canvas VFX `position: fixed`, `z-index: 10`, `pointer-events: none`, dan `aria-hidden="true"`.
- Dialog eksperimen terverifikasi tetap `:modal`.
- Tidak ada page error atau console warning pada suite prototype.

## 6. Antislop DURING dan AFTER

### DURING

- `DESIGN-DIRECTION.md` dijadikan satu-satunya otoritas desain.
- Implementasi dibatasi pada dua ID target.
- Native button, ID, event flow, teks, focus, ARIA, dan status disabled tidak diganti.
- Efek hanya berupa tiga aksen kecil selama `0.24s`.
- Warna memakai token biru interaksi yang sudah ada.
- Tidak ada gradient, glow, neon, dekorasi tetap, atau tema anime.
- Tidak ada perubahan algoritma maupun lifecycle bunga.

### AFTER

Audit diff dan browser mengonfirmasi:
- hanya tiga file existing yang berubah;
- seluruh file renderer/scheduler tetap identik dengan baseline;
- 16/16 canvas identik pada state setara;
- screenshot before/after idle identik;
- tidak ada overflow/layout shift;
- modal, navigasi, keyboard, disabled state, dan reduced motion tetap berfungsi;
- tidak ada VFX yang berjalan saat idle atau saat reduced motion aktif.

## 7. Batasan dan pekerjaan yang belum dilakukan

`NOT TESTED`:
- Firefox dan Safari;
- perangkat fisik iOS/Android;
- pengujian manual dengan VoiceOver, NVDA, atau TalkBack;
- pengukuran CPU/battery jangka panjang pada perangkat nyata;
- pengujian browser melalui deployment produksi.

Harness browser menggunakan Playwright `page.set_content` dan Chromium headless. Hasil ini membuktikan perilaku pada konteks pengujian tersebut, bukan sertifikasi lintas-browser/perangkat.

Tahap prototype ini tidak memperluas efek ke 14 studi lain, cover, toggle lain, toast, atau fitur baru. Perluasan harus menunggu keputusan berikutnya dan acceptance criteria tahap prototype tetap menjadi gerbang.

## 8. Artefak verifikasi

- `verification/logs/raw-results/sakuga-prototype.json`
- `verification/screenshots/sakuga/before-lily.png`
- `verification/screenshots/sakuga/after-lily-idle.png`
- `verification/screenshots/sakuga/after-palette-vfx.png`
- `anti-slop/antislop-during-sakuga-001.md`
- `anti-slop/antislop-after-sakuga-001.md`
- `THIRD-PARTY-NOTICES.md`
- `vendor/sakuga-vfx/LOCAL-PATCH.md`

**Status akhir:** prototype Replay dan Palette Lily `PASS` pada acceptance tests yang dijalankan. Integrasi selektif tahap selanjutnya belum dimulai.
