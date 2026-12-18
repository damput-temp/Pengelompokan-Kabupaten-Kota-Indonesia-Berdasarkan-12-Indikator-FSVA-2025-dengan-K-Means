"""Pemuatan konteks data untuk pembangun laporan (semua angka dari artefak nyata)."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent.parent
OUT = BASE / "Notebooks" / "output"


def num(value, nd=3):
    return f"{float(value):.{nd}f}".replace(".", ",")


def numk(value, nd=0):
    s = f"{float(value):,.{nd}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def load_context() -> dict:
    meta = json.loads((OUT / "06_artefak" / "model_metadata.json").read_text(encoding="utf-8"))
    deploy_meta = json.loads((BASE / "deployment" / "model" / "model_metadata.json").read_text(encoding="utf-8"))
    native_model = json.loads((OUT / "06_artefak" / "model_kmeans_fsva2025_native.json").read_text(encoding="utf-8"))
    deploy_model = json.loads((BASE / "deployment" / "model" / "kmeans_native_model.json").read_text(encoding="utf-8"))

    dataset = pd.read_csv(BASE / "data" / "dataset_2025.csv", dtype={"kode_bps": str})
    dataset["kode_bps"] = dataset["kode_bps"].str.zfill(4)
    metrics = pd.read_csv(OUT / "04_kmeans" / "kmeans_metrics.csv")
    profile = pd.read_csv(OUT / "05_evaluasi" / "cluster_centroid_mean.csv")
    median = pd.read_csv(OUT / "05_evaluasi" / "cluster_centroid_median.csv")
    eta = pd.read_csv(OUT / "05_evaluasi" / "indikator_pembeda.csv")
    crosstab6 = pd.read_csv(OUT / "05_evaluasi" / "crosstab_cluster_kelompok_ikp.csv", index_col=0)
    crosstab_bin = pd.read_csv(OUT / "05_evaluasi" / "crosstab_cluster_rentan.csv", index_col=0)
    komposisi_tipe = pd.read_csv(OUT / "05_evaluasi" / "cluster_komposisi_tipe.csv", index_col=0)
    komposisi_prov = pd.read_csv(OUT / "05_evaluasi" / "cluster_komposisi_provinsi.csv")
    outlier_summary = pd.read_csv(OUT / "02_audit" / "outlier_summary.csv")
    outlier_detail = pd.read_csv(OUT / "02_audit" / "outlier_detail.csv")
    scaler_2025 = pd.read_csv(OUT / "03_preprocessing" / "scaler_params_2025.csv")
    scaler_2024 = pd.read_csv(OUT / "03_preprocessing" / "scaler_params_2024.csv")
    daftar = pd.read_csv(OUT / "05_evaluasi" / "daftar_wilayah_per_cluster.csv", dtype={"kode_bps": str})
    daftar["kode_bps"] = daftar["kode_bps"].str.zfill(4)
    labels_deploy = pd.read_csv(BASE / "deployment" / "data" / "cluster_labels_k_best.csv", dtype={"kode_bps": str})
    labels_deploy["kode_bps"] = labels_deploy["kode_bps"].str.zfill(4)

    features = meta["features"]
    fitur = deploy_meta["indikator"]
    short_labels = {
        "ncp": "NCP", "energi": "Energi", "prohe": "Protein hewani", "cbpd": "CBPD",
        "miskin": "Kemiskinan", "cvharga": "CV harga pangan", "pou": "PoU",
        "rlsp": "Lama sekolah perempuan", "tnpair": "Tanpa air bersih",
        "amanpangan": "Keamanan pangan", "pph": "PPH", "stunting": "Stunting",
    }
    short_ind = {
        "ncp": "Rasio konsumsi normatif (NCP)",
        "energi": "Ketersediaan energi",
        "prohe": "Protein hewani",
        "cbpd": "Cadangan beras pemerintah daerah (CBPD)",
        "miskin": "Kemiskinan",
        "cvharga": "CV harga pangan",
        "pou": "Prevalence of Undernourishment (PoU)",
        "rlsp": "Lama sekolah perempuan",
        "tnpair": "Rumah tangga tanpa air bersih",
        "amanpangan": "Keamanan pangan",
        "pph": "Pola Pangan Harapan (PPH)",
        "stunting": "Stunting",
    }

    descriptive = dataset[features].agg(["mean", "std", "min", "median", "max"]).T
    descriptive["skew"] = dataset[features].skew()
    national_mean = dataset[features].mean().to_dict()

    # Rasio varians PCA dua komponen dihitung ulang dengan PCANative pada data z-score.
    import sys
    sys.path.insert(0, str(BASE))
    from native_kmeans import PCANative

    zscore = pd.read_csv(OUT / "03_preprocessing" / "dataset_2025_zscore.csv")
    zcols = [f"z_{f}" for f in features]
    pca_native = PCANative(n_components=2).fit(zscore[zcols].to_numpy())

    return {
        "meta": meta,
        "deploy_meta": deploy_meta,
        "native_model": native_model,
        "deploy_model": deploy_model,
        "dataset": dataset,
        "metrics": metrics,
        "profile": profile.set_index("indikator"),
        "median": median.set_index("indikator"),
        "eta": eta.set_index("indikator")["eta_squared_cluster"],
        "crosstab6": crosstab6,
        "crosstab_bin": crosstab_bin,
        "komposisi_tipe": komposisi_tipe,
        "komposisi_prov": komposisi_prov,
        "outlier_summary": outlier_summary,
        "outlier_detail": outlier_detail,
        "scaler_2025": scaler_2025,
        "scaler_2024": scaler_2024,
        "daftar": daftar,
        "labels_deploy": labels_deploy,
        "features": features,
        "fitur": fitur,
        "short_labels": short_labels,
        "short_ind": short_ind,
        "descriptive": descriptive,
        "national_mean": national_mean,
        "pca_var": pca_native.explained_variance_ratio_,
        "row2": metrics[metrics["K"] == 2].iloc[0],
        "label_num": num,
        "label_numk": numk,
    }
