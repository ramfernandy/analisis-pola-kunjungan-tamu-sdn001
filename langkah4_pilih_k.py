"""
LANGKAH 4 - Menentukan jumlah kelompok (k):
  4.1 dendrogram Ward           -> output/01_dendrogram.png
  4.2 Elbow, Silhouette, DBI    -> output/02_elbow_silhouette.png
  4.3 memilih k di rentang 2-4
Jalankan sendiri:  python langkah4_pilih_k.py
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.cluster.hierarchy import dendrogram
from config import K_RANGE, FOLDER_OUTPUT, TAMPILKAN_GRAFIK
from langkah3_metode import buat_linkage, hybrid_ward_kmeans, nilai


def selesai_grafik(nama_file):
    plt.savefig(FOLDER_OUTPUT / nama_file, dpi=160, bbox_inches="tight")
    print(f"  Grafik disimpan: output/{nama_file}")
    if TAMPILKAN_GRAFIK:
        plt.show()
    plt.close()


def gambar_dendrogram(Z):
    tinggi = Z[:, 2][::-1]
    fig, ax = plt.subplots(figsize=(11, 4.6))
    dendrogram(Z, ax=ax, no_labels=True, color_threshold=(tinggi[2] + tinggi[3]) / 2,
               above_threshold_color="#777")
    for k in K_RANGE:
        potong = (tinggi[k - 2] + tinggi[k - 1]) / 2
        ax.axhline(potong, ls="--", lw=1, color={2: "#1f4e9c", 3: "#c0392b", 4: "#7f8c8d"}[k])
        ax.text(ax.get_xlim()[1], potong, f"  k = {k}", va="center", fontsize=9)
    ax.set_title("Dendrogram Agglomerative Hierarchical Clustering (keterkaitan Ward), 270 kunjungan")
    ax.set_ylabel("Jarak penggabungan (Ward)")
    ax.set_xlabel("Baris kunjungan")
    ax.spines[["top", "right"]].set_visible(False)
    selesai_grafik("01_dendrogram.png")
    print("  Tinggi 6 penggabungan terakhir:", np.round(tinggi[:6], 3))
    print("  Lompatan tinggi saat k = 2..6 :", np.round(-np.diff(tinggi[:6]), 3))


def hitung_tabel_k(X, Z):
    baris = []
    for k in range(1, 9):
        if k == 1:
            inersia = ((X - X.mean(axis=0)) ** 2).sum()
            s = d = np.nan
        else:
            lab, inersia, _ = hybrid_ward_kmeans(X, k, Z)
            s, d = nilai(X, lab)
        baris.append({"k": k, "inersia (SSE)": inersia, "silhouette": s, "dbi": d})
    tabel_k = pd.DataFrame(baris)
    tabel_k["penurunan SSE (%)"] = (-tabel_k["inersia (SSE)"].pct_change() * 100).round(1)
    return tabel_k


def gambar_elbow(tabel_k):
    fig, ax = plt.subplots(1, 2, figsize=(11, 3.8))
    ax[0].plot(tabel_k["k"], tabel_k["inersia (SSE)"], "o-", color="#555")
    ax[0].axvspan(1.5, 4.5, color="#1f4e9c", alpha=.08)
    ax[0].set_title("Metode Elbow (metode gabungan)")
    ax[0].set_xlabel("Jumlah kelompok k"); ax[0].set_ylabel("SSE / inersia")
    ax[1].plot(tabel_k["k"][1:], tabel_k["silhouette"][1:], "o-", color="#1f4e9c", label="Silhouette (naik = baik)")
    ax[1].plot(tabel_k["k"][1:], tabel_k["dbi"][1:], "s--", color="#999", label="DBI (turun = baik)")
    ax[1].axvspan(1.5, 4.5, color="#1f4e9c", alpha=.08)
    ax[1].set_title("Silhouette dan DBI per k"); ax[1].set_xlabel("Jumlah kelompok k"); ax[1].legend()
    for a in ax:
        a.spines[["top", "right"]].set_visible(False)
    selesai_grafik("02_elbow_silhouette.png")


def pilih_k(X, Z, tampilkan=True):
    if tampilkan:
        print("=== LANGKAH 4: MENENTUKAN JUMLAH KELOMPOK ===")
        gambar_dendrogram(Z)
    tabel_k = hitung_tabel_k(X, Z)
    if tampilkan:
        gambar_elbow(tabel_k)
        print("\nTabel pemilihan k:")
        print(tabel_k.round(4).to_string(index=False))

    # Aturan: Silhouette tertinggi di k = 2-4; jika selisih < 0,01 pilih DBI terendah
    kandidat = tabel_k[tabel_k["k"].isin(K_RANGE)].sort_values("silhouette", ascending=False)
    terbaik = kandidat.iloc[0]
    if len(kandidat) > 1 and terbaik["silhouette"] - kandidat.iloc[1]["silhouette"] < 0.01:
        terbaik = kandidat.iloc[:2].sort_values("dbi").iloc[0]
    K = int(terbaik["k"])
    if tampilkan:
        print(f"\nJumlah kelompok terpilih: k = {K}")
    return K, tabel_k


if __name__ == "__main__":
    from langkah1_muat_data import muat_data
    from langkah2_preprocessing import preprocessing
    _, _, _, X = preprocessing(muat_data(), tampilkan=False)
    pilih_k(X, buat_linkage(X))
