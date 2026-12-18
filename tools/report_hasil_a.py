"""Isi Bab 4 bagian A: 4.1–4.6 (data, K, robustness, ukuran klaster, profil)."""
from __future__ import annotations

from report_data import num
from report_lib import (
    BASE, GRAY, NAVY, add_figure, add_par, add_table, bullets, caption_table, h1, h2,
)

SHORT_IND = {
    "ncp": "Rasio konsumsi normatif (NCP)",
    "energi": "Ketersediaan energi",
    "prohe": "Protein hewani",
    "cbpd": "CBPD",
    "miskin": "Kemiskinan",
    "cvharga": "CV harga pangan",
    "pou": "PoU",
    "rlsp": "Lama sekolah perempuan",
    "tnpair": "Tanpa akses air bersih",
    "amanpangan": "Keamanan pangan",
    "pph": "Pola Pangan Harapan (PPH)",
    "stunting": "Stunting",
}

OUT = BASE / "Notebooks" / "output"


def build_bab4_a(doc, ctx) -> None:
    meta = ctx["meta"]
    features = ctx["features"]
    row2 = ctx["row2"]
    h1(doc, "4.  HASIL DAN PEMBAHASAN")

    # ------------------------------------------------------------------ 4.1
    h2(doc, "4.1  Karakteristik dan Kualitas Data")
    add_par(
        doc,
        "Dataset final mencakup 514 kabupaten/kota di 38 provinsi, terdiri atas 416 kabupaten "
        "dan 98 kota. Seluruh 12 indikator memiliki 514 nilai teramati: tidak ada missing, "
        "tidak ada kode BPS duplikat, dan semua kode unik. Statistik deskriptif pada Tabel 4.1 "
        "menunjukkan rentang yang lebar pada hampir semua indikator sehingga standardisasi "
        "menjadi langkah yang diperlukan sebelum K-Means.",
    )
    caption_table(doc, "Tabel 4.1", "Statistik deskriptif 12 indikator FSVA 2025 (skala asli, n = 514)")
    desc = ctx["descriptive"]
    rows = []
    for feat in features:
        r = desc.loc[feat]
        rows.append([
            f"`{feat}`", SHORT_IND[feat], num(r["mean"], 3), num(r["std"], 3),
            num(r["min"], 3), num(r["median"], 3), num(r["max"], 3), num(r["skew"], 3),
        ])
    add_table(doc, ["Kode", "Indikator", "Mean", "SD", "Min", "Median", "Maks", "Skew."],
              rows, [1.25, 4.9, 1.65, 1.55, 1.55, 1.65, 1.7, 1.65],
              align=["L", "L", "R", "R", "R", "R", "R", "R"], font_size=8.2)
    add_par(
        doc,
        "Keterangan: SD adalah simpangan baku sampel (ddof = 1) untuk ringkasan deskriptif; "
        "standardisasi K-Means memakai simpangan baku populasi (ddof = 0). Skew. = kemencengan.",
        size=8.5, color=GRAY, italic=True, space_before=2,
    )
    add_par(
        doc,
        "Sebaran indikator tidak simetris. PoU (2,549), CV harga pangan (2,515), kemiskinan "
        "(1,646), rumah tangga tanpa akses air bersih (1,276), dan NCP (1,018) menceng ke kanan, "
        "sedangkan PPH (−1,416) dan lama sekolah perempuan (−0,756) menceng ke kiri. "
        "Ketersediaan energi paling mendekati simetris (0,090). CBPD memiliki 178 wilayah "
        "bernilai nol dengan median 20,355 dan rata-rata 38,099; sebaran ini menjelaskan "
        "mengapa CBPD tetap dipertahankan sebagai indikator yang bermakna, bukan dianggap "
        "missing. Nilai IKP resmi (bukan fitur clustering) memiliki rata-rata 69,703 dengan "
        "rentang 19,930–88,790.",
    )
    add_par(
        doc,
        "Korelasi Pearson antarfeluruh 12 fitur tidak ada yang sangat ekstrem; nilai absolut "
        "tertinggi adalah 0,620 pada pasangan PoU–PPH yang bertanda negatif, sesuai hubungan "
        "konseptual keduanya. Pasangan positif terkuat adalah kemiskinan–PoU (0,606), "
        "kemiskinan–tanpa air bersih (0,585), energi–PPH (0,583), kemiskinan–stunting (0,528), "
        "dan protein hewani–lama sekolah perempuan (0,524). Karena tidak ada pasangan fitur "
        "yang mendekati kolinearitas sempurna, seluruh 12 indikator dipertahankan tanpa "
        "seleksi fitur.",
    )
    add_figure(doc, OUT / "02_audit" / "boxplot_indikator.png", "Gambar 4.1",
               "Sebaran 12 indikator FSVA 2025 pada skala asli; nilai ekstrem dan nol CBPD dipertahankan",
               15.8, "output notebook 2025")
    add_figure(doc, OUT / "02_audit" / "heatmap_korelasi.png", "Gambar 4.2",
               "Matriks korelasi Pearson 12 indikator FSVA dan IKP resmi (pembanding, bukan fitur K-Means)",
               12.2, "output notebook 2025")

    # ------------------------------------------------------------------ 4.2
    h2(doc, "4.2  Audit Outlier dan Standardisasi")
    add_par(
        doc,
        "Aturan IQR 1,5 menemukan 178 titik outlier yang tersebar pada sembilan indikator "
        "(Tabel 4.2). Tidak ada outlier pada NCP, CBPD, dan keamanan pangan. Jumlah terbanyak "
        "berada pada PoU (46 titik) dan kemiskinan (34 titik). Outlier tersebut tidak dihapus "
        "dan tidak diwinsorize karena penelitian bertujuan memetakan keragaman wilayah, bukan "
        "membersihkan data yang terbukti salah input; nilai ekstrem seperti PoU atau kemiskinan "
        "tinggi justru merupakan informasi substantif.",
    )
    caption_table(doc, "Tabel 4.2", "Batas IQR dan jumlah outlier per indikator (n = 514)")
    osum = ctx["outlier_summary"].set_index("indikator")
    rows = []
    for feat in features:
        r = osum.loc[feat]
        rows.append([SHORT_IND[feat], num(r["batas_bawah"], 2), num(r["batas_atas"], 2),
                     str(int(r["n_outlier"]))])
    add_table(doc, ["Indikator", "Batas bawah", "Batas atas", "Jumlah outlier"],
              rows, [6.4, 3.2, 3.2, 3.2],
              align=["L", "R", "R", "C"], font_size=8.5)
    add_par(
        doc,
        "Setelah standardisasi `StandardScalerNative`, seluruh 12 fitur memiliki rata-rata "
        "0 dan simpangan baku populasi 1 (diperiksa dengan toleransi 1e-10). Nilai z-score "
        "tertinggi dan terendah tetap berasal dari wilayah yang sama dengan outlier pada data "
        "asli; tidak ada baris yang dihapus. Scaler 2025 dan scaler 2024 dihitung terpisah "
        "dan disimpan pada `scaler_params_2025.csv` serta `scaler_params_2024.csv`.",
    )

    # ------------------------------------------------------------------ 4.3
    h2(doc, "4.3  Evaluasi Jumlah Klaster dan Stabilitas")
    add_par(
        doc,
        "Tabel 4.3 menyajikan hasil evaluasi sembilan kandidat K = 2–10 menggunakan K-Means "
        "native. Setiap K dijalankan dengan 50 inisialisasi dan delapan seed untuk pengujian "
        "kestabilan. Baris K = 2 disorot karena merupakan kandidat terpilih.",
    )
    caption_table(doc, "Tabel 4.3", "WCSS, silhouette, dan stabilitas delapan seed untuk K = 2–10 (native)")
    metrics = ctx["metrics"]
    rows = []
    for _, r in metrics.iterrows():
        rows.append([
            str(int(r["K"])), num(r["WCSS"], 3), num(r["Silhouette"], 6),
            num(r["mean_ARI"], 6), num(r["min_ARI"], 6), num(r["max_ARI"], 6),
        ])
    add_table(doc, ["K", "WCSS", "Silhouette", "Mean ARI", "Min ARI", "Maks ARI"],
              rows, [1.2, 3.3, 3.0, 2.9, 2.8, 2.8],
              align=["C", "R", "R", "R", "R", "R"], font_size=8.5,
              row_fills=["E4ECF6"] + [None] * 8, bold_rows={0})
    add_par(
        doc,
        "Keterangan: ARI dihitung berpasangan antarpartisi dari delapan seed (0, 1, 2, 10, 21, "
        "42, 73, 100); nilai ditampilkan rata-rata, minimum, dan maksimum. WCSS dan silhouette "
        "dibulatkan pada tampilan tabel.",
        size=8.5, color=GRAY, italic=True, space_before=2,
    )
    add_figure(doc, OUT / "04_kmeans" / "kmeans_diagnostics.png", "Gambar 4.3",
               "Diagnostik pemilihan K: (kiri) elbow WCSS, (tengah) silhouette, (kanan) stabilitas ARI antar-seed dengan rentang min–maks",
               16.0, "output notebook 2025")

    drop_23 = float(metrics.loc[metrics["K"] == 2, "WCSS"].iloc[0]) - float(metrics.loc[metrics["K"] == 3, "WCSS"].iloc[0])
    drop_34 = float(metrics.loc[metrics["K"] == 3, "WCSS"].iloc[0]) - float(metrics.loc[metrics["K"] == 4, "WCSS"].iloc[0])
    add_par(
        doc,
        f"WCSS menurun monoton dari {num(metrics['WCSS'].max(), 3)} pada K = 2 menjadi "
        f"{num(metrics['WCSS'].min(), 3)} pada K = 10. Penurunan terbesar terjadi dari K = 2 "
        f"ke K = 3 (selisih {num(drop_23, 3)}) diikuti K = 3 ke K = 4 (selisih {num(drop_34, 3)}); "
        "setelah itu penurunan melandai tanpa membentuk siku yang tajam. Pola WCSS semacam ini "
        "umum pada data wilayah yang kontinu sehingga tidak cukup untuk menetapkan K secara "
        "tunggal.",
    )
    add_par(
        doc,
        "Silhouette memberi bukti yang lebih tegas. Nilai tertinggi dicapai pada K = 2 sebesar "
        "0,334723, jauh di atas K = 3 (0,182007), K = 4 (0,188832), dan kandidat lain yang "
        "berkisar 0,141250–0,154372. Stabilitas seed juga paling tinggi pada K = 2: seluruh "
        "pasangan partisi dari delapan seed identik (mean ARI = min ARI = 1,000000). K = 3 dan "
        "K = 4 memang masih sangat stabil (mean ARI 0,996842 dan 0,999094), tetapi silhouette "
        "keduanya jauh lebih rendah. Sebaliknya, K = 9 memiliki stabilitas terendah (mean ARI "
        "0,760323; min ARI 0,620488). Berdasarkan ketiga bukti—silhouette tertinggi, WCSS yang "
        "tetap memberikan penurunan berarti, dan stabilitas sempurna—**K = 2 ditetapkan sebagai "
        "jumlah klaster final**. Nilai silhouette 0,3347 menunjukkan pemisahan yang moderat, "
        "sehingga klaster perlu ditafsirkan secara hati-hati.",
    )

    # ------------------------------------------------------------------ 4.4
    h2(doc, "4.4  Uji Robustness Data 2024")
    add_par(
        doc,
        "Untuk memeriksa apakah indikasi struktur dua kelompok juga muncul pada periode "
        "sebelumnya, data FSVA 2024 (514 wilayah) dianalisis terpisah dengan konfigurasi K = 2, "
        "seed 42, dan `n_init = 50`. Data 2024 distandardisasi dengan scaler yang dihitung dari "
        "data 2024 sendiri. Hasilnya dirangkum pada Tabel 4.4.",
    )
    caption_table(doc, "Tabel 4.4", "Perbandingan hasil utama 2025 dan uji robustness 2024 (native, terpisah)")
    rows = [
        ["Data dan scaler", "FSVA 2025; `StandardScalerNative` 2025", "FSVA 2024; `StandardScalerNative` terpisah 2024"],
        ["K; seed; n_init", "2; 42; 50", "2; 42; 50"],
        ["Silhouette", num(meta["silhouette_2025"], 6), num(meta["silhouette_2024"], 6)],
        ["Ukuran klaster", "422 / 92", "411 / 103"],
        ["WCSS K = 2", num(meta["wcss_2025"], 6), "Tidak dilaporkan (fokus pada silhouette)"],
        ["Pelacakan label lintas tahun", "Tidak ada", "Tidak ada; bukan analisis panel"],
    ]
    add_table(doc, ["Aspek", "Data 2025 (utama)", "Data 2024 (robustness)"],
              rows, [4.1, 5.6, 6.3], align=["L", "L", "L"], font_size=8.5, first_col_bold=True)
    add_par(
        doc,
        "Pada data 2024, silhouette K = 2 sebesar 0,299436 dengan ukuran klaster 411 dan 103 "
        "wilayah. Nilai ini moderat dan tidak jauh berbeda dari data 2025, sehingga indikasi "
        "struktur dua kelompok tidak sepenuhnya bergantung pada tahun 2025. Namun, karena "
        "label tidak dilacak antartahun dan scaler berbeda, kesamaan ini **tidak** berarti "
        "wilayah yang sama tetap berada di klaster yang sama dari 2024 ke 2025. Ukuran klaster "
        "yang berbeda (422/92 vs 411/103) juga menunjukkan bahwa keanggotaan tiap wilayah "
        "tidak boleh diasumsikan stabil lintas tahun.",
    )
    add_par(
        doc,
        "Perlu dicatat bahwa catatan eksperimen lama (draf yang masih memakai `scikit-learn`) "
        "mencatat silhouette 2024 sebesar 0,304079 dengan ukuran 414/100. Angka tersebut "
        "berbeda dari hasil native 0,299436 (411/103) karena aliran bilangan acak inisialisasi "
        "k-means++ pada NumPy `RandomState` berbeda dari pustaka sebelumnya. Seluruh angka "
        "dalam laporan revisi ini diambil dari eksekusi native yang sama; angka draf lama "
        "tidak dicampurkan ke dalam tabel maupun narasi.",
    )

    # ------------------------------------------------------------------ 4.5
    h2(doc, "4.5  Ukuran Klaster dan Kedekatan Anggota")
    labels = ctx["labels_deploy"]
    native = ctx["native_model"]
    add_par(
        doc,
        f"Model final K = 2 konvergen dalam {int(native['kmeans']['n_iter'])} iterasi dengan "
        f"WCSS {num(native['kmeans']['inertia'], 6)}. Klaster diberi nomor sehingga Cluster 0 "
        "adalah kelompok mayoritas (422 wilayah; 82,10%) dan Cluster 1 adalah kelompok 92 "
        "wilayah (17,90%). Statistik jarak setiap anggota ke centroid klasternya ditunjukkan "
        "pada Tabel 4.5; jarak dihitung pada ruang 12 fitur z-score.",
    )
    caption_table(doc, "Tabel 4.5", "Ukuran klaster, komposisi tipe wilayah, rata-rata IKP, dan jarak ke centroid")
    rows = []
    for cid in [0, 1]:
        sub = labels[labels["cluster"] == cid]
        d = sub["jarak_ke_centroid_sendiri"]
        rows.append([
            f"Cluster {cid}", str(len(sub)), num(len(sub) / 514 * 100, 2) + "%",
            f"{int((sub['tipe'] == 'Kabupaten').sum())} / {int((sub['tipe'] == 'Kota').sum())}",
            num(sub["ikp"].mean(), 2), num(d.min(), 3), num(d.median(), 3),
            num(d.mean(), 3), num(d.max(), 3),
        ])
    add_table(doc, ["Klaster", "n", "%", "Kab / Kota", "Rata-rata IKP", "Jarak min", "Median", "Mean", "Maks"],
              rows, [1.75, 0.95, 1.35, 1.75, 2.05, 1.6, 1.55, 1.55, 1.55],
              align=["L", "C", "R", "C", "R", "R", "R", "R", "R"], font_size=8.2)
    add_par(
        doc,
        "Cluster 0 lebih besar dan lebih rapat: rata-rata jarak ke centroid 2,699 dengan "
        "kisaran 1,203–5,163. Cluster 1 lebih kecil, lebih menyebar, dan memiliki rata-rata "
        "jarak lebih jauh (3,682; kisaran 2,123–8,507), terutama karena beberapa wilayah di "
        "Papua bagian tengah dan pegunungan berada jauh dari centroid. Rata-rata IKP resmi "
        "Cluster 0 (73,62) juga lebih tinggi daripada Cluster 1 (51,73), konsisten dengan "
        "profil indikator yang dibahas pada Bagian 4.6. Tabel 4.6 memperlihatkan 10 wilayah "
        "yang paling dekat dengan centroid klasternya sebagai contoh anggota yang paling "
        "representatif.",
    )
    caption_table(doc, "Tabel 4.6", "Sepuluh wilayah terdekat ke centroid klasternya (lima terdekat per klaster)")
    rows = []
    for cid in [0, 1]:
        sub = labels[labels["cluster"] == cid].nsmallest(5, "jarak_ke_centroid_sendiri")
        for _, r in sub.iterrows():
            rows.append([
                f"Cluster {cid}", str(r["kode_bps"]), str(r["nama"]), str(r["provinsi"]),
                str(r["tipe"]), num(r["jarak_ke_centroid_sendiri"], 3),
                num(r["ikp"], 2), str(int(r["KELOMPOK IKP"])),
            ])
    add_table(doc, ["Klaster", "Kode BPS", "Kabupaten/Kota", "Provinsi", "Tipe", "Jarak", "IKP", "Kel."],
              rows, [1.45, 1.35, 3.6, 3.05, 1.65, 1.35, 1.25, 0.9],
              align=["L", "C", "L", "L", "L", "R", "R", "C"], font_size=8.0)

    # ------------------------------------------------------------------ 4.6
    h2(doc, "4.6  Profil Klaster dan Indikator Pembeda")
    add_par(
        doc,
        "Tabel 4.7 membandingkan rata-rata setiap indikator pada skala asli antara Cluster 0, "
        "Cluster 1, dan rata-rata nasional, diurutkan menurut eta-squared dari yang terbesar. "
        "Kolom Arah menunjukkan indikator yang diinginkan bernilai lebih rendah (R) atau lebih "
        "tinggi (T) secara konseptual.",
    )
    caption_table(doc, "Tabel 4.7", "Profil rata-rata indikator per klaster, rata-rata nasional, dan eta-squared")
    profile = ctx["profile"]
    national = ctx["national_mean"]
    eta = ctx["eta"].sort_values(ascending=False)
    rows = []
    for feat in eta.index:
        info = ctx["fitur"][feat]
        arah = "R" if info["arah"].startswith("rendah") else "T"
        rows.append([
            f"`{feat}`", SHORT_IND[feat], num(profile.loc[feat, "0"], 2),
            num(profile.loc[feat, "1"], 2), num(national[feat], 2), arah,
            num(eta.loc[feat], 4),
        ])
    add_table(doc, ["Kode", "Indikator", "C0 (n=422)", "C1 (n=92)", "Nasional", "Arah", "η²"],
              rows, [1.35, 4.75, 1.95, 1.9, 1.9, 1.3, 1.75],
              align=["L", "L", "R", "R", "R", "C", "R"], font_size=8.2,
              row_fills=["EDF3FA"] * 3 + [None] * 9, bold_rows={0, 1, 2})
    add_par(
        doc,
        "Keterangan: R = nilai lebih rendah dianggap lebih baik; T = nilai lebih tinggi dianggap "
        "lebih baik. η² = proporsi variasi indikator yang berada di antara klaster (0–1). Tiga "
        "baris teratas disorot sebagai indikator pembeda terkuat.",
        size=8.5, color=GRAY, italic=True, space_before=2,
    )
    add_par(
        doc,
        "Pada seluruh 12 indikator, rata-rata Cluster 0 berada pada sisi yang lebih favorable "
        "menurut arah interpretasinya dibandingkan Cluster 1. Perbedaan paling lebar terjadi "
        "pada PPH (88,13 vs 71,45), kemiskinan (8,79 vs 22,10), dan PoU (8,41 vs 23,31). "
        "Eta-squared mengonfirmasi tiga indikator tersebut sebagai pembeda terkuat: PPH "
        "(0,5311), kemiskinan (0,5219), dan PoU (0,4286). Kelompok menengah terdiri atas "
        "stunting (0,2371), protein hewani (0,2258), tanpa air bersih (0,2237), keamanan pangan "
        "(0,2237), dan energi (0,2107). Sebaliknya, CBPD (0,1353), lama sekolah perempuan "
        "(0,0939), NCP (0,0469), dan CV harga pangan (0,0196) memiliki daya pembeda yang lebih "
        "kecil; jarak rata-rata CV harga antarklaster hanya 5,65 vs 6,41 meskipun arahnya "
        "konsisten.",
    )
    add_par(
        doc,
        "Dengan demikian, Cluster 0 dapat dideskripsikan sebagai kelompok wilayah dengan "
        "ketahanan pangan relatif lebih baik, sedangkan Cluster 1 sebagai kelompok wilayah "
        "dengan indikasi kerentanan pangan lebih tinggi. Deskripsi ini bersifat relatif "
        "terhadap kedua klaster, bukan penetapan status resmi. Nilai eta-squared juga bukan "
        "bukti sebab-akibat: ia hanya menunjukkan seberapa besar variasi tiap indikator "
        "berasosiasi dengan pemisahan klaster.",
    )
    add_figure(doc, OUT / "05_evaluasi" / "profil_cluster_mean.png", "Gambar 4.4",
               "Profil rata-rata 12 indikator per klaster pada skala asli",
               15.6, "output notebook 2025")
    add_figure(doc, OUT / "05_evaluasi" / "profil_cluster_zscore_heatmap.png", "Gambar 4.5",
               "Heatmap centroid z-score per klaster; merah positif, biru negatif (perhatikan arah interpretasi tiap indikator)",
               8.6, "output notebook 2025")
