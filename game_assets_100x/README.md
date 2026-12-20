# Asset game 100x - Jianghu Tiga Meterai

4.500 file piksel 1:1 = 45 aset dasar x 100 varian.

Distribusi:
- 800 potret 96x96 (8 dasar x 100)
- 1.000 tempat 48x48 (10 x 100)
- 800 item 32x32 (8 x 100)
- 1.400 tile 16x16 (14 x 100)
- 400 emblem 48x48 (4 x 100)
- 100 peta 256x256 (1 x 100)

Varian:
- `v000` = aset dasar asli
- `v001`-`v099` = variasi palet hue/light/dark deterministik (seed dari nama+varian)

Semua file dirender ulang dan diexport di Pixelorama 1.2.4-stable via
pix-MCP bridge (`batch_commands`), lalu diverifikasi ukuran+warna.
`render_report.json` mencatat status tiap file (4500/4500 ok).

File:
- `manifest.json` / metadata aset (kode, ukuran, sumber, varian)
- `portraits_sheet_100x.png`, `places_sheet_100x.png`, `items_sheet_100x.png`,
  `tiles_sheet_100x.png`, `emblems_sheet_100x.png`, `maps_sheet_100x.png`,
  `contact_sheet_100x.png`
- `render_report.json` (hasil render/verifikasi per file)
- `gen_100x.py` (generator varian), `build_sheets_100x.py` (lembar)
- `po_batch_render.py` (renderer batch Pixelorama)

Catatan: varian adalah variasi palet/aset turunan dari 45 aset dasar yang
berbasis data canon (tabel dunia/sekte/barang/tempat). Desain detail tetap
ada pada 45 aset dasar (`v000`).