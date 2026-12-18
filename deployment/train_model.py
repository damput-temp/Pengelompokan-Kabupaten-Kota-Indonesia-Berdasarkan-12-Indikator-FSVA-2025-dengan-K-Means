"""Pelatihan model K-Means native (tanpa scikit-learn) untuk deployment FSVA 2025.

Jalankan dari folder Final_Revisi_KMeans_FSVA_2025:
    python deployment/train_model.py
"""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

import numpy as np
import pandas as pd

DEPLOY_DIR = Path(__file__).resolve().parent
FINAL_DIR = DEPLOY_DIR.parent
if str(FINAL_DIR) not in sys.path:
    sys.path.insert(0, str(FINAL_DIR))

from native_kmeans import (  # noqa: E402
    KMeansNative,
    PCANative,
    StandardScalerNative,
    adjusted_rand_score_native,
    normalized_mutual_info_score_native,
    silhouette_score_native,
)

DATA_SRC = FINAL_DIR / "data" / "dataset_2025.csv"
DEPLOY_DATA_DIR = DEPLOY_DIR / "data"
MODEL_DIR = DEPLOY_DIR / "model"

DEPLOY_DATA_DIR.mkdir(parents=True, exist_ok=True)
MODEL_DIR.mkdir(parents=True, exist_ok=True)

FEATURES = [
    "ncp", "energi", "prohe", "cbpd", "miskin", "cvharga",
    "pou", "rlsp", "tnpair", "amanpangan", "pph", "stunting",
]

INDIKATOR_INFO = {
    "ncp": {"nama": "Rasio konsumsi normatif terhadap ketersediaan pangan", "satuan": "rasio", "arah": "rendah lebih baik", "aspek": "Ketersediaan"},
    "energi": {"nama": "Rasio ketersediaan energi per kapita per hari", "satuan": "%", "arah": "tinggi lebih baik", "aspek": "Ketersediaan"},
    "prohe": {"nama": "Rasio ketersediaan protein hewani per kapita per hari", "satuan": "%", "arah": "tinggi lebih baik", "aspek": "Ketersediaan"},
    "cbpd": {"nama": "Rasio pemenuhan Cadangan Beras Pemerintah Daerah", "satuan": "%", "arah": "tinggi lebih baik", "aspek": "Ketersediaan"},
    "miskin": {"nama": "Persentase penduduk di bawah garis kemiskinan", "satuan": "%", "arah": "rendah lebih baik", "aspek": "Keterjangkauan"},
    "cvharga": {"nama": "Koefisien variasi harga pangan", "satuan": "%", "arah": "rendah lebih baik", "aspek": "Keterjangkauan"},
    "pou": {"nama": "Prevalence of Undernourishment (PoU)", "satuan": "%", "arah": "rendah lebih baik", "aspek": "Keterjangkauan"},
    "rlsp": {"nama": "Rata-rata lama sekolah perempuan usia >15 tahun", "satuan": "tahun", "arah": "tinggi lebih baik", "aspek": "Pemanfaatan"},
    "tnpair": {"nama": "Rumah tangga tanpa akses air bersih", "satuan": "%", "arah": "rendah lebih baik", "aspek": "Pemanfaatan"},
    "amanpangan": {"nama": "Persentase skor keamanan pangan", "satuan": "%", "arah": "tinggi lebih baik", "aspek": "Pemanfaatan"},
    "pph": {"nama": "Skor Pola Pangan Harapan (PPH)", "satuan": "skor", "arah": "tinggi lebih baik", "aspek": "Pemanfaatan"},
    "stunting": {"nama": "Prevalensi balita stunting", "satuan": "%", "arah": "rendah lebih baik", "aspek": "Pemanfaatan"},
}

K = 2
SEED = 42
N_INIT = 50
MAX_ITER = 300


def main() -> None:
    if not DATA_SRC.exists():
        raise FileNotFoundError(f"Dataset tidak ditemukan: {DATA_SRC}")

    data = pd.read_csv(DATA_SRC, dtype={"kode_bps": str}, encoding="utf-8-sig")
    data["kode_bps"] = data["kode_bps"].astype(str).str.zfill(4)

    if len(data) != 514:
        raise ValueError(f"Jumlah baris harus 514, ditemukan {len(data)}")
    if data[FEATURES].isna().sum().sum() != 0:
        raise ValueError("Terdapat nilai missing pada fitur")

    X = data[FEATURES].to_numpy(dtype=float)
    scaler = StandardScalerNative()
    Z = scaler.fit_transform(X)

    # Evaluasi K=2..10 untuk kurva Elbow & Silhouette pada dashboard
    k_metrics = []
    for k_cand in range(2, 11):
        km_cand = KMeansNative(n_clusters=k_cand, init="k-means++", n_init=N_INIT, max_iter=MAX_ITER, random_state=SEED)
        lbl_cand = km_cand.fit_predict(Z)
        k_metrics.append({
            "k": k_cand,
            "wcss": float(km_cand.inertia_),
            "silhouette": float(silhouette_score_native(Z, lbl_cand)),
        })

    # Model final K=2
    kmeans = KMeansNative(n_clusters=K, init="k-means++", n_init=N_INIT, max_iter=MAX_ITER, random_state=SEED)
    labels = kmeans.fit_predict(Z)

    # Konsistensi penomoran: Cluster 0 = kelompok mayoritas (422 wilayah), Cluster 1 = kelompok rentan (92 wilayah)
    counts = np.bincount(labels)
    if counts[0] < counts[1]:
        labels = 1 - labels
        kmeans.cluster_centers_ = kmeans.cluster_centers_[[1, 0]]
        kmeans.labels_ = labels

    distances = kmeans.transform(Z)
    pca = PCANative(n_components=2).fit(Z)

    silhouette = float(silhouette_score_native(Z, labels))
    wcss = float(kmeans.inertia_)

    ikp_groups = data["KELOMPOK IKP"].to_numpy()
    vulnerable = np.where(np.isin(ikp_groups, [1, 2, 3]), 1, 0)
    ari_six = float(adjusted_rand_score_native(labels, ikp_groups))
    nmi_six = float(normalized_mutual_info_score_native(labels, ikp_groups))
    ari_binary = float(adjusted_rand_score_native(labels, vulnerable))
    nmi_binary = float(normalized_mutual_info_score_native(labels, vulnerable))

    # Profil & eta-squared
    profile = data.assign(cluster=labels).groupby("cluster")[FEATURES].mean()
    overall_mean = data[FEATURES].mean()

    differentiation = []
    for feature in FEATURES:
        groups = [data.loc[labels == c, feature].to_numpy() for c in sorted(set(labels))]
        grand_mean = float(data[feature].mean())
        between_ss = sum(len(g) * (float(np.mean(g)) - grand_mean) ** 2 for g in groups)
        total_ss = float(((data[feature] - grand_mean) ** 2).sum())
        eta_sq = float(between_ss / total_ss) if total_ss > 0 else 0.0
        differentiation.append({"indikator": feature, "eta_squared_cluster": eta_sq})
    differentiation.sort(key=lambda r: r["eta_squared_cluster"], reverse=True)

    cluster_sizes = {str(c): int((labels == c).sum()) for c in sorted(set(labels))}

    # Simpan dataset & label hasil klaster ke deployment/data
    shutil.copy2(DATA_SRC, DEPLOY_DATA_DIR / "dataset_2025.csv")
    labels_df = data[["kode_bps", "nama", "provinsi", "tipe", "ikp", "KELOMPOK IKP", "PERINGKAT KAB/KOTA", "Status Kerentanan"]].copy()
    labels_df.insert(4, "cluster", labels)
    labels_df["jarak_centroid_0"] = distances[:, 0]
    labels_df["jarak_centroid_1"] = distances[:, 1]
    labels_df["jarak_ke_centroid_sendiri"] = distances[np.arange(len(data)), labels]
    labels_df.to_csv(DEPLOY_DATA_DIR / "cluster_labels_k_best.csv", index=False, encoding="utf-8-sig")

    # Simpan model native JSON
    model_artifact = {
        "implementasi": "Python + NumPy Native (tanpa scikit-learn)",
        "features": FEATURES,
        "k": K,
        "seed": SEED,
        "n_init": N_INIT,
        "max_iter": MAX_ITER,
        "scaler": {
            "mean": scaler.mean_.tolist(),
            "scale": scaler.scale_.tolist(),
        },
        "kmeans": {
            "cluster_centers_z": kmeans.cluster_centers_.tolist(),
            "inertia": wcss,
            "n_iter": int(kmeans.n_iter_),
        },
        "pca": {
            "mean": pca.mean_.tolist(),
            "components": pca.components_.tolist(),
            "explained_variance_ratio": pca.explained_variance_ratio_.tolist(),
        },
    }
    (MODEL_DIR / "kmeans_native_model.json").write_text(
        json.dumps(model_artifact, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    metadata = {
        "judul": "Pengelompokan Kabupaten/Kota di Indonesia Berdasarkan Indikator Ketahanan Pangan Menggunakan Algoritma K-Means (Native)",
        "penulis": "Danil Amrulloh",
        "nim": "362458302131",
        "unit_analisis": "514 kabupaten/kota di 38 provinsi",
        "periode": 2025,
        "implementasi": "Native Python + NumPy (tanpa scikit-learn)",
        "features": FEATURES,
        "indikator": INDIKATOR_INFO,
        "k": K,
        "seed": SEED,
        "n_init": N_INIT,
        "max_iter": MAX_ITER,
        "init": "k-means++",
        "cluster_sizes": cluster_sizes,
        "metrik": {
            "silhouette": silhouette,
            "wcss": wcss,
            "ari_enam_kelompok_ikp": ari_six,
            "nmi_enam_kelompok_ikp": nmi_six,
            "ari_biner_kerentanan": ari_binary,
            "nmi_biner_kerentanan": nmi_binary,
        },
        "k_evaluation": k_metrics,
        "centroid_raw": {
            str(c): {f: float(profile.loc[c, f]) for f in FEATURES}
            for c in sorted(profile.index)
        },
        "centroid_zscore": {
            str(c): {f: float(kmeans.cluster_centers_[c, i]) for i, f in enumerate(FEATURES)}
            for c in range(K)
        },
        "profil_rata_rata_nasional": {f: float(overall_mean[f]) for f in FEATURES},
        "indikator_pembeda": differentiation,
    }
    (MODEL_DIR / "model_metadata.json").write_text(
        json.dumps(metadata, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    print("Pelatihan model native selesai.")
    print(f"Ukuran cluster : {cluster_sizes}")
    print(f"Silhouette     : {silhouette:.6f}")
    print(f"WCSS           : {wcss:.4f}")


if __name__ == "__main__":
    main()
