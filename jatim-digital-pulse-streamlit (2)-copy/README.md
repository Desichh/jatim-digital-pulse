# Jatim Digital Pulse

Dashboard akademik untuk proyek Data Storytelling, bukan dashboard resmi Dinas Komunikasi dan Informatika Provinsi Jawa Timur.

## Menjalankan versi Streamlit

Gunakan Python 3.10 atau lebih baru. Dari folder proyek:

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
streamlit run app.py
```

Di PowerShell, aktifkan lingkungan dengan `.venv\Scripts\Activate.ps1`.

## Data dan metode

- `data/` memuat dua Excel sumber, tabel tujuan penggunaan internet BPS Susenas Maret 2025 dan CSV hasil penggabungan.
- `assets/jatim.geojson` memuat 38 batas wilayah dari geoBoundaries IDN ADM2, rilis `9469f09` ([sumber](https://www.geoboundaries.org/)).
- Siluet Indonesia berasal dari Natural Earth 1:50m, Admin 0 Countries.
- `prepare.py` menormalisasi nama wilayah, memvalidasi pasangan satu-ke-satu, dan menghitung Spearman dengan SciPy.
- Versi Sites menyajikan antarmuka Plotly yang berjalan di browser dan memakai hasil Python yang sudah dihitung saat penyiapan data. Cloudflare Workers yang digunakan Sites tidak menjalankan server Streamlit.
- Untuk menjalankan antarmuka Sites lengkap secara lokal dari folder proyek: `py -3 -m http.server 8000 --bind 127.0.0.1 --directory "sites-local\dist"`, lalu buka `http://127.0.0.1:8000`. Narasi untuk versi ini berada di `sites-local/dist/app.js`; perubahan di root `app.py` hanya memengaruhi Streamlit.

## Narasi dan kebijakan

- Dashboard menambahkan interpretasi otomatis berdasarkan data untuk peringkat wilayah, korelasi, perbandingan kabupaten/kota, dan dua wilayah.
- Bagian temuan membedakan kebijakan yang sudah diterapkan dari usulan kebijakan baru **JATIM DIGITAL BERDAYA**.
- Kebijakan yang dirujuk meliputi TPBIS Pergub Jawa Timur Nomor 86 Tahun 2023, program infrastruktur digital Komdigi, dan pelatihan digital UMKM.
