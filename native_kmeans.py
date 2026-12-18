"""Implementasi native (Python + NumPy murni) untuk StandardScaler, K-Means,
PCA, dan metrik evaluasi klaster tanpa ketergantungan pada scikit-learn.
"""

from __future__ import annotations

import numpy as np


class StandardScalerNative:
    """Standardisasi z-score: (x - mean) / std dengan ddof=0."""

    def __init__(self) -> None:
        self.mean_: np.ndarray | None = None
        self.scale_: np.ndarray | None = None

    def fit(self, X: np.ndarray) -> "StandardScalerNative":
        arr = np.asarray(X, dtype=float)
        self.mean_ = np.mean(arr, axis=0)
        std = np.std(arr, axis=0, ddof=0)
        self.scale_ = np.where(std == 0.0, 1.0, std)
        return self

    def transform(self, X: np.ndarray) -> np.ndarray:
        if self.mean_ is None or self.scale_ is None:
            raise RuntimeError("Scaler belum di-fit.")
        arr = np.asarray(X, dtype=float)
        return (arr - self.mean_) / self.scale_

    def fit_transform(self, X: np.ndarray) -> np.ndarray:
        return self.fit(X).transform(X)


class KMeansNative:
    """Implementasi native algoritma K-Means (Lloyd) dengan inisialisasi k-means++."""

    def __init__(
        self,
        n_clusters: int = 2,
        init: str = "k-means++",
        n_init: int = 50,
        max_iter: int = 300,
        tol: float = 1e-4,
        random_state: int = 42,
    ) -> None:
        self.n_clusters = int(n_clusters)
        self.init = init
        self.n_init = int(n_init)
        self.max_iter = int(max_iter)
        self.tol = float(tol)
        self.random_state = int(random_state)

        self.cluster_centers_: np.ndarray | None = None
        self.labels_: np.ndarray | None = None
        self.inertia_: float = float("inf")
        self.n_iter_: int = 0

    def _init_kmeans_pp(self, X: np.ndarray, rng: np.random.RandomState) -> np.ndarray:
        n_samples = X.shape[0]
        centers = np.empty((self.n_clusters, X.shape[1]), dtype=float)
        first_idx = int(rng.randint(0, n_samples))
        centers[0] = X[first_idx]

        closest_dist_sq = np.sum((X - centers[0]) ** 2, axis=1)
        for c in range(1, self.n_clusters):
            total = float(np.sum(closest_dist_sq))
            if total <= 0.0:
                idx = int(rng.randint(0, n_samples))
            else:
                probs = closest_dist_sq / total
                idx = int(rng.choice(n_samples, p=probs))
            centers[c] = X[idx]
            dist_sq = np.sum((X - centers[c]) ** 2, axis=1)
            closest_dist_sq = np.minimum(closest_dist_sq, dist_sq)
        return centers

    def _init_random(self, X: np.ndarray, rng: np.random.RandomState) -> np.ndarray:
        indices = rng.choice(X.shape[0], size=self.n_clusters, replace=False)
        return X[indices].copy()

    @staticmethod
    def _assign_labels(X: np.ndarray, centers: np.ndarray) -> tuple[np.ndarray, float]:
        # Hitung jarak kuadrat Euclidean dari setiap titik ke setiap centroid
        diff = X[:, np.newaxis, :] - centers[np.newaxis, :, :]
        sq_dists = np.sum(diff ** 2, axis=2)
        labels = np.argmin(sq_dists, axis=1)
        inertia = float(np.sum(sq_dists[np.arange(X.shape[0]), labels]))
        return labels, inertia

    def _run_single(
        self, X: np.ndarray, rng: np.random.RandomState
    ) -> tuple[np.ndarray, np.ndarray, float, int]:
        if self.init == "k-means++":
            centers = self._init_kmeans_pp(X, rng)
        else:
            centers = self._init_random(X, rng)

        n_iter = 0
        labels = np.zeros(X.shape[0], dtype=int)
        inertia = float("inf")

        for it in range(1, self.max_iter + 1):
            n_iter = it
            labels, inertia = self._assign_labels(X, centers)

            new_centers = np.zeros_like(centers)
            for k in range(self.n_clusters):
                mask = labels == k
                if np.any(mask):
                    new_centers[k] = np.mean(X[mask], axis=0)
                else:
                    # Jika ada cluster kosong, pilih titik terjauh dari centroidnya
                    diff = X - centers[labels]
                    farthest_idx = int(np.argmax(np.sum(diff ** 2, axis=1)))
                    new_centers[k] = X[farthest_idx]

            shift = float(np.sum((new_centers - centers) ** 2))
            centers = new_centers
            if shift <= self.tol:
                break

        labels, inertia = self._assign_labels(X, centers)
        return centers, labels, inertia, n_iter

    def fit(self, X: np.ndarray) -> "KMeansNative":
        arr = np.asarray(X, dtype=float)
        rng = np.random.RandomState(self.random_state)

        best_inertia = float("inf")
        best_centers = None
        best_labels = None
        best_iter = 0

        for _ in range(self.n_init):
            centers, labels, inertia, n_iter = self._run_single(arr, rng)
            if inertia < best_inertia:
                best_inertia = inertia
                best_centers = centers
                best_labels = labels
                best_iter = n_iter

        self.cluster_centers_ = best_centers
        self.labels_ = best_labels
        self.inertia_ = best_inertia
        self.n_iter_ = best_iter
        return self

    def fit_predict(self, X: np.ndarray) -> np.ndarray:
        self.fit(X)
        assert self.labels_ is not None
        return self.labels_.copy()

    def transform(self, X: np.ndarray) -> np.ndarray:
        """Jarak Euclidean setiap baris ke masing-masing centroid."""
        if self.cluster_centers_ is None:
            raise RuntimeError("Model KMeansNative belum di-fit.")
        arr = np.asarray(X, dtype=float)
        diff = arr[:, np.newaxis, :] - self.cluster_centers_[np.newaxis, :, :]
        return np.sqrt(np.sum(diff ** 2, axis=2))


class PCANative:
    """Principal Component Analysis (PCA) native berbasis Singular Value Decomposition."""

    def __init__(self, n_components: int = 2) -> None:
        self.n_components = int(n_components)
        self.mean_: np.ndarray | None = None
        self.components_: np.ndarray | None = None
        self.explained_variance_ratio_: np.ndarray | None = None

    def fit(self, X: np.ndarray) -> "PCANative":
        arr = np.asarray(X, dtype=float)
        n_samples = arr.shape[0]
        self.mean_ = np.mean(arr, axis=0)
        centered = arr - self.mean_
        _, singular_values, vt = np.linalg.svd(centered, full_matrices=False)
        explained_variance = (singular_values ** 2) / (n_samples - 1)
        total_var = np.sum(explained_variance)
        ratio = explained_variance / total_var if total_var > 0 else np.zeros_like(explained_variance)

        # Pastikan orientasi tanda komponen deterministik (elemen absolut terbesar positif)
        components = vt[: self.n_components].copy()
        for i in range(components.shape[0]):
            max_abs_idx = int(np.argmax(np.abs(components[i])))
            if components[i, max_abs_idx] < 0:
                components[i] *= -1.0

        self.components_ = components
        self.explained_variance_ratio_ = ratio[: self.n_components]
        return self

    def transform(self, X: np.ndarray) -> np.ndarray:
        if self.mean_ is None or self.components_ is None:
            raise RuntimeError("PCA belum di-fit.")
        arr = np.asarray(X, dtype=float)
        return (arr - self.mean_) @ self.components_.T

    def fit_transform(self, X: np.ndarray) -> np.ndarray:
        return self.fit(X).transform(X)


def silhouette_score_native(X: np.ndarray, labels: np.ndarray) -> float:
    """Hitung rata-rata Silhouette Coefficient (jarak Euclidean) secara native."""
    arr = np.asarray(X, dtype=float)
    lbl = np.asarray(labels)
    unique_labels = np.unique(lbl)
    if len(unique_labels) < 2 or len(unique_labels) >= len(arr):
        return 0.0

    # Matriks jarak Euclidean berpasangan
    diff = arr[:, np.newaxis, :] - arr[np.newaxis, :, :]
    dist_matrix = np.sqrt(np.sum(diff ** 2, axis=2))

    n = arr.shape[0]
    sil_values = np.zeros(n, dtype=float)

    for i in range(n):
        own_label = lbl[i]
        own_mask = lbl == own_label
        own_count = int(np.sum(own_mask))
        if own_count <= 1:
            sil_values[i] = 0.0
            continue

        a_i = float(np.sum(dist_matrix[i, own_mask]) / (own_count - 1))

        b_i = float("inf")
        for other_label in unique_labels:
            if other_label == own_label:
                continue
            other_mask = lbl == other_label
            mean_dist = float(np.mean(dist_matrix[i, other_mask]))
            if mean_dist < b_i:
                b_i = mean_dist

        denom = max(a_i, b_i)
        sil_values[i] = (b_i - a_i) / denom if denom > 0.0 else 0.0

    return float(np.mean(sil_values))


def _comb2(n: np.ndarray | int | float) -> np.ndarray | float:
    return n * (n - 1) / 2.0


def _contingency_matrix(labels_true: np.ndarray, labels_pred: np.ndarray) -> np.ndarray:
    u_vals = np.unique(labels_true)
    v_vals = np.unique(labels_pred)
    u_idx = np.searchsorted(u_vals, labels_true)
    v_idx = np.searchsorted(v_vals, labels_pred)
    mat = np.zeros((len(u_vals), len(v_vals)), dtype=np.int64)
    np.add.at(mat, (u_idx, v_idx), 1)
    return mat


def adjusted_rand_score_native(labels_true: np.ndarray, labels_pred: np.ndarray) -> float:
    """Adjusted Rand Index (Huber & Arabie) secara native."""
    u = np.asarray(labels_true)
    v = np.asarray(labels_pred)
    n = len(u)
    if n == 0:
        return 1.0

    contingency = _contingency_matrix(u, v)
    sum_comb_c = float(np.sum(_comb2(contingency)))
    sum_comb_a = float(np.sum(_comb2(np.sum(contingency, axis=1))))
    sum_comb_b = float(np.sum(_comb2(np.sum(contingency, axis=0))))
    total_comb = float(_comb2(n))

    if total_comb == 0.0:
        return 1.0

    expected_index = (sum_comb_a * sum_comb_b) / total_comb
    max_index = 0.5 * (sum_comb_a + sum_comb_b)
    denom = max_index - expected_index
    if denom == 0.0:
        return 1.0 if sum_comb_c == expected_index else 0.0
    return float((sum_comb_c - expected_index) / denom)


def normalized_mutual_info_score_native(labels_true: np.ndarray, labels_pred: np.ndarray) -> float:
    """Normalized Mutual Information (rata-rata aritmetika) secara native."""
    u = np.asarray(labels_true)
    v = np.asarray(labels_pred)
    n = len(u)
    if n == 0:
        return 1.0

    contingency = _contingency_matrix(u, v).astype(float)
    a = np.sum(contingency, axis=1)
    b = np.sum(contingency, axis=0)

    def _entropy(counts: np.ndarray) -> float:
        probs = counts[counts > 0] / n
        return float(-np.sum(probs * np.log(probs)))

    h_u = _entropy(a)
    h_v = _entropy(b)
    if h_u == 0.0 and h_v == 0.0:
        return 1.0

    nz_rows, nz_cols = np.nonzero(contingency)
    p_ij = contingency[nz_rows, nz_cols] / n
    p_i = a[nz_rows] / n
    p_j = b[nz_cols] / n
    mi = float(np.sum(p_ij * np.log(p_ij / (p_i * p_j))))

    denom = 0.5 * (h_u + h_v)
    return float(mi / denom) if denom > 0.0 else 0.0
