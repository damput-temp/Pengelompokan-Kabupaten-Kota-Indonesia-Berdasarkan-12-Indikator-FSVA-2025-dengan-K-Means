"""Isi Bab 5, Daftar Pustaka, dan Lampiran A–C laporan revisi."""
from __future__ import annotations

import json
from pathlib import Path

from docx.shared import Cm, Pt, RGBColor

from report_data import num
from report_lib import (
    BASE, DARK, GRAY, NAVY, add_code_box, add_par, add_spacer, add_table,
    add_rich_text, bullets, caption_table, h1, h2, h3,
)

OUT = BASE / "Notebooks" / "output"


def build_bab5(doc, ctx) -> None:
    meta = ctx["meta"]
    h1(doc, "5.  KESIMPULAN")
    add_par(
        doc,
        "Revisi proyek tugas akhir ini menghasilkan satu alur penelitian yang utuh: data FSVA "
        "2025 dan 2024 diaudit, distandardisasi, dikelompokkan dengan K-Means, dievaluasi, "
        "ditafsirkan, dan ditampilkan melalui deployment Streamlit. Seluruh komponen "
        "komputasi—standardisasi, K-Means dengan inisialisasi k-means++, PCA, silhouette, "
        "ARI, dan NMI—diimplementasikan native dengan Python dan NumPy tanpa `scikit-learn`. "
        "Berdasarkan hasil pada Bab 4, dapat disimpulkan hal-hal berikut.",
    )
    bullets(doc, [
        "**Kualitas data.** Dataset mencakup 514 kabupaten/kota di 38 provinsi (416 kabupaten "
        "dan 98 kota) dengan 12 indikator FSVA 2025 yang lengkap: 0 missing, 0 duplikasi kode "
        "BPS, dan 0 nilai tak hingga. Terdapat 178 titik outlier IQR pada sembilan indikator "
        "dan 178 wilayah dengan CBPD = 0; keduanya dipertahankan karena bermakna secara "
        "substantif dan bukan kesalahan input.",

        "**Pemilihan jumlah klaster.** Di antara K = 2–10, K = 2 memberikan silhouette "
        "tertinggi (0,334723) dan stabilitas sempurna antar-delapan seed (mean ARI = min ARI = "
        "1,000000), dengan WCSS 4678,258573 yang masih turun berarti dari K = 2 ke K = 3. "
        "K = 2 ditetapkan sebagai jumlah klaster final; nilai silhouette moderat menunjukkan "
        "pemisahan yang tidak sepenuhnya tegas sehingga interpretasi perlu berhati-hati.",

        "**Ukuran dan profil klaster.** Model final konvergen dalam "
        f"{int(ctx['native_model']['kmeans']['n_iter'])} iterasi dan membentuk Cluster 0 "
        "sebanyak 422 wilayah (82,10%) serta Cluster 1 sebanyak 92 wilayah (17,90%). Cluster "
        "0 memiliki profil relatif lebih baik pada seluruh 12 indikator, sedangkan Cluster 1 "
        "menunjukkan PPH lebih rendah (71,45 vs 88,13), kemiskinan lebih tinggi (22,10 vs "
        "8,79), dan PoU lebih tinggi (23,31 vs 8,41). Indikator pembeda terkuat adalah PPH "
        "(η² = 0,5311), kemiskinan (η² = 0,5219), dan PoU (η² = 0,4286).",

        "**Kesesuaian dengan IKP.** Klaster K-Means tidak identik dengan enam kelompok IKP "
        "(ARI 0,225656; NMI 0,353860), tetapi sangat sesuai dengan dikotomi rentan–tidak "
        "rentan (ARI 0,787888; NMI 0,637769). Sebanyak 20 wilayah IKP 1, 19 wilayah IKP 2, "
        "dan 36 dari 42 wilayah IKP 3 berada di Cluster 1; seluruh wilayah IKP 5 dan 6 berada "
        "di Cluster 0. Klaster karenanya lebih tepat dimaknai sebagai ringkasan dua profil "
        "ketahanan pangan, bukan pengganti kategori resmi IKP.",

        "**Pola kewilayahan.** Cluster 1 didominasi kabupaten (89 dari 92 anggota) dan "
        "terkonsentrasi di wilayah timur: 74 dari 92 anggota berasal dari sembilan provinsi "
        "yang dikelompokkan sebagai wilayah timur, dengan Nusa Tenggara Timur (20 wilayah) "
        "dan Maluku (10 wilayah) sebagai kontributor terbesar. Pola ini muncul dari kemiripan "
        "nilai indikator, bukan karena variabel lokasi dimasukkan ke dalam model.",

        "**Robustness dan konsistensi implementasi.** Analisis terpisah pada data FSVA 2024 "
        "dengan scaler tersendiri menghasilkan silhouette K = 2 sebesar 0,299436 dan ukuran "
        "klaster 411/103. Nilai tersebut moderat dan tidak jauh berbeda dari data 2025, "
        "tetapi bukan bukti stabilitas keanggotaan wilayah lintas tahun. Pelatihan ulang via "
        "`deployment/train_model.py` menghasilkan ukuran klaster, silhouette, dan WCSS yang "
        "identik dengan notebook, dan seluruh angka dalam laporan ini berasal dari eksekusi "
        "native yang sama.",

        "**Deployment.** Aplikasi Streamlit lokal menampilkan tiga tab—Daftar Anggota "
        "Klaster, Profil & Indikator Pembeda, serta Visualisasi & Evaluasi—tanpa input data "
        "manual dan tanpa fungsi prediksi wilayah baru. Empat pengujian otomatis lulus, "
        "termasuk verifikasi 514 wilayah, ukuran klaster 422/92, dan fungsi daftar anggota "
        "`get_cluster_members`.",
    ])

    h2(doc, "5.1  Saran")
    add_par(
        doc,
        "Saran berikut disusun untuk pengembangan lanjutan dan bukan merupakan kelemahan "
        "yang membatalkan hasil penelitian ini.",
    )
    bullets(doc, [
        "Menambahkan pembanding metode clustering lain (misalnya Ward atau K-Medoids) dan uji "
        "sensitivitas terhadap perlakuan outlier untuk menguji ketahanan struktur dua klaster.",
        "Menganalisis keanggotaan wilayah lintas tahun dengan kode BPS sebagai kunci bila "
        "ingin menguji stabilitas label 2024–2025 secara langsung.",
        "Menguji jumlah klaster di luar rentang 2–10 atau memakai kriteria internal lain "
        "seperti Davies–Bouldin dan Calinski–Harabasz sebagai pembanding silhouette.",
        "Untuk penggunaan institusional, menggabungkan hasil klaster dengan data sektoral "
        "terkini dan IKP resmi sebelum dijadikan pertimbangan kebijakan, karena penelitian "
        "ini bersifat deskriptif-asosiatif dan tidak menguji sebab-akibat.",
    ], numbered=True, size=10.5)


REFS = [
    "Badan Pangan Nasional, “Peta Ketahanan dan Kerentanan Pangan (FSVA) 2025,” 2025. [Daring]. Tersedia: https://fsva.badanpangan.go.id/",
    "Badan Pangan Nasional, “Indeks Ketahanan Pangan (IKP) Kabupaten/Kota 2024–2026,” 2025. [Daring]. Tersedia: https://data.badanpangan.go.id/",
    "T. K. Wijayanti, K. I. Hafsari, M. T. Al Hijrah, dan R. Kurniawan, “Implementasi algoritma K-Means pada pengelompokkan ketahanan pangan di Indonesia menurut kabupaten/kota,” Prosiding Seminar Nasional Sains Data, vol. 4, no. 1, 2024, doi: 10.33005/senada.v4i1.161.",
    "M. F. Maulana dan D. S. Priyarsono, “Pembandingan beberapa metode pengelompokan tingkat ketahanan pangan kabupaten/kota untuk peningkatan efektivitas kebijakan di Indonesia,” skripsi, IPB University, 2024.",
    "Z. R. Buleuw, R. J. Situmeang, dan D. J. Fitri, “Perbandingan metode K-Means dan Ward pada pengelompokan ketahanan pangan kabupaten/kota di Indonesia,” Algoritme, vol. 7, no. 1, 2026.",
    "M. Diarty dan A. W. Wijayanto, “Analisis aspek ketahanan pangan Indonesia dengan hard dan soft clustering, 2022,” Rekayasa, vol. 17, no. 1, 2024, doi: 10.21107/rekayasa.v17i1.21774.",
    "Y. Wangsarahardja dkk., “Segmentasi ketahanan pangan kabupaten/kota di Indonesia tahun 2025 menggunakan algoritma K-Means clustering,” 2026, preprint, doi: 10.5281/zenodo.23802975.",
    "G. N. Irawan, T. Handayani, dan I. Lewenusa, “Pengelompokan wilayah kabupaten/kota di Indonesia berdasarkan ketahanan pangan,” Jurnal Ilmu Komputer dan Sistem Informasi, vol. 14, no. 1, 2026.",
    "R. Alfarizal dkk., “Model-based approach for clustering regencies/cities in the Land of Papua based on food security indicators,” Jurnal Ilmu Pertanian Indonesia, vol. 30, no. 1, 2024, doi: 10.18343/jipi.30.1.19.",
    "I. S. Beno dkk., “Clustering for mapping food insecurity in the Land of Papua: A five-year multiyear analysis with spatial interpretation (2020–2024),” CAUCHY, vol. 11, no. 1, 2026, doi: 10.18860/cauchy.v11i1.40366.",
    "S. Nuradilla, W. Saputra, dan M. Rizal, “Regional clustering of food insecurity to support the attainment of SDG 2: Zero hunger through machine learning approaches,” ICDSOS, 2025.",
    "J. Suryadi, “Clustering ketidakcukupan konsumsi pangan per kabupaten/kota menggunakan algoritma K-Means dan Fuzzy C-Means,” Jurnal Komputer dan Informatika, vol. 19, no. 1, 2024.",
    "A. A. Naufalia dkk., “Comparison of k-Means and hierarchical clustering (Ward) methods for clustering regencies/cities based on the food security index in West Java Province,” Data Science Insights, vol. 4, no. 2, 2026.",
    "J. MacQueen, “Some methods for classification and analysis of multivariate observations,” in Proceedings of the Fifth Berkeley Symposium on Mathematical Statistics and Probability, vol. 1, 1967, pp. 281–297.",
    "S. P. Lloyd, “Least squares quantization in PCM,” IEEE Transactions on Information Theory, vol. 28, no. 2, pp. 129–137, 1982, doi: 10.1109/TIT.1982.1056489.",
    "D. Arthur dan S. Vassilvitskii, “k-means++: The advantages of careful seeding,” in Proceedings of the 18th Annual ACM-SIAM Symposium on Discrete Algorithms (SODA), 2007, pp. 1027–1035.",
    "P. J. Rousseeuw, “Silhouettes: A graphical aid to the interpretation and validation of cluster analysis,” Journal of Computational and Applied Mathematics, vol. 20, pp. 53–65, 1987, doi: 10.1016/0377-0427(87)90125-7.",
    "L. Hubert dan P. Arabie, “Comparing partitions,” Journal of Classification, vol. 2, no. 1, pp. 193–218, 1985, doi: 10.1007/BF01908075.",
    "N. X. Vinh, J. Epps, dan J. Bailey, “Information theoretic measures for clusterings comparison: Variants, properties, normalization and correction for chance,” Journal of Machine Learning Research, vol. 11, pp. 2837–2854, 2010.",
    "I. T. Jolliffe, Principal Component Analysis, 2nd ed. New York: Springer, 2002.",
    "P. Fränti dan S. Sieranoja, “How much can k-means be improved by using better initialization and repeats?,” Pattern Recognition, vol. 93, pp. 95–112, 2019, doi: 10.1016/j.patcog.2019.04.014.",
]


def build_pustaka(doc, ctx) -> None:
    h1(doc, "6.  DAFTAR PUSTAKA")
    add_par(
        doc,
        "Nomor 1–13 merupakan referensi utama yang juga tercantum pada notebook; nomor 14–21 "
        "adalah rujukan metodologis untuk algoritma dan metrik yang diimplementasikan native.",
        size=9, color=GRAY, italic=True, space_after=8,
    )
    for i, ref in enumerate(REFS, start=1):
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.alignment = 3  # justify
        pf.left_indent = Cm(0.85)
        pf.first_line_indent = Cm(-0.85)
        pf.space_before = Pt(0)
        pf.space_after = Pt(4)
        pf.line_spacing = 1.1
        r = p.add_run(f"[{i}]")
        r.bold = True
        r.font.size = Pt(10)
        r.font.color.rgb = RGBColor.from_string(NAVY)
        t = p.add_run("\t" + ref)
        t.font.size = Pt(10)
        pf.tab_stops.add_tab_stop(Cm(0.85))


def _cell_title(index: int, source: str) -> str:
    for line in source.splitlines():
        s = line.strip().lstrip("#").strip()
        if s and not s.startswith("%"):
            return s[:96]
    return "Sel kode"


def build_lampiran_a(doc, ctx) -> None:
    h1(doc, "LAMPIRAN A  —  KODE LENGKAP NOTEBOOK")
    add_par(
        doc,
        "Lampiran ini memuat seluruh sel kode dari `Notebooks/Penelitian_FSVA_KMeans_End_to_End.ipynb` "
        "tanpa perubahan, diurutkan menurut indeks sel aslinya. Sel Markdown tidak disalin karena "
        "naratifnya telah dirangkum pada Bab 1–4. Sel 3 berisi definisi lengkap kelas dan fungsi "
        "native yang juga menjadi isi `native_kmeans.py` pada Bagian 3.3.",
        size=9.8, color=DARK, space_after=6,
    )
    nb_path = BASE / "Notebooks" / "Penelitian_FSVA_KMeans_End_to_End.ipynb"
    nb = json.loads(nb_path.read_text(encoding="utf-8"))
    number = 0
    for idx, cell in enumerate(nb["cells"]):
        if cell.get("cell_type") != "code":
            continue
        source = "".join(cell.get("source", [])).rstrip("\n")
        if not source.strip():
            continue
        number += 1
        n_lines = len(source.splitlines())
        title = f"Sel {idx}  ·  {_cell_title(idx, source)}  ({n_lines} baris)"
        add_code_box(doc, title, source, font_pt=6.6)
        add_spacer(doc, 3)


def build_lampiran_b(doc, ctx) -> None:
    h1(doc, "LAMPIRAN B  —  KODE LENGKAP DEPLOYMENT")
    add_par(
        doc,
        "Lampiran ini memuat seluruh berkas deployment Streamlit revisi: antarmuka, utilitas, "
        "pelatihan ulang model native, pengujian otomatis, dan daftar dependensi. Berkas "
        "`native_kmeans.py` yang diimpor oleh deployment telah ditampilkan lengkap pada "
        "Bagian 3.3 sehingga tidak diulang di sini.",
        size=9.8, color=DARK, space_after=6,
    )
    files = [
        ("B.1", "deployment/app.py", "Antarmuka Streamlit tiga tab tanpa input data manual"),
        ("B.2", "deployment/deployment_utils.py", "Pemuatan artefak, daftar anggota klaster, tabel profil"),
        ("B.3", "deployment/train_model.py", "Pelatihan ulang model native dan ekspor artefak"),
        ("B.4", "deployment/test_deployment.py", "Empat pengujian otomatis deployment native"),
        ("B.5", "deployment/requirements.txt", "Dependensi deployment (tanpa scikit-learn)"),
    ]
    for code_no, rel, desc in files:
        path = BASE / rel
        source = path.read_text(encoding="utf-8").rstrip("\n")
        add_code_box(
            doc,
            f"Lampiran {code_no} — {rel} · {desc} ({len(source.splitlines())} baris)",
            source, font_pt=6.7,
        )
        add_spacer(doc, 3)


def build_lampiran_c(doc, ctx) -> None:
    h1(doc, "LAMPIRAN C  —  DAFTAR 514 WILAYAH PER KLASTER")
    add_par(
        doc,
        "Tabel berikut memuat seluruh 514 kabupaten/kota beserta klaster hasil training K-Means "
        "native (K = 2, seed 42). Wilayah diurutkan menurut klaster lalu jarak ke centroid "
        "klasternal sendiri (terdekat lebih dahulu). Kolom IKP, Kelompok IKP, dan Status "
        "Kerentanan berasal dari data IKP resmi dan hanya dipakai sebagai pembanding, bukan "
        "fitur clustering. Nilai jarak dihitung pada ruang 12 fitur z-score.",
        size=9.5, color=DARK, space_after=6,
    )
    daftar = ctx["labels_deploy"].sort_values(
        ["cluster", "jarak_ke_centroid_sendiri", "kode_bps"]
    ).reset_index(drop=True)
    rows = []
    for i, r in daftar.iterrows():
        rows.append([
            str(i + 1), f"`{r['kode_bps']}`", str(r["nama"]), str(r["provinsi"]), str(r["tipe"]),
            str(int(r["cluster"])), num(r["ikp"], 2), str(int(r["KELOMPOK IKP"])),
            str(r["Status Kerentanan"]), num(r["jarak_ke_centroid_sendiri"], 3),
        ])
    caption_table(doc, "Tabel C.1", "Daftar 514 kabupaten/kota menurut klaster, diurutkan menurut jarak ke centroid")
    add_table(
        doc, ["No", "Kode BPS", "Kabupaten/Kota", "Provinsi", "Tipe", "Klaster", "IKP", "Kel.", "Status IKP", "Jarak"],
        rows, [0.75, 1.3, 3.35, 3.05, 1.55, 1.15, 1.15, 0.85, 1.55, 1.3],
        align=["C", "C", "L", "L", "L", "C", "R", "C", "L", "R"], font_size=6.9,
        margins=(15, 45, 15, 45), header_size=7.0,
    )
    add_par(
        doc,
        "Keterangan: Deretan angka kecil di kolom Kode BPS adalah kode wilayah BPS empat digit; "
        "Kel. = kelompok IKP resmi (1 paling rentan hingga 6 paling tahan); Status IKP = status "
        "kerentanan resmi pada data IKP. Sumber: `deployment/data/cluster_labels_k_best.csv` dan "
        "`Notebooks/output/05_evaluasi/daftar_wilayah_per_cluster.csv`.",
        size=8, color=GRAY, italic=True, space_before=3,
    )
