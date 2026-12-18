"""Membuat diagram alur penelitian revisi (termasuk tahap deployment tanpa input manual)."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

OUT = Path(r"D:\Tugas Akhir Pak Lutfi\Final_Revisi_KMeans_FSVA_2025\assets\alur_penelitian_revisi.png")

fig, ax = plt.subplots(figsize=(9.4, 11.8), dpi=170)
ax.set_xlim(0, 100)
ax.set_ylim(0, 101)
ax.axis("off")

boxes = [
    (92.0, "Data FSVA 2025: 514 kabupaten/kota di 38 provinsi\n12 indikator ketahanan pangan (+ IKP resmi sebagai pembanding)"),
    (80.0, "Audit data & EDA: kelengkapan, duplikasi, outlier IQR\n(dipertahankan), kemencengan, dan korelasi antarikator"),
    (68.0, "Preprocessing: standardisasi z-score 12 indikator\n(StandardScalerNative, Python + NumPy, ddof = 0)"),
    (56.0, "Implementasi K-Means native (Python + NumPy)\nLloyd + k-means++, n_init = 50, max_iter = 300, K = 2–10"),
    (44.0, "Evaluasi jumlah klaster: WCSS (elbow), Silhouette native,\ndan stabilitas 8 seed (ARI native)"),
    (32.0, "Kandidat klaster terpilih: K = 2 → model final (seed = 42)"),
    (20.0, "Evaluasi & interpretasi: eta-squared, tabel silang,\nARI/NMI vs IKP (6 kelompok & rentan–tidak rentan), PCA 2D"),
    (8.0, "Deployment Streamlit (data training):\ntampilkan klaster 514 wilayah, daftar anggota tiap klaster,\nprofil & evaluasi — TANPA input data baru"),
]

h = 9.0
x0, w = 4.0, 68.0
for yc, text in boxes:
    color = "#E8F1FB" if yc != 8.0 else "#FFF1E0"
    edge = "#1F4E79" if yc != 8.0 else "#B45F06"
    patch = FancyBboxPatch(
        (x0, yc - h / 2), w, h,
        boxstyle="round,pad=0.35,rounding_size=1.6",
        linewidth=1.7, edgecolor=edge, facecolor=color,
    )
    ax.add_patch(patch)
    ax.text(x0 + w / 2, yc, text, ha="center", va="center", fontsize=9.6, color="#1A1A1A", linespacing=1.35)

# panah vertikal antar kotak
for (y1, _), (y2, _) in zip(boxes[:-1], boxes[1:]):
    ax.add_patch(FancyArrowPatch(
        (x0 + w / 2, y1 - h / 2 - 0.5), (x0 + w / 2, y2 + h / 2 + 0.65),
        arrowstyle="-|>", mutation_scale=15, linewidth=1.6, color="#44546A", shrinkA=0, shrinkB=0,
    ))

# kotak samping: robustness 2024
side_y, side_h = 50.0, 8.6
side_x, side_w = 79.5, 19.5
side = FancyBboxPatch(
    (side_x, side_y - side_h / 2), side_w, side_h,
    boxstyle="round,pad=0.35,rounding_size=1.4",
    linewidth=1.4, edgecolor="#7F7F7F", facecolor="#F2F2F2", linestyle="--",
)
ax.add_patch(side)
ax.text(side_x + side_w / 2, side_y, "Data FSVA 2024\n(robustness/backcasting)\nscaler terpisah", ha="center", va="center", fontsize=8.2, color="#333333", linespacing=1.3)
ax.add_patch(FancyArrowPatch(
    (side_x - 0.6, side_y), (x0 + w + 0.45, 52.5),
    arrowstyle="-|>", mutation_scale=13, linewidth=1.4, color="#7F7F7F",
    connectionstyle="arc3,rad=-0.12", shrinkA=0, shrinkB=0,
))

ax.text(
    50, 99.8,
    "Tahapan Penelitian Revisi — K-Means Native FSVA 2025",
    ha="center", va="top", fontsize=13.5, fontweight="bold", color="#1F3864",
)

fig.savefig(OUT, bbox_inches="tight", facecolor="white")
plt.close(fig)
print("saved", OUT)
