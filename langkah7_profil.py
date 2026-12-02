"""
LANGKAH 7 - Analisis profil tiap kelompok dan sebarannya per hari dan bulan.
  -> output/04_sebaran_hari_bulan.png
Jalankan sendiri:  python langkah7_profil.py
"""
import pandas as pd
import matplotlib.pyplot as plt
from config import HARI, NAMA_BULAN
from langkah4_pilih_k import selesai_grafik


def dominan(kolom, n=2):
    vc = kolom.value_counts(normalize=True)
    return "; ".join(f"{i} ({v * 100:.0f}%)" for i, v in vc.head(n).items())


def beri_nama(g):
    if g["jenis_tamu"].value_counts(normalize=True).iloc[0] >= .8:
        return f"{g['jenis_tamu'].mode()[0]} - {g['keperluan'].mode()[0]}"
    return "Instansi, orang tua & tamu umum - urusan dinas dan koordinasi"


def profil_kelompok(data, lab_hyb):
    print("=== LANGKAH 7: PROFIL DAN SEBARAN KELOMPOK ===")
    data = data.copy()
    data["kelompok"] = lab_hyb
    urut = data["kelompok"].value_counts().index.tolist()          # kelompok 1 = anggota terbanyak
    data["kelompok"] = data["kelompok"].map({c: i + 1 for i, c in enumerate(urut)})
    nama = {k: beri_nama(g) for k, g in data.groupby("kelompok")}
    data["nama_kelompok"] = data["kelompok"].map(nama)

    profil = data.groupby("kelompok").agg(
        jumlah_kunjungan=("no", "size"), jumlah_orang=("jumlah_orang", "sum"),
        rata_orang=("jumlah_orang", "mean"), jenis_tamu=("jenis_tamu", dominan),
        keperluan=("keperluan", dominan), hari=("hari", dominan),
        bulan=("bulan", lambda s: dominan(s, 3)))
    profil.insert(0, "nama_kelompok", profil.index.map(nama))
    profil["persen_kunjungan"] = (profil["jumlah_kunjungan"] / len(data) * 100).round(1)
    print("\nProfil kelompok:")
    print(profil.round(2).to_string())
    print("\nTabel silang kelompok x jenis tamu:")
    print(pd.crosstab(data["kelompok"], data["jenis_tamu"]))
    print("\nTabel silang kelompok x keperluan:")
    print(pd.crosstab(data["kelompok"], data["keperluan"]))

    sebar_hari = pd.crosstab(data["hari"], data["kelompok"]).reindex(HARI[:6]).fillna(0).astype(int)
    sebar_bulan = pd.crosstab(data["bulan"], data["kelompok"]).reindex(range(1, 13)).fillna(0).astype(int)
    print("\nSebaran per hari:"); print(sebar_hari)
    print("\nSebaran per bulan:"); print(sebar_bulan)

    # Heatmap: angka = jumlah kunjungan, warna = persen dari kelompoknya
    fig, ax = plt.subplots(1, 2, figsize=(13, 3.6), gridspec_kw={"width_ratios": [1, 2]})
    for a, tab, label, judul in [(ax[0], sebar_hari.T, HARI[:6], "per hari"),
                                 (ax[1], sebar_bulan.T, NAMA_BULAN, "per bulan")]:
        persen = tab.div(tab.sum(axis=1), axis=0) * 100
        a.imshow(persen.values, cmap="Blues", aspect="auto", vmin=0)
        for i in range(tab.shape[0]):
            for j in range(tab.shape[1]):
                a.text(j, i, int(tab.values[i, j]), ha="center", va="center", fontsize=9,
                       color="white" if persen.values[i, j] > persen.values.max() * .6 else "black")
        a.set_xticks(range(len(label)), label)
        a.set_yticks(range(tab.shape[0]), [f"Kelompok {k}" for k in tab.index])
        a.set_title(f"Sebaran kunjungan {judul} (warna = % dari kelompoknya)", fontsize=10)
        a.spines[:].set_visible(False)
    plt.tight_layout()
    selesai_grafik("04_sebaran_hari_bulan.png")

    # Pengecekan pola khusus
    kes = data[data["keperluan"] == "Layanan kesehatan"]["bulan"].value_counts().reindex(range(1, 13), fill_value=0)
    ortu = data[data["jenis_tamu"] == "Orang tua/komite"]
    print("\nLayanan kesehatan per bulan (cek bulan BIAS Agustus & November):")
    print(dict(zip(NAMA_BULAN, kes.tolist())))
    print(f"\nKunjungan orang tua/komite: {len(ortu)} (cek masa rapor Juni & Desember)")
    print(dict(zip(NAMA_BULAN, ortu["bulan"].value_counts().reindex(range(1, 13), fill_value=0).tolist())))
    print("Keperluan yang menyebut rapor:", ortu["maksud"].str.contains("rapor", case=False, na=False).sum())
    return data, profil, sebar_hari, sebar_bulan


if __name__ == "__main__":
    from langkah1_muat_data import muat_data
    from langkah2_preprocessing import preprocessing
    from langkah3_metode import buat_linkage
    from langkah4_pilih_k import pilih_k
    from langkah5_metode_gabungan import jalankan_gabungan
    _, data, _, X = preprocessing(muat_data(), tampilkan=False)
    Z = buat_linkage(X)
    K, _ = pilih_k(X, Z, tampilkan=False)
    lab_hyb, _, _ = jalankan_gabungan(X, Z, K, tampilkan=False)
    profil_kelompok(data, lab_hyb)
