"""
LANGKAH 2 - Preprocessing:
  2.1 memecah hari/tanggal dan mengecek nama hari terhadap kalender
  2.2 memeriksa data yang kosong
  2.3 encoding dan normalisasi menjadi matriks fitur X
Jalankan sendiri:  python langkah2_preprocessing.py
"""
import numpy as np
import pandas as pd
from config import HARI
from langkah1_muat_data import muat_data


def pecah_tanggal(teks):
    """'Kamis 25-05-17' -> hari = 'Kamis', tanggal = 2017-05-25"""
    bagian = str(teks).strip().split()
    hari = bagian[0].capitalize()
    tanggal = pd.to_datetime(bagian[1], format="%d-%m-%y") if len(bagian) > 1 else pd.NaT
    return pd.Series({"hari": hari, "tanggal": tanggal})


def minmax(kolom):
    return (kolom - kolom.min()) / (kolom.max() - kolom.min())


def preprocessing(raw, tampilkan=True):
    # ---- 2.1 Pecah hari/tanggal ----
    df = pd.concat([raw, raw["hari_tanggal"].apply(pecah_tanggal)], axis=1)
    df["hari_kalender"] = df["tanggal"].dt.dayofweek.map(lambda i: HARI[int(i)] if pd.notna(i) else None)
    df["bulan"] = df["tanggal"].dt.month
    df["tahun"] = df["tanggal"].dt.year
    ada_tgl = df["tanggal"].notna()
    cocok = (df.loc[ada_tgl, "hari"] == df.loc[ada_tgl, "hari_kalender"]).sum()

    # ---- 2.2 Pemeriksaan kelengkapan ----
    cek = pd.DataFrame({
        "Pemeriksaan": ["Jenis tamu tidak tercatat", "Kategori keperluan tidak tercatat",
                        "Maksud kunjungan kosong", "Hasil dan saran kosong", "Baris tanpa tanggal"],
        "Jumlah baris": [(df["jenis_tamu"] == "Tidak tercatat").sum(),
                         (df["keperluan"] == "Tidak tercatat").sum(),
                         df["maksud"].isna().sum(), df["hasil_saran"].isna().sum(), (~ada_tgl).sum()]})
    rekap_tahun = df.groupby(df["tahun"].fillna(0).astype(int)).agg(
        kunjungan=("no", "size"), orang=("jumlah_orang", "sum"))
    rekap_tahun.index = rekap_tahun.index.map(lambda t: "Tanpa tanggal" if t == 0 else str(t))

    # ---- 2.3 Encoding dan normalisasi ----
    data = df[ada_tgl].copy().reset_index(drop=True)          # buang 2 baris tanpa tanggal
    data["hari_num"] = data["hari"].map({h: i + 1 for i, h in enumerate(HARI)})
    angka = pd.DataFrame({"hari": minmax(data["hari_num"]),
                          "bulan": minmax(data["bulan"]),
                          "jumlah_orang": minmax(data["jumlah_orang"])})
    oh_jenis = pd.get_dummies(data["jenis_tamu"], prefix="jenis").astype(float) / np.sqrt(2)
    oh_kep = pd.get_dummies(data["keperluan"], prefix="kep").astype(float) / np.sqrt(2)
    fitur = pd.concat([angka, oh_jenis, oh_kep], axis=1)
    X = fitur.values

    if tampilkan:
        print("=== LANGKAH 2: PREPROCESSING ===")
        print(f"Baris bertanggal          : {ada_tgl.sum()}")
        print(f"Nama hari sesuai kalender : {cocok} dari {ada_tgl.sum()}")
        print(f"Baris tanpa tanggal       : {(~ada_tgl).sum()} -> {df.loc[~ada_tgl, 'hari_tanggal'].tolist()}")
        print("\nPemeriksaan kelengkapan data:")
        print(cek.to_string(index=False))
        print("\nRekap per tahun:")
        print(rekap_tahun)
        print(f"\nData yang dimodelkan: {len(data)} baris")
        print("Ukuran matriks fitur X:", X.shape)
    return df, data, fitur, X


if __name__ == "__main__":
    raw = muat_data()
    df, data, fitur, X = preprocessing(raw)
    print("\nContoh 3 baris fitur:")
    print(fitur.head(3).round(3))
