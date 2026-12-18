"""Pembangun 6 bagian utama isi laporan revisi K-Means FSVA 2025."""

from __future__ import annotations

import json
from pathlib import Path
import pandas as pd
from docx import Document

from docx_helpers import (
    add_bullets,
    add_callout,
    add_code_block,
    add_figure,
    add_numbered,
    add_para,
    add_styled_table,
)


def _extract_lines(path: Path, start: int, end: int) -> str:
    lines = path.read_text(encoding="utf-8").splitlines()
    return "\n".join(lines[start - 1 : end])


def build_main_sections(doc: Document, final_dir: Path, root_dir: Path) -> None:
    meta = json.loads((final_dir / "deployment" / "model" / "model_metadata.json").read_text(encoding="utf-8"))
    nb_out = final_dir / "Notebooks" / "output"
    k_native_df = pd.read_csv(nb_out / "04_kmeans" / "kmeans_metrics.csv")
    k_old_df = pd.read_csv(root_dir / "06_Tahap-6_Implementasi-K-Means" / "data" / "processed" / "kmeans_metrics.csv")

    # =========================================================================
    # 1. DESKRIPSI SINGKAT PROYEK
    # =========================================================================
    doc.add_heading("1. Deskripsi Singkat Proyek", level=1)
    add_para(
        doc,
        "Proyek ini mengelompokkan seluruh 514 kabupaten/kota di 38 provinsi Indonesia berdasarkan "
        "12 indikator Food Security and Vulnerability Atlas (FSVA) tahun 2025 yang diterbitkan oleh "
        "Badan Pangan Nasional menggunakan metode klasterisasi K-Means. Kedua belas indikator tersebut "
        "mewakili tiga pilar ketahanan pangan, yaitu aspek Ketersediaan (ncp, energi, prohe, cbpd), "
        "aspek Keterjangkauan (miskin, cvharga, pou), dan aspek Pemanfaatan (rlsp, tnpair, amanpangan, "
        "pph, stunting). Nilai dan kelompok Indeks Ketahanan Pangan (IKP) resmi tidak dimasukkan sebagai "
        "fitur pembentuk klaster, melainkan dipertahankan sebagai pembanding eksternal setelah klaster terbentuk."
    )
    add_para(
        doc,
        "Berdasarkan arahan dosen penguji pada ujian lisan, terdapat dua revisi utama yang diterapkan pada "
        "versi final ini. Pertama, seluruh implementasi algoritma — meliputi standardisasi Z-Score, "
        "klasterisasi K-Means (inisialisasi k-means++ dan iterasi Lloyd), proyeksi PCA 2D, serta metrik "
        "evaluasi (Silhouette Score, Adjusted Rand Index/ARI, dan Normalized Mutual Information/NMI) — "
        "ditulis secara native menggunakan Python dan NumPy tanpa ketergantungan pada library scikit-learn. "
        "Kedua, aplikasi deployment berbasis Streamlit direvisi agar hanya menampilkan hasil klasterisasi "
        "dari 514 data latih beserta daftar anggota setiap klaster, dengan menghapus seluruh formulir input "
        "data baru agar tidak bergeser menjadi metode klasifikasi seperti K-Nearest Neighbors (KNN)."
    )

    # =========================================================================
    # 2. TAHAPAN / METODOLOGI PROYEK
    # =========================================================================
    doc.add_heading("2. Tahapan / Metodologi Proyek", level=1)
    add_para(
        doc,
        "Pelaksanaan proyek disusun secara sistematis mulai dari pengumpulan data hingga deployment "
        "dashboard hasil klasterisasi. Alur kerja lengkap proyek revisi ditunjukkan pada Gambar 1."
    )
    add_figure(
        doc,
        final_dir / "assets" / "alur_penelitian_revisi.png",
        "Gambar 1. Diagram alur sistematis tahapan proyek klasterisasi FSVA 2025 (versi revisi native).",
        width_cm=15.2,
    )
    add_numbered(
        doc,
        [
            (
                "Pengambilan & Audit Dataset: ",
                "Mengumpulkan data FSVA 2025 untuk 514 kabupaten/kota beserta pembanding IKP resmi dan data "
                "FSVA 2024 untuk uji ketahanan (robustness). Pada tahap ini diperiksa kelengkapan data, "
                "duplikasi kode BPS, distribusi statistik deskriptif, kemencengan, korelasi antarindikator, "
                "serta identifikasi outlier menggunakan metode Interquartile Range (IQR). Outlier dipertahankan "
                "karena mencerminkan kondisi riil keragaman dan kerentanan wilayah.",
            ),
            (
                "Preprocessing & Standardisasi Z-Score Native: ",
                "Menyamakan skala seluruh 12 indikator ke ruang Z-Score (rata-rata 0 dan simpangan baku "
                "populasi ddof=0 bernilai 1) menggunakan kelas StandardScalerNative. Langkah ini wajib "
                "dilakukan karena K-Means berbasis jarak Euclidean sangat sensitif terhadap perbedaan satuan "
                "dan rentang nilai antarindikator.",
            ),
            (
                "Implementasi & Seleksi Model K-Means Native: ",
                "Menjalankan KMeansNative (algoritma Lloyd dengan inisialisasi k-means++, n_init=50, "
                "max_iter=300, tol=1e-4, dan random_state=42) pada rentang K = 2 hingga 10. Stabilitas "
                "partisi diuji pada delapan seed acak ([0, 1, 2, 10, 21, 42, 73, 100]) menggunakan "
                "mean pairwise ARI. Model K terpilih juga diuji ulang pada dataset FSVA 2024 secara terpisah.",
            ),
            (
                "Evaluasi, Interpretasi & Pembandingan IKP: ",
                "Menentukan K terbaik berdasarkan Silhouette Score tertinggi, penurunan WCSS (Elbow), dan "
                "stabilitas seed. Profil klaster diinterpretasikan menggunakan rata-rata nilai asli dan "
                "Z-Score centroid, daya pembeda indikator (eta-squared), proyeksi PCA 2D native, serta "
                "tabulasi silang terhadap 6 kelompok IKP resmi menggunakan ARI dan NMI.",
            ),
            (
                "Deployment Dashboard Hasil Klasterisasi: ",
                "Menyajikan hasil klasterisasi data latih (514 kabupaten/kota) melalui aplikasi web Streamlit "
                "yang menampilkan daftar anggota lengkap tiap klaster, filter provinsi/tipe wilayah, profil "
                "indikator, serta grafik evaluasi tanpa fitur input data baru.",
            ),
        ],
    )

    # =========================================================================
    # 3. SYNTAX CODE & TAUTAN GOOGLE COLAB
    # =========================================================================
    doc.add_heading("3. Syntax Code dan Tautan Google Colab", level=1)
    add_callout(
        doc,
        "Lampiran Tautan Proyek (Diperbarui Setelah Unggah)",
        [
            "• Link Google Colab (.ipynb): [TEMPEL_LINK_GOOGLE_COLAB_IPYNB_DI_SINI]",
            "• Link Repositori GitHub (Notebook + Deployment): [TEMPEL_LINK_REPO_GITHUB_DI_SINI]",
            "• Lokasi berkas lokal: Final_Revisi_KMeans_FSVA_2025/Notebooks/Penelitian_FSVA_KMeans_End_to_End.ipynb",
        ],
    )
    add_para(
        doc,
        "Berikut adalah cuplikan kode inti implementasi native pada modul native_kmeans.py dan kode "
        "antarmuka deployment pada deployment/app.py serta deployment/deployment_utils.py. Kode lengkap "
        "seluruh sel notebook dan seluruh berkas deployment dilampirkan pada Lampiran A dan Lampiran B."
    )

    native_path = final_dir / "native_kmeans.py"
    add_code_block(
        doc,
        "Kode 3.1. StandardScalerNative dan KMeansNative (native_kmeans.py, baris 10–139)",
        _extract_lines(native_path, 10, 139),
    )
    add_code_block(
        doc,
        "Kode 3.2. Evaluasi Silhouette, ARI, dan NMI Native (native_kmeans.py, baris 184–296)",
        _extract_lines(native_path, 184, 296),
    )
    add_code_block(
        doc,
        "Kode 3.3. Pengambilan Daftar Anggota Klaster Tanpa Input Manual (deployment/deployment_utils.py, baris 101–145)",
        _extract_lines(final_dir / "deployment" / "deployment_utils.py", 101, 145),
    )
    add_code_block(
        doc,
        "Kode 3.4. Tampilan Tab Daftar Anggota Klaster (deployment/app.py, baris 68–133)",
        _extract_lines(final_dir / "deployment" / "app.py", 68, 133),
    )

    # =========================================================================
    # 4. HASIL DAN PEMBAHASAN
    # =========================================================================
    doc.add_heading("4. Hasil dan Pembahasan", level=1)

    doc.add_heading("4.1 Hasil Audit Dataset dan Preprocessing", level=2)
    add_para(
        doc,
        "Audit terhadap dataset FSVA 2025 memastikan seluruh 514 kabupaten/kota (416 kabupaten dan 98 kota) "
        "di 38 provinsi memiliki kode BPS unik sepanjang 4 digit, 0 missing value pada seluruh 12 indikator, "
        "serta 0 duplikasi data. Sebanyak 178 titik outlier terdeteksi oleh aturan IQR (terbanyak pada pou "
        "46 wilayah, miskin 34 wilayah, tnpair 20 wilayah, pph 19 wilayah, cvharga 16 wilayah, energi 14 wilayah, "
        "rlsp 14 wilayah, stunting 9 wilayah, dan prohe 6 wilayah), dan seluruhnya dipertahankan (0 dihapus) "
        "agar ketimpangan riil antarwilayah tetap terpetakan. Selain itu, 178 nilai nol pada indikator cbpd "
        "dipertahankan karena bermakna daerah belum memenuhi cadangan beras pemerintah daerah."
    )
    add_para(
        doc,
        "Analisis statistik deskriptif menunjukkan variasi yang lebar antarwilayah, dengan nilai kemencengan "
        "(skewness) tertinggi pada pou (2,549) dan cvharga (2,515). Korelasi linear terkuat tercatat antara "
        "miskin dan pou (+0,606) serta korelasi negatif antara pou dan pph (-0,620). Setelah standardisasi "
        "Z-Score menggunakan StandardScalerNative (ddof=0), seluruh 12 fitur tepat memiliki rata-rata 0,0000 "
        "dan simpangan baku 1,0000."
    )
    add_figure(
        doc,
        nb_out / "02_audit" / "boxplot_indikator.png",
        "Gambar 2. Sebaran nilai dan outlier 12 indikator FSVA 2025 pada 514 kabupaten/kota.",
        width_cm=15.0,
    )
    add_figure(
        doc,
        nb_out / "02_audit" / "heatmap_korelasi.png",
        "Gambar 3. Matriks korelasi Pearson antar-12 indikator FSVA 2025.",
        width_cm=13.5,
    )

    doc.add_heading("4.2 Seleksi Jumlah Klaster (K = 2..10) dan Perbandingan Native vs Scikit-Learn", level=2)
    add_para(
        doc,
        "Pengujian K = 2 hingga 10 dilakukan dengan KMeansNative (k-means++, n_init=50, max_iter=300, "
        "random_state=42) dan diuji stabilitasnya pada delapan seed acak. Tabel 1 merangkum perbandingan "
        "hasil eksekusi implementasi native terhadap hasil scikit-learn sebelumnya."
    )

    k_rows = []
    for _, rn in k_native_df.iterrows():
        kv = int(rn["K"])
        ro = k_old_df.loc[k_old_df["k"] == kv].iloc[0]
        k_rows.append([
            str(kv),
            f"{ro['wcss']:.4f}",
            f"{rn['WCSS']:.4f}",
            f"{ro['silhouette']:.6f}",
            f"{rn['Silhouette']:.6f}",
            f"{rn['mean_ARI']:.6f}",
            f"{rn['min_ARI']:.6f}",
        ])
    add_styled_table(
        doc,
        ["K", "WCSS (Sklearn)", "WCSS (Native)", "Silh. (Sklearn)", "Silh. (Native)", "Mean ARI Seed", "Min ARI Seed"],
        k_rows,
        col_widths_cm=[1.0, 2.5, 2.5, 2.4, 2.4, 2.5, 2.5],
        right_align_cols={1, 2, 3, 4, 5, 6},
        font_size_pt=8.2,
    )

    add_para(
        doc,
        "Berdasarkan Tabel 1, K = 2 memperoleh Silhouette Score tertinggi (0,334723) dan stabilitas antar-seed "
        "sempurna (mean ARI = 1,000000; min ARI = 1,000000), dengan konvergensi dicapai dalam 6 iterasi. "
        "Pada K = 2, hasil implementasi native 100% identik dengan scikit-learn pada seluruh metrik maupun "
        "keanggotaan 514/514 wilayah (422 wilayah pada Cluster 0 dan 92 wilayah pada Cluster 1). Perbedaan "
        "numerik minor hanya muncul pada K = 3 hingga K = 10 (misalnya pada K = 10: WCSS native 2615,4435 "
        "vs scikit-learn 2605,6324) serta pada pengujian robustness data FSVA 2024 terpisah (Silhouette native "
        "0,299436 dengan ukuran 411/103 dibanding catatan lama scikit-learn 0,304079 dengan ukuran 414/100). "
        "Perbedaan tersebut wajar terjadi karena scikit-learn menggunakan varian greedy k-means++ (mengevaluasi "
        "beberapa kandidat titik tiap langkah dengan RNG Cython internal), sedangkan implementasi native "
        "menerapkan sampling probabilistik k-means++ standar berbasis numpy.random.RandomState."
    )
    add_figure(
        doc,
        nb_out / "04_kmeans" / "elbow_wcss.png",
        "Gambar 4. Kurva Elbow (WCSS) untuk K = 2 hingga 10 pada implementasi K-Means native.",
        width_cm=13.5,
    )
    add_figure(
        doc,
        nb_out / "04_kmeans" / "silhouette_k.png",
        "Gambar 5. Perbandingan Silhouette Score dan stabilitas antar-seed untuk K = 2 hingga 10.",
        width_cm=13.5,
    )
    add_figure(
        doc,
        nb_out / "04_kmeans" / "kmeans_diagnostics.png",
        "Gambar 6. Ringkasan diagnostik WCSS, Silhouette, dan stabilitas ARI delapan seed.",
        width_cm=15.0,
    )

    doc.add_heading("4.3 Profil Klaster, Faktor Pembeda, dan Distribusi Anggota", level=2)
    add_para(
        doc,
        "Model K = 2 membagi 514 kabupaten/kota menjadi Cluster 0 sebanyak 422 wilayah (82,10%; terdiri dari "
        "327 kabupaten dan 95 kota; rata-rata IKP 73,62) dan Cluster 1 sebanyak 92 wilayah (17,90%; terdiri dari "
        "89 kabupaten dan 3 kota — yaitu Kota Subulussalam, Kota Tual, dan Kota Tidore Kepulauan; rata-rata IKP 51,73). "
        "Pada proyeksi PCA 2D native, dua komponen utama menjelaskan 51,80% total varians (PC1 = 37,35% dan "
        "PC2 = 14,45%). Tabel 2 menyajikan perbandingan rata-rata nilai asli 12 indikator dan nilai eta-squared."
    )

    eta_map = {r["indikator"]: r["eta_squared_cluster"] for r in meta["indikator_pembeda"]}
    prof_rows = []
    for feat in meta["features"]:
        info = meta["indikator"][feat]
        prof_rows.append([
            info["aspek"],
            feat,
            info["satuan"],
            f"{meta['centroid_raw']['0'][feat]:.2f}",
            f"{meta['centroid_raw']['1'][feat]:.2f}",
            f"{meta['profil_rata_rata_nasional'][feat]:.2f}",
            f"{eta_map[feat]:.4f}",
        ])
    add_styled_table(
        doc,
        ["Aspek", "Indikator", "Satuan", "Cluster 0 (422)", "Cluster 1 (92)", "Nasional", "Eta-Sq"],
        prof_rows,
        col_widths_cm=[2.6, 2.2, 1.5, 2.4, 2.3, 2.4, 2.4],
        right_align_cols={3, 4, 5, 6},
        font_size_pt=8.2,
    )

    add_para(
        doc,
        "Berdasarkan nilai eta-squared, tiga indikator pembeda terkuat antara Cluster 0 dan Cluster 1 adalah "
        "skor Pola Pangan Harapan/pph (0,5311), persentase kemiskinan/miskin (0,5219), dan Prevalence of "
        "Undernourishment/pou (0,4286), diikuti stunting (0,2371), prohe (0,2258), tnpair (0,2237), dan "
        "amanpangan (0,2237). Secara geografis, anggota Cluster 1 terkonsentrasi di kawasan timur Indonesia "
        "(74 dari 92 wilayah berasal dari 9 provinsi: NTT 20, Maluku 10, Papua Tengah 8, Papua Pegunungan 8, "
        "Maluku Utara 7, Papua 7, Papua Barat 6, Papua Barat Daya 5, dan Papua Selatan 3), sementara 21 provinsi "
        "lainnya tidak memiliki anggota di Cluster 1. Dari jarak Euclidean terhadap centroid masing-masing pada "
        "ruang Z-Score, wilayah yang paling dekat dengan pusat Cluster 0 adalah Dharmasraya (1,2025), "
        "Muko Muko (1,3178), dan Pinrang (1,3752), sedangkan pada Cluster 1 adalah Lembata (2,1235), "
        "Sorong (2,2112), dan Maluku Tenggara (2,2945)."
    )
    add_figure(
        doc,
        nb_out / "05_evaluasi" / "pca_cluster.png",
        "Gambar 7. Sebaran 514 kabupaten/kota pada ruang PCA 2D native (PC1 37,35% dan PC2 14,45%).",
        width_cm=13.5,
    )
    add_figure(
        doc,
        nb_out / "05_evaluasi" / "profil_cluster_mean.png",
        "Gambar 8. Perbandingan profil rata-rata indikator antara Cluster 0 dan Cluster 1.",
        width_cm=14.5,
    )
    add_figure(
        doc,
        nb_out / "05_evaluasi" / "profil_cluster_zscore_heatmap.png",
        "Gambar 9. Heatmap Z-Score centroid Cluster 0 dan Cluster 1 pada 12 indikator.",
        width_cm=13.0,
    )

    doc.add_heading("4.4 Kesesuaian Hasil Klasterisasi dengan Kategori IKP Resmi", level=2)
    add_para(
        doc,
        "Perbandingan partisi klaster K = 2 dengan enam kelompok IKP resmi (Kelompok 1–6) menghasilkan "
        "ARI = 0,225656 dan NMI = 0,353860. Nilai ini moderat karena K-Means hanya membentuk dua klaster "
        "sedangkan IKP resmi membagi wilayah ke dalam enam tingkat. Ketika enam kelompok IKP digabung menjadi "
        "kategori biner Rentan (Kelompok 1–3, total 81 wilayah) dan Tidak Rentan (Kelompok 4–6, total 433 wilayah), "
        "kesesuaian meningkat tajam menjadi ARI = 0,787888 dan NMI = 0,637769. Sebanyak 75 dari 81 wilayah "
        "rentan IKP masuk ke Cluster 1 dan 416 dari 433 wilayah tidak rentan masuk ke Cluster 0 (Tabel 3)."
    )
    ctab_rows = [
        ["Cluster 0", "0", "0", "6", "94", "216", "106", "422"],
        ["Cluster 1", "20", "19", "36", "17", "0", "0", "92"],
        ["Total", "20", "19", "42", "111", "216", "106", "514"],
    ]
    add_styled_table(
        doc,
        ["Klaster", "IKP 1", "IKP 2", "IKP 3", "IKP 4", "IKP 5", "IKP 6", "Total"],
        ctab_rows,
        col_widths_cm=[2.6, 1.8, 1.8, 1.8, 1.8, 1.9, 1.9, 2.2],
        right_align_cols={1, 2, 3, 4, 5, 6, 7},
        font_size_pt=8.5,
    )

    doc.add_heading("4.5 Hasil Revisi Deployment Dashboard Streamlit", level=2)
    add_para(
        doc,
        "Aplikasi deployment pada deployment/app.py telah direvisi sesuai masukan dosen: seluruh input manual "
        "dan fungsi prediksi data baru dihapus, sehingga aplikasi murni menampilkan hasil klasterisasi dari "
        "514 wilayah hasil pelatihan. Halaman utama langsung menyajikan tab Daftar Anggota Klaster (terpisah "
        "untuk Cluster 0 dan Cluster 1, lengkap dengan filter provinsi, filter kabupaten/kota, pencarian nama/kode "
        "BPS, jarak ke centroid, dan tombol unduh CSV), diikuti tab Profil & Indikator Pembeda serta tab "
        "Visualisasi & Evaluasi. Pengujian otomatis (deployment/test_deployment.py) lulus 4/4 pengujian. "
        "Tampilan aplikasi ditunjukkan pada Gambar 10 hingga Gambar 13."
    )
    ss_dir = final_dir / "assets" / "screenshots"
    add_figure(doc, ss_dir / "01_daftar_anggota_klaster.png", "Gambar 10. Tampilan awal dashboard & daftar anggota Cluster 0 (422 wilayah).", width_cm=15.0)
    add_figure(doc, ss_dir / "02_daftar_anggota_cluster1.png", "Gambar 11. Tampilan daftar anggota Cluster 1 (92 wilayah) beserta tombol unduh CSV.", width_cm=15.0)
    add_figure(doc, ss_dir / "03_profil_indikator_pembeda.png", "Gambar 12. Tab Profil & Indikator Pembeda (tabel perbandingan, grafik Z-Score, dan eta-squared).", width_cm=14.8)
    add_figure(doc, ss_dir / "04_visualisasi_evaluasi.png", "Gambar 13. Tab Visualisasi & Evaluasi (PCA 2D, kurva WCSS/Silhouette, tabulasi silang IKP, ARI/NMI).", width_cm=14.8)

    # =========================================================================
    # 5. KESIMPULAN DAN SARAN
    # =========================================================================
    doc.add_heading("5. Kesimpulan dan Saran", level=1)
    doc.add_heading("5.1 Kesimpulan", level=2)
    add_numbered(
        doc,
        [
            (
                "Implementasi Native 100% Tanpa Scikit-Learn: ",
                "Seluruh tahapan standardisasi Z-Score, klasterisasi K-Means (k-means++ dan Lloyd), proyeksi "
                "PCA 2D, serta perhitungan Silhouette, ARI, dan NMI berhasil dibangun secara native menggunakan "
                "Python dan NumPy serta terverifikasi berjalan konsisten.",
            ),
            (
                "Kualitas & Stabilitas Klaster K = 2: ",
                "K = 2 merupakan jumlah klaster paling optimal pada rentang K = 2..10 dengan Silhouette Score "
                "0,334723, WCSS 4678,2586, dan stabilitas delapan seed sempurna (mean ARI = 1,000000). Hasil K = 2 "
                "identik 100% (514/514 wilayah) dengan implementasi scikit-learn sebelumnya.",
            ),
            (
                "Karakteristik & Kesesuaian IKP: ",
                "Cluster 0 (422 wilayah) merepresentasikan wilayah dengan ketahanan pangan relatif lebih baik, "
                "sedangkan Cluster 1 (92 wilayah, 74 di antaranya di kawasan timur Indonesia) menunjukkan indikasi "
                "kerentanan lebih tinggi, dengan indikator pembeda utama pph, miskin, dan pou. Partisi K = 2 "
                "memiliki kesesuaian tinggi terhadap status biner kerentanan IKP (ARI = 0,7879; NMI = 0,6378).",
            ),
            (
                "Deployment Sesuai Prinsip Klasterisasi: ",
                "Dashboard Streamlit telah disempurnakan tanpa input data baru dan berfokus pada penyajian "
                "hasil pelatihan beserta daftar anggota tiap klaster secara transparan.",
            ),
        ],
    )
    doc.add_heading("5.2 Keterbatasan dan Saran", level=2)
    add_para(
        doc,
        "Nilai Silhouette 0,3347 menunjukkan masih adanya wilayah di sekitar batas antarklaster, dan hasil "
        "klaster bersifat deskriptif-asosiatif (bukan hubungan sebab-akibat maupun pengganti klasifikasi resmi IKP). "
        "Untuk pengembangan selanjutnya, disarankan membandingkan metode klasterisasi berbasis kepadatan atau "
        "hierarkis (seperti Ward atau DBSCAN) secara native serta melakukan analisis longitudinal lintas tahun."
    )

    # =========================================================================
    # 6. DAFTAR PUSTAKA
    # =========================================================================
    doc.add_heading("6. Daftar Pustaka", level=1)
    refs = [
        'Badan Pangan Nasional, "Peta Ketahanan dan Kerentanan Pangan (FSVA) Indonesia Tahun 2025," Jakarta, 2025. https://fsva.badanpangan.go.id/',
        'Badan Pangan Nasional, "Indeks Ketahanan Pangan (IKP) Kabupaten/Kota 2024–2026," Jakarta, 2025. https://data.badanpangan.go.id/',
        'T. K. Wijayanti, K. I. Hafsari, M. T. Al Hijrah, dan R. Kurniawan, "Implementasi algoritma K-Means pada pengelompokkan ketahanan pangan di Indonesia menurut kabupaten/kota," Prosiding Seminar Nasional Sains Data, vol. 4, no. 1, 2024, doi: 10.33005/senada.v4i1.161.',
        'M. F. Maulana dan D. S. Priyarsono, "Pembandingan beberapa metode pengelompokan tingkat ketahanan pangan kabupaten/kota untuk peningkatan efektivitas kebijakan di Indonesia," Skripsi, IPB University, 2024.',
        'Z. R. Buleuw, R. J. Situmeang, dan D. J. Fitri, "Perbandingan metode K-Means dan Ward pada pengelompokan ketahanan pangan kabupaten/kota di Indonesia," Algoritme, vol. 7, no. 1, 2026.',
        'M. Diarty dan A. W. Wijayanto, "Analisis aspek ketahanan pangan Indonesia dengan hard dan soft clustering, 2022," Rekayasa, vol. 17, no. 1, 2024, doi: 10.21107/rekayasa.v17i1.21774.',
        'Y. Wangsarahardja dkk., "Segmentasi ketahanan pangan kabupaten/kota di Indonesia tahun 2025 menggunakan algoritma K-Means clustering," Preprint, 2026, doi: 10.5281/zenodo.23802975.',
        'G. N. Irawan, T. Handayani, dan I. Lewenusa, "Pengelompokan wilayah kabupaten/kota di Indonesia berdasarkan ketahanan pangan," Jurnal Ilmu Komputer dan Sistem Informasi, vol. 14, no. 1, 2026.',
        'R. Alfarizal dkk., "Model-based approach for clustering regencies/cities in the Land of Papua based on food security indicators," Jurnal Ilmu Pertanian Indonesia, vol. 30, no. 1, 2024, doi: 10.18343/jipi.30.1.19.',
        'I. S. Beno dkk., "Clustering for mapping food insecurity in the Land of Papua: A five-year multiyear analysis with spatial interpretation (2020–2024)," CAUCHY, vol. 11, no. 1, 2026, doi: 10.18860/cauchy.v11i1.40366.',
        'S. Nuradilla, W. Saputra, dan M. Rizal, "Regional clustering of food insecurity to support the attainment of SDG 2: Zero hunger through machine learning approaches," ICDSOS, 2025.',
        'J. Suryadi, "Clustering ketidakcukupan konsumsi pangan per kabupaten/kota menggunakan algoritma K-Means dan Fuzzy C-Means," Jurnal Komputer dan Informatika, vol. 19, no. 1, 2024.',
        'A. A. Naufalia dkk., "Comparison of k-Means and hierarchical clustering (Ward) methods for clustering regencies/cities based on the food security index in West Java Province," Data Science Insights, vol. 4, no. 2, 2026.',
        'J. MacQueen, "Some methods for classification and analysis of multivariate observations," Proc. 5th Berkeley Symp. Math. Statist. Probab., vol. 1, pp. 281–297, 1967.',
        'S. Lloyd, "Least squares quantization in PCM," IEEE Trans. Information Theory, vol. 28, no. 2, pp. 129–137, 1982, doi: 10.1109/TIT.1982.1056489.',
        'D. Arthur dan S. Vassilvitskii, "k-means++: The advantages of careful seeding," Proc. 18th Annual ACM-SIAM Symp. Discrete Algorithms (SODA), pp. 1027–1035, 2007.',
        'P. J. Rousseeuw, "Silhouettes: A graphical aid to the interpretation and validation of cluster analysis," J. Comput. Appl. Math., vol. 20, pp. 53–65, 1987, doi: 10.1016/0377-0427(87)90125-7.',
        'L. Hubert dan P. Arabie, "Comparing partitions," Journal of Classification, vol. 2, no. 1, pp. 193–218, 1985, doi: 10.1007/BF01908075.',
        'N. X. Vinh, J. Epps, dan J. Bailey, "Information theoretic measures for clusterings comparison: Variants, properties, normalization and correction for chance," JMLR, vol. 11, pp. 2837–2854, 2010.',
        'I. T. Jolliffe, Principal Component Analysis, 2nd ed. New York: Springer, 2002.',
    ]
    add_numbered(doc, [("", r) for r in refs])
