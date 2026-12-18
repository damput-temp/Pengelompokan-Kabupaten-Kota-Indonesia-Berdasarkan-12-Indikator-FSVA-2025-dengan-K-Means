"""Aplikasi Streamlit Deployment K-Means FSVA 2025 (Versi Revisi Native).

Menampilkan hasil klasterisasi data pelatihan (514 kabupaten/kota) beserta daftar
anggota tiap klaster, profil indikator, dan evaluasi model — tanpa input manual.

Jalankan dari folder Final_Revisi_KMeans_FSVA_2025:
    streamlit run deployment/app.py
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

from deployment_utils import (
    SHORT_LABEL,
    AssetsError,
    cluster_heading,
    cluster_profile_table,
    get_cluster_members,
    load_assets,
)

st.set_page_config(
    page_title="K-Means FSVA 2025 — Hasil Klasterisasi",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_resource(show_spinner="Memuat artefak model native...")
def get_assets():
    return load_assets()


def render_sidebar(assets: dict) -> None:
    metadata = assets["metadata"]
    metrics = metadata["metrik"]
    sizes = metadata["cluster_sizes"]

    with st.sidebar:
        st.header("Ringkasan Model Native")
        st.markdown(
            f"**{metadata['judul']}**\n\n"
            f"Periode **FSVA {metadata['periode']}** · {metadata['unit_analisis']}"
        )
        st.info(f"Metode: **{metadata['implementasi']}**")
        st.metric("Jumlah Klaster (K)", metadata["k"])
        st.metric("Silhouette Score", f"{metrics['silhouette']:.4f}")
        st.metric("WCSS (Inertia)", f"{metrics['wcss']:.2f}")

        st.markdown("**Ukuran Klaster Hasil Training**")
        for cid, size in sizes.items():
            st.markdown(f"- **Cluster {cid}**: {size} wilayah ({size / 514 * 100:.1f}%)")

        st.divider()
        st.warning(
            "Dashboard ini hanya menampilkan hasil klasterisasi K-Means dari data "
            "pelatihan (514 wilayah) tanpa menerima input data baru. Hasil klaster "
            "bersifat deskriptif dan bukan pengganti klasifikasi resmi IKP."
        )
        st.caption(
            f"Penulis: {metadata['penulis']} ({metadata['nim']}) · "
            f"Seed {metadata['seed']} · n_init {metadata['n_init']} · {metadata['init']}"
        )


def render_member_tab(assets: dict) -> None:
    st.subheader("Daftar Anggota Setiap Klaster (514 Kabupaten/Kota)")
    st.caption(
        "Pilih klaster di bawah ini untuk melihat seluruh wilayah anggota hasil klasterisasi "
        "K-Means, diurutkan berdasarkan kedekatan ke centroid masing-masing klaster."
    )

    df = assets["dataset"]
    col_f1, col_f2, col_f3, col_f4 = st.columns([1.2, 1.2, 1.5, 1.1])
    with col_f1:
        prov_list = ["Semua"] + sorted(df["provinsi"].dropna().unique().tolist())
        sel_prov = st.selectbox("Filter Provinsi", prov_list, key="filter_prov")
    with col_f2:
        sel_tipe = st.selectbox("Filter Tipe Wilayah", ["Semua", "Kabupaten", "Kota"], key="filter_tipe")
    with col_f3:
        search_q = st.text_input("Cari Nama Wilayah / Kode BPS", "", placeholder="Contoh: Banyuwangi, 3510...", key="search_q")
    with col_f4:
        show_ind = st.checkbox("Tampilkan 12 indikator", value=False, key="show_ind")

    subtab_c0, subtab_c1 = st.tabs([
        f"Cluster 0 ({assets['metadata']['cluster_sizes']['0']} wilayah)",
        f"Cluster 1 ({assets['metadata']['cluster_sizes']['1']} wilayah)",
    ])

    for cid, container in [(0, subtab_c0), (1, subtab_c1)]:
        with container:
            st.markdown(f"#### {cluster_heading(cid)}")
            members = get_cluster_members(
                assets,
                cluster=cid,
                provinsi=sel_prov,
                tipe=sel_tipe,
                search=search_q,
                include_indicators=show_ind,
            )

            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Jumlah Terfilter", f"{len(members)} wilayah")
            kab_cnt = int((members["tipe"] == "Kabupaten").sum()) if not members.empty else 0
            kota_cnt = int((members["tipe"] == "Kota").sum()) if not members.empty else 0
            m2.metric("Kabupaten / Kota", f"{kab_cnt} / {kota_cnt}")
            avg_ikp = f"{members['ikp'].mean():.2f}" if not members.empty else "-"
            m3.metric("Rata-rata IKP", avg_ikp)
            prov_cnt = members["provinsi"].nunique() if not members.empty else 0
            m4.metric("Cakupan Provinsi", f"{prov_cnt} provinsi")

            rename_map = {
                "kode_bps": "Kode BPS",
                "nama": "Kabupaten/Kota",
                "provinsi": "Provinsi",
                "tipe": "Tipe",
                "jarak_ke_centroid_sendiri": "Jarak ke Centroid",
                "ikp": "Skor IKP",
                "KELOMPOK IKP": "Kelompok IKP",
                "Status Kerentanan": "Status IKP",
            }
            display_df = members.rename(columns=rename_map)
            st.dataframe(display_df, use_container_width=True, height=420)

            csv_bytes = display_df.to_csv(index=False).encode("utf-8-sig")
            st.download_button(
                label=f"Unduh Daftar Anggota Cluster {cid} (CSV)",
                data=csv_bytes,
                file_name=f"anggota_cluster_{cid}_fsva_2025.csv",
                mime="text/csv",
                key=f"dl_c{cid}",
            )


def render_profile_tab(assets: dict) -> None:
    st.subheader("Profil Rata-Rata Indikator & Faktor Pembeda Klaster")
    profile_df = cluster_profile_table(assets)

    st.markdown("**Perbandingan Rata-Rata Nilai Asli (12 Indikator)**")
    show_cols = [
        "Aspek", "Indikator", "Satuan", "Arah",
        "Cluster 0 (n=422)", "Cluster 1 (n=92)", "Rata-rata Nasional",
    ]
    st.dataframe(
        profile_df[show_cols].style.format({
            "Cluster 0 (n=422)": "{:.2f}",
            "Cluster 1 (n=92)": "{:.2f}",
            "Rata-rata Nasional": "{:.2f}",
        }),
        width="stretch",
        height=460,
    )

    col_left, col_right = st.columns([1.2, 1])
    with col_left:
        st.markdown("**Profil Centroid pada Ruang Z-Score**")
        fig, ax = plt.subplots(figsize=(7.4, 5.6))
        y = np.arange(len(profile_df))
        h = 0.36
        ax.barh(y - h / 2, profile_df["Z-Score C0"], height=h, label="Cluster 0 (n=422)", color="#2b6cb0")
        ax.barh(y + h / 2, profile_df["Z-Score C1"], height=h, label="Cluster 1 (n=92)", color="#dd6b20")
        ax.axvline(0, color="#4a5568", linewidth=0.9, linestyle="--")
        ax.set_yticks(y)
        ax.set_yticklabels(profile_df["Indikator"])
        ax.invert_yaxis()
        ax.set_xlabel("Nilai Z-Score Centroid")
        ax.set_title("Perbandingan Centroid Klaster (Z-Score)")
        ax.legend(loc="lower right")
        ax.grid(axis="x", alpha=0.3)
        fig.tight_layout()
        st.pyplot(fig, width="stretch")
        plt.close(fig)

    with col_right:
        st.markdown("**Daya Pembeda Indikator ($\\eta^2$ / Eta-Squared)**")
        diff_df = pd.DataFrame(assets["metadata"]["indikator_pembeda"])
        diff_df["Indikator"] = diff_df["indikator"].map(SHORT_LABEL)
        diff_df["Eta-Squared"] = diff_df["eta_squared_cluster"]
        st.dataframe(
            diff_df[["indikator", "Indikator", "Eta-Squared"]].style.format({"Eta-Squared": "{:.4f}"}),
            width="stretch",
        )
        st.caption(
            "Eta-squared mengukur proporsi variasi indikator yang berkaitan dengan "
            "pemisahan klaster; bukan bukti kausalitas."
        )


def render_eval_tab(assets: dict) -> None:
    st.subheader("Visualisasi PCA 2D, Evaluasi K, dan Kesesuaian dengan IKP")
    df = assets["dataset"]
    meta = assets["metadata"]
    model_art = assets["model"]
    var_ratio = model_art["pca"]["explained_variance_ratio"]

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Proyeksi PCA 2D Hasil Klasterisasi (514 Wilayah)**")
        fig, ax = plt.subplots(figsize=(6.8, 5))
        colors = {0: "#2b6cb0", 1: "#dd6b20"}
        for cid in [0, 1]:
            sub = df.loc[df["cluster"] == cid]
            ax.scatter(
                sub["PC1"], sub["PC2"],
                s=22, alpha=0.7, color=colors[cid],
                label=f"Cluster {cid} (n={len(sub)})",
            )
        centers_pca = assets["centers_pca"]
        ax.scatter(
            centers_pca[:, 0], centers_pca[:, 1],
            s=180, marker="X", color="#1a202c", edgecolor="white", linewidth=1.2,
            label="Centroid Klaster", zorder=5,
        )
        ax.set_xlabel(f"PC1 ({var_ratio[0] * 100:.1f}% varians)")
        ax.set_ylabel(f"PC2 ({var_ratio[1] * 100:.1f}% varians)")
        ax.set_title("Sebaran 514 Kabupaten/Kota pada Ruang PCA 2D")
        ax.legend()
        ax.grid(alpha=0.25)
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

    with c2:
        st.markdown("**Evaluasi Jumlah Klaster (K = 2..10)**")
        k_df = pd.DataFrame(meta["k_evaluation"])
        fig, ax1 = plt.subplots(figsize=(6.8, 5))
        ax1.plot(k_df["k"], k_df["wcss"], marker="o", color="#2b6cb0", label="WCSS (Elbow)")
        ax1.set_xlabel("Jumlah Klaster (K)")
        ax1.set_ylabel("WCSS", color="#2b6cb0")
        ax1.tick_params(axis="y", labelcolor="#2b6cb0")
        ax1.grid(alpha=0.25)

        ax2 = ax1.twinx()
        ax2.plot(k_df["k"], k_df["silhouette"], marker="s", color="#dd6b20", label="Silhouette Score")
        ax2.set_ylabel("Silhouette Score", color="#dd6b20")
        ax2.tick_params(axis="y", labelcolor="#dd6b20")
        ax1.set_title("Kurva WCSS & Silhouette Score (Native K-Means)")
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

    st.markdown("**Tabulasi Silang Klaster K-Means vs Kelompok IKP Resmi (1–6)**")
    ctab = pd.crosstab(df["cluster"], df["KELOMPOK IKP"], margins=True, margins_name="Total")
    ctab.index = [f"Cluster {i}" if i != "Total" else "Total" for i in ctab.index]
    st.dataframe(ctab, use_container_width=True)

    m = meta["metrik"]
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("ARI (6 Kelompok IKP)", f"{m['ari_enam_kelompok_ikp']:.4f}")
    k2.metric("NMI (6 Kelompok IKP)", f"{m['nmi_enam_kelompok_ikp']:.4f}")
    k3.metric("ARI (Rentan vs Tidak Rentan)", f"{m['ari_biner_kerentanan']:.4f}")
    k4.metric("NMI (Rentan vs Tidak Rentan)", f"{m['nmi_biner_kerentanan']:.4f}")


def main() -> None:
    try:
        assets = get_assets()
    except AssetsError as exc:
        st.error(str(exc))
        st.stop()

    render_sidebar(assets)
    st.title("Hasil Klasterisasi Ketahanan Pangan Kabupaten/Kota (FSVA 2025)")
    st.markdown(
        "Dashboard ini menyajikan hasil pengelompokan **514 kabupaten/kota di Indonesia** "
        "berdasarkan **12 indikator FSVA 2025** menggunakan algoritma **K-Means Native** "
        "(Python + NumPy tanpa `scikit-learn`)."
    )

    tab1, tab2, tab3 = st.tabs([
        "Daftar Anggota Klaster",
        "Profil & Indikator Pembeda",
        "Visualisasi & Evaluasi",
    ])

    with tab1:
        render_member_tab(assets)
    with tab2:
        render_profile_tab(assets)
    with tab3:
        render_eval_tab(assets)


if __name__ == "__main__":
    main()
