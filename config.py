"""
config.py
Pengaturan umum proyek: lokasi file, parameter penelitian, dan nama hari/bulan.
File ini dipakai (di-import) oleh semua file langkah.
"""
from pathlib import Path
import pandas as pd

# ---------- Lokasi file ----------
FOLDER_PROYEK = Path(__file__).resolve().parent
FILE_DATA = FOLDER_PROYEK / "data" / "Final_Data_Kunjungan_SDN_001.xlsx"
FOLDER_OUTPUT = FOLDER_PROYEK / "output"
FOLDER_OUTPUT.mkdir(exist_ok=True)

# ---------- Parameter penelitian (sesuai resume) ----------
K_RANGE = [2, 3, 4]   # jumlah kelompok yang diuji
N_RUN = 30            # jumlah percobaan uji stabilitas
SEED = 42             # angka awal acak agar hasil bisa diulang

# ---------- Nama hari dan bulan ----------
HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
NAMA_BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]

# True = grafik juga muncul di jendela (program berhenti sampai jendela ditutup)
TAMPILKAN_GRAFIK = False

# Supaya tabel di terminal tidak terpotong
pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 20)
pd.set_option("display.max_colwidth", 60)
