# Jianghu Tiga Meterai — situs GitHub Pages & paket wiki Fandom

Repositori ini mengubah kanon novel **Jianghu Tiga Meterai** (100 bab, satu berkas
markdown) menjadi:

- **situs statis untuk GitHub Pages** — beranda + 100 halaman bab, bisa dicari, mode
  gelap, tautan permanen per bab;
- **HTML siap tempel untuk wiki Fandom** (MediaWiki);
- **pratinjau mandiri satu berkas** untuk membuka seluruh kanon secara luring.

**Situs terbit:** <https://trikastain.github.io/Three-Meterai/>

## Isi repositori

| Path | Keterangan |
|---|---|
| `Jianghu_Tiga_Meterai_Lengkap (1).md` | Sumber kanon: 100 bab, ± 200.000 kata, 731 tabel. |
| `site/` | Situs GitHub Pages hasil build (diabaikan Git; dibuat ulang oleh Actions). |
| `fandom/beranda.html` | Halaman utama wiki: kutipan, ringkasan dunia, peta bagian, tautan ke 100 bab. |
| `fandom/bab-01.html` … `bab-100.html` | Satu berkas HTML per bab, siap tempel. |
| `fandom/mediawiki-common.css` | Gaya tampilan; dipasang sekali di `MediaWiki:Common.css`. |
| `fandom/PANDUAN-PASANG.md` | Langkah pemasangan di Fandom. **Baca ini lebih dulu.** |
| `preview/index.html` | Pratinjau mandiri (satu berkas, tanpa internet): sidebar, pencarian, mode gelap. |
| `tools/build_fandom.py` | Generator markdown → HTML (Fandom, pratinjau, dan situs). |
| `assets/` | Sumber gaya: `fandom.css` (wiki), `preview.css` + `preview.js` (pratinjau), `site.css` + `site.js` (situs). |
| `.github/workflows/pages.yml` | Build + deploy otomatis ke GitHub Pages setiap push ke `main`. |

## GitHub Pages

Situs dibangun dan diterbitkan **otomatis** oleh GitHub Actions
(`.github/workflows/pages.yml`) setiap kali `main` menerima push:

1. runner memasang `mistune`, menjalankan `python tools/build_fandom.py`;
2. folder `site/` (beranda + 100 bab + `assets/`) diunggah sebagai artefak Pages;
3. artefak diterbitkan ke <https://trikastain.github.io/Three-Meterai/>.

Karena `site/` adalah hasil build, foldernya **tidak masuk Git** (lihat
`.gitignore`). Untuk memeriksa hasilnya secara lokal:

```bash
.venv/bin/python tools/build_fandom.py
python3 -m http.server 8080 --directory .
# buka http://localhost:8080/site/
```

Halaman bab memakai alamat bersih tanpa `.html`, misalnya
`/bab-01-landasan-dan-batas-dunia/`. Situs juga menyertakan `404.html`,
`sitemap.xml`, `robots.txt`, dan favicon. Berkas `index.html` di akar repositori
hanya berisi pengalihan ke `site/`, supaya alamat repo tetap membuka situs
(jika Pages menerbitkan dari akar `main`, bukan dari Actions).

> **Catatan pengaturan.** Workflow memerlukan Pages dengan sumber
> **GitHub Actions**: *Settings → Pages → Build and deployment → Source: GitHub
> Actions*. Satu kali saja; setelah itu setiap push ke `main` terbit otomatis.

## Membangun ulang

```bash
python3 -m venv .venv
.venv/bin/pip install mistune
.venv/bin/python tools/build_fandom.py
```

Semua isi `fandom/`, `preview/`, dan `site/` dihasilkan dari markdown. Jangan
menyunting hasilnya secara manual — ubah markdown atau `tools/build_fandom.py`,
lalu bangun ulang.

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
