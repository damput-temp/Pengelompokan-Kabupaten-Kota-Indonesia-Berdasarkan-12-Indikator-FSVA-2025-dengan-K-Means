"""Utilitas inti aplikasi deployment K-Means FSVA 2025 (versi revisi native).

Hanya menampilkan hasil klasterisasi dari data yang telah dilatih (514 kabupaten/kota),
tanpa input manual data baru dan tanpa ketergantungan pada scikit-learn.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

DEPLOY_DIR = Path(__file__).resolve().parent
MODEL_PATH = DEPLOY_DIR / "model" / "kmeans_native_model.json"
METADATA_PATH = DEPLOY_DIR / "model" / "model_metadata.json"
DATASET_PATH = DEPLOY_DIR / "data" / "dataset_2025.csv"
LABELS_PATH = DEPLOY_DIR / "data" / "cluster_labels_k_best.csv"

SHORT_LABEL = {
    "ncp": "NCP",
    "energi": "Energi",
    "prohe": "Protein hewani",
    "cbpd": "CBPD",
    "miskin": "Kemiskinan",
    "cvharga": "CV harga",
    "pou": "PoU",
    "rlsp": "Lama sekolah P",
    "tnpair": "Tanpa air bersih",
    "amanpangan": "Aman pangan",
    "pph": "PPH",
    "stunting": "Stunting",
}

ASPECT_ORDER = ["Ketersediaan", "Keterjangkauan", "Pemanfaatan"]


class AssetsError(RuntimeError):
    """Kesalahan saat memuat artefak model atau dataset hasil klasterisasi."""


def _read_csv(path: Path) -> pd.DataFrame:
    frame = pd.read_csv(path, dtype={"kode_bps": str}, encoding="utf-8-sig")
    if "kode_bps" in frame.columns:
        frame["kode_bps"] = frame["kode_bps"].astype(str).str.zfill(4)
    return frame


def load_assets() -> dict[str, Any]:
    """Muat artefak model native, metadata, dataset hasil training, dan koordinat PCA."""
    for p, label in [
        (MODEL_PATH, "Model native"),
        (METADATA_PATH, "Metadata model"),
        (DATASET_PATH, "Dataset 2025"),
        (LABELS_PATH, "Label klaster"),
    ]:
        if not p.exists():
            raise AssetsError(
                f"{label} tidak ditemukan ({p}). Jalankan: python deployment/train_model.py"
            )

    model_art = json.loads(MODEL_PATH.read_text(encoding="utf-8"))
    metadata = json.loads(METADATA_PATH.read_text(encoding="utf-8"))
    features = list(metadata["features"])

    dataset = _read_csv(DATASET_PATH)
    labels = _read_csv(LABELS_PATH)

    merge_cols = ["kode_bps", "cluster"]
    for extra_col in ["jarak_centroid_0", "jarak_centroid_1", "jarak_ke_centroid_sendiri"]:
        if extra_col in labels.columns:
            merge_cols.append(extra_col)

    merged = dataset.merge(
        labels[merge_cols],
        on="kode_bps",
        how="left",
        validate="one_to_one",
    )
    if merged["cluster"].isna().any():
        raise AssetsError("Ada wilayah tanpa label cluster.")
    merged["cluster"] = merged["cluster"].astype(int)

    # Hitung Z-score dan koordinat PCA 2D secara native
    mean = np.asarray(model_art["scaler"]["mean"], dtype=float)
    scale = np.asarray(model_art["scaler"]["scale"], dtype=float)
    Z = (merged[features].to_numpy(dtype=float) - mean) / scale

    pca_mean = np.asarray(model_art["pca"]["mean"], dtype=float)
    pca_comp = np.asarray(model_art["pca"]["components"], dtype=float)
    pca_scores = (Z - pca_mean) @ pca_comp.T

    centers_z = np.asarray(model_art["kmeans"]["cluster_centers_z"], dtype=float)
    centers_pca = (centers_z - pca_mean) @ pca_comp.T

    merged["PC1"] = pca_scores[:, 0]
    merged["PC2"] = pca_scores[:, 1]

    return {
        "model": model_art,
        "metadata": metadata,
        "features": features,
        "dataset": merged,
        "z_matrix": Z,
        "pca_scores": pca_scores,
        "centers_pca": centers_pca,
    }


def cluster_heading(cluster: int) -> str:
    if cluster == 0:
        return "Cluster 0 — Ketahanan Pangan Relatif Lebih Baik"
    return "Cluster 1 — Indikasi Kerentanan Pangan Lebih Tinggi"


def get_cluster_members(
    assets: dict[str, Any],
    cluster: int,
    provinsi: str = "Semua",
    tipe: str = "Semua",
    search: str = "",
    include_indicators: bool = False,
) -> pd.DataFrame:
    """Ambil daftar anggota untuk satu klaster tertentu dengan filter opsional."""
    df = assets["dataset"]
    sub = df.loc[df["cluster"] == int(cluster)].copy()

    if provinsi != "Semua":
        sub = sub.loc[sub["provinsi"] == provinsi]
    if tipe != "Semua":
        sub = sub.loc[sub["tipe"] == tipe]
    if search.strip():
        q = search.strip().lower()
        sub = sub.loc[
            sub["nama"].str.lower().str.contains(q, na=False)
            | sub["provinsi"].str.lower().str.contains(q, na=False)
            | sub["kode_bps"].str.contains(q, na=False)
        ]

    base_cols = [
        "kode_bps",
        "nama",
        "provinsi",
        "tipe",
        "jarak_ke_centroid_sendiri",
        "ikp",
        "KELOMPOK IKP",
        "Status Kerentanan",
    ]
    cols = [c for c in base_cols if c in sub.columns]
    if include_indicators:
        cols.extend(assets["features"])

    if "jarak_ke_centroid_sendiri" in sub.columns:
        sub = sub.sort_values("jarak_ke_centroid_sendiri", ascending=True)
    else:
        sub = sub.sort_values("kode_bps")

    return sub[cols].reset_index(drop=True)


def cluster_profile_table(assets: dict[str, Any]) -> pd.DataFrame:
    """Tabel perbandingan rata-rata nilai asli tiap indikator antar klaster & nasional."""
    metadata = assets["metadata"]
    rows = []
    for feat in assets["features"]:
        info = metadata["indikator"][feat]
        c0 = float(metadata["centroid_raw"]["0"][feat])
        c1 = float(metadata["centroid_raw"]["1"][feat])
        nat = float(metadata["profil_rata_rata_nasional"][feat])
        rows.append({
            "Aspek": info["aspek"],
            "Indikator": SHORT_LABEL[feat],
            "Kode": feat,
            "Satuan": info["satuan"],
            "Arah": info["arah"],
            "Cluster 0 (n=422)": c0,
            "Cluster 1 (n=92)": c1,
            "Rata-rata Nasional": nat,
            "Z-Score C0": float(metadata["centroid_zscore"]["0"][feat]),
            "Z-Score C1": float(metadata["centroid_zscore"]["1"][feat]),
        })
    return pd.DataFrame(rows)
