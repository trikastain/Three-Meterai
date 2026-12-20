# Assets game - Jianghu Tiga Meterai

Kumpulan asset piksel 1:1 untuk adaptasi game dari kanon
[Jianghu Tiga Meterai](https://github.com/trikastain/Three-Meterai).
Semua gambar berlatar transparan, tanpa anti-aliasing, dan siap dibuka/diimpor
di Pixelorama (PNG murni, scale 1x).

## Isi

- `portraits/` - 8 potret 96x96 (H00, H05, H18, H22, H24, H27, H29, H31).
- `places/` - 10 ikon tempat sakral/terlarang 48x48 (TS01, TS02, TS04, TS07,
  TS09, TS10, TS11, TS12, TS13, TS17).
- `items/` - 8 ikon barang 32x32 (pedang qi, scroll, herba, kristal, buku,
  koin 1 TM, kunci perunggu, obat calon).
- `tiles/` - 14 tile 16x16 (grass, dirt, sand, water, bamboo, tree, path,
  brick, planks, mountain, snow, roof, dsb.).
- `emblems/` - 4 emblem sekte 48x48 (SK01, SK03, SK19, SK20).
- `map.png` - peta kecil 256x256 dengan 10 titik pin.
- `*_sheet.png` - lembar kumpulan tiap jenis.
- `contact_sheet.png` - pratinjau seluruh asset dengan label.
- `manifest.json` / `manifest.csv` - metadata, sumber bab/kode, dan ukuran.

## Sumber data

Semua nama, kode, dan konteks diambil dari kanon di repositori:
`Jianghu_Tiga_Meterai_Lengkap (1).md` (100 bab, tabel dunia).

Kode tokoh/tempat:
- H00 Chen Bei Xuan, H05 Chu Feng, H18 Shen Yao, H22 Shen Luhua,
  H24 Pei Suyun, H27 Xue Aran, H29 Guo Yanshu, H31 Yan Shao (Bab 21).
- TS01, TS02, TS04, TS07, TS09, TS10, TS11, TS12, TS13, TS17 (Bab 22).
- SK01, SK03, SK19, SK20 (Bab 17).
- Barang/peta merujuk Bab 3, 12, 13, 28, 47, 50, 51, 57, 73, 79, 87, 88, 91.

## Memakai di Pixelorama

1. Buka Pixelorama, File > Import (atau drag-drop PNG).
2. Set scale 1x dan interpolation Nearest neighbor.
3. Untuk tileset, import `tileset_sheet.png` lalu buka sebagai tile atlas
   (16x16 per sel, 7x2).
4. Untuk animasi/pose, pecah potret ke layer bila perlu; potret dibuat statis.

## Catatan

Semua asset digambar per piksel 1:1 (latar transparan, tanpa anti-aliasing),
lalu dirender dan diexport lewat **Pixelorama 1.2.4-stable** (pix-MCP bridge,
HTTP 7373): tiap file dibuat kanvasnya di Pixelorama, pikselnya ditulis, lalu
diexport kembali ke PNG. Hasilnya diverifikasi (ukuran + warna) sebelum dipakai;
`manifest.json` mencatat sumber tiap file. Untuk mengubahnya, buka langsung di
Pixelorama dan edit — tidak perlu ulang generate. Generator aslinya ada di
`gen_part1.py`, `gen_part2.py`, dan `gen_part3.py`.
