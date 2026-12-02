"""
LANGKAH 6 - Pengujian: membandingkan 3 metode.
  6.1 tiap metode 30 kali pada data yang sama (Silhouette, DBI, ARI antar percobaan)
  6.2 uji stabilitas 30 subsampel 90%            -> output/03_perbandingan_metode.png
  6.3 uji Wilcoxon
  6.4 perbandingan untuk k = 2, 3, 4
Jalankan sendiri:  python langkah6_perbandingan.py   (sekitar 10-30 detik)
"""
import itertools
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.cluster.hierarchy import fcluster
from scipy.stats import wilcoxon
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score, adjusted_rand_score
from config import K_RANGE, N_RUN, SEED
from langkah3_metode import buat_linkage, hybrid_ward_kmeans, kmeans_acak, kmedoids, nilai
from langkah4_pilih_k import selesai_grafik

METODE = ["Ward + K-Means", "K-Means acak", "K-Medoids"]


def jalankan(X, Z, nama, k, seed):
    if nama == "Ward + K-Means":
        return hybrid_ward_kmeans(X, k, Z)[0]
    if nama == "K-Means acak":
        return kmeans_acak(X, k, seed)
    return kmedoids(X, k, seed)


def ari_rata(daftar_label):
    return np.mean([adjusted_rand_score(a, b) for a, b in itertools.combinations(daftar_label, 2)])


def label_subsampel(X, nama, idx, K, seed):
    Xs = X[idx]
    if nama == "Ward + K-Means":
        Zs = buat_linkage(Xs)
        lw = fcluster(Zs, K, criterion="maxclust") - 1
        c0 = np.vstack([Xs[lw == c].mean(axis=0) for c in range(K)])
        return KMeans(n_clusters=K, init=c0, n_init=1).fit(Xs).labels_
    if nama == "K-Means acak":
        return KMeans(n_clusters=K, init="random", n_init=1, random_state=seed).fit(Xs).labels_
    return kmedoids(Xs, K, seed)


def bandingkan(X, Z, K, s_hyb, d_hyb):
    print(f"=== LANGKAH 6: PERBANDINGAN 3 METODE (k = {K}) ===")

    # ---- 6.1 30 kali pada data yang sama ----
    hasil_run, label_run = [], {m: [] for m in METODE}
    for m in METODE:
        for r in range(N_RUN):
            lab = jalankan(X, Z, m, K, SEED + r)
            s, d = nilai(X, lab)
            hasil_run.append({"metode": m, "percobaan": r + 1, "silhouette": s, "dbi": d})
            label_run[m].append(lab)
    hasil_run = pd.DataFrame(hasil_run)
    ringkas = hasil_run.groupby("metode", sort=False).agg(
        silhouette_rata=("silhouette", "mean"), silhouette_sd=("silhouette", "std"),
        silhouette_min=("silhouette", "min"), silhouette_maks=("silhouette", "max"),
        dbi_rata=("dbi", "mean"), dbi_sd=("dbi", "std"), dbi_min=("dbi", "min"), dbi_maks=("dbi", "max"))
    ringkas["ARI antar percobaan"] = [ari_rata(label_run[m]) for m in ringkas.index]
    print("\n6.1 Hasil 30 percobaan pada data yang sama:")
    print(ringkas.round(4))

    # ---- 6.2 Stabilitas subsampel 90% ----
    rng = np.random.default_rng(SEED)
    subs = [np.sort(rng.choice(len(X), int(0.9 * len(X)), replace=False)) for _ in range(N_RUN)]
    ari_sub, sil_sub = {}, {}
    for m in METODE:
        labs = [pd.Series(label_subsampel(X, m, idx, K, SEED + i), index=idx) for i, idx in enumerate(subs)]
        sil_sub[m] = [silhouette_score(X[idx], l.values) for idx, l in zip(subs, labs)]
        aris = []
        for a, b in itertools.combinations(labs, 2):
            sama = a.index.intersection(b.index)
            aris.append(adjusted_rand_score(a[sama], b[sama]))
        ari_sub[m] = aris
    stab_tabel = pd.DataFrame({m: {"ARI rata-rata": np.mean(v), "ARI simpangan baku": np.std(v, ddof=1),
                                   "Silhouette subsampel rata-rata": np.mean(sil_sub[m]),
                                   "Silhouette subsampel SD": np.std(sil_sub[m], ddof=1)}
                               for m, v in ari_sub.items()}).T
    print("\n6.2 Stabilitas 30 subsampel 90%:")
    print(stab_tabel.round(4))

    # Grafik boxplot
    fig, ax = plt.subplots(1, 3, figsize=(12, 3.8))
    warna = ["#1f4e9c", "#999", "#bbb"]
    label_x = ["Ward+\nK-Means", "K-Means\nacak", "K-Medoids"]
    isi = [([hasil_run.loc[hasil_run.metode == m, "silhouette"] for m in METODE], "Silhouette (makin tinggi makin baik)"),
           ([hasil_run.loc[hasil_run.metode == m, "dbi"] for m in METODE], "Davies-Bouldin Index (makin rendah makin baik)"),
           ([ari_sub[m] for m in METODE], "ARI antar subsampel 90% (stabilitas)")]
    for a, (data_box, judul) in zip(ax, isi):
        bp = a.boxplot(data_box, patch_artist=True, widths=.5, medianprops={"color": "black"})
        for patch, w in zip(bp["boxes"], warna):
            patch.set_facecolor(w)
        a.set_xticks(range(1, 4), label_x)
        a.set_title(judul, fontsize=10)
        a.spines[["top", "right"]].set_visible(False)
    plt.suptitle(f"Perbandingan 3 metode, k = {K}, {N_RUN} percobaan", y=1.02)
    plt.tight_layout()
    selesai_grafik("03_perbandingan_metode.png")

    # ---- 6.3 Uji Wilcoxon ----
    uji = []
    for m in METODE[1:]:
        s_val = hasil_run.loc[hasil_run.metode == m, "silhouette"].values
        d_val = hasil_run.loc[hasil_run.metode == m, "dbi"].values
        uji.append({"pembanding": m,
                    "p Silhouette (pembanding < gabungan)": wilcoxon(s_val - s_hyb, alternative="less").pvalue,
                    "p DBI (pembanding > gabungan)": wilcoxon(d_val - d_hyb, alternative="greater").pvalue,
                    "% Silhouette < gabungan": (s_val < s_hyb - 1e-9).mean() * 100,
                    "% DBI > gabungan": (d_val > d_hyb + 1e-9).mean() * 100})
    uji = pd.DataFrame(uji)
    print("\n6.3 Uji Wilcoxon satu sampel (alpha = 0,05):")
    print(uji.round(4).to_string(index=False))

    # ---- 6.4 Semua k ----
    semua_k = []
    for k in K_RANGE:
        for m in METODE:
            n = 1 if m == "Ward + K-Means" else N_RUN
            vals = np.array([nilai(X, jalankan(X, Z, m, k, SEED + r)) for r in range(n)])
            semua_k.append({"k": k, "metode": m, "silhouette": vals[:, 0].mean(), "dbi": vals[:, 1].mean()})
    semua_k = pd.DataFrame(semua_k)
    print("\n6.4 Rata-rata Silhouette dan DBI untuk k = 2-4:")
    print(semua_k.pivot(index="metode", columns="k", values=["silhouette", "dbi"]).round(4))

    return hasil_run, ringkas, stab_tabel, uji, semua_k


if __name__ == "__main__":
    from langkah1_muat_data import muat_data
    from langkah2_preprocessing import preprocessing
    from langkah4_pilih_k import pilih_k
    from langkah5_metode_gabungan import jalankan_gabungan
    _, _, _, X = preprocessing(muat_data(), tampilkan=False)
    Z = buat_linkage(X)
    K, _ = pilih_k(X, Z, tampilkan=False)
    _, s_hyb, d_hyb = jalankan_gabungan(X, Z, K, tampilkan=False)
    bandingkan(X, Z, K, s_hyb, d_hyb)
