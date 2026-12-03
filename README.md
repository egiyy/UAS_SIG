# WebGIS Kerentanan Tanah Longsor — Lampung Barat

WebGIS Kelompok IK-09 untuk melihat zonasi kerentanan longsor dan kejadian longsor di Kabupaten Lampung Barat. Aplikasi dibuat sebagai situs statis dan menggunakan Supabase (PostgreSQL/PostGIS) untuk data dinamis, sehingga dapat dibuka publik melalui GitHub Pages.

## Tema dan tujuan

Menyajikan peta tematik P1–P6, data kejadian longsor 2021–2023, serta analisis spasial sederhana dalam satu aplikasi WebGIS.

## Fitur

- Peta interaktif berbasis Leaflet dengan pilihan layer P1–P6, basemap, legenda, dan popup.
- Memuat titik longsor dan batas kecamatan dari Supabase.
- CRUD titik longsor (tambah, ubah, dan hapus) melalui formulir web.
- Filter titik berdasarkan tahun, pencarian, serta ringkasan grafik per tahun dan kecamatan.
- Analisis titik di dalam wilayah kecamatan, nearest point, dan buffer menggunakan Turf.js.
- Data layer statis tersedia di folder `data/`; data dinamis disimpan di Supabase.

## Struktur repository

```text
.
├── .github/workflows/deploy-pages.yml  # Deploy otomatis ke GitHub Pages
├── data/                               # GeoJSON dan overlay peta
├── js/                                 # Modul peta dan API
├── sql/                                # Skema Supabase dan data seed
├── config.js                           # URL Supabase dan publishable key
├── index.html
├── style.css
└── server.py                           # Server lokal SQLite (opsional)
```

## Menyiapkan database Supabase

Di Supabase Dashboard, buka **SQL Editor**. Jalankan file berikut **satu per satu** dan berurutan:

1. `sql/schema_supabase_postgis.sql`
2. `sql/seed_kecamatan_supabase.sql`
3. `sql/seed_titik_longsor.sql`

Setelah itu, cek **Table Editor** dan pastikan tabel `kecamatan` memiliki 15 baris dan `titik_longsor` memiliki 18 baris.

> **Penting:** skema menjalankan `DROP TABLE IF EXISTS` sebelum membuat tabel. Jalankan hanya pada proyek baru/kosong atau setelah memastikan tidak ada data yang perlu dipertahankan. Kebijakan RLS saat ini mengizinkan pengunjung anonim mengubah data longsor agar fitur CRUD demo dapat digunakan; jangan gunakan konfigurasi ini untuk data sensitif atau produksi tanpa menambahkan autentikasi dan pembatasan akses.

`config.js` berisi URL proyek dan Supabase **publishable key** untuk frontend publik. Jangan pernah menaruh `service_role` atau secret key di repository.

## Menjalankan lokal

Pastikan Python 3 tersedia, lalu dari folder repository jalankan:

```powershell
python server.py 8090
```

Buka `http://localhost:8090`. Untuk mode SQLite lokal, kosongkan `SUPABASE_URL` dan `SUPABASE_ANON_KEY` pada `config.js`. Untuk menguji data Supabase, biarkan konfigurasi Supabase terisi dan pastikan SQL di atas sudah dijalankan.

## Hosting GitHub Pages

Workflow GitHub Actions di `.github/workflows/deploy-pages.yml` akan menerbitkan file situs ketika ada push ke branch `main`.

1. Buka repository **Settings → Pages**.
2. Pada **Build and deployment → Source**, pilih **GitHub Actions**.
3. Tunggu workflow **Deploy GitHub Pages** selesai pada tab **Actions**.
4. Buka alamat `https://egiyy.github.io/UAS_SIG/`.

Setelah perubahan dipush ke `main`, GitHub Actions akan memperbarui situs secara otomatis. Pastikan database Supabase sudah disiapkan agar data dan fitur CRUD daring berfungsi.

## Screenshot

Pratinjau ini menggunakan server lokal SQLite; pada hosting publik data dinamis dimuat dari Supabase.

![Tampilan utama WebGIS](docs/screenshots/webgis-utama.png)

![Analisis spasial WebGIS](docs/screenshots/analisis-spasial.png)

## Teknologi

HTML, CSS, JavaScript, Leaflet, Turf.js, Chart.js, Supabase PostgreSQL/PostGIS, dan GitHub Pages.
