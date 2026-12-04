# NegoroKepri – Final Project

## Panduan Menjalankan Aplikasi

Berikut adalah langkah-langkah untuk menjalankan aplikasi NegoroKepri pada sistem operasi Windows menggunakan Visual Studio Code dan Windows PowerShell.

### Langkah 1. Membuka Project

1. Buka aplikasi Visual Studio Code.
2. Pilih menu **File → Open Folder**.
3. Cari dan pilih folder `NegoroKepri_Final`.
4. Pastikan seluruh file project sudah tersedia di bagian Explorer.

### Langkah 2. Membuka Terminal

1. Pada Visual Studio Code, pilih menu **Terminal**.
2. Klik **New Terminal**.
3. Pastikan terminal sudah berada di dalam direktori project `NegoroKepri_Final`.

### Langkah 3. Membuat Virtual Environment

Jika belum memiliki virtual environment, jalankan perintah berikut:

```bash
python -m venv .venv
```

Jika virtual environment sudah tersedia, langsung aktifkan menggunakan perintah:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Langkah 4. Menginstal Dependensi

Setelah virtual environment aktif, instal seluruh library yang dibutuhkan aplikasi dengan menjalankan perintah:

```bash
python -m pip install -r requirements.txt
```

Tunggu hingga proses instalasi selesai.

### Langkah 5. Menjalankan Aplikasi

Setelah seluruh dependensi berhasil diinstal, jalankan aplikasi menggunakan perintah:

```bash
python -m streamlit run app.py
```

### Langkah 6. Membuka Aplikasi

1. Tunggu hingga Streamlit selesai menjalankan aplikasi.
2. Browser akan terbuka secara otomatis.
3. Jika tidak terbuka, salin alamat lokal yang muncul di terminal.
4. Aplikasi NegoroKepri siap digunakan.

---

## Struktur File Aplikasi

- `app.py` : File utama aplikasi berbasis Streamlit yang menyediakan lima menu utama.
- `data_wisata.csv` : Dataset yang digunakan sebagai database informasi destinasi wisata.
- `assets/logo.png` : Logo aplikasi NegoroKepri.
- `requirements.txt` : Daftar library dan dependensi yang diperlukan untuk menjalankan aplikasi.
- `README.md` : Dokumentasi dan panduan penggunaan aplikasi.

## Catatan Pengembangan

1. Informasi cuaca dan kondisi laut menggunakan layanan Open-Meteo berdasarkan koordinat pusat Kota Tanjungpinang.
2. Dataset Decision Tree menggunakan
