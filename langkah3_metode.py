"""
LANGKAH 3 - Fungsi ketiga metode dan fungsi evaluasi.
File ini hanya berisi fungsi; dipakai oleh langkah 4 sampai 6.
  - hybrid_ward_kmeans : metode gabungan (metode yang diusulkan)
  - kmeans_acak        : pembanding 1
  - kmedoids           : pembanding 2
  - nilai              : menghitung Silhouette dan Davies-Bouldin Index
Jalankan sendiri (uji cepat):  python langkah3_metode.py
"""
import numpy as np
from scipy.cluster.hierarchy import linkage, fcluster
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score, davies_bouldin_score, pairwise_distances


def buat_linkage(X):
    """Agglomerative Hierarchical Clustering dengan keterkaitan Ward."""
    return linkage(X, method="ward")


def hybrid_ward_kmeans(X, k, Z=None):
    """Ward menentukan k kelompok dan titik pusat awal, lalu K-Means memperhalus."""
    if Z is None:
        Z = buat_linkage(X)
    lab_ward = fcluster(Z, k, criterion="maxclust") - 1                          # 1. potong dendrogram
    pusat_awal = np.vstack([X[lab_ward == c].mean(axis=0) for c in range(k)])    # 2. rata-rata tiap kelompok
    km = KMeans(n_clusters=k, init=pusat_awal, n_init=1, max_iter=300).fit(X)   # 3. K-Means dari titik itu
    return km.labels_, km.inertia_, lab_ward


def kmeans_acak(X, k, seed):
    """K-Means biasa: titik pusat awal dipilih acak, satu kali inisialisasi."""
    km = KMeans(n_clusters=k, init="random", n_init=1, max_iter=300, random_state=seed).fit(X)
    return km.labels_


def kmedoids(X, k, seed, max_iter=300):
    """K-Medoids (algoritme alternate): pusat kelompok berupa data asli, medoid awal acak."""
    rng = np.random.default_rng(seed)
    D = pairwise_distances(X)
    medoid = rng.choice(len(X), k, replace=False)
    for _ in range(max_iter):
        label = np.argmin(D[:, medoid], axis=1)
        baru = medoid.copy()
        for c in range(k):
            anggota = np.where(label == c)[0]
            if len(anggota):
                baru[c] = anggota[np.argmin(D[np.ix_(anggota, anggota)].sum(axis=1))]
        if np.array_equal(np.sort(baru), np.sort(medoid)):
            break
        medoid = baru
    return np.argmin(D[:, medoid], axis=1)


def nilai(X, label):
    """Mengembalikan (Silhouette, DBI)."""
    if len(set(label)) < 2:
        return np.nan, np.nan
    return silhouette_score(X, label), davies_bouldin_score(X, label)


if __name__ == "__main__":
    from langkah1_muat_data import muat_data
    from langkah2_preprocessing import preprocessing
    _, _, _, X = preprocessing(muat_data(), tampilkan=False)
    print("=== LANGKAH 3: UJI CEPAT FUNGSI METODE (k = 4) ===")
    lab, _, _ = hybrid_ward_kmeans(X, 4)
    print("Ward + K-Means : Silhouette = %.4f | DBI = %.4f" % nilai(X, lab))
    print("K-Means acak   : Silhouette = %.4f | DBI = %.4f" % nilai(X, kmeans_acak(X, 4, 42)))
    print("K-Medoids      : Silhouette = %.4f | DBI = %.4f" % nilai(X, kmedoids(X, 4, 42)))
