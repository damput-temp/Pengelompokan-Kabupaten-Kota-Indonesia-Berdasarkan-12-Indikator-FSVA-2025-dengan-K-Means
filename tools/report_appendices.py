"""Pembangun Lampiran A (Kode Notebook), Lampiran B (Kode Deployment), dan Lampiran C (514 Wilayah)."""

from __future__ import annotations

from pathlib import Path
import nbformat
import pandas as pd
from docx import Document

from docx_helpers import add_code_block, add_para, add_styled_table


def build_appendices(doc: Document, final_dir: Path) -> None:
    doc.add_page_break()
    # =========================================================================
    # LAMPIRAN A: KODE LENGKAP NOTEBOOK
    # =========================================================================
    doc.add_heading("Lampiran A. Kode Lengkap Notebook (.ipynb)", level=1)
    add_para(
        doc,
        "Lampiran ini memuat seluruh sel kode pada berkas Notebooks/Penelitian_FSVA_KMeans_End_to_End.ipynb "
        "yang telah dieksekusi secara penuh tanpa dependensi scikit-learn."
    )

    nb = nbformat.read(final_dir / "Notebooks" / "Penelitian_FSVA_KMeans_End_to_End.ipynb", as_version=4)
    code_idx = 0
    for idx, cell in enumerate(nb.cells):
        if cell.cell_type == "code" and cell.source.strip():
            code_idx += 1
            add_code_block(doc, f"Sel Kode #{code_idx} (Index Notebook {idx})", cell.source)

    # =========================================================================
    # LAMPIRAN B: KODE LENGKAP MODUL NATIVE & DEPLOYMENT
    # =========================================================================
    doc.add_page_break()
    doc.add_heading("Lampiran B. Kode Lengkap Modul Native & Deployment", level=1)
    files_to_include = [
        ("B.1 native_kmeans.py", final_dir / "native_kmeans.py"),
        ("B.2 deployment/train_model.py", final_dir / "deployment" / "train_model.py"),
        ("B.3 deployment/deployment_utils.py", final_dir / "deployment" / "deployment_utils.py"),
        ("B.4 deployment/app.py", final_dir / "deployment" / "app.py"),
        ("B.5 deployment/test_deployment.py", final_dir / "deployment" / "test_deployment.py"),
        ("B.6 deployment/requirements.txt", final_dir / "deployment" / "requirements.txt"),
    ]
    for title, fpath in files_to_include:
        add_code_block(doc, title, fpath.read_text(encoding="utf-8"))

    # =========================================================================
    # LAMPIRAN C: DAFTAR LENGKAP 514 WILAYAH ANGGOTA KLASTER
    # =========================================================================
    doc.add_page_break()
    doc.add_heading("Lampiran C. Daftar Lengkap 514 Kabupaten/Kota Anggota Klaster", level=1)
    csv_path = final_dir / "Notebooks" / "output" / "05_evaluasi" / "daftar_wilayah_per_cluster.csv"
    df = pd.read_csv(csv_path, dtype={"kode_bps": str}, encoding="utf-8-sig")
    df["kode_bps"] = df["kode_bps"].astype(str).str.zfill(4)

    for cid in [0, 1]:
        sub = df.loc[df["cluster"] == cid].sort_values(["provinsi", "kode_bps"]).reset_index(drop=True)
        doc.add_heading(f"C.{cid + 1} Anggota Cluster {cid} ({len(sub)} Wilayah)", level=2)
        rows = []
        for i, r in sub.iterrows():
            rows.append([
                str(i + 1),
                str(r["kode_bps"]),
                str(r["nama"]),
                str(r["provinsi"]),
                str(r["tipe"]),
                f"{float(r['ikp']):.2f}",
                str(int(r["KELOMPOK IKP"])),
            ])
        add_styled_table(
            doc,
            ["No", "Kode", "Kabupaten/Kota", "Provinsi", "Tipe", "IKP", "Kel."],
            rows,
            col_widths_cm=[1.0, 1.3, 4.8, 3.8, 2.0, 1.5, 1.4],
            right_align_cols={0, 5, 6},
            font_size_pt=7.5,
        )
