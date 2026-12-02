"""
LANGKAH 1 - Memuat data buku tamu dari file Excel.
Jalankan sendiri:  python langkah1_muat_data.py
"""
import pandas as pd
from config import FILE_DATA


def muat_data():
    raw = pd.read_excel(FILE_DATA)
    raw.columns = ["no", "hari_tanggal", "nama_instansi", "jenis_tamu", "keperluan",
                   "jumlah_orang", "maksud", "hasil_saran"]
    return raw


if __name__ == "__main__":
    raw = muat_data()
    print("=== LANGKAH 1: MEMUAT DATA ===")
    print("Jumlah baris :", len(raw))
    print("Jumlah tamu  :", raw["jumlah_orang"].sum())
    print(raw[["no", "hari_tanggal", "jenis_tamu", "keperluan", "jumlah_orang"]].head())
