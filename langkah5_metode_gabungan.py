"""
LANGKAH 5 - Menjalankan metode gabungan Ward + K-Means pada k terpilih.
Jalankan sendiri:  python langkah5_metode_gabungan.py
"""
import numpy as np
from langkah3_metode import buat_linkage, hybrid_ward_kmeans, nilai


def jalankan_gabungan(X, Z, K, tampilkan=True):
    lab_hyb, _, lab_ward = hybrid_ward_kmeans(X, K, Z)
    s_hyb, d_hyb = nilai(X, lab_hyb)
    s_ward, d_ward = nilai(X, lab_ward)
    if tampilkan:
        print(f"=== LANGKAH 5: METODE GABUNGAN WARD + K-MEANS (k = {K}) ===")
        print(f"Ward saja      : Silhouette = {s_ward:.4f} | DBI = {d_ward:.4f}")
        print(f"Ward + K-Means : Silhouette = {s_hyb:.4f} | DBI = {d_hyb:.4f}")
        print(f"Baris yang pindah kelompok setelah K-Means: {(lab_hyb != lab_ward).sum()}")
        print("Ukuran kelompok (urutan label asli):", np.bincount(lab_hyb))
    return lab_hyb, s_hyb, d_hyb


if __name__ == "__main__":
    from langkah1_muat_data import muat_data
    from langkah2_preprocessing import preprocessing
    from langkah4_pilih_k import pilih_k
    _, _, _, X = preprocessing(muat_data(), tampilkan=False)
    Z = buat_linkage(X)
    K, _ = pilih_k(X, Z, tampilkan=False)
    jalankan_gabungan(X, Z, K)
