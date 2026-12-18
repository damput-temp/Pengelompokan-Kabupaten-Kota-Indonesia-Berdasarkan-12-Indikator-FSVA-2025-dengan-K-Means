"""Isi Bab 1–3 laporan revisi."""
from __future__ import annotations

from pathlib import Path

from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.shared import Cm, Pt, RGBColor

from report_config import COLAB_PLACEHOLDER, COLAB_URL
from report_data import num, numk
from report_lib import (
    BASE, BORDER, CALLOUT_BG, CONTENT_W, DARK, GRAY, NAVY, WARN_BG, WARN_BORDER,
    add_callout, add_code_box, add_figure, add_formula, add_hyperlink, add_par,
    add_rich_text, add_table, bullets, caption_table, h1, h2, h3,
)


def _colab_box(doc) -> None:
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    from report_lib import set_cell_margins, set_cell_shading, set_col_widths, set_table_borders

    set_table_borders(table, color=WARN_BG, sz=4, inside=False, outer=False,
                      left_color=WARN_BORDER, left_sz=24)
    set_col_widths(table, [CONTENT_W])
    cell = table.rows[0].cells[0]
    set_cell_shading(cell, WARN_BG)
    set_cell_margins(cell, 120, 170, 120, 150)

    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(5)
    add_rich_text(p, "TAUTAN NOTEBOOK GOOGLE COLAB (.ipynb)", size=9.5, color=NAVY, bold=True)

    p2 = cell.add_paragraph()
    p2.paragraph_format.space_before = Pt(0)
    p2.paragraph_format.space_after = Pt(5)
    p2.paragraph_format.line_spacing = 1.1
    if COLAB_URL.strip():
        add_rich_text(p2, "Tautan aktif: ", size=10, color=DARK, bold=True)
        add_hyperlink(p2, COLAB_URL.strip(), COLAB_URL.strip(), size=10.5, bold=True)
    else:
        run = p2.add_run(COLAB_PLACEHOLDER)
        run.bold = True
        run.font.size = Pt(11)
        run.font.color.rgb = RGBColor.from_string("92400E")
        run.font.name = "Consolas"

    p3 = cell.add_paragraph()
    p3.paragraph_format.space_before = Pt(0)
    p3.paragraph_format.space_after = Pt(0)
    p3.paragraph_format.line_spacing = 1.12
    add_rich_text(
        p3,
        "Berkas: `Notebooks/Penelitian_FSVA_KMeans_End_to_End.ipynb` "
        "(33 sel: 24 sel kode dan 9 sel Markdown; seluruh output sudah tereksekusi).",
        size=9, color="4B5563",
    )
    from report_lib import add_spacer
    add_spacer(doc, 4)


def build_bab1(doc, ctx) -> None:
    meta = ctx["meta"]
    h1(doc, "1.  DESKRIPSI SINGKAT", page_break=False)

    h2(doc, "1.1  Latar Belakang dan Tujuan Revisi")
    add_par(
        doc,
        "Laporan ini disusun sebagai dokumen revisi pasca ujian lisan proyek pengelompokan "
        "kabupaten/kota di Indonesia berdasarkan 12 indikator Peta Ketahanan dan Kerentanan "
        "Pangan (FSVA) 2025. Proyek awal telah membangun alur penelitian dari audit data hingga "
        "evaluasi klaster; revisi diarahkan pada kejelasan implementasi, konsistensi angka, dan "
        "kesesuaian luaran dengan ketentuan dosen pengampu.",
    )
    add_par(
        doc,
        "Substansi revisi bersumber pada empat catatan utama. **Pertama**, algoritma K-Means dan "
        "komponen pendukungnya tidak boleh lagi bergantung pada `scikit-learn`; seluruh komponen "
        "harus diimplementasikan secara native dengan Python dan NumPy. **Kedua**, aplikasi "
        "deployment tidak boleh menerima input data baru secara manual, melainkan hanya "
        "menampilkan hasil klasterisasi dari 514 data latih. **Ketiga**, daftar anggota setiap "
        "klaster harus dapat dilihat pada aplikasi maupun laporan. **Keempat**, seluruh angka "
        "hasil harus berasal dari satu eksekusi native yang konsisten dan dapat direproduksi.",
    )
    add_par(
        doc,
        "Melalui revisi ini, seluruh rantai analisis—pemuatan data, audit, standardisasi, "
        "K-Means, evaluasi jumlah klaster, interpretasi, hingga deployment—berada dalam satu "
        "alur yang saling terverifikasi. Dokumen ini disusun mengikuti tujuh ketentuan dosen: "
        "(1) sampul, (2) deskripsi singkat, (3) tahapan/metodologi, (4) syntax code beserta "
        "tautan notebook `.ipynb` Google Colab, (5) hasil dan pembahasan, (6) kesimpulan, dan "
        "(7) daftar pustaka. Kode lengkap notebook dan deployment, serta daftar seluruh wilayah, "
        "disediakan pada Lampiran A–C.",
    )

    h2(doc, "1.2  Pokok Revisi Pasca Ujian Lisan")
    caption_table(doc, "Tabel 1.1", "Catatan revisi dan wujud implementasinya dalam proyek")
    rows = [
        ["1", "K-Means masih memakai `scikit-learn`",
         "Seluruh komponen dipindahkan ke implementasi native Python + NumPy: `StandardScalerNative`, "
         "`KMeansNative` (Lloyd + k-means++), `PCANative`, silhouette, ARI, dan NMI.",
         "`native_kmeans.py`; Sel 3 notebook; Lampiran A"],
        ["2", "Deployment masih menerima input data manual",
         "Input manual dan fungsi prediksi data baru dihapus. Aplikasi hanya memuat artefak model "
         "dan dataset latih 514 wilayah, lalu menampilkan hasilnya.",
         "`deployment/app.py`; `deployment_utils.py`; 4/4 uji lulus"],
        ["3", "Daftar anggota tiap klaster belum tampil",
         "Tab pertama menampilkan 514 wilayah per klaster (422 dan 92), diurutkan menurut jarak "
         "ke centroid, dengan filter provinsi, tipe wilayah, dan pencarian.",
         "Tab Daftar Anggota Klaster; Lampiran C"],
        ["4", "Angka dan metode belum konsisten",
         "Seluruh angka dihitung ulang dalam satu eksekusi native; 19 pemeriksaan angka kunci "
         "lulus; uji robustness 2024 dilaporkan memakai angka native.",
         "Sel 28 notebook; `kmeans_metrics.csv`"],
        ["5", "Laporan belum mengikuti 7 ketentuan dosen",
         "Dokumen ini memuat sampul, deskripsi singkat, tahapan/metodologi, syntax code + tautan "
         "Colab, hasil & pembahasan, kesimpulan, dan daftar pustaka, ditambah lampiran.",
         "Laporan PDF ini; Lampiran A–C"],
    ]
    add_table(
        doc, ["No", "Catatan revisi", "Implementasi dalam proyek", "Bukti / berkas"],
        rows, [0.8, 3.5, 7.2, 4.5],
        align=["C", "L", "L", "L"], font_size=8.3,
    )

    h2(doc, "1.3  Ringkasan Hasil Utama")
    add_par(
        doc,
        "Ringkasan berikut memuat angka kunci yang dibahas lebih rinci pada Bab 4. Seluruh nilai "
        "merupakan hasil eksekusi notebook native yang telah diverifikasi ulang.",
    )
    caption_table(doc, "Tabel 1.2", "Ringkasan angka kunci hasil penelitian revisi")
    summary_rows = [
        ["Unit analisis", "514 kabupaten/kota di 38 provinsi (416 kabupaten, 98 kota)"],
        ["Fitur clustering", "12 indikator FSVA 2025; z-score dengan `StandardScalerNative` (ddof = 0)"],
        ["Kualitas data", "0 missing; 0 duplikasi kode BPS; 178 outlier IQR (0 dihapus); 178 nilai CBPD = 0 dipertahankan"],
        ["Algoritma", "K-Means native (Lloyd + k-means++), n_init = 50, max_iter = 300, tol = 1e-4, seed = 42"],
        ["K terpilih", "K = 2 (rentang uji K = 2–10)"],
        ["WCSS K = 2", numk(meta["wcss_2025"], 6)],
        ["Silhouette K = 2", num(meta["silhouette_2025"], 6)],
        ["Stabilitas 8 seed", "Mean ARI = minimum ARI = 1,000000"],
        ["Ukuran klaster", "Cluster 0 = 422 wilayah (82,10%); Cluster 1 = 92 wilayah (17,90%)"],
        ["Uji robustness 2024", "Silhouette = 0,299436; ukuran 411/103; scaler terpisah; tanpa pelacakan label lintas tahun"],
        ["Kesesuaian enam kelompok IKP", "ARI = 0,225656; NMI = 0,353860"],
        ["Kesesuaian biner (rentan vs tidak rentan)", "ARI = 0,787888; NMI = 0,637769"],
        ["Indikator pembeda utama", "PPH (0,5311), kemiskinan (0,5219), PoU (0,4286), stunting (0,2371), protein hewani (0,2258)"],
        ["Deployment", "Streamlit lokal; 4/4 pengujian otomatis lulus; hanya menampilkan hasil data latih; tanpa input manual"],
    ]
    add_table(doc, ["Aspek", "Hasil"], summary_rows, [4.8, 11.2],
              align=["L", "L"], font_size=8.5, first_col_bold=True)

    h2(doc, "1.4  Ruang Lingkup, Batasan, dan Status Tautan Colab")
    add_par(
        doc,
        "Penelitian ini merupakan analisis kuantitatif deskriptif-asosiatif. Klaster yang "
        "terbentuk adalah segmentasi statistik atas kemiripan 12 indikator, bukan kategori resmi "
        "kerentanan pangan, bukan pengganti Indeks Ketahanan Pangan (IKP), dan tidak mendukung "
        "klaim sebab-akibat. Data 2024 dianalisis terpisah sebagai pemeriksaan robustness, bukan "
        "sebagai panel wilayah yang sama.",
    )
    add_par(
        doc,
        "Deployment yang disertakan berjalan secara lokal melalui Streamlit. Aplikasi tidak "
        "menerima input pengguna untuk data wilayah baru; widget yang tersedia hanya filter dan "
        "pencarian untuk menelusuri 514 anggota klaster hasil pelatihan. Tautan Google Colab "
        "disediakan pada Bagian 3.1. Apabila tautan masih berupa placeholder, penulis perlu "
        "mengunggah notebook beserta data ke Google Colab/Drive lalu mengganti placeholder "
        "tersebut sebelum laporan dicetak.",
    )


def build_bab2(doc, ctx) -> None:
    meta = ctx["meta"]
    fitur = ctx["fitur"]
    features = ctx["features"]
    h1(doc, "2.  TAHAPAN DAN METODOLOGI")

    h2(doc, "2.1  Sumber Data dan Variabel Penelitian")
    add_par(
        doc,
        "Data utama adalah `dataset_2025.csv` yang memuat 514 kabupaten/kota di 38 provinsi "
        "dengan 12 indikator FSVA 2025 serta kolom pembanding IKP resmi. Sumber indikator "
        "ketahanan pangan berasal dari FSVA Badan Pangan Nasional [1], sedangkan kolom IKP, "
        "kelompok IKP, peringkat, dan status kerentanan berasal dari dataset resmi IKP "
        "Kabupaten/Kota [2]. Kode wilayah BPS empat digit digunakan sebagai kunci pencocokan "
        "antarsumber dan antartahun.",
    )
    add_par(
        doc,
        "Fitur yang masuk ke matriks K-Means hanya 12 indikator FSVA. Kolom IKP, kelompok IKP, "
        "peringkat, status kerentanan, nama, provinsi, dan tipe wilayah tidak dimasukkan ke "
        "dalam perhitungan jarak; kolom-kolom tersebut baru digunakan pada tahap evaluasi dan "
        "interpretasi. Tabel 2.1 merinci variabel, satuan, dan arah interpretasinya.",
    )
    caption_table(doc, "Tabel 2.1", "Variabel penelitian: 12 indikator FSVA 2025 dan arah interpretasinya")
    rows = []
    for feat in features:
        info = fitur[feat]
        rows.append([
            info["aspek"], f"`{feat}`", info["nama"], info["satuan"],
            info["arah"].capitalize(),
        ])
    add_table(doc, ["Aspek", "Kode", "Indikator", "Satuan", "Arah"], rows,
              [2.25, 1.35, 7.55, 1.35, 3.5], align=["L", "L", "L", "C", "L"],
              font_size=8.2)
    add_par(
        doc,
        "Arah interpretasi menunjukkan indikator mana yang secara konseptual diinginkan lebih "
        "tinggi atau lebih rendah; arah tersebut tidak dipakai untuk membalik skor sebelum "
        "clustering karena jarak Euclidean invarian terhadap pembalikan tanda, dan nilai asli "
        "lebih mudah dibaca pada tahap profiling.",
        size=9.5, color=GRAY, italic=True, space_before=3,
    )

    h2(doc, "2.2  Alur Tahapan Penelitian")
    add_par(
        doc,
        "Penelitian revisi ini dijalankan dalam delapan tahap yang saling berurutan. Tahap 1 "
        "memuat dan mengaudit data 514 wilayah. Tahap 2 memeriksa kelengkapan, duplikasi, "
        "outlier IQR, kemencengan, dan korelasi. Tahap 3 melakukan standardisasi z-score 12 "
        "indikator. Tahap 4 menjalankan K-Means native untuk K = 2–10. Tahap 5 mengevaluasi "
        "WCSS/elbow, silhouette, dan stabilitas delapan seed. Tahap 6 menetapkan model final "
        "K = 2 dengan seed 42, lalu mengevaluasi profil, indikator pembeda, komposisi wilayah, "
        "kesesuaian dengan IKP, dan proyeksi PCA. Tahap 7 menjalankan uji robustness pada data "
        "2024 secara terpisah. Tahap 8 mengemas hasil ke dalam deployment Streamlit tanpa input "
        "manual. Diagram alur ditunjukkan pada Gambar 2.1.",
    )
    add_figure(doc, BASE / "assets" / "alur_penelitian_revisi.png", "Gambar 2.1",
               "Alur penelitian revisi dari data FSVA 2025 hingga deployment Streamlit tanpa input manual",
               11.2, "dokumen ini")

    h2(doc, "2.3  Audit Data dan Penanganan Outlier")
    add_par(
        doc,
        "Audit dilakukan sebelum data ditransformasi. Pemeriksaan mencakup ukuran data, "
        "keunikan kode BPS, distribusi tipe wilayah dan provinsi, nilai hilang, nilai tidak "
        "hingga, nilai ekstrem, serta outlier menurut aturan IQR 1,5. Batas bawah dan batas atas "
        "outlier untuk setiap indikator dihitung dari kuartil pertama (Q1) dan kuartil ketiga "
        "(Q3): batas bawah = Q1 − 1,5·IQR dan batas atas = Q3 + 1,5·IQR. Tabel 2.2 merangkum "
        "aturan dan keputusan yang diambil.",
    )
    caption_table(doc, "Tabel 2.2", "Ringkasan aturan audit data dan tindak lanjutnya")
    audit_rows = [
        ["Ukuran dan cakupan wilayah", "514 baris; 38 provinsi; 416 kabupaten dan 98 kota", "Dipakai seluruhnya; tidak ada wilayah yang dikeluarkan"],
        ["Keunikan kode BPS", "514 kode unik; 0 duplikasi", "Kode BPS menjadi kunci penggabungan data"],
        ["Nilai hilang (missing)", "0 missing pada 12 indikator", "Tidak diperlukan imputasi"],
        ["Nilai tak hingga", "0 nilai tidak hingga", "Matriks siap distandardisasi"],
        ["Outlier aturan IQR 1,5", "178 titik pada 9 indikator; 0 pada NCP, CBPD, dan keamanan pangan", "**Dipertahankan**; tidak dihapus dan tidak diwinsorize karena bukan kesalahan input"],
        ["Nilai CBPD = 0", "178 wilayah bernilai nol", "**Dipertahankan** sebagai nilai bermakna (tidak memenuhi CBPD), bukan missing"],
    ]
    add_table(doc, ["Pemeriksaan", "Temuan", "Keputusan"], audit_rows,
              [3.6, 5.2, 7.2], align=["L", "L", "L"], font_size=8.4)

    h2(doc, "2.4  Preprocessing dengan StandardScalerNative")
    add_par(
        doc,
        "Sebelum K-Means dijalankan, setiap fitur distandardisasi menggunakan z-score agar "
        "indikator dengan satuan berbeda—rasio, persen, tahun, dan skor—memiliki skala yang "
        "setara dalam perhitungan jarak Euclidean. Implementasi `StandardScalerNative` "
        "menghitung rata-rata dan simpangan baku populasi (ddof = 0) pada data 2025, lalu "
        "mentransformasi setiap nilai:",
    )
    add_formula(doc, "z = (x − μ) / σ",
                "x = nilai asli indikator; μ = rata-rata 514 wilayah; σ = simpangan baku populasi (ddof = 0). "
                "Jika σ = 0, skala ditetapkan 1.")
    add_par(
        doc,
        "Hasil validasi menunjukkan seluruh 12 fitur memiliki rata-rata z-score 0 dan simpangan "
        "baku populasi 1. Data FSVA 2024 untuk uji robustness distandardisasi dengan scaler "
        "terpisah yang dihitung dari data 2024 itu sendiri, sehingga tidak ada kebocoran "
        "informasi antartahun. Outlier dan CBPD = 0 tetap berada dalam matriks z-score.",
    )

    h2(doc, "2.5  Implementasi K-Means Native")
    add_par(
        doc,
        "Algoritma K-Means diimplementasikan native dalam kelas `KMeansNative` dengan "
        "mengikuti prosedur Lloyd [15] dan inisialisasi k-means++ [16]. Inisialisasi memilih "
        "centroid pertama secara acak, kemudian memilih centroid berikutnya dengan probabilitas "
        "sebanding jarak kuadrat terdekat setiap titik terhadap centroid yang sudah dipilih. "
        "Setelah inisialisasi, setiap iterasi melakukan dua langkah: (a) menetapkan setiap "
        "wilayah ke centroid terdekat berdasarkan jarak Euclidean, dan (b) memperbarui setiap "
        "centroid dengan rata-rata anggota klasternya. Jika sebuah klaster kosong, titik "
        "terjauh dari centroidnya ditetapkan sebagai centroid pengganti. Iterasi berhenti bila "
        "perpindahan kuadrat centroid ≤ toleransi 1e-4 atau setelah 300 iterasi.",
    )
    add_par(
        doc,
        "Karena K-Means sensitif terhadap inisialisasi, setiap nilai K dijalankan dengan "
        "`n_init = 50`, yaitu 50 kali inisialisasi dan iterasi Lloyd, lalu dipilih solusi "
        "dengan WCSS (inertia) terkecil. Rentang K yang diuji adalah 2 sampai 10. Untuk "
        "pemeriksaan kestabilan, setiap K juga dijalankan pada delapan seed: 0, 1, 2, 10, 21, "
        "42, 73, dan 100 [14], [21].",
    )
    caption_table(doc, "Tabel 2.3", "Konfigurasi K-Means native dan prosedur evaluasi")
    cfg_rows = [
        ["Algoritma", "K-Means (Lloyd) dengan inisialisasi k-means++"],
        ["Fungsi jarak", "Euclidean (L2) pada 12 fitur z-score"],
        ["Rentang K", "2–10 (sembilan kandidat)"],
        ["n_init", "50 inisialisasi per K; dipilih inertia terkecil"],
        ["max_iter / tol", "300 iterasi / perpindahan kuadrat centroid ≤ 1e-4"],
        ["Seed utama", "42 (NumPy `RandomState`)"],
        ["Seed stabilitas", "0, 1, 2, 10, 21, 42, 73, 100"],
        ["Penomoran klaster", "Setelah model final, klaster mayoritas diberi label 0 (422 wilayah)"],
        ["Metrik evaluasi", "WCSS/inertia; silhouette [17]; mean dan min ARI antar-seed [18]"],
        ["Data uji robustness", "FSVA 2024 (514 wilayah), scaler terpisah, K = 2, seed 42"],
    ]
    add_table(doc, ["Parameter / komponen", "Nilai / keterangan"], cfg_rows,
              [4.3, 11.7], align=["L", "L"], font_size=8.5, first_col_bold=True)

    h2(doc, "2.6  Evaluasi Jumlah Klaster dan Stabilitas")
    add_par(
        doc,
        "Pemilihan K tidak hanya bergantung pada bentuk grafik elbow. Tiga bukti "
        "dipertimbangkan bersama: (1) WCSS yang menunjukkan kekompakan klaster dan cenderung "
        "turun saat K bertambah; (2) silhouette coefficient yang mengukur kekompakan dan "
        "keterpisahan klaster; serta (3) stabilitas partisi antar-seed yang diukur dengan "
        "Adjusted Rand Index (ARI).",
    )
    add_formula(doc, "s(i) = (b(i) − a(i)) / max{a(i), b(i)}",
                "a(i) = rata-rata jarak titik i ke anggota klaster sendiri; b(i) = rata-rata jarak ke klaster tetangga terdekat. "
                "Silhouette = rata-rata s(i) untuk seluruh titik; nilai mendekati 1 lebih baik.")
    add_par(
        doc,
        "Untuk setiap K, delapan partisi dari delapan seed dibandingkan berpasangan. Nilai ARI "
        "1 berarti kedua partisi identik, sedangkan nilai lebih rendah menunjukkan penomoran "
        "atau keanggotaan yang tidak stabil. Ringkasan stabilitas dinyatakan sebagai rata-rata "
        "dan nilai minimum ARI lintas pasangan seed.",
    )

    h2(doc, "2.7  Evaluasi Kesesuaian dengan IKP dan Interpretasi")
    add_par(
        doc,
        "Profil setiap klaster dihitung dari rata-rata dan median 12 indikator pada skala asli. "
        "Besarnya perbedaan antarklaster untuk setiap indikator diringkas dengan eta-squared "
        "(η²), yaitu proporsi variasi total indikator yang berada di antara klaster:",
    )
    add_formula(doc, "η² = SS_antar / SS_total",
                "SS_antar = Σ n_c (mean_c − mean_total)²; SS_total = Σ (x_i − mean_total)². "
                "Nilai 0–1; semakin besar, semakin kuat asosiasi indikator dengan pemisahan klaster.")
    add_par(
        doc,
        "Kesesuaian klaster dengan pengelompokan resmi diukur pada dua tingkat. Pertama, "
        "pembanding utama adalah enam kelompok IKP (1–6) menggunakan tabel silang, ARI [18], "
        "dan Normalized Mutual Information (NMI) dengan normalisasi rata-rata aritmetika [19]. "
        "Kedua, analisis tambahan menggabungkan kelompok 1–3 sebagai rentan dan 4–6 sebagai "
        "tidak rentan, lalu menghitung kembali ARI, NMI, dan tabel silang. Penggabungan biner "
        "tidak menggantikan pembandingan enam kelompok.",
    )
    add_par(
        doc,
        "Visualisasi struktur klaster menggunakan PCA dua komponen native [20]. PCA dihitung "
        "dari matriks z-score melalui Singular Value Decomposition (SVD), dengan orientasi tanda "
        "komponen dibuat deterministik. PCA hanya alat bantu visualisasi dan tidak digunakan "
        "untuk membentuk klaster atau memilih K. Seluruh interpretasi dibatasi sebagai hubungan "
        "deskriptif, bukan kausalitas atau validasi prediktif.",
    )

    h2(doc, "2.8  Deployment Streamlit Tanpa Input Manual")
    add_par(
        doc,
        "Deployment revisi berupa aplikasi Streamlit lokal yang membaca artefak hasil pelatihan "
        "native: model JSON, metadata evaluasi, dataset latih 514 wilayah, dan label klaster. "
        "Tidak ada widget input data wilayah baru, tidak ada fungsi prediksi data baru, dan "
        "tidak ada pemanggilan `scikit-learn`. Aplikasi menampilkan tiga tab:",
    )
    bullets(doc, [
        "**Daftar Anggota Klaster**—menampilkan 514 wilayah menurut klaster (Cluster 0: 422; "
        "Cluster 1: 92), diurutkan menurut jarak ke centroid masing-masing, dengan filter "
        "provinsi, tipe wilayah, pencarian nama/kode BPS, opsi menampilkan 12 indikator, dan "
        "unduh CSV per klaster.",
        "**Profil & Indikator Pembeda**—tabel rata-rata nilai asli 12 indikator untuk Cluster 0, "
        "Cluster 1, dan nasional; grafik centroid z-score; serta tabel eta-squared.",
        "**Visualisasi & Evaluasi**—proyeksi PCA 2D 514 wilayah, kurva WCSS dan silhouette "
        "K = 2–10, tabel silang klaster terhadap enam kelompok IKP, dan empat metrik ARI/NMI.",
    ])
    add_par(
        doc,
        "Model dan metadata dihasilkan ulang oleh `deployment/train_model.py` menggunakan modul "
        "`native_kmeans.py`. Pengujian `deployment/test_deployment.py` memeriksa empat hal: "
        "tidak ada string `sklearn` pada berkas deployment dan modul native; tidak ada fungsi "
        "prediksi manual; jumlah 514 wilayah dengan ukuran klaster 422/92; serta fungsi "
        "`get_cluster_members` mengembalikan 422 anggota Cluster 0 dan 92 anggota Cluster 1 "
        "beserta jarak ke centroid.",
    )

    h2(doc, "2.9  Lingkungan Perangkat dan Reproduksibilitas")
    add_par(
        doc,
        "Eksperimen dijalankan pada Python 3.14.0 dengan NumPy 2.5.2, pandas 3.0.5, "
        "Matplotlib 3.11.2, dan Seaborn 0.13.2 untuk visualisasi. Deployment menggunakan "
        "Streamlit 1.67.0, NumPy, pandas, dan Matplotlib. Laporan dibangun dengan `python-docx` "
        "1.2.0 lalu diekspor ke PDF melalui Microsoft Word. Seluruh proses analisis dan "
        "deployment tidak mengimpor atau membutuhkan `scikit-learn`.",
    )
    add_par(
        doc,
        "Reproduksibilitas dijaga melalui seed tetap, `n_init = 50`, penyimpanan parameter "
        "scaler dan centroid dalam JSON, serta verifikasi 19 angka kunci di dalam notebook. "
        "Pelatihan ulang melalui `deployment/train_model.py` menghasilkan ukuran klaster "
        "422/92, silhouette 0,334723, dan WCSS 4678,2586—identik dengan keluaran notebook. "
        "Berkas keluaran notebook tersimpan di `Notebooks/output/` (30 artefak CSV, PNG, dan "
        "JSON).",
    )


def _slice_lines(path: Path, start: int, end: int) -> str:
    lines = path.read_text(encoding="utf-8").splitlines()
    return "\n".join(lines[start - 1:end])


def build_bab3(doc, ctx) -> None:
    h1(doc, "3.  SYNTAX CODE DAN TAUTAN GOOGLE COLAB")
    add_par(
        doc,
        "Bab ini menyajikan tautan notebook `.ipynb`, struktur berkas proyek, dan kutipan kode "
        "inti yang membentuk seluruh mesin analisis native serta deployment. Kode lengkap "
        "notebook dan deployment ditempatkan pada Lampiran A dan Lampiran B agar badan laporan "
        "tetap dapat dibaca.",
    )

    h2(doc, "3.1  Tautan Notebook Google Colab (.ipynb)")
    _colab_box(doc)
    add_par(
        doc,
        "Langkah mengunggah notebook ke Google Colab:",
        space_before=3,
    )
    bullets(doc, [
        "Unggah `Notebooks/Penelitian_FSVA_KMeans_End_to_End.ipynb` ke Google Drive, lalu buka "
        "berkas tersebut dengan **Google Colab**.",
        "Unggah `data/dataset_2025.csv` dan `data/fsva_2024_514.csv` ke folder kerja yang sama "
        "atau langsung ke `/content/`; notebook mendeteksi akar proyek dari keberadaan "
        "`data/dataset_2025.csv` dan memiliki fallback `/content`.",
        "Pilih **Runtime → Run all**. Notebook akan menjalankan seluruh 24 sel kode dan "
        "menghasilkan artefak di `output/` (di Colab: `/content/output`).",
        "Bagikan tautan dengan pengaturan **Anyone with the link – Viewer**, lalu ganti "
        "placeholder pada `tools/report_config.py` atau minta pembangun laporan dijalankan "
        "ulang agar tautan tercantum di sini.",
    ], numbered=True, size=10.5)

    h2(doc, "3.2  Struktur Notebook dan Berkas Proyek")
    caption_table(doc, "Tabel 3.1", "Pemetaan sel notebook terhadap tahapan penelitian")
    nb_rows = [
        ["0–1", "Markdown", "Judul, identitas penulis, catatan revisi native, dan cara menjalankan notebook di lokal/Colab"],
        ["2–3", "Kode", "Impor pustaka, konfigurasi path, deteksi root proyek, dan definisi seluruh kelas/fungsi native"],
        ["4–10", "Markdown + kode", "Bagian 1–2: pemuatan data 2025/2024, audit struktur, statistik deskriptif, outlier IQR, boxplot, korelasi"],
        ["11–13", "Markdown + kode", "Bagian 3: validasi integritas dan standardisasi z-score 2025 serta scaler terpisah 2024"],
        ["14–18", "Markdown + kode", "Bagian 4: evaluasi K = 2–10, stabilitas delapan seed, model final K = 2, robustness 2024"],
        ["19–26", "Markdown + kode", "Bagian 5: profil klaster, eta-squared, ARI/NMI vs IKP, komposisi wilayah, PCA, daftar anggota"],
        ["27–32", "Markdown + kode", "Bagian 6: verifikasi 19 angka kunci, ringkasan, ekspor artefak, manifest, keterbatasan, referensi"],
    ]
    add_table(doc, ["Sel", "Jenis", "Isi"], nb_rows, [1.7, 2.5, 11.8],
              align=["C", "L", "L"], font_size=8.4)

    caption_table(doc, "Tabel 3.2", "Berkas utama proyek revisi dan fungsinya")
    file_rows = [
        ["`native_kmeans.py`", "Modul native: `StandardScalerNative`, `KMeansNative`, `PCANative`, silhouette, ARI, NMI (309 baris)"],
        ["`Notebooks/Penelitian_FSVA_KMeans_End_to_End.ipynb`", "Notebook end-to-end 33 sel; seluruh output tersimpan dan sudah dieksekusi ulang"],
        ["`deployment/app.py`", "Antarmuka Streamlit tiga tab tanpa input data manual"],
        ["`deployment/deployment_utils.py`", "Pemuatan artefak, filter/daftar anggota klaster, tabel profil"],
        ["`deployment/train_model.py`", "Pelatihan ulang model native dan ekspor model JSON + metadata"],
        ["`deployment/test_deployment.py`", "Empat pengujian otomatis deployment native"],
        ["`data/dataset_2025.csv`, `data/fsva_2024_514.csv`", "Data utama 2025 (514 × 20) dan data robustness 2024 (514 × 30)"],
        ["`Notebooks/output/`", "30 artefak hasil: CSV, PNG, JSON model dan metadata"],
    ]
    add_table(doc, ["Berkas", "Fungsi"], file_rows, [6.2, 9.8],
              align=["L", "L"], font_size=8.4)

    native_path = BASE / "native_kmeans.py"
    h2(doc, "3.3  Kode Inti Implementasi Native (`native_kmeans.py`)")
    add_par(
        doc,
        "Empat kotak kode berikut memuat seluruh isi `native_kmeans.py` yang juga identik "
        "dengan Sel 3 notebook. Kode tidak mengimpor `scikit-learn`; satu-satunya dependensi "
        "numerik adalah NumPy.",
    )
    add_code_box(doc, "Kode 3.1 — Header modul dan StandardScalerNative (baris 1–31)",
                 _slice_lines(native_path, 1, 31), font_pt=7.6)
    add_code_box(doc, "Kode 3.2 — KMeansNative: k-means++, penugasan, iterasi Lloyd, dan fit (baris 34–159)",
                 _slice_lines(native_path, 34, 159), font_pt=7.35)
    add_code_box(doc, "Kode 3.3 — PCANative berbasis SVD (baris 162–199)",
                 _slice_lines(native_path, 162, 199), font_pt=7.6)
    add_code_box(doc, "Kode 3.4 — Metrik evaluasi native: silhouette, ARI, dan NMI (baris 202–309)",
                 _slice_lines(native_path, 202, 309), font_pt=7.35)

    h2(doc, "3.4  Kode Inti Deployment Streamlit")
    add_par(
        doc,
        "Inti deployment terletak pada fungsi pengambilan anggota klaster dan tab daftar "
        "anggota. Perhatikan bahwa `get_cluster_members` hanya memfilter data latih berdasarkan "
        "kolom `cluster` yang sudah tersimpan; tidak ada parameter nilai indikator untuk "
        "wilayah baru sehingga tidak ada jalur prediksi manual. Kode lengkap `app.py`, "
        "`deployment_utils.py`, `train_model.py`, dan `test_deployment.py` ada pada Lampiran B.",
    )
    add_code_box(doc, "Kode 3.5 — deployment_utils.py: get_cluster_members (baris 118–161)",
                 _slice_lines(BASE / "deployment" / "deployment_utils.py", 118, 161), font_pt=7.6)
    add_code_box(doc, "Kode 3.6 — app.py: render_member_tab, tab Daftar Anggota Klaster (baris 71–137)",
                 _slice_lines(BASE / "deployment" / "app.py", 71, 137), font_pt=7.6)

    h2(doc, "3.5  Cara Menjalankan dan Menguji")
    add_par(
        doc,
        "Dari folder `Final_Revisi_KMeans_FSVA_2025`, seluruh alur dapat dijalankan dengan "
        "perintah berikut.",
    )
    cmd = (
        "# 1) Pasang dependensi deployment (NumPy, pandas, Matplotlib, Streamlit)\n"
        "pip install -r deployment/requirements.txt\n\n"
        "# 2) Latih ulang model native dan ekspor artefak ke deployment/model & deployment/data\n"
        "python deployment/train_model.py\n\n"
        "# 3) Jalankan empat pengujian otomatis (tanpa scikit-learn, tanpa prediksi manual)\n"
        "python deployment/test_deployment.py\n\n"
        "# 4) Jalankan aplikasi Streamlit lokal\n"
        "streamlit run deployment/app.py\n\n"
        "# 5) Opsional: eksekusi ulang notebook dari baris perintah\n"
        "python -m nbconvert --to notebook --execute --inplace "
        "Notebooks/Penelitian_FSVA_KMeans_End_to_End.ipynb"
    )
    add_code_box(doc, "Perintah eksekusi lokal", cmd, font_pt=7.8)
    add_par(
        doc,
        "Kode lengkap notebook 33 sel tersedia pada **Lampiran A**, kode lengkap deployment "
        "pada **Lampiran B**, dan daftar 514 anggota klaster pada **Lampiran C**.",
        size=10, color=GRAY, italic=True,
    )
