# Jianghu Tiga Meterai — paket wiki Fandom

Repositori ini mengubah kanon novel **Jianghu Tiga Meterai** (100 bab, satu berkas
markdown) menjadi HTML yang siap ditempel ke wiki Fandom, lengkap dengan pratinjau
mandiri untuk memeriksa hasilnya di peramban.

## Isi repositori

| Path | Keterangan |
|---|---|
| `Jianghu_Tiga_Meterai_Lengkap (1).md` | Sumber kanon: 100 bab, ± 200.000 kata, 731 tabel. |
| `fandom/beranda.html` | Halaman utama wiki: kutipan, ringkasan dunia, peta bagian, tautan ke 100 bab. |
| `fandom/bab-01.html` … `bab-100.html` | Satu berkas HTML per bab, siap tempel. |
| `fandom/mediawiki-common.css` | Gaya tampilan; dipasang sekali di `MediaWiki:Common.css`. |
| `fandom/PANDUAN-PASANG.md` | Langkah pemasangan di Fandom. **Baca ini lebih dulu.** |
| `preview/index.html` | Pratinjau mandiri (satu berkas, tanpa internet): sidebar, pencarian, mode gelap. |
| `tools/build_fandom.py` | Generator markdown → HTML. |
| `assets/` | Sumber gaya: `fandom.css` (wiki) dan `preview.css` + `preview.js` (pratinjau). |

## Membangun ulang

```bash
python3 -m venv .venv
.venv/bin/pip install mistune
.venv/bin/python tools/build_fandom.py
```

Semua isi `fandom/` dan `preview/` dihasilkan dari markdown. Jangan menyunting
hasilnya secara manual — ubah markdown atau `tools/build_fandom.py`, lalu bangun
ulang.

## Cara kerja singkat

1. Markdown dipecah per bab (`## NN. Judul`), lalu ditautkan ke bagian I–IX
   berdasarkan daftar isi di berkas sumber.
2. Setiap bab dirender dengan mistune, lalu disesuaikan untuk MediaWiki:
   - tabel menjadi `class="wikitable tm-table"` dan dibungkus wadah yang bisa digeser;
   - subbagian `###` menjadi `<h2>` (masuk daftar isi MediaWiki), `####`–`######`
     tetap bertingkat;
   - hanya tag yang diizinkan MediaWiki (tanpa `section`, `nav`, `style`, `script`);
   - baris kosong dihapus agar seluruh halaman dibaca sebagai satu blok HTML,
     sedangkan baris kosong di dalam `<pre>` diganti `&#160;` supaya peta ASCII utuh.
3. `beranda.html` dan setiap halaman bab memakai tautan relatif
   (`Bab_01_-_Landasan_dan_batas_dunia`) sehingga bekerja baik di `/wiki/`
   maupun `/id/wiki/`.

## Struktur halaman di wiki

```
Beranda
├── Bagian I  → Bab 01 … Bab 14
├── Bagian II → Bab 15, 16, 57
├── …
└── Bagian IX → Bab 24, 25, 26
```

Judul halaman: `Bab NN - Judul bab`. Daftar lengkapnya ada di `beranda.html`.
