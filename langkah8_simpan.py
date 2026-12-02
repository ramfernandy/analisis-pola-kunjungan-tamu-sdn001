"""
LANGKAH 8 - Menyimpan hasil dan menarik kesimpulan hipotesis.
  - output/kunjungan_tamu.db  (tabel kunjungan_tamu + kolom kelompok, tabel profil_kelompok)
  - output/Hasil_Clustering_Kunjungan_SDN001.xlsx
Fungsi di file ini dipanggil dari main.py (butuh hasil langkah 1-7).
Untuk MySQL, ganti sqlite3.connect(...) dengan:
    from sqlalchemy import create_engine
    db = create_engine("mysql+pymysql://user:password@localhost/db_buku_tamu")
"""
import sqlite3
import pandas as pd
from config import FOLDER_OUTPUT


def simpan_hasil(df, data, profil, tabel_k, ringkas, stab_tabel, hasil_run, sebar_hari, sebar_bulan):
    print("=== LANGKAH 8: MENYIMPAN HASIL ===")
    df_out = df.merge(data[["no", "kelompok", "nama_kelompok"]], on="no", how="left")
    tabel = df_out[["no", "tanggal", "hari", "bulan", "jenis_tamu", "keperluan", "jumlah_orang",
                    "maksud", "hasil_saran", "kelompok", "nama_kelompok"]].copy()
    tabel["tanggal"] = tabel["tanggal"].dt.strftime("%Y-%m-%d")
    tabel = tabel.rename(columns={"no": "id_kunjungan", "keperluan": "kategori_keperluan"})

    db = sqlite3.connect(FOLDER_OUTPUT / "kunjungan_tamu.db")
    tabel.to_sql("kunjungan_tamu", db, if_exists="replace", index=False)
    profil.reset_index().to_sql("profil_kelompok", db, if_exists="replace", index=False)
    print(pd.read_sql("SELECT kelompok, COUNT(*) AS jumlah FROM kunjungan_tamu GROUP BY kelompok", db))
    db.close()
    print("  Basis data disimpan: output/kunjungan_tamu.db")

    with pd.ExcelWriter(FOLDER_OUTPUT / "Hasil_Clustering_Kunjungan_SDN001.xlsx") as w:
        tabel.to_excel(w, sheet_name="Data + Kelompok", index=False)
        profil.to_excel(w, sheet_name="Profil Kelompok")
        tabel_k.to_excel(w, sheet_name="Pemilihan k", index=False)
        ringkas.to_excel(w, sheet_name="Perbandingan 30x")
        stab_tabel.to_excel(w, sheet_name="Stabilitas Subsampel")
        hasil_run.to_excel(w, sheet_name="Detail 30 Percobaan", index=False)
        sebar_hari.to_excel(w, sheet_name="Sebaran Hari")
        sebar_bulan.to_excel(w, sheet_name="Sebaran Bulan")
    print("  Excel disimpan: output/Hasil_Clustering_Kunjungan_SDN001.xlsx")


def kesimpulan(K, s_hyb, d_hyb, ringkas, stab_tabel, uji):
    print("\n=== KESIMPULAN UJI HIPOTESIS ===")
    pemb = ringkas.drop(index="Ward + K-Means")
    h_sil = all(s_hyb > pemb["silhouette_rata"])
    h_dbi = all(d_hyb < pemb["dbi_rata"])
    h_stab = (ringkas.loc["Ward + K-Means", "ARI antar percobaan"] == 1 and
              all(stab_tabel.loc["Ward + K-Means", "ARI rata-rata"] > stab_tabel.drop(index="Ward + K-Means")["ARI rata-rata"]))
    print(f"k terpilih = {K}")
    print(f"Silhouette gabungan {s_hyb:.4f} vs rata-rata pembanding {pemb['silhouette_rata'].round(4).to_dict()}"
          f" -> {'lebih tinggi' if h_sil else 'TIDAK lebih tinggi'}")
    print(f"DBI gabungan {d_hyb:.4f} vs rata-rata pembanding {pemb['dbi_rata'].round(4).to_dict()}"
          f" -> {'lebih rendah' if h_dbi else 'TIDAK lebih rendah'}")
    print(f"Stabilitas -> {'lebih stabil' if h_stab else 'TIDAK lebih stabil'}")
    for _, r in uji.iterrows():
        status = "signifikan" if r["p Silhouette (pembanding < gabungan)"] < 0.05 else "TIDAK signifikan"
        print(f"Catatan: Silhouette vs {r['pembanding']}: p = {r['p Silhouette (pembanding < gabungan)']:.4f} ({status})")
    print("H1: DITERIMA (data berhasil dikelompokkan)")
    print("H2:", "DITERIMA" if (h_sil and h_dbi and h_stab) else "TIDAK SEPENUHNYA DITERIMA")


if __name__ == "__main__":
    print("Langkah 8 membutuhkan hasil langkah 1 sampai 7.")
    print("Jalankan seluruh langkah dengan perintah:  python main.py")
