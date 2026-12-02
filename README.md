# Analisis Pola Kunjungan Tamu SDN 001 Loa Janan Ilir

**Gabungan Agglomerative Hierarchical Clustering (Ward) dan K-Means**

Capstone Project 2026 – skema Scientific Method (bidang kunjungan tamu)
Muhammad Rama Fernandi (246152009) – D3 Teknik Informatika, Politeknik Negeri Samarinda
Mitra: SDN 001 Loa Janan Ilir, Samarinda
Repositori: https://github.com/ramfernandy/analisis-pola-kunjungan-tamu-sdn001

Program ini mengelompokkan catatan buku kunjungan tamu sekolah (272 baris, Mei 2017 – September 2026, 559 orang tamu) berdasarkan hari kunjungan, bulan kunjungan, jenis tamu, kategori keperluan, dan jumlah orang per kunjungan. Hierarchical Clustering (keterkaitan Ward) dijalankan lebih dulu untuk menentukan jumlah kelompok dan titik pusat awal, lalu K-Means memperhalus hasilnya. Sebagai pembanding dipakai K-Means dengan titik pusat acak dan K-Medoids.

## Cara menjalankan

```bash
pip install -r requirements.txt
python main.py
```

Waktu proses sekitar 10 detik. Semua hasil tersimpan di folder `output/`. Setiap langkah juga bisa dijalankan sendiri, misalnya `python langkah4_pilih_k.py`.

## Struktur

| File | Isi |
|---|---|
| `config.py` | Lokasi file dan parameter (k = 2–4, 30 percobaan, seed 42) |
| `langkah1_muat_data.py` | Memuat data buku tamu dari Excel |
| `langkah2_preprocessing.py` | Memecah hari/tanggal, mencocokkan nama hari dengan kalender, memeriksa kelengkapan data, encoding, dan normalisasi min-max |
| `langkah3_metode.py` | Fungsi Ward + K-Means, K-Means acak, K-Medoids, Silhouette, dan DBI |
| `langkah4_pilih_k.py` | Dendrogram, metode Elbow, dan pemilihan k |
| `langkah5_metode_gabungan.py` | Menjalankan metode gabungan pada k terpilih |
| `langkah6_perbandingan.py` | Perbandingan tiga metode (30 percobaan), uji stabilitas subsampel 90%, dan uji Wilcoxon |
| `langkah7_profil.py` | Profil tiap kelompok serta sebaran per hari dan bulan |
| `langkah8_simpan.py` | Menyimpan label ke basis data `kunjungan_tamu` dan laporan Excel, lalu menarik kesimpulan hipotesis |
| `main.py` | Menjalankan langkah 1–8 sekaligus |

## Keluaran (`output/`)

| File | Isi |
|---|---|
| `01_dendrogram.png` | Dendrogram Ward dengan garis potong k = 2, 3, 4 |
| `02_elbow_silhouette.png` | Grafik Elbow, Silhouette, dan DBI per k |
| `03_perbandingan_metode.png` | Boxplot Silhouette, DBI, dan ARI ketiga metode |
| `04_sebaran_hari_bulan.png` | Sebaran kunjungan tiap kelompok per hari dan bulan |
| `Hasil_Clustering_Kunjungan_SDN001.xlsx` | Data dengan label kelompok, profil kelompok, pemilihan k, perbandingan metode, dan sebaran |
| `kunjungan_tamu.db` | Basis data SQLite: tabel `kunjungan_tamu` (dengan kolom `kelompok`) dan `profil_kelompok` |

## Ringkasan hasil (k = 4)

| Metode | Silhouette (rata-rata 30x) | DBI (rata-rata 30x) | ARI antar percobaan | ARI subsampel 90% |
|---|---|---|---|---|
| **Ward + K-Means** | **0,3116** | **1,3002** | **1,0000** | **0,7123** |
| K-Means acak | 0,3114 | 1,5584 | 0,4500 | 0,5013 |
| K-Medoids | 0,1906 | 2,2599 | 0,3147 | 0,3347 |

| Kelompok | Profil | Kunjungan |
|---|---|---|
| 1 | Instansi, orang tua dan tamu umum – urusan dinas dan koordinasi | 146 (54,1%) |
| 2 | Kesehatan – layanan kesehatan (puncak bulan Agustus) | 45 (16,7%) |
| 3 | Perusahaan – sosialisasi/promosi | 43 (15,9%) |
| 4 | Perguruan tinggi – observasi/penelitian | 36 (13,3%) |

Metode gabungan unggul pada DBI dan stabilitas. Keunggulan Silhouette terhadap K-Means acak tidak signifikan (uji Wilcoxon, p = 0,57). Keunggulan terhadap K-Medoids signifikan (p < 0,001).

## Catatan data

- Kolom nama, NIP, dan nomor HP tamu sudah **dihapus** dari `data/Final_Data_Kunjungan_SDN_001.xlsx` di repositori ini. Yang tersisa hanya keterangan instansi. Kolom tersebut tidak dipakai dalam perhitungan, sehingga hasilnya sama dengan data asli.
- Dua baris hanya bertuliskan nama hari tanpa tanggal. Kedua baris ini tetap disimpan di basis data, tetapi tidak dimodelkan karena bulannya tidak diketahui. Jadi yang dimodelkan ada 270 baris.
- Untuk memakai MySQL (basis data sistem buku tamu digital), lihat petunjuk di `langkah8_simpan.py`.
