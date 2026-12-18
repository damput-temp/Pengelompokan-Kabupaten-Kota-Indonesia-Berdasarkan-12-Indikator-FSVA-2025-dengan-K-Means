# Revisi Final Proyek K-Means FSVA 2025 (Implementasi Native)

Folder ini berisi artefak final hasil revisi pasca ujian lisan untuk mata kuliah **Sistem Pendukung Keputusan & Karya Tulis Ilmiah**:

- **`native_kmeans.py`**: Implementasi 100% native (Python + NumPy, tanpa `scikit-learn`) untuk `StandardScalerNative`, `KMeansNative` (`k-means++` + Lloyd), `PCANative`, `silhouette_score_native`, `adjusted_rand_score_native`, dan `normalized_mutual_info_score_native`.
- **`Notebooks/Penelitian_FSVA_KMeans_End_to_End.ipynb`**: Notebook end-to-end versi native (33 sel, 19/19 pemeriksaan lulus) beserta seluruh output di `Notebooks/output/`.
- **`deployment/`**: Aplikasi Streamlit (`app.py`, `deployment_utils.py`, `train_model.py`, `test_deployment.py`, `requirements.txt`) yang **hanya menampilkan hasil klasterisasi data latih (514 kabupaten/kota)** beserta **daftar anggota tiap klaster**, tanpa input data baru.
- **`Laporan_Revisi_KMeans_FSVA_2025.docx`** & **`Laporan_Revisi_KMeans_FSVA_2025.pdf`**: Laporan lengkap (Cover, Daftar Isi, 6 bagian utama sesuai ketentuan dosen, serta Lampiran A kode notebook, Lampiran B kode deployment, dan Lampiran C daftar 514 wilayah per klaster).
- **`tools/`**: Skrip pembangun laporan (`build_report.py`, `docx_helpers.py`, `report_sections.py`, `report_appendices.py`, `render_pdf.ps1`).

## 1. Menjalankan Deployment Secara Lokal
```bash
cd Final_Revisi_KMeans_FSVA_2025
pip install -r deployment/requirements.txt
python deployment/train_model.py
python deployment/test_deployment.py
streamlit run deployment/app.py
```

## 2. Langkah Unggah ke Google Colab
1. Buka [Google Colab](https://colab.research.google.com/) → **File → Upload notebook** → pilih `Notebooks/Penelitian_FSVA_KMeans_End_to_End.ipynb`.
2. Di panel **Files** (ikon folder di sebelah kiri Colab), unggah 2 berkas data dari folder `data/`:
   - `data/dataset_2025.csv`
   - `data/fsva_2024_514.csv`
3. Jalankan **Runtime → Run all** untuk memverifikasi seluruh sel berjalan tanpa error.
4. Klik tombol **Share** (kanan atas) → ubah akses ke **Anyone with the link (Viewer)** → salin tautannya untuk ditempel ke laporan (Bagian 3).

## 3. Langkah Push ke GitHub
Jalankan perintah berikut dari dalam folder `Final_Revisi_KMeans_FSVA_2025`:
```bash
git init
git add .
git commit -m "Final revisi: K-Means native tanpa scikit-learn dan deployment daftar anggota klaster"
git branch -M main
git remote add origin https://github.com/<USERNAME_GITHUB>/<NAMA_REPO>.git
git push -u origin main
```

## 4. Regenerasi PDF Setelah Menambahkan Tautan Colab/GitHub
1. Buka `Laporan_Revisi_KMeans_FSVA_2025.docx` di Microsoft Word (atau ubah placeholder di `tools/report_sections.py` lalu jalankan `python tools/build_report.py`).
2. Simpan/ekspor ulang ke PDF atau jalankan `powershell -ExecutionPolicy Bypass -File tools/render_pdf.ps1`.
