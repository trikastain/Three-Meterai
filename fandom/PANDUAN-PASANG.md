# Panduan memasang kanon **Jianghu Tiga Meterai** di Fandom

Paket ini berisi HTML siap tempel untuk wiki Fandom (MediaWiki). Tidak ada
JavaScript, tidak ada `<style>`, dan tidak ada berkas luar — semuanya bisa
ditempel apa adanya lewat **editor sumber (source / wikitext)**.

Alasannya dipisah per bab: satu halaman MediaWiki dibatasi ± 2 MB, sedangkan
seluruh kanon ± 1,4 MB teks (lebih dari 2 MB setelah menjadi HTML). Halaman per
bab juga lebih mudah ditautkan, dicari, dan disunting.

---

## 1. Isi paket

| Berkas | Isi | Dipakai untuk |
|---|---|---|
| `beranda.html` | Halaman utama: kutipan, ringkasan dunia, peta bagian, dan tautan ke 100 bab | Halaman **Beranda** |
| `bab-01.html` … `bab-100.html` | Satu bab per berkas | Satu halaman wiki per bab |
| `mediawiki-common.css` | Gaya tampilan (opsional) | `MediaWiki:Common.css` |
| `PANDUAN-PASANG.md` | Berkas ini | — |

Judul halaman harus sama persis dengan yang dipakai tautan di `beranda.html`:

```
Bab 01 - Landasan dan batas dunia
Bab 02 - Bentang benua dan perjalanan
...
Bab 100 - Kalender Kehidupan 1 TM - 360 Hari dalam Setahun
```

Tidak perlu mengetik judul manual: cukup klik tautan merah di Beranda
(langkah 4).

---

## 2. Pasang CSS (sekali saja, butuh hak admin)

1. Buka `MediaWiki:Common.css` di wiki Anda:
   `https://<wiki>.fandom.com/wiki/MediaWiki:Common.css`
2. Tempel seluruh isi `mediawiki-common.css`, lalu simpan.
3. Muat ulang dengan Ctrl+F5.

Tanpa CSS pun halaman tetap terbaca: tabel memakai kelas `wikitable` bawaan
Fandom. CSS hanya menambah kartu daftar bab, kotak info, warna judul, dan
penanda bagian.

---

## 3. Buat halaman Beranda

1. Buka `https://<wiki>.fandom.com/wiki/Beranda` (atau halaman depan wiki).
2. **Edit** → pilih **Source editing / Sunting sumber** — jangan editor visual.
3. Tempel seluruh isi `beranda.html`, lalu simpan.

---

## 4. Buat 100 halaman bab

Cara paling aman adalah lewat **tautan merah di Beranda**:

1. Setelah Beranda tersimpan, semua tautan bab berwarna merah (belum ada).
2. Klik tautan **Bab 01** → editor terbuka dengan judul yang tepat.
3. **Sebelum mengetik**, pindah ke tab **Source / Sunting sumber**.
4. Tempel isi `bab-01.html`, simpan.
5. Ulangi untuk bab 02–100.

Karena judul halaman dibuat oleh tautan, tidak ada risiko salah ketik.
Alternatif: buka `...?action=edit` pada tiap judul, tempel, simpan.

---

## 5. Aturan penting saat menempel

- **Selalu mode sumber/wikitext.** Editor visual akan membuang sebagian besar HTML.
- Paket ini tidak memuat `<head>`, `<style>`, `<script>`, atau `<iframe>` — kalau
  Anda menambahkannya sendiri, MediaWiki akan menghapusnya.
- Baris `[[Kategori:Bab]]` di akhir setiap halaman menambahkan kategori otomatis.
  Untuk wiki berbahasa Inggris, ganti menjadi `[[Category:Chapters]]`.
- Tautan memakai alamat relatif (`Bab_01_-_Landasan_dan_batas_dunia`), sehingga
  benar di `/wiki/` maupun `/id/wiki/`. Bila wiki Anda memakai
  `index.php?title=`, lakukan pencarian-ganti `href="` menjadi `href="/wiki/`
  pada berkas HTML sebelum menempel.

---

## 6. Batas teknis Fandom

| Hal | Batas / perilaku |
|---|---|
| Ukuran halaman | ± 2 MB. Bab terbesar (51) ± 150 KB — aman. |
| `<style>`, `<script>`, `<iframe>` | Ditolak MediaWiki; gaya hanya lewat Common.css. |
| `class` khusus (`tm-…`) | Diizinkan, tetapi baru berfungsi setelah CSS dipasang. |
| Tabel lebar | Dibungkus `<div class="tm-table-wrap">` agar bisa digeser. |
| Subjudul | Berupa `<h2>`–`<h5>` biasa. MediaWiki hanya membuat daftar isi & tautan sunting dari sintaks `== Judul ==` (lihat bagian 7). |

---

## 7. Menyesuaikan

**Ganti nama halaman.** Bila Anda ingin judul lain (misalnya `Bab 01` saja),
lakukan pencarian-ganti pada `beranda.html` dan berkas bab, lalu sesuaikan nama
halaman di wiki. Pola tautan: `Bab_01_-_Landasan_dan_batas_dunia`.

**Warna dan tipografi.** Semua warna memakai variabel di bagian atas
`mediawiki-common.css`:

```css
.tm-page,
.tm-beranda {
  --tm-ink: #1b1814;
  --tm-red: #9d2b20;
  --tm-jade: #2c6a58;
  --tm-gold: #b3893c;
}
```

**Infobox.** Setiap halaman bab memuat kotak info (bagian, subbagian, tabel,
kata). Hapus blok `<table class="wikitable tm-infobox">…</table>` bila tidak
diinginkan.

**Navigasi.** Tombol "sebelumnya / berikutnya" ada di `<div class="tm-nav">`
paling bawah setiap halaman; boleh dihapus atau diganti.

**Daftar isi otomatis MediaWiki.** MediaWiki hanya membangun daftar isi
(termasuk tautan "sunting" per bagian) dari sintaks wikitext `== Judul ==`.
Bila Anda menginginkannya, ubah setiap `<h2 id="…">Judul</h2>` menjadi
`== Judul ==`:

```bash
cd fandom
sed -i -E 's|<h2 id="[^"]*">(.*)</h2>|=  =|g' bab-*.html
```

Perintah ini aman untuk berkas ini karena setiap judul berada pada satu baris.
Tanpa langkah ini pun halaman tetap normal: judul tampil, jangkar `id` bekerja,
hanya tidak muncul di kotak daftar isi.

---

## 8. Memeriksa hasil

- Buka satu bab di ponsel: tabel harus bisa digeser ke samping.
- Setiap subbagian tampil sebagai judul; tautan navigasi bawah harus menuju bab
  sebelum/sesudahnya.
- Buka `preview/index.html` di komputer untuk melihat seluruh kanon sekaligus
  sebelum diunggah (termasuk pencarian dan mode gelap).
- Atau buka situs GitHub Pages repositori ini, yang memuat kanon yang sama:
  <https://trikastain.github.io/Three-Meterai/>

---

## 9. Membangun ulang

Bila isi markdown berubah:

```bash
python3 -m venv .venv
.venv/bin/pip install mistune
.venv/bin/python tools/build_fandom.py
```

Seluruh berkas di `fandom/` dan `preview/` dihasilkan ulang dari markdown —
jangan menyunting hasilnya secara manual.
