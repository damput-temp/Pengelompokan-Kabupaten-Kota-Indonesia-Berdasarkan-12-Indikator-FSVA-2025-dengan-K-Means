"""Isi Bab 4 bagian B: 4.7–4.12 (komposisi, IKP, PCA, deployment, pembahasan, keterbatasan)."""
from __future__ import annotations

from report_data import num
from report_lib import (
    BASE, DARK, GRAY, NAVY, add_figure, add_par, add_table, bullets, caption_table, h2, h3,
)

OUT = BASE / "Notebooks" / "output"
SHOT = BASE / "assets" / "screenshots"


def build_bab4_b(doc, ctx) -> None:
    meta = ctx["meta"]
    daftar = ctx["daftar"]
    labels = ctx["labels_deploy"]

    # ------------------------------------------------------------------ 4.7
    h2(doc, "4.7  Komposisi Wilayah")
    add_par(
        doc,
        "Komposisi kabupaten/kota dan provinsi dihitung setelah klaster terbentuk dan tidak "
        "digunakan dalam perhitungan jarak. Tabel 4.8 menunjukkan bahwa Cluster 0 mencakup "
        "hampir seluruh kota (95 dari 98 kota), sedangkan Cluster 1 didominasi kabupaten "
        "(89 dari 92 anggota). Hanya tiga kota yang masuk Cluster 1.",
    )
    caption_table(doc, "Tabel 4.8", "Komposisi kabupaten/kota pada setiap klaster")
    kt = ctx["komposisi_tipe"]
    rows = []
    for idx, label in [(0, "Cluster 0"), (1, "Cluster 1")]:
        r = kt.iloc[idx]
        rows.append([label, str(int(r["Kabupaten"])), str(int(r["Kota"])), str(int(r["Total"]))])
    rt = kt.iloc[2]
    rows.append(["Total", str(int(rt["Kabupaten"])), str(int(rt["Kota"])), str(int(rt["Total"]))])
    add_table(doc, ["Klaster", "Kabupaten", "Kota", "Total"], rows,
              [4.2, 3.8, 3.8, 3.8], align=["L", "C", "C", "C"], font_size=9,
              bold_rows={2}, row_fills=[None, None, "E4ECF6"])

    cities_c1 = daftar[(daftar["cluster"] == 1) & (daftar["tipe"] == "Kota")]["nama"].tolist()
    prov = ctx["komposisi_prov"].copy()
    prov_c1 = prov[prov["1"] > 0].sort_values("1", ascending=False, kind="stable")
    add_par(
        doc,
        "Tiga kota di Cluster 1 adalah " + ", ".join(cities_c1) + ". Sebaran geografis "
        "klaster ditunjukkan pada Tabel 4.9 untuk 17 provinsi yang memiliki anggota Cluster 1; "
        "21 provinsi lainnya seluruhnya berada di Cluster 0. Cluster 0 tersebar di 36 provinsi, "
        "sedangkan Cluster 1 tersebar di 17 provinsi.",
    )
    caption_table(doc, "Tabel 4.9", "Provinsi dengan anggota Cluster 1, diurutkan menurut jumlah anggota (17 provinsi)")
    rows = []
    for _, r in prov_c1.iterrows():
        rows.append([str(r["provinsi"]), str(int(r["0"])), str(int(r["1"])), str(int(r["Total"]))])
    rows.append([
        "Total 17 provinsi", str(int(prov_c1["0"].sum())),
        str(int(prov_c1["1"].sum())), str(int(prov_c1["Total"].sum())),
    ])
    add_table(doc, ["Provinsi", "Cluster 0", "Cluster 1", "Total"], rows,
              [6.4, 3.1, 3.1, 3.1], align=["L", "C", "C", "C"], font_size=8.4,
              bold_rows={len(rows) - 1}, row_fills=[None] * (len(rows) - 1) + ["E4ECF6"])

    eastern = [
        "Nusa Tenggara Timur", "Maluku", "Maluku Utara", "Papua", "Papua Tengah",
        "Papua Pegunungan", "Papua Barat", "Papua Barat Daya", "Papua Selatan",
    ]
    eastern_c1 = int(((daftar["cluster"] == 1) & (daftar["provinsi"].isin(eastern))).sum())
    eastern_all = int(daftar["provinsi"].isin(eastern).sum())
    add_par(
        doc,
        f"Konsentrasi terbesar Cluster 1 berada di Nusa Tenggara Timur (20 wilayah), Maluku "
        f"(10), Papua Tengah (8), Papua Pegunungan (8), Maluku Utara (7), dan Papua (7). "
        f"Jika sembilan provinsi yang dirujuk sebagai wilayah timur dalam notebook (NTT, "
        f"Maluku, Maluku Utara, dan enam provinsi di Papua) dijumlahkan, sebanyak "
        f"{eastern_c1} dari {eastern_all} wilayahnya berada di Cluster 1, atau "
        f"{num(eastern_c1 / 92 * 100, 2)}% dari seluruh 92 anggota Cluster 1. Pengelompokan "
        "provinsi ini bersifat operasional untuk deskripsi, bukan klasifikasi geografis resmi. "
        "Karena fitur K-Means tidak memuat variabel lokasi, pola kewilayahan tersebut muncul "
        "dari kemiripan nilai indikator, bukan dimasukkan sebagai input.",
    )

    # ------------------------------------------------------------------ 4.8
    h2(doc, "4.8  Kesesuaian dengan Kelompok IKP")
    add_par(
        doc,
        "Tabel 4.10 membandingkan partisi K-Means (K = 2) dengan enam kelompok IKP resmi. "
        "Kolom 1–6 menyatakan kelompok IKP, dengan kelompok 1 sebagai kategori paling rentan "
        "dan kelompok 6 sebagai kategori paling tahan.",
    )
    caption_table(doc, "Tabel 4.10", "Tabel silang klaster K-Means dan enam kelompok IKP resmi")
    ct6 = ctx["crosstab6"]
    def _int_row(row):
        return [str(int(row.iloc[i])) for i in range(len(row))]
    r0, r1, rt6 = _int_row(ct6.iloc[0]), _int_row(ct6.iloc[1]), _int_row(ct6.iloc[2])
    rows = [
        ["Cluster 0"] + r0,
        ["Cluster 1"] + r1,
        ["Total"] + rt6,
    ]
    add_table(doc, ["Klaster", "IKP 1", "IKP 2", "IKP 3", "IKP 4", "IKP 5", "IKP 6", "Total"],
              rows, [2.35, 1.9, 1.9, 1.9, 1.9, 1.9, 1.9, 2.0],
              align=["L", "C", "C", "C", "C", "C", "C", "C"], font_size=8.8,
              bold_rows={2}, row_fills=[None, None, "E4ECF6"])

    caption_table(doc, "Tabel 4.11", "Kesesuaian partisi K-Means dengan pengelompokan IKP (ARI dan NMI)")
    metrics = meta["ari_nmi_enam_kelompok"]
    metrics_bin = meta["ari_nmi_biner"]
    rows = [
        ["Enam kelompok IKP (pembanding utama)", num(metrics["ari"], 6), num(metrics["nmi"], 6), "Kesesuaian terbatas–sedang"],
        ["Rentan (1–3) vs tidak rentan (4–6) (tambahan)", num(metrics_bin["ari"], 6), num(metrics_bin["nmi"], 6), "Kesesuaian tinggi"],
    ]
    add_table(doc, ["Pembanding", "ARI", "NMI", "Catatan"], rows,
              [6.5, 2.5, 2.5, 4.3], align=["L", "R", "R", "L"], font_size=8.6)

    caption_table(doc, "Tabel 4.12", "Tabel silang klaster dan status rentan–tidak rentan (analisis tambahan)")
    ctb = ctx["crosstab_bin"]
    b0, b1, bt = _int_row(ctb.iloc[0]), _int_row(ctb.iloc[1]), _int_row(ctb.iloc[2])
    rows = [["Cluster 0"] + b0, ["Cluster 1"] + b1, ["Total"] + bt]
    add_table(doc, ["Klaster", "Rentan (IKP 1–3)", "Tidak rentan (IKP 4–6)", "Total"], rows,
              [2.8, 4.2, 4.4, 4.2], align=["L", "C", "C", "C"], font_size=8.8,
              bold_rows={2}, row_fills=[None, None, "E4ECF6"])

    add_par(
        doc,
        "Pola pada Tabel 4.10 sangat terstruktur: seluruh 20 wilayah IKP 1 dan 19 wilayah IKP 2 "
        "berada di Cluster 1; 36 dari 42 wilayah IKP 3 (85,71%) juga di Cluster 1, sedangkan 6 "
        "sisanya di Cluster 0. Sebaliknya, seluruh 216 wilayah IKP 5 dan 106 wilayah IKP 6 "
        "berada di Cluster 0; 94 dari 111 wilayah IKP 4 (84,68%) di Cluster 0 dan 17 sisanya di "
        "Cluster 1. Dengan demikian, 416 dari 422 anggota Cluster 0 (98,58%) berasal dari IKP "
        "4–6, dan 75 dari 92 anggota Cluster 1 (81,52%) berasal dari IKP 1–3. Meskipun "
        "demikian, ARI enam kelompok hanya 0,225656 dan NMI 0,353860 karena K = 2 tidak dapat "
        "membedakan enam tingkat menjadi enam partisi; nilai ARI yang rendah mencerminkan "
        "kehilangan informasi gradasi tersebut, bukan berarti tidak ada hubungan.",
    )
    add_par(
        doc,
        "Ketika kategori IKP diringkas menjadi dua tingkat—rentan (1–3) dan tidak rentan "
        "(4–6)—kesesuaian meningkat tajam: ARI 0,787888 dan NMI 0,637769. Sebanyak 75 dari 81 "
        "wilayah rentan (92,59%) berada di Cluster 1, dan 416 dari 433 wilayah tidak rentan "
        "(96,07%) berada di Cluster 0. Hasil ini menunjukkan bahwa K = 2 pada dasarnya "
        "memisahkan wilayah berdasarkan kontras rentan–tidak rentan, bukan mereproduksi enam "
        "kategori resmi. Karena IKP dan FSVA dibangun dari kerangka indikator yang berdekatan, "
        "kesesuaian ini tidak boleh ditafsirkan sebagai validasi prediktif atau bukti bahwa "
        "klaster lebih benar daripada IKP resmi.",
    )

    # ------------------------------------------------------------------ 4.9
    h2(doc, "4.9  Visualisasi PCA Dua Dimensi")
    var1, var2 = ctx["pca_var"]
    add_par(
        doc,
        f"Proyeksi PCA dua dimensi (Gambar 4.6) dibuat dari matriks z-score menggunakan "
        f"`PCANative` berbasis SVD. PC1 menjelaskan {num(var1 * 100, 1)}% varians dan PC2 "
        f"{num(var2 * 100, 1)}% varians, sehingga keduanya menangkap {num((var1 + var2) * 100, 1)}% "
        "varians total. Arah PC1 merepresentasikan kontras antara indikator kerentanan "
        "(kemiskinan, PoU, tanpa air bersih, stunting bernilai positif) dan indikator "
        "kesejahteraan/ketersediaan pangan (PPH, protein hewani, keamanan pangan, lama sekolah "
        "perempuan, energi bernilai negatif).",
    )
    add_figure(doc, OUT / "05_evaluasi" / "pca_cluster.png", "Gambar 4.6",
               "Proyeksi PCA dua dimensi 514 kabupaten/kota berdasarkan 12 indikator z-score, diwarnai menurut klaster",
               12.4, "output notebook 2025")
    add_par(
        doc,
        "Pada ruang PCA, Cluster 0 terkonsentrasi di sisi kiri (PC1 negatif), sedangkan "
        "Cluster 1 cenderung berada di sisi kanan (PC1 positif) dan lebih menyebar, dengan "
        "beberapa titik ekstrem di kanan bawah. Terdapat wilayah yang berdekatan di sekitar "
        "batas kedua kelompok; tumpang tindih ini konsisten dengan silhouette 0,3347 yang "
        "menunjukkan pemisahan moderat. PCA tidak digunakan untuk membentuk klaster ataupun "
        "memilih K; visualisasi ini hanya membantu membaca struktur ruang 12 dimensi.",
    )

    # ------------------------------------------------------------------ 4.10
    h2(doc, "4.10  Implementasi dan Pengujian Deployment Revisi")
    add_par(
        doc,
        "Deployment revisi dijalankan secara lokal dari folder `deployment/`. Aplikasi tidak "
        "memuat kotak input nilai indikator untuk wilayah baru dan tidak memiliki fungsi "
        "prediksi data baru; seluruh tampilan berasal dari artefak pelatihan 514 wilayah. "
        "Tabel 4.13 merangkum empat pengujian otomatis yang dijalankan dengan "
        "`python deployment/test_deployment.py`; seluruhnya berstatus lulus.",
    )
    caption_table(doc, "Tabel 4.13", "Hasil pengujian otomatis deployment native")
    rows = [
        ["1", "`test_no_sklearn_dependency`", "Tidak ada string `sklearn` pada `app.py`, `deployment_utils.py`, `train_model.py`, dan `native_kmeans.py`", "LULUS"],
        ["2", "`test_no_manual_prediction_functions`", "`deployment_utils` tidak memiliki fungsi `predict_profile` atau `validate_values`", "LULUS"],
        ["3", "`test_total_514_regions_and_cluster_sizes`", "Dataset 514 wilayah; Cluster 0 = 422; Cluster 1 = 92", "LULUS"],
        ["4", "`test_get_cluster_members`", "`get_cluster_members` mengembalikan 422 anggota Cluster 0 dan 92 anggota Cluster 1, dengan kolom jarak ke centroid", "LULUS"],
    ]
    add_table(doc, ["No", "Nama pengujian", "Yang diperiksa", "Hasil"], rows,
              [0.8, 4.6, 8.5, 1.8], align=["C", "L", "L", "C"], font_size=8.0)
    add_par(
        doc,
        "Gambar 4.7–4.10 memperlihatkan tangkapan layar aplikasi saat dijalankan pada "
        "http://localhost:8501. Sidebar menampilkan ringkasan model native: K = 2, silhouette "
        "0,3347, WCSS 4678,26, ukuran klaster 422 (82,1%) dan 92 (17,9%), serta peringatan "
        "bahwa dashboard hanya menampilkan hasil pelatihan dan bukan pengganti IKP resmi.",
    )
    add_figure(doc, SHOT / "01_daftar_anggota_klaster.png", "Gambar 4.7",
               "Tampilan tab Daftar Anggota Klaster untuk Cluster 0 (422 wilayah; 327 kabupaten dan 95 kota)",
               13.6, "tangkapan layar aplikasi lokal, 18 Desember 2026")
    add_par(
        doc,
        "Tab Daftar Anggota Klaster menyediakan filter provinsi, filter tipe wilayah, "
        "pencarian nama/kode BPS, opsi menampilkan 12 indikator, serta unduh CSV. Untuk "
        "Cluster 0, ringkasan di atas tabel menunjukkan 422 wilayah, 327 kabupaten dan 95 kota, "
        "rata-rata IKP 73,62, dan cakupan 36 provinsi. Anggota diurutkan dari jarak terdekat ke "
        "centroid, dengan Dharmasraya, Muko Muko, dan Pinrang sebagai tiga wilayah terdekat.",
    )
    add_figure(doc, SHOT / "02_daftar_anggota_cluster1.png", "Gambar 4.8",
               "Tampilan tab Daftar Anggota Klaster untuk Cluster 1 (92 wilayah; 89 kabupaten dan 3 kota)",
               13.6, "tangkapan layar aplikasi lokal, 18 Desember 2026")
    add_par(
        doc,
        "Pada Cluster 1, ringkasan menunjukkan 92 wilayah, 89 kabupaten dan 3 kota, rata-rata "
        "IKP 51,73, dan cakupan 17 provinsi. Pengurutan yang sama menempatkan Lembata, Sorong, "
        "dan Maluku Tenggara sebagai anggota terdekat ke centroid Cluster 1. Daftar lengkap 514 "
        "wilayah, termasuk jarak ke centroid dan kelompok IKP, disediakan pada Lampiran C.",
    )
    add_figure(doc, SHOT / "03_profil_indikator_pembeda.png", "Gambar 4.9",
               "Tampilan tab Profil & Indikator Pembeda: tabel rata-rata 12 indikator, centroid z-score, dan eta-squared",
               14.4, "tangkapan layar aplikasi lokal, 18 Desember 2026")
    add_par(
        doc,
        "Tab Profil & Indikator Pembeda menampilkan perbandingan rata-rata nilai asli untuk "
        "Cluster 0 (n=422), Cluster 1 (n=92), dan nasional, disertai grafik centroid pada ruang "
        "z-score serta tabel eta-squared. Tampilan ini memudahkan penelusuran indikator pembeda "
        "utama tanpa harus membuka notebook.",
    )
    add_figure(doc, SHOT / "04_visualisasi_evaluasi.png", "Gambar 4.10",
               "Tampilan tab Visualisasi & Evaluasi: proyeksi PCA 2D, kurva WCSS–silhouette K = 2–10, tabel silang IKP, dan metrik ARI/NMI",
               14.4, "tangkapan layar aplikasi lokal, 18 Desember 2026")
    add_par(
        doc,
        "Tab Visualisasi & Evaluasi menampilkan proyeksi PCA 2D, kurva WCSS dan silhouette, "
        "tabel silang klaster terhadap enam kelompok IKP, serta empat metrik kesesuaian. "
        "Seluruh angka pada tangkapan layar konsisten dengan Tabel 4.3, 4.10, 4.11, dan 4.12. "
        "Deployment ini bersifat lokal sehingga penilaian dapat dilakukan dengan menjalankan "
        "perintah pada Bagian 3.5 di komputer penilai.",
    )

    # ------------------------------------------------------------------ 4.11
    h2(doc, "4.11  Pembahasan")
    h3(doc, "4.11.1  Dua Profil Ketahanan Pangan dan Maknanya")
    add_par(
        doc,
        "Temuan utama penelitian ini adalah struktur dua kelompok yang stabil terhadap seed, "
        "tetapi tidak identik dengan enam kelompok IKP. Cluster 0 (422 wilayah; 82,10%) "
        "menunjukkan profil relatif lebih baik pada seluruh 12 indikator, dengan centroid "
        "yang lebih dekat ke rata-rata nasional pada indikator ketersediaan dan pemanfaatan. "
        "Cluster 1 (92 wilayah; 17,90%) menunjukkan profil sebaliknya: PPH lebih rendah, "
        "kemiskinan dan PoU lebih tinggi, konsumsi protein hewani lebih rendah, akses air "
        "bersih lebih terbatas, dan stunting lebih tinggi. Perbedaan terkuat terkonsentrasi "
        "pada PPH, kemiskinan, dan PoU, yang secara konseptual berkaitan dengan kualitas "
        "konsumsi pangan dan daya beli.",
    )
    add_par(
        doc,
        "Kesesuaian yang rendah dengan enam kelompok IKP (ARI 0,2257; NMI 0,3539) tetapi tinggi "
        "dengan dikotomi rentan–tidak rentan (ARI 0,7879; NMI 0,6378) menunjukkan bahwa K = 2 "
        "menangkap kontras besar antara wilayah yang relatif tahan dan wilayah yang relatif "
        "rentan, bukan gradasi enam tingkat. Hal ini konsisten dengan sifat K-Means yang "
        "mempartisi ruang fitur menjadi dua wilayah besar; informasi tentang perbedaan halus "
        "antara IKP 4 dan 5 atau antara IKP 2 dan 3 tidak seluruhnya terwakili. Oleh karena "
        "itu, klaster ini lebih tepat dipandang sebagai ringkasan deskriptif dua profil "
        "ketahanan pangan, bukan klasifikasi alternatif atas IKP.",
    )
    h3(doc, "4.11.2  Pola Kewilayahan dan Tipe Daerah")
    add_par(
        doc,
        "Cluster 1 didominasi kabupaten (89 dari 92 anggota) dan terkonsentrasi di wilayah "
        "timur: 74 dari 92 anggota berasal dari sembilan provinsi yang dikelompokkan sebagai "
        "wilayah timur, dengan Nusa Tenggara Timur (20 wilayah) dan Maluku (10 wilayah) sebagai "
        "kontributor terbesar. Sebaliknya, 95 dari 98 kota berada di Cluster 0; tiga kota yang "
        "masuk Cluster 1 adalah Kota Subulussalam, Kota Tual, dan Kota Tidore Kepulauan. "
        "Karena fitur K-Means tidak memuat variabel geografis maupun tipe wilayah, pola ini "
        "merupakan konsekuensi dari kemiripan nilai indikator, bukan akibat langsung dari "
        "lokasi atau status administratif. Temuan ini sejalan dengan literatur yang menunjukkan "
        "adanya konsentrasi ketahanan pangan rendah di wilayah timur dan pedesaan, tetapi "
        "penelitian ini tidak menguji faktor penyebabnya [9]–[11].",
    )
    h3(doc, "4.11.3  Posisi terhadap Penelitian Terdahulu")
    add_par(
        doc,
        "Studi-studi terdahulu mengelompokkan wilayah Indonesia dengan fitur, unit, dan metode "
        "yang beragam: memakai IKP bersama indikator lain [3], memakai IKP sebagai satu-satunya "
        "fitur [4], membandingkan K-Means dengan Ward [5], [13], menganalisis level provinsi "
        "[6], atau berfokus pada wilayah tertentu [9], [10]. Sejumlah studi melaporkan struktur "
        "dua kelompok atau beberapa kelompok, tetapi perbedaan fitur dan definisi klaster "
        "membuat angka mereka tidak dapat dibandingkan langsung dengan penelitian ini. "
        "Kontribusi penelitian ini adalah (1) penggunaan 12 indikator FSVA 2025 tanpa "
        "memasukkan IKP sebagai fitur, (2) evaluasi eksplisit kesesuaian klaster terhadap enam "
        "kelompok IKP dengan ARI, NMI, dan tabel silang, (3) pemeriksaan stabilitas delapan "
        "seed, dan (4) implementasi native Python + NumPy yang dapat direproduksi tanpa "
        "ketergantungan pustaka pembelajaran mesin.",
    )
    h3(doc, "4.11.4  Konsistensi Implementasi Native")
    add_par(
        doc,
        "Seluruh angka yang dilaporkan berasal dari satu eksekusi native. Pelatihan ulang "
        "melalui `deployment/train_model.py` menghasilkan ukuran klaster 422/92, silhouette "
        "0,334723, dan WCSS 4678,2586 yang identik dengan notebook, sehingga jalur notebook "
        "dan deployment saling mengonfirmasi. Perbedaan kecil terhadap draf lama yang memakai "
        "`scikit-learn`—terutama pada uji robustness 2024 (0,304079 menjadi 0,299436; ukuran "
        "414/100 menjadi 411/103) dan beberapa nilai K lain—bersumber dari perbedaan aliran "
        "bilangan acak inisialisasi k-means++. Perbedaan tersebut bukan kesalahan, tetapi "
        "konsekuensi implementasi yang harus dilaporkan secara transparan; karena itu seluruh "
        "tabel pada laporan ini memakai angka native yang sama dan tidak mencampurkannya "
        "dengan angka draf sebelumnya.",
    )
    add_par(
        doc,
        "Dari sisi rekayasa perangkat lunak, implementasi native memberikan kendali penuh atas "
        "standardisasi, inisialisasi k-means++, iterasi Lloyd, perhitungan silhouette, ARI, "
        "NMI, dan PCA. Deployment hanya memuat artefak JSON dan CSV, tidak menerima input data "
        "baru, serta lolos empat pengujian otomatis. Dengan demikian, perubahan dari "
        "`scikit-learn` ke implementasi native tidak sekadar mengganti pustaka, melainkan "
        "memperjelas alur perhitungan dan memudahkan audit oleh dosen penguji.",
    )
    h3(doc, "4.11.5  Implikasi Praktis")
    add_par(
        doc,
        "Profil dua klaster dapat dimanfaatkan sebagai alat eksplorasi awal untuk mengenali "
        "wilayah yang perlu perhatian lebih pada indikator PPH, kemiskinan, PoU, stunting, dan "
        "protein hewani. Namun, hasil ini tidak dapat dijadikan dasar tunggal penetapan "
        "penerima program atau kategori resmi kerentanan. Penggunaan kebijakan tetap harus "
        "mengacu pada IKP resmi dan data sektoral terkini; klaster penelitian ini lebih cocok "
        "sebagai pelengkap deskriptif untuk memahami kemiripan profil antarwilayah.",
    )

    # ------------------------------------------------------------------ 4.12
    h2(doc, "4.12  Keterbatasan")
    add_par(doc, "Hasil penelitian perlu dibaca dengan memperhatikan keterbatasan berikut.")
    bullets(doc, [
        "**Pemisahan klaster moderat.** Silhouette 0,3347 menunjukkan bahwa sebagian wilayah "
        "berada di sekitar batas antarklaster; klaster tidak boleh diperlakukan sebagai "
        "kategori diskret yang sepenuhnya terpisah.",
        "**Ruang pencarian K terbatas.** Pemilihan K hanya diuji pada rentang 2–10 dan hanya "
        "memakai satu algoritma (K-Means); belum ada perbandingan dengan metode clustering "
        "alternatif seperti Ward atau K-Medoids.",
        "**Outlier dipertahankan.** Keputusan mempertahankan 178 outlier sesuai tujuan pemetaan, "
        "tetapi nilai ekstrem tetap dapat memengaruhi posisi centroid; uji sensitivitas "
        "terhadap winsorisasi atau penghapusan outlier belum dilakukan.",
        "**Data 2024 dianalisis terpisah.** Tidak ada pelacakan keanggotaan wilayah lintas "
        "tahun sehingga klaim stabilitas label 2024–2025 tidak dapat dibuat.",
        "**Pembanding IKP tidak sepenuhnya independen.** IKP dan FSVA memiliki kedekatan "
        "konseptual; ARI/NMI mengukur kesesuaian partisi, bukan validasi prediktif terhadap "
        "label eksternal.",
        "**Nomor klaster arbitrer.** Penomoran 0 dan 1 hanya untuk kemudahan; bukan peringkat, "
        "bukan status resmi, dan dapat dipertukarkan bila label dihitung ulang.",
        "**Bersifat deskriptif-asosiatif.** Hasil tidak mendukung klaim sebab-akibat dan belum "
        "dapat dijadikan dasar intervensi langsung.",
        "**Deployment bersifat lokal dan statis.** Aplikasi hanya menampilkan hasil pelatihan "
        "514 wilayah tanpa hosting daring, tanpa autentikasi, dan tanpa input data baru; bila "
        "data berubah, model dan artefak harus dilatih ulang.",
    ], numbered=True, size=10.5)
