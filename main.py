"""
main.py - Menjalankan seluruh langkah dari awal sampai akhir.
Jalankan:  python main.py
Semua grafik, Excel, dan basis data tersimpan di folder output/.
"""
from langkah1_muat_data import muat_data
from langkah2_preprocessing import preprocessing
from langkah3_metode import buat_linkage
from langkah4_pilih_k import pilih_k
from langkah5_metode_gabungan import jalankan_gabungan
from langkah6_perbandingan import bandingkan
from langkah7_profil import profil_kelompok
from langkah8_simpan import simpan_hasil, kesimpulan


def garis():
    print("\n" + "=" * 90 + "\n")


if __name__ == "__main__":
    raw = muat_data()                                                   # Langkah 1
    print(f"=== LANGKAH 1: {len(raw)} baris, {raw['jumlah_orang'].sum()} tamu ==="); garis()
    df, data, fitur, X = preprocessing(raw); garis()                    # Langkah 2
    Z = buat_linkage(X)                                                 # Langkah 3 (Ward)
    K, tabel_k = pilih_k(X, Z); garis()                                 # Langkah 4
    lab_hyb, s_hyb, d_hyb = jalankan_gabungan(X, Z, K); garis()         # Langkah 5
    hasil_run, ringkas, stab_tabel, uji, semua_k = bandingkan(X, Z, K, s_hyb, d_hyb); garis()  # Langkah 6
    data, profil, sebar_hari, sebar_bulan = profil_kelompok(data, lab_hyb); garis()            # Langkah 7
    simpan_hasil(df, data, profil, tabel_k, ringkas, stab_tabel, hasil_run, sebar_hari, sebar_bulan)  # Langkah 8
    kesimpulan(K, s_hyb, d_hyb, ringkas, stab_tabel, uji)
    print("\nSelesai. Semua hasil ada di folder output/")
