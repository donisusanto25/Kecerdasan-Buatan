# NegoroKepri Tahap 3

## Menjalankan aplikasi (Windows PowerShell)

1. Buka folder project ini di VS Code.
2. Aktifkan virtual environment yang sudah digunakan sebelumnya, atau buat environment baru.
3. Install dependensi:

```powershell
python -m pip install -r requirements.txt
```

4. Jalankan:

```powershell
python -m streamlit run app.py
```

## Struktur
- `app.py`: aplikasi Streamlit dengan lima menu.
- `data_wisata.csv`: database destinasi.

## Catatan
- Data cuaca/laut menggunakan Open-Meteo pada koordinat pusat Tanjungpinang.
- Dataset Decision Tree adalah data simulasi untuk demonstrasi.
- Foto ilustrasi dimuat dari Unsplash dan memerlukan koneksi internet.
- Verifikasi informasi destinasi dan kondisi perjalanan kepada pengelola/operator serta sumber resmi sebelum digunakan.
